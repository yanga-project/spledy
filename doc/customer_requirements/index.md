# Customer Requirements

What each customer of the product line asks for, one need per requirement. The software requirements
link to the customer requirements they satisfy.

{# A customer requirement belongs to the customer of a variant, so the variant decides, not a feature. #}
{% if report_data.variant_name == "Disco" %}
## Customer A: Disco Light

```{custreq} Blinking light
:id: CR_DISCO-001

While the light is on, it blinks, and the user sets how fast it blinks with the main knob.
```

```{custreq} Power button
:id: CR_DISCO-002

The user switches the light on and off with the power button.
```

```{custreq} Green light
:id: CR_DISCO-003

The light is green.
```
{% elif report_data.variant_name == "Sleep" %}
## Customer B: Sleep Light

```{custreq} Power button
:id: CR_SLEEP-001

The user switches the light on and off with the power button.
```

```{custreq} Brightness set by the user
:id: CR_SLEEP-002

While the light is on, the user sets its brightness with the main knob.
```

```{custreq} Purple light
:id: CR_SLEEP-003

The light is purple.
```
{% elif report_data.variant_name == "Spa" %}
## Customer C: Spa Light

```{custreq} Power button
:id: CR_SPA-001

The user switches the light on and off with the power button.
```

```{custreq} Brightness that rises and falls by itself
:id: CR_SPA-002

While the light is on, its brightness rises and falls by itself, slowly and evenly.
```

```{custreq} Two colours in turn
:id: CR_SPA-003

The light shows purple and green in turn.
```
{% else %}
This variant has no customer.
{% endif %}
