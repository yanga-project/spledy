# {{ variant }} aggregated traceability report

The trace items of all builds of the variant, merged into one set, and the findings of the traceability rules on that set. A link that one build has counts for the whole variant.

## Totals

One row per trace item type that a traceability rule asks a link of. Missing counts the trace items with at least one finding; traced is the total minus missing.

```{traceability-totals}
```

## Findings

The first table counts the findings per rule. The second lists each trace item that breaks a rule. Platforms names the builds that contain the trace item, so you see where a gap comes from: for example, a spec that only `pc_terminal` builds has no test, because `pc_terminal` has no tests.

```{traceability-findings}
:platforms:
```

## Trace graph

The trace items and their links, on a page of its own. Choose a customer requirement or a component there to see everything it traces to, down to the test results.

```{trace-graph}
```
