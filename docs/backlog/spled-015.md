---
status: Done (2026-11-29)
priority: Medium
blocked_by: [SPLED-013]
---

# [SPLED-015] Build the variant aggregated report with yanga-core's step

## Summary

As a maintainer of SPLedY, I want the variant aggregated report built by yanga-core's own step and found in the overview data, so that SPLedY holds no pipeline code for it and no folder name is a contract between the pipeline and the overview template.

## Description

SPLedY builds the variant aggregated traceability report with a step of its own, `BuildAggregatedReports` in `pipeline/aggregate_traceability.py`. Three things come with it:

- `spl_pypeline.yaml` lists the variants a second time, for that step.
- `conf.py` switches to the aggregated pages through two environment variables, `SPLED_AGGREGATED_VARIANT` and `SPLED_AGGREGATED_NEEDS`.
- `spl_overview.html.jinja` finds the report of a variant by the text `/aggregated/` in the link, and hides the same links from the product line list.

yanga-core now has the report kind itself: the scope `VARIANT_AGGREGATED`, the step `BuildVariantAggregatedReports`, a publish manifest per report, and `reports` on each variant in the overview data. This item makes SPLedY use it and deletes its own code. The reports a reader sees stay the same, with the differences named under "What users see".

## Scope decisions

- **The pipeline** (`spl_pypeline.yaml`): the step `BuildAggregatedReports` and its `variants:` list go. `BuildVariantAggregatedReports` (`yanga_core.steps.build_variant_aggregated_reports`) runs after `CollectPublishManifests` and before `RenderSplOverview`, with `root_doc: doc/aggregated/index`.
- **`conf.py`** reads what it builds from the report config, as for the other scopes: it branches on `report_data.has_variant_aggregated_scope`, takes the variant from `report_data.variant_name` and the merged file from the entry tagged `trace-items`. It reads no `SPLED_AGGREGATED_*` variable and does not set `root_doc`. When the entry is absent, the report is built without imported trace items.
- **The overview template** shows the reports of a variant from `variant.reports` and no longer filters the product line list.
- **`pipeline/aggregate_traceability.py` and `test/test_aggregate_traceability.py` are deleted.** yanga-core's step and the package's `merge_needs_files` do that work and have their own tests.
- **The site keeps its paths**: `variants/<variant>/aggregated/reports/doc/aggregated/index.html`. Links from outside stay valid.
- **The name of the link** in the overview comes from the template ("Aggregated traceability report"), as today, not from the manifest entry.
- **Not released yet.** yanga-core and `sphinx-needs-trace` are installed as editable from their local folders for this item. The version floor of yanga-core in `pyproject.toml`, the lock file and the gate from the lock file are done after the releases, as the last step.
- **Fix round after the architecture review of the epic** (2026-11-29, decided by the main session of the epic run of SB-012a): `conf.py` no longer declares the field `platforms` in `needs_fields`, because the extension `sphinx_needs_trace` declares `platforms` and `conflicting_fields` itself and a second declaration only warns and is replaced. `conf.py` takes the path of the merged file from `report_data.files("trace-items")` and no longer builds it by hand: the first entry starts with `/` and is relative to the project root, which is the Sphinx source folder here, and that is the form `needs_import_keys` reads.
- **The build name in the Platforms column** (2026-11-29): the human approved it, see "What users see". This closes the two review findings on it: the column that shows `pc_terminal/Debug`, and the wording "platforms" in the how-to and in `doc/aggregated/index.md`.

## What users see

- **Every variant with a build gets an aggregated report**, not only the three in a list. Today these are the same three (Disco, Sleep, Spa). Breaking: no. UAT: yes, with the check below. Why nothing existing does it: the list in the pipeline had to be kept in step with the builds by hand. Approved by the human (2026-11-29)
- **A variant whose builds wrote no `needs.json` still gets the report**, without trace items; the old step stopped the pipeline. Breaking: no. UAT: no, it does not occur in SPLedY, where every report build writes the file. Why nothing existing does it: the report kind is more than traceability. Approved by the human (2026-11-29)
- **The SPL publish manifest no longer lists the aggregated reports**; each has its own manifest at `variants/<variant>/aggregated/publish_manifest.json`. Breaking: no for a reader of the site; a tool that read the reports from the SPL manifest must read the new file. UAT: no, covered by a test. Why nothing existing does it: a report of one variant belongs to that variant, not to the product line run. Approved by the human (2026-11-29)
- **The Platforms column of the aggregated findings table names a build by platform and build type**, for example `pc_terminal/Debug` where it showed `pc_terminal`. Breaking: no. UAT: yes, seen in this UAT. Why nothing existing does it: two build types of one platform are two builds. Approved by the human (2026-11-29)

