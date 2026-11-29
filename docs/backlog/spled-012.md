---
status: Done (2026-11-29)
priority: Medium
---

# [SPLED-012] Variant aggregated traceability report for every variant

## Summary

As the author of a yanga SPL, I want one traceability report per variant that merges the trace data of all its platform builds, with totals, a table of what is missing and an interactive trace graph I can filter by a pattern, so that I can judge whether the whole variant is implemented and tested.

## Description

Each build has its own Traceability Report page (SPLED-007). A platform without tests shows every spec as untested, so no page says whether the variant as a whole is traced. Nothing reads the trace data of more than one build, and no report shows the trace as a graph.

A **trace item** is one element of the trace chain (requirement, spec, implementation, test, result). sphinx-needs calls it a "need"; that word stays only where sphinx-needs is named (`needs.json`, `needimport`).

## What exists

- `doc/_ext/traceability_findings.py`: renders `schema_violations.json` as counts and a findings table.
- `conf.py`: trace item types, link types, 16 schema rules; pages are chosen per report by the scope in yanga-core's report config, split by file (kept so by `test_no_page_asks_for_the_scope`). `needs_build_json` is not set.
- `test/test_spl.py:17-25`: the seven builds the publish node makes, then `spl_pypeline.yaml` renders the overview; `CollectSite` publishes `variants/**/reports/**`.
- yanga-core 0.18.0: a step registers a `PublishedFile`, `WritePublishManifest` writes it, the overview reads only manifests; entries of the SPL run show in the overview's SPL list.
- Checked 2026-11-28 on sphinx-needs 9.3.0: schema rules run on imported needs as on written ones, and a declared extra field survives the import.
- sphinxcontrib-mermaid 2.1.1 loads Mermaid with an inline `import` from `cdn.jsdelivr.net`, without a hash.

## Scope decisions

- **Merge first, then check.** All builds' trace items are merged: each once, with the union of its links and the platforms that have it. The schema rules run once on the merged set, so a spec tested on one platform counts as tested. Rejected: merging the findings of each build (counts gaps another build covers).
- **No own rule code.** The merged file uses the `needs.json` format; the aggregated build imports it with `needimport`, and sphinx-needs writes `schema_violations.json` for the existing directive.
- **A report of its own per variant**, built with Sphinx from the same `conf.py`. Rejected: a page in the SPL report, a Jinja page, a section on the overview.
- **Built here first, moved to yanga-core later**, once the shape of the merged data is known.
- **What builds it.** A step in `spl_pypeline.yaml` runs `sphinx-build` per variant with an environment variable naming the variant; `conf.py` then uses its own front page under `doc/aggregated/` and only that folder. Output: `.yanga/build/variants/<variant>/aggregated/reports/`.
- **How the overview links it.** The step registers each report as a `PublishedFile`, before `WritePublishManifest`; the link shows in the overview's SPL list. No yanga-core change.
- **On the variant card** (2026-11-28, after the UAT): the overview shows each aggregated report on its variant's card, above the builds, and not in the product line documentation. `PublishedFile` has no variant field, so the template picks the entry by its link `variants/<variant>/aggregated/`; a variant field belongs to the move to yanga-core.
- **Which builds feed it:** the builds in `test/test_spl.py` that have a `publish_manifest.json`; the `aggregated/` folders are skipped.
- **Scripts from a CDN only with a hash check.** Cytoscape.js is a copy in `doc/_static` with its licence. Mermaid stays on jsdelivr, with its integrity hash in an import map the browser verifies; diagrams need internet. Rejected: a local Mermaid copy (an ES module, which browsers block from `file://`).
- **Totals:** one row per trace item type that a schema rule asks a link of. Missing = trace items with at least one finding; traced = total minus missing.
- **Graph filter:** an unanchored, case-sensitive regular expression on ID and title; shows the matches, their direct neighbours and the links between them. IDs link to the trace item's entry in the aggregated report.
- **Mermaid stays as it is in this change** (2026-11-28): plan step 2 and the criterion on integrity hashes wait for later work, so the item stays In Progress after this change. Found while planning: sphinxcontrib-mermaid 2.1.1 always writes `import mermaid from "<url>"` as an ES module, and `mermaid@11.12.1/dist/mermaid.esm.min.mjs` imports 146 chunks, so an import map that hashes only the entry leaves the chunks unchecked.
- **The integrity hashes moved to SPLED-014** (2026-11-29): the criterion "No report page loads an external script or module without an integrity hash" and plan step 2 are not part of this item any more, so it can be closed. Decided by the human.
- **Fields that differ between builds** (2026-11-28): links and `platforms` are merged as a union; every other field comes from the first build in sorted platform order. A field that differs is noted in the merged file and shown nowhere in this increment.
- **Builds found on disk** (2026-11-28): the step finds a variant's builds by the `publish_manifest.json` files under `.yanga/build/variants/<variant>/`, skipping `aggregated/`. `test/test_spl.py` deletes old manifests first, so these are its builds.
- **Trace graph after the UAT** (2026-11-28): replaces the graph filter above; agreed on a mockup. The `trace-graph` directive renders a link, and each report that uses it gets one standalone page `trace_graph.html` with the data embedded, so it also opens from `file://`. It shows the trace items of the report it is built in, so it works in any report; `:start:` names the item whose trace it opens on, by ID or, for a component, by title. The Traceability Report page of each variant and component report has it, in a section "Trace graph"; in a component report it opens on its component. The page leaves out the report structure of sphinx-test-reports (test suites, test files, the `links` link type). It starts with the customer requirements, hazards, safety goals, software requirements and architecture elements. A list on the left offers customer requirements, components (architecture elements, by title) and software requirements, and a search over all IDs and titles; choosing one shows its trace: everything above it and everything below it, in layers, a long layer wrapped. Test results are shown only when "Test results" is ticked. A trace item is a box like a class diagram: ID and title, a line, then type, platforms, result and the rules it breaks; one with a finding has a red border. A click highlights the box and its direct links and offers "Show its whole trace", "Hide everything else" and "Open in report"; a double click shows its whole trace. "Back" returns to the view before, "Start view" to the first.
- **Per-build page after the UAT** (2026-11-28): the Traceability Report page of a build gets the same wording as the aggregated report: the column "Trace item" instead of "Need", and a caption on each table. Its content is unchanged.
- **First increment only:** totals, the findings table with platforms, the filtered graph. No decision records in this repository.

