# Software Architecture

The architecture follows the arc42 template. This chapter holds the sections that depend on the variant's
configuration; the sections that are the same for every variant are in the product line documentation.

{% set features = report_data.features %}
{% set knob_is_used = features.BLINKING or features.BRIGHTNESS_ADJUSTMENT_MANUAL %}
{% set colours_take_turns = features.COLOR_1_IS_ENABLED and features.BRIGHTNESS_ADJUSTMENT_AUTOMATIC %}

## 5 Building Block View

### Level 1

All software components communicate only through the RTE (Runtime Environment). The architecture
elements below realise the software requirements; the detailed design of each component refines
them. An element tagged `interface` is an RTE interface between two components, and an integration
test exercises it with the components on both of its sides.

```{mermaid}
flowchart LR
    BTN["button_interface<br/>(platform adapter)"]
    PB["power_button"]
    PSP["power_signal_processing"]
    MCK["main_control_knob"]
{% if features.BRIGHTNESS_ADJUSTMENT_ENABLED %}
    BC["brightness_controller"]
{% endif %}
    LC["light_controller"]
    LED["led_interface<br/>(platform adapter)"]

    BTN -->|key state| PB
    BTN -->|key state| MCK
    PB -->|power key pressed event| PSP
    PSP -->|power state| LC
{% if features.BLINKING %}
    MCK -->|main knob value| LC
{% elif features.BRIGHTNESS_ADJUSTMENT_MANUAL %}
    MCK -->|main knob value| BC
{% endif %}
{% if features.BRIGHTNESS_ADJUSTMENT_ENABLED %}
    BC -->|brightness| LC
{% endif %}
{% if colours_take_turns %}
    BC -->|position in the brightness cycle| LC
{% endif %}
    LC -->|light value| LED

    classDef adapter fill:#E1F5EE,stroke:#0F6E56,color:#085041
    class BTN,LED adapter
```

The components of this variant and the RTE interfaces between them. Each arrow is one RTE interface, named by
the value it carries. The two adapters are the only parts that differ between platforms.

#### Components

```{arch} power_button
:id: ARCH_PB
:realises: SWRS_POWER-002

The component that reads the power button and reports a press only after it is debounced.
```

```{arch} power_signal_processing
:id: ARCH_PSP
:realises: SWRS_POWER-001

The component that toggles the power state on each reported press of the power button.
```

{% set light_controller_realises = ["SWRS_POWER-001", "SWRS_COLOR-001"]
    + (["SWRS_BLINK-001", "SWRS_BLINK-002"] if features.BLINKING else [])
    + (["SWRS_BRIGHT-001"] if features.BRIGHTNESS_ADJUSTMENT_MANUAL else [])
    + (["SWRS_BRIGHT-002"] if features.BRIGHTNESS_ADJUSTMENT_AUTOMATIC else [])
    + (["SWRS_COLOR-002"] if colours_take_turns else []) %}
```{arch} light_controller
:id: ARCH_LC
:realises: {{ light_controller_realises | join(", ") }}

The component that sets the light value from the power state: off, or the selected colour at the
current brightness{% if features.BLINKING %}, and blinks it{% endif %}.
```

