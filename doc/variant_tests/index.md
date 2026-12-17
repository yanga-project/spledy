# Variant Test Specification

The tests of a whole variant, each with the software requirement it tests and its results. A test is
written once for all variants; a specification that names a feature is in the report of every variant
that selects it, like its test runs only there.

{% set features = report_data.features %}
## Power

```{vtest} variants.tests.test_power_button.test_the_power_button_toggles_the_light
:id: VT_POWER-001
:tests: SWRS_POWER-001

A press of the power button switches the light on, and the next press switches it off.
```

```{vtest} variants.tests.test_power_button.test_a_short_press_does_not_toggle_the_light
:id: VT_POWER-002
:tests: SWRS_POWER-002

A press of 9 task cycles, one less than the debounce, leaves the light off.
```

{% if features.BLINKING %}
## Blinking

```{vtest} variants.tests.test_blinking.test_blinking_flashes_at_most_three_times_per_second
:id: VT_BLINK-001
:tests: SWRS_BLINK-002

With the knob at 100 (the fastest blink), the light changes at most six times in 100 task cycles of
10 ms, so it flashes at most three times in one second.
```
{% endif %}

{% if features.BRIGHTNESS_ADJUSTMENT_MANUAL %}
## Brightness

```{vtest} variants.tests.test_brightness.test_the_brightness_follows_the_main_knob
:id: VT_BRIGHT-001
:tests: SWRS_BRIGHT-001

With the knob turned up to 100 % the light has the brightness 255, and turned down to 0 % it has 0.
```
{% endif %}

{% if features.BRIGHTNESS_ADJUSTMENT_AUTOMATIC %}
## Brightness

```{vtest} variants.tests.test_brightness.test_the_brightness_rises_and_falls_within_one_period
:id: VT_BRIGHT-002
:tests: SWRS_BRIGHT-002

Over one brightness adjustment period the brightness of the light goes from 50 up to 200 and back.
```
{% endif %}

## Colour

```{vtest} variants.tests.test_colour.test_the_light_has_the_selected_colour
:id: VT_COLOR-001
:tests: SWRS_COLOR-001

The light that is switched on has the colour the variant selects.
```

{% if features.COLOR_1_IS_ENABLED and features.BRIGHTNESS_ADJUSTMENT_AUTOMATIC %}
```{vtest} variants.tests.test_colour.test_the_two_colours_take_turns
:id: VT_COLOR-002
:tests: SWRS_COLOR-002

Over two brightness adjustment periods the light shows its first and its second colour, and it changes
its colour twice.
```
{% endif %}
