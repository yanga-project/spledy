# Software Requirements

The requirements on the software of the product line. A functional requirement satisfies a customer
requirement, a safety requirement satisfies a safety goal. The condition of a feature decides which
variants have the requirements of a function.

{% set features = report_data.features %}
{# The customer requirements of the variant's customer, by function. A variant without a customer has none. #}
{% set customer = {
    "Disco": {"power": "CR_DISCO-002", "colour": "CR_DISCO-003"},
    "Sleep": {"power": "CR_SLEEP-001", "colour": "CR_SLEEP-003"},
    "Spa": {"power": "CR_SPA-001", "colour": "CR_SPA-003"},
}.get(report_data.variant_name, {}) %}

## Power

```{req} The power button toggles the light
:id: SWRS_POWER-001{%- if customer.power %}
:satisfies: {{ customer.power }}{%- endif %}

After start the light is off. Each press of the power button switches the light on if it is off, and
off if it is on.
```

```{req} A press counts after 10 task cycles
:id: SWRS_POWER-002{%- if customer.power %}
:satisfies: {{ customer.power }}{%- endif %}

A press of the power button counts only after the button was read as pressed in 10 task cycles in a
row, so that a bouncing contact does not toggle the light.
```

{% if features.BLINKING %}
## Blinking

% Gap on purpose: SWRS_BLINK-001 has no variant test, so the Traceability Report page shows a `req-is-tested`
% finding for it. Do not add a test to remove the finding.
```{req} Blink period follows the main knob
:id: SWRS_BLINK-001
:satisfies: CR_DISCO-001

While the light is on, it switches between on and off. The higher the main knob value, the shorter
the time between two switches.
```

```{req} The light switches no faster than every 170 ms
:id: SWRS_BLINK-002
:satisfies: SG_BLINK-001

The time between two switches of the light is at least 170 ms. The light then flashes at most
2.9 times in one second (1000 ms divided by two switches of 170 ms each).
```
{% endif %}

{% if features.BRIGHTNESS_ADJUSTMENT_MANUAL %}
## Brightness

```{req} Brightness follows the main knob
:id: SWRS_BRIGHT-001
:satisfies: CR_SLEEP-002

While the light is on, its brightness follows the main knob value: 0 % gives brightness 0 and 100 %
gives brightness 255, linear in between.
```
{% endif %}

{% if features.BRIGHTNESS_ADJUSTMENT_AUTOMATIC %}
## Brightness

```{req} Brightness rises and falls in a fixed period
:id: SWRS_BRIGHT-002
:satisfies: CR_SPA-002

While the light is on, its brightness rises linearly from 50 to 200 and falls back to 50. One rise and
fall takes the brightness adjustment period, {{ features.BRIGHTNESS_ADJUSTMENT_PERIOD }} seconds in this
variant.
```
{% endif %}

## Colour

{% set colour = "green" if features.COLOR_GREEN else "blue" if features.COLOR_BLUE else "red" if features.COLOR_RED else "purple" %}
```{req} The light has the selected colour
:id: SWRS_COLOR-001{%- if customer.colour %}
:satisfies: {{ customer.colour }}{%- endif %}

While the light is on, it shows the colour the variant selects: {{ colour }} in this variant.
```

{% if features.COLOR_1_IS_ENABLED and features.BRIGHTNESS_ADJUSTMENT_AUTOMATIC %}
```{req} The two colours take turns
:id: SWRS_COLOR-002
:satisfies: CR_SPA-003

The light changes to the other of its two colours each time a rise and fall of the brightness starts
again.
```
{% endif %}
