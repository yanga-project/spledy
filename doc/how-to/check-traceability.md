# Check the traceability of a report

Every variant report and every component report has a Traceability Report page. It lists the needs of
that report that break a traceability rule, with the need, its type, the rule, the severity and the
rule's message, and a count per rule. A report without findings says so, and a build in which the rules
did not run says that instead.

The rules are sphinx-needs schema rules in `conf.py` (`needs_schema_definitions`). They follow the
trace model of the product line documentation (`doc/trace_model.md`):

- `test-results-required` (violation): a unit or variant test spec has at least one test result.
- `test-traces-to-spec` (violation): a test spec tests at least one spec, and its `tests` links point only to specs.
- `impl-traces-to-spec` (violation): an implementation implements at least one spec, and its `implements` links point only to specs.
- `spec-is-tested` (warning): a spec is tested by at least one test spec.
- `spec-is-implemented` (warning): a spec is implemented by at least one implementation.
- `hazard-arises-from-req` (violation): a hazard arises from at least one software requirement (a function), and only from those.
- `safetygoal-mitigates-hazard` (violation): a safety goal mitigates at least one hazard, and only hazards.
- `req-satisfies-custreq-or-safetygoal` (violation): a software requirement satisfies at least one customer requirement or safety goal, and only those.
- `arch-realises-req` (violation): an architecture element realises at least one software requirement, and only software requirements.
- `spec-refines-arch` (warning): a spec refines at least one architecture element, and only architecture elements.
- `spec-realises-only-req` (violation): a spec that realises something realises only software requirements.
- `vtest-traces-to-req` (violation): a variant test spec tests at least one software requirement, and only software requirements.
- `req-is-tested` (warning): a software requirement is tested by at least one variant test spec.
- `itest-traces-to-arch` (violation): an integration test spec tests at least one architecture element, and only architecture elements.
- `interface-is-tested` (warning): an architecture element tagged `interface` is tested by at least one integration test spec.

Each report is its own Sphinx build, so a page shows the findings of exactly that variant or component.
A spec that is tested only behind a feature the variant does not select shows up in that variant's
report only.

Findings never fail the build. sphinx-needs logs them and writes them to `schema_violations.json` in the
report's output folder; the `traceability-findings` directive reads
that file and renders the page. The product line documentation report has no Traceability Report page.

To add a rule, add an entry with an `id` to `needs_schema_definitions`. The page reads the rule's name
from the `id`, so give every rule one.

## The variant aggregated traceability report

A build sees only its own trace items. A platform without tests, such as `pc_terminal`, lists every spec
as untested, although the `test` build of the same variant tests it. The variant aggregated traceability
report answers whether the variant as a whole is traced.

A trace item is one element of the trace chain: a requirement, a spec, an implementation, a test or a test
result (sphinx-needs calls it a "need"). The report merges the trace items of all builds of a variant that
wrote a `needs.json`: each trace item once, with the union of its links and the platforms whose build has
it. The traceability rules above then run once on the merged set, so a spec tested on one platform counts
as tested.

The SPL pipeline (`spl_pypeline.yaml`, step `BuildVariantAggregatedReports` of yanga-core) builds one report per variant into
`.yanga/build/variants/<variant>/aggregated/reports/`, and the SPL overview links each one on its
variant's card, above the builds. The report shows:

- **Totals:** one row per trace item type that a rule asks a link of, with the number of trace items, the
  traced ones and the missing ones. A trace item is missing when it has at least one finding.
- **Findings:** the same table as on the Traceability Report page of a build, with a Platforms column that lists the platforms
  of each trace item.
- **Trace graph:** a link to a page of its own, which uses the full window.
  It starts with every trace item except the test results.
  The list on the left has one heading per trace item type that the report has, such as "Customer Requirement"
  or "Architecture Element". Choose a trace item in the list, or search for any ID or title, to see everything
  it traces to: up to the customer requirements and down to the tests. A trace item that breaks a rule has a
  red border and names the rule. The rest of the page is described in the docs of the package:
  [The trace graph page](https://github.com/yanga-project/sphinx-needs-trace/blob/main/docs/trace-graph.md).

The directives `traceability-findings`, `traceability-totals` and `trace-graph` come from the package
sphinx-needs-trace; its docs describe their options: [Usage](https://github.com/yanga-project/sphinx-needs-trace/blob/main/docs/usage.md).
The merge of the builds is the package's `merge_needs_files`:
[Merge the trace items of several builds](https://github.com/yanga-project/sphinx-needs-trace/blob/main/docs/merge.md).

The `trace-graph` directive shows the trace items of the report it is built in. The Traceability Report page of every
variant and component report has it, in the section "Trace graph"; in a component report it opens on that component:

````markdown
```{trace-graph}
:start: ARCH_LC
```
````
