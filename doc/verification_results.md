# Verification Results

{#- Results merged over several components or integrations, the variant test, and everything together. -#}
{% for title, files in [
    ("All components", report_data.files("component", "merged")),
    ("All Integrations", report_data.files("integration", "merged")),
    ("Variant", report_data.files("variant", "test") + report_data.files("variant", "coverage")),
    ("Overall", report_data.files("overall")),
] if files %}

## {{ title }}

```{toctree}
:maxdepth: 1

{% for file in files %}
{{ file }}
{% endfor %}
```

{% endfor %}

## Traceability

```{toctree}
:maxdepth: 1

/doc/traceability
```
