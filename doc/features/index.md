# Features

The features of the feature model, one need per feature the variant selects. The feature model is built
from the customer requirements: it holds a feature only where customers differ, so that a function can be
switched on or off or set per variant. A feature has no trace links; each need names its definition in the
feature model (`KConfig`).

Switching the light on and off with the power button has no feature: every variant has it.

{% set features = report_data.features %}
{% if features.BLINKING %}
```{feature} Blinking
:id: FEAT_BLINKING

Switches the blinking function on: Disco blinks, Sleep and Spa do not. Defined as
[`config BLINKING`](source:KConfig#2) in the feature model.
```
{% endif %}

{% if features.BRIGHTNESS_ADJUSTMENT_MANUAL %}
```{feature} Manual brightness adjustment
:id: FEAT_BRIGHTNESS_MANUAL

The user sets the brightness. One of the two modes of the choice
[`BRIGHTNESS_ADJUSTMENT`](source:KConfig#6), which a blinking variant cannot select.
```
{% endif %}

{% if features.BRIGHTNESS_ADJUSTMENT_AUTOMATIC %}
```{feature} Automatic brightness adjustment
:id: FEAT_BRIGHTNESS_AUTOMATIC

The brightness rises and falls by itself. One of the two modes of the choice
[`BRIGHTNESS_ADJUSTMENT`](source:KConfig#6), which a blinking variant cannot select.
```

```{feature} Brightness adjustment period
:id: FEAT_BRIGHTNESS_PERIOD

The length of one rise and fall of the brightness, in seconds. This variant sets it to
{{ features.BRIGHTNESS_ADJUSTMENT_PERIOD }}. A feature with a value, not a switch: defined as
[`config BRIGHTNESS_ADJUSTMENT_PERIOD`](source:KConfig#21) with the range 1 to 60.
```
{% endif %}

{% set colour = "green" if features.COLOR_GREEN else "blue" if features.COLOR_BLUE else "red" if features.COLOR_RED else "purple" %}
```{feature} Colour
:id: FEAT_COLOR

The colour of the light. This variant selects {{ colour }}. Defined as the choice
[`COLOR`](source:components/light_controller/KConfig#2) in the feature model of the `light_controller`
component.
```

{% if features.COLOR_1_IS_ENABLED %}
{% set second_colour = "green" if features.COLOR_1_GREEN else "blue" if features.COLOR_1_BLUE else "red" if features.COLOR_1_RED else "purple" %}
```{feature} Second colour
:id: FEAT_COLOR_1

A second colour that the light shows in turn with the first. This variant selects {{ second_colour }}.
Defined as the choice [`COLOR_1`](source:components/light_controller/KConfig#18), whose default is off.
```
{% endif %}