## What users see

- **New report: the variant aggregated traceability report**, one per variant, linked from the SPL overview. Breaking: no. UAT: yes. Approved by the human (2026-11-27)
- **New domain term: variant aggregated report.** Breaking: no. UAT: no. Approved by the human (2026-11-27)
- **Changed: every report build also writes `needs.json`.** Breaking: no. UAT: no. Approved by the human (2026-11-27)
- **New domain term: trace item**, instead of sphinx-needs' "need". Breaking: no. UAT: no. Approved by the human (2026-11-28)
- **New directive for the trace graph** in `doc/_ext`. Breaking: no. UAT: no, covered by the report's UAT. Approved by the human (2026-11-27)

## Out of scope

Moving it to yanga-core, the further graph features, renaming existing pages to "trace item" (the column of the per-build findings table is the one exception, see Scope decisions), CI artifacts, waivers.

## Acceptance criteria

- [x] One aggregated report per variant (Disco, Sleep, Spa). Check: `test/test_spl.py` asserts each index page; `test_overview_links_every_build` still counts the seven build links.
- [x] Every variant report build writes `needs.json`. Check: `test/test_spl.py`.
- [x] Two builds with the same trace item merge into one with the union of links and both platforms. Check: unit test.
- [x] An imported spec without a test link is listed in `schema_violations.json`. Check: test build.
- [x] In Disco's aggregated report, a spec tested on `test` is not missing although `pc_terminal` has no tests. Check: test on the findings.
- [x] Totals per type as defined above. Check: unit test.
- [x] The findings table lists the platforms of each trace item; the per-build page gets the same column name and captions. Check: unit test; `test/test_traceability_findings.py` passes.
- [x] The trace graph page as defined in "Trace graph after the UAT". Check: unit tests on the graph data; `test/test_spl.py` on the page and its link; the views and clicks in the UAT.
- [x] The overview links each aggregated report. Check: `test/test_spl.py` on the overview and the SPL manifest.
- [x] `doc/how-to/check-traceability.md` describes the report and the filter. Check: test on the built page.

## UAT

- [x] Build the publish pipeline locally, open the overview, follow Disco's aggregated report: totals, findings with platforms, and the trace graph page; choosing a customer requirement or a component shows its trace. Mermaid diagrams still render.

## Plan

1. `conf.py`: turn on `needs_build_json`; extend `test/test_spl.py`.
2. `doc/_tmpl`: an import map with the integrity hash of the pinned Mermaid URL; the test for external scripts.
3. `pipeline/`: the merge step; unit test.
4. `conf.py`, `doc/aggregated/`, `pipeline/`, `spl_pypeline.yaml`: the aggregated build step and its pages; register the `PublishedFile`; extend `test/test_spl.py`.
5. `doc/_ext`: platform column on the findings table; test.
6. `doc/_ext`: totals; test.
7. `doc/_ext`, `doc/_static`: graph directive with filter, Cytoscape.js copy (a classic script); tests.
8. `doc/how-to/check-traceability.md`; test.
9. UAT, run by the human.

Notes for the builder: recreate `.venv` first (it has sphinx-needs 2.1.0, the lock has 9.3.0); declare the platforms field with `needs_fields` (`needs_extra_options` is deprecated); check that `results` links and `testcase` items survive the import.