{# The knob component is built into every variant. Where no function uses its value, it realises nothing,
   and the Traceability Report page says so. #}
```{arch} main_control_knob
:id: ARCH_MCK{%- if knob_is_used %}
:realises: {{ "SWRS_BLINK-001" if features.BLINKING else "SWRS_BRIGHT-001" }}{%- endif %}

The component that raises and lowers the main knob value with the up and down keys.
```

{% if features.BRIGHTNESS_ADJUSTMENT_ENABLED %}
```{arch} brightness_controller
:id: ARCH_BC
:realises: {{ "SWRS_BRIGHT-001" if features.BRIGHTNESS_ADJUSTMENT_MANUAL else "SWRS_BRIGHT-002" }}

The component that computes the brightness of the light in every task cycle,
{% if features.BRIGHTNESS_ADJUSTMENT_MANUAL %}from the main knob value{% else %}as a rise and fall over the brightness adjustment period{% endif %}.
```
{% endif %}

#### Interfaces

```{arch} RteSetPowerKeyPressedEvent / RteGetPowerKeyPressedEvent
:id: ARCH_RTE_POWER_KEY
:tags: interface
:realises: SWRS_POWER-001, SWRS_POWER-002

The RTE interface through which `power_button` reports a debounced press to `power_signal_processing`.
```

```{arch} RteSetPowerState / RteGetPowerState
:id: ARCH_RTE_POWER_STATE
:tags: interface
:realises: SWRS_POWER-001

The RTE interface through which `power_signal_processing` gives the power state to `light_controller`.
```

```{arch} RteSetLightValue / RteGetLightValue
:id: ARCH_RTE_LIGHT_VALUE
:tags: interface
:realises: SWRS_POWER-001, SWRS_COLOR-001

The RTE interface through which `light_controller` gives the light value, a colour at a brightness, to
the LED adapter of the platform.
```

{% if knob_is_used %}
```{arch} RteSetMainKnobValue / RteGetMainKnobValue
:id: ARCH_RTE_MAIN_KNOB
:tags: interface
:realises: {{ "SWRS_BLINK-001" if features.BLINKING else "SWRS_BRIGHT-001" }}

The RTE interface through which `main_control_knob` gives the main knob value to
{% if features.BLINKING %}`light_controller`, which sets the blink period from it{% else %}`brightness_controller`, which sets the brightness from it{% endif %}.
```
{% endif %}

{% if features.BRIGHTNESS_ADJUSTMENT_ENABLED %}
```{arch} RteSetBrightnessValue / RteGetBrightnessValue
:id: ARCH_RTE_BRIGHTNESS
:tags: interface
:realises: {{ "SWRS_BRIGHT-001" if features.BRIGHTNESS_ADJUSTMENT_MANUAL else "SWRS_BRIGHT-002" }}

The RTE interface through which `brightness_controller` gives the brightness to `light_controller`.
```
{% endif %}

{% if colours_take_turns %}
```{arch} RteSetBrightnessAdjustmentCounter / RteGetBrightnessAdjustmentCounter
:id: ARCH_RTE_BRIGHTNESS_COUNTER
:tags: interface
:realises: SWRS_COLOR-002

The RTE interface through which `brightness_controller` gives its position in the rise and fall to
`light_controller`, which changes the colour when the position starts again at zero.
```
{% endif %}

## 6 Runtime View

### One task cycle

The platform's scheduler calls the application every {{ features.OS_TASK_PERIOD }} ms (`OS_TASK_PERIOD`). In
each task cycle the application calls its components once, in a fixed order, so a value written to the RTE
by one component is read by the next in the same cycle. No component calls another.

```{mermaid}
sequenceDiagram
    participant S as Scheduler (platform)
    participant A as spled
    participant PB as power_button
    participant PSP as power_signal_processing
    participant MCK as main_control_knob
{% if features.BRIGHTNESS_ADJUSTMENT_ENABLED %}
    participant BC as brightness_controller
{% endif %}
    participant LC as light_controller
    participant LED as led_interface (platform)
    participant RTE as RTE

    S->>A: Task_{{ features.OS_TASK_PERIOD }}ms()
    A->>PB: powerButton()
    PB->>RTE: is the power key pressed?
    PB->>RTE: power key pressed event
    A->>PSP: powerSignalProcessing()
    RTE-->>PSP: power key pressed event
    PSP->>RTE: power state
    A->>MCK: mainControlKnob()
    MCK->>RTE: main knob value
{% if features.BRIGHTNESS_ADJUSTMENT_ENABLED %}
    A->>BC: brightnessController()
{% if features.BRIGHTNESS_ADJUSTMENT_MANUAL %}
    RTE-->>BC: main knob value
{% endif %}
    BC->>RTE: brightness
{% if colours_take_turns %}
    BC->>RTE: position in the brightness cycle
{% endif %}
{% endif %}
    A->>LC: lightController()
    RTE-->>LC: power state
{% if features.BLINKING %}
    RTE-->>LC: main knob value
{% endif %}
{% if features.BRIGHTNESS_ADJUSTMENT_ENABLED %}
    RTE-->>LC: brightness
{% endif %}
    LC->>RTE: light value
    A->>LED: ledInterface()
    RTE-->>LED: light value
```

A solid arrow to the RTE writes a value, a dashed arrow from the RTE reads one. The order of the calls is
the order in [`spled()`](source:components/spled/src/spled.c#14).

## 7 Deployment View

{% set platform = report_data.platform_name %}
{# What each platform builds and with which toolchain; the overview of all platforms is in the product line
   documentation. #}
{% set deployments = {
    "test": ["the host compiler", "the host", "no product binary: the test executables of the components, the integrations and the variant, with their results"],
    "pc_terminal": ["clang", "a PC terminal (Windows or Linux)", "an executable that reads the keyboard and prints the light"],
    "pc_gui": ["the host compiler", "a PC (Windows, Linux or macOS)", "the variant as a shared library, loaded by the Python GUI and by the variant tests"],
    "arduino_uno_r3": ["avr-gcc", "the Arduino Uno R3", "a firmware image for the board"],
    "tc375": ["tricore-elf GCC", "the Infineon AURIX TC375 ShieldBuddy", "a firmware image for the board"],
    "zephyr_sim": ["the host compiler, as a Zephyr application", "Zephyr `native_sim` (Linux only)", "an executable that runs the Zephyr application on the host"],
    "zephyr_esp32h2": ["riscv64-zephyr-elf, as a Zephyr application", "the ESP32-H2 devkit", "a Zephyr firmware image for the board"],
    "zephyr_esp32h2_waveshare": ["riscv64-zephyr-elf, as a Zephyr application", "the Waveshare ESP32-H2-DEV-KIT-N4, a board defined in this repository", "a Zephyr firmware image for the board"],
} %}
{% set deployment = deployments.get(platform) %}

This report is for the variant {{ report_data.variant_name }} on the platform `{{ platform }}`.

```{mermaid}
flowchart TB
    subgraph TARGET["{{ (deployment[1] if deployment else platform) | replace("`", "") }}"]
        subgraph PLATFORM["Platform {{ platform }}"]
            SCHED["Scheduler<br/>calls the application every task cycle"]
            BTN["Button adapter<br/>behind button_interface"]
            LED["LED adapter<br/>behind led_interface"]
        end
        APP["Product code of {{ report_data.variant_name }}<br/>the same on every platform"]
    end
    SCHED --> APP
    BTN --> APP
    APP --> LED
```

{% if deployment %}
- **Toolchain:** {{ deployment[0] }}
- **Target:** {{ deployment[1] }}
- **Built artefact:** {{ deployment[2] }}
{% endif %}

The product code is the same on every platform. The platform brings the scheduler that calls the
application and the adapters behind `button_interface` and `led_interface`.

{# The variants that select from the platform's own feature model, and the file with their selection. #}
{% set platform_selection = {
    "Disco/zephyr_esp32h2": "variants/Disco/zephyr_esp32h2.txt",
    "Disco/zephyr_esp32h2_waveshare": "variants/Disco/zephyr_esp32h2_waveshare.txt",
}.get(report_data.variant_name ~ "/" ~ platform) %}
{% if platform_selection %}
### The variant's selection of the platform's options

Zephyr has its own feature model, apart from the product's. This variant selects from it in
`{{ platform_selection }}`:

```{literalinclude} /{{ platform_selection }}
```
{% endif %}
