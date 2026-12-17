# Software Detailed Design

```{toctree}
:maxdepth: 2
:caption: Table of Contents
```

{% set features = report_data.features %}
{% set knob_is_used = features.BLINKING or features.BRIGHTNESS_ADJUSTMENT_MANUAL %}
{% set colours_take_turns = features.COLOR_1_IS_ENABLED and features.BRIGHTNESS_ADJUSTMENT_AUTOMATIC %}

## Introduction

The runtime environment (RTE) passes values from one component to another. Each interface stores the
last value its writer set and gives it to every reader, until the writer sets a new one.

## Interfaces

```{spec} Power key pressed event
:id: SWDD_RTE-001
:refines: ARCH_RTE_POWER_KEY

`RteSetPowerKeyPressedEvent()` stores whether a debounced press of the power key happened, and
`RteGetPowerKeyPressedEvent()` returns the stored value.
```

```{spec} Power state
:id: SWDD_RTE-002
:refines: ARCH_RTE_POWER_STATE

`RteSetPowerState()` stores the power state, and `RteGetPowerState()` returns it.
```

```{spec} Light value
:id: SWDD_RTE-003
:refines: ARCH_RTE_LIGHT_VALUE

`RteSetLightValue()` stores the light value, a colour at a brightness, and `RteGetLightValue()`
copies it into the caller's variable.
```

{% if knob_is_used %}
```{spec} Main knob value
:id: SWDD_RTE-004
:refines: ARCH_RTE_MAIN_KNOB

`RteSetMainKnobValue()` stores the main knob value as a percentage, clamped to 100, and
`RteGetMainKnobValue()` returns it.
```
{% endif %}

{% if features.BRIGHTNESS_ADJUSTMENT_ENABLED %}
```{spec} Brightness value
:id: SWDD_RTE-005
:refines: ARCH_RTE_BRIGHTNESS

`RteSetBrightnessValue()` stores the brightness of the light, and `RteGetBrightnessValue()` returns it.
```
{% endif %}

{% if colours_take_turns %}
```{spec} Brightness adjustment counter
:id: SWDD_RTE-006
:refines: ARCH_RTE_BRIGHTNESS_COUNTER

`RteSetBrightnessAdjustmentCounter()` stores the position of the brightness cycle, and
`RteGetBrightnessAdjustmentCounter()` copies it into the caller's variable.
```
{% endif %}
