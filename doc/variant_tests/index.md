# Variant Test Specification

The tests of a whole variant, each with the software requirement it tests and its results.

{% set features = report_data.features %}
{% if report_data.variant_name == "Disco" %}
```{vtest} variants.Disco.test_disco_variant.test_holding_the_power_button_turns_the_light_green
:id: VT_DISCO-002
:tests: SWRS_POWER-001, SWRS_COLOR-001

Holding the power button for 10 task cycles switches the light on, and the light is green.
```

```{vtest} variants.Disco.test_disco_variant.test_a_short_press_does_not_switch_the_light_on
:id: VT_DISCO-003
:tests: SWRS_POWER-002

A press of 9 task cycles, one less than the debounce, leaves the light off.
```

```{vtest} variants.Disco.test_disco_variant.test_blinking_flashes_at_most_three_times_per_second
:id: VT_DISCO-001
:tests: SWRS_BLINK-002

With the knob at 100 (the fastest blink), the light changes at most six times in 100 task cycles of
10 ms, so it flashes at most three times in one second.
```
{% elif report_data.variant_name == "Sleep" %}
```{vtest} variants.Sleep.test_sleep_variant.test_the_power_button_toggles_the_light
:id: VT_SLEEP-001
:tests: SWRS_POWER-001

A press of the power button switches the light on, and the next press switches it off.
```

```{vtest} variants.Sleep.test_sleep_variant.test_a_short_press_does_not_toggle_the_light
:id: VT_SLEEP-002
:tests: SWRS_POWER-002

A press of 9 task cycles, one less than the debounce, leaves the light off.
```

```{vtest} variants.Sleep.test_sleep_variant.test_the_brightness_follows_the_main_knob
:id: VT_SLEEP-003
:tests: SWRS_BRIGHT-001

With the knob turned up to 100 % the light has the brightness 255, and turned down to 0 % it has 0.
```

```{vtest} variants.Sleep.test_sleep_variant.test_the_light_is_purple
:id: VT_SLEEP-004
:tests: SWRS_COLOR-001

The light that is on is purple: blue with half as much red, and no green.
```
{% elif report_data.variant_name == "Spa" %}
```{vtest} variants.Spa.test_spa_variant.test_the_power_button_toggles_the_light
:id: VT_SPA-001
:tests: SWRS_POWER-001

A press of the power button switches the light on, and the next press switches it off.
```

```{vtest} variants.Spa.test_spa_variant.test_a_short_press_does_not_toggle_the_light
:id: VT_SPA-002
:tests: SWRS_POWER-002

A press of 9 task cycles, one less than the debounce, leaves the light off.
```

```{vtest} variants.Spa.test_spa_variant.test_the_brightness_rises_and_falls_within_one_period
:id: VT_SPA-003
:tests: SWRS_BRIGHT-002

Over one period of 10 seconds the brightness of the light goes from 50 up to 200 and back.
```

```{vtest} variants.Spa.test_spa_variant.test_the_light_shows_purple_and_green_in_turn
:id: VT_SPA-004
:tests: SWRS_COLOR-001, SWRS_COLOR-002

Over two periods the light is purple or green, and it changes its colour twice.
```
{% else %}
This variant has no variant tests.
{% endif %}