## Out of scope

Changes to the pages of the report, to the how-to beyond the paths it names, to `pipeline/collect_site.py`, and to the trace graph.

## Acceptance criteria

- [x] The repository has no `pipeline/aggregate_traceability.py` and no `test/test_aggregate_traceability.py`, `spl_pypeline.yaml` has no variant list, and `conf.py` reads no `SPLED_AGGREGATED_*` variable. Check: a search of the repository.
- [x] The publish pipeline builds one variant aggregated report for each of Disco, Sleep and Spa at the same path as before, with the totals, the findings with platforms and the trace graph page. Check: the existing tests of `test/test_spl.py` on the aggregated reports pass with unchanged paths.
- [x] In Disco's aggregated report, a specification tested on `test` is not listed as missing although `pc_terminal` has no tests. Check: the existing test in `test/test_spl.py`.
- [x] The overview shows each variant's aggregated report on its card, above the builds, and the template has no match on a folder name. Check: the existing overview test, and a search of the template for `aggregated/`.
- [x] Each aggregated report has its own publish manifest with scope `VARIANT_AGGREGATED`, and the SPL manifest lists none of them. Check: `test/test_spl.py` asserts both.
- [x] The count of build links in the overview is still seven. Check: `test_overview_links_every_build`, changed only if it filtered on the folder name.
- [x] The tests pass with yanga-core and `sphinx-needs-trace` installed as editable: the unit tests, the report tests of Disco, Sleep and Spa, and the publish pipeline. Check: their exit codes.
- [x] `pyproject.toml` asks for a yanga-core version that has the step (directly, or through the yanga version that needs it), the lock file has it, and the gate passes from the lock file. Check: both files and the gate's exit code. Done after the releases.

## UAT

- [x] The human opens the overview of the locally built site: each of the three variant cards links its aggregated report above the builds, the product line list does not show them, and Disco's aggregated report shows the totals, the findings with platforms and the trace graph as before.

## Plan

1. `spl_pypeline.yaml`: replace the step, drop the list. Check: the publish pipeline runs to the overview.
2. `conf.py`: the branch on the scope and the `trace-items` entry, without the two variables. Check: the three aggregated reports build.
3. `spl_overview.html.jinja`: `variant.reports`. Check: the overview test.
4. Delete `pipeline/aggregate_traceability.py` and its test; `test/test_spl.py`: the manifest assertions. Check: the unit tests and `test/test_spl.py`.
5. The how-to, only where it names a changed path or file. Check: its test.
6. The tests with both upstreams as editable, then the UAT by the human.
7. After the releases: the version floor, the lock file, the full gate.

## Handoff

- **Intent:** SPLedY builds the variant aggregated report with yanga-core's step `BuildVariantAggregatedReports` and holds no pipeline code for it; the overview template reads the report of a variant from `variant.reports`.
- **Verified, with yanga-core installed as editable from its worktree at `d25c8d3` and `sphinx-needs-trace` from its clone at `6bb33e9`:** `test/test_collect_site.py`, the report tests of Disco, Sleep and Spa (`pytest -k` with the selectors of `.github/workflows/test.yml`) and `pypeline run --config-file publish_pypeline.yaml` (35 tests of `test/test_spl.py`, then the site folder) exit with 0, on macOS. Acceptance criteria 1 to 7.
- **State:** `spl_pypeline.yaml` runs the step after `CollectPublishManifests` with `root_doc: doc/aggregated/index`; `conf.py` branches on `report_data.has_variant_aggregated_scope` and imports the entry tagged `trace-items`; `pipeline/aggregate_traceability.py` and `test/test_aggregate_traceability.py` are deleted; `test/test_spl.py` asserts the manifest of each aggregated report and that the SPL manifest lists none.
- **Released (2026-11-29):** `pyproject.toml` asks for `yanga[zephyr]>=2.52,<3`; yanga 2.52.0 requires `yanga-core>=0.19,<1`, the version that has the step, and `poetry.lock` has yanga 2.52.0 and yanga-core 0.19.0. SPLedY does not name `yanga-core[trace]`: it does not name yanga-core at all, and it has `sphinx-needs-trace` as its own dependency (SPLED-013) because `conf.py` loads the extension. The gate from the lock file: the environment recreated from the lock file with no editable install (yanga 2.52.0, yanga-core 0.19.0, `sphinx-needs-trace` 0.1.0), then the unit tests, the report tests of Disco, Sleep and Spa and the publish pipeline, all exit 0, on macOS, on the tip of the branch (2026-11-29).
- **Next step:** none. The UAT passed on 2026-11-29, on the site built with the local upstreams.
- **Known problems:** none.
