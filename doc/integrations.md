# Integrations

{#- An integration component with its pages by kind, the same on every platform. -#}
{% for component in report_data.components if report_data.files("integration", component.name) %}

## {{ component.name }}

{% set pages = namespace(lines=[]) %}
{% for kind in ["docs", "sources", "test", "coverage", "static-analysis"] %}
{% set pages.lines = pages.lines + report_data.files("integration", component.name, kind) %}
{% endfor %}
{% set pages.lines = pages.lines + (report_data.files("integration", component.name) | reject("in", pages.lines) | list) %}

Integrates: {{ component.integrates | join(", ") }}

```{toctree}
:maxdepth: 1

{% for file in pages.lines %}
{{ file }}
{% endfor %}
```

{% else %}

This variant has no integration components on this platform.

{% endfor %}
