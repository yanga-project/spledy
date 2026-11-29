---
status: Done (2026-11-29)
priority: Medium
related: [SPLED-012]
---

# [SPLED-013] Take the traceability directives and the merge from sphinx-needs-trace

## Summary

As a maintainer of SPLedY, I want the traceability directives, the trace graph and the merge of trace items to come from the package `sphinx-needs-trace`, so that SPLedY holds only its own content and gets fixes to these features with a version bump.

## Description

SPLED-007 and SPLED-012 built the Traceability Report page, the totals, the trace graph and the merge of trace items as project code: two Sphinx extensions in `doc/_ext/`, the graph files in `doc/_static/`, and two merge functions in `pipeline/aggregate_traceability.py`. None of this is about the SPLedY product. The package `sphinx-needs-trace` now provides the same directives and functions.

This item switches SPLedY to the package and deletes its own copies. The reports stay the same, except for the trace graph page: the package's graph reads the trace model from the Sphinx configuration, so two points of its view change (see "What users see").

The pipeline step `BuildAggregatedReports` and `find_builds` stay in SPLedY in this item; they move in a later one.

## Scope decisions

- Needs a release of `sphinx-needs-trace` on PyPI that has the extension `sphinx_needs_trace` and the functions `merge_trace_items` and `needs_file`. The item cannot start before that; an editable install from a local folder is not a way around it.
- Built and tested against the local package first, installed as editable from its clone; the releases come after (the human, 2026-11-29). This replaces the decision above for the build. The dependency in `pyproject.toml` and `poetry.lock` and the full gate, which installs from the lock file, wait for the release.
- `conf.py` loads `sphinx_needs_trace` instead of the two local extensions and no longer adds `doc/_ext` to the Python path. The package brings its own static files.
- `pipeline/aggregate_traceability.py` imports `merge_trace_items` and `needs_file` from the package and keeps `find_builds` and the step.
- Deleted: `doc/_ext/`, `doc/_static/trace_graph.js`, `doc/_static/trace_graph.css`, `doc/_static/cytoscape.min.js`, `doc/_static/cytoscape.LICENSE`, `test/test_traceability_findings.py`, `test/test_trace_graph.py`, and the tests of the two merge functions in `test/test_aggregate_traceability.py`. Those tests live with the package. The tests of `find_builds` and of the built site stay.
- The test that each element the page script looks up is one element of the page leaves `test/test_spl.py`; it tests the package's page, not SPLedY. The page and its script both come from the package and no SPLedY file changes them, so the package's test `test_every_id_the_page_script_looks_up_is_one_element_of_the_page` (`tests/test_sample.py`) covers the check (2026-11-29, answer to the architecture review of the epic SB-012a).
- The how-to `doc/how-to/check-traceability.md` keeps what is about SPLedY (the rules, where the reports are, what the aggregated report shows) and links the package's docs for the directives and the graph page. Its description of the graph follows the new view.
- The pages `doc/traceability.md` and `doc/aggregated/*.md` do not change: the directive names and options are the same.

## What users see

- **Changed trace graph page in every SPLedY report.** The start view shows every trace item except the test results, where it showed only customer requirements, hazards, safety goals, software requirements and architecture elements. The list has one heading per trace item type with the type's title, so "Components" becomes "Architecture Element" and the other types get a heading too. Breaking: no. UAT: yes. Why nothing existing does it: the old view needs SPLedY's type names inside the shared code. Approved by the human (2026-11-29)
- **New dependency `sphinx-needs-trace`.** Breaking: no. UAT: no, the build checks it. Why nothing existing does it: the code was a copy in this repository. Approved by the human (2026-11-29)

## Out of scope

Moving the pipeline step, the mode switch in `conf.py` and the overview template (a later item, with yanga-core's report kind), new graph features, the integrity hashes (SPLED-014).

## Acceptance criteria

- [x] `sphinx-needs-trace` is a dependency in `pyproject.toml` and in `poetry.lock`. Check: both files.
- [x] The repository has no `doc/_ext/` and no trace graph or Cytoscape file in `doc/_static/`, and `conf.py` does not change `sys.path` for them. Check: a search of the repository.
- [x] Every variant and component report still has the Traceability Report page with the findings and the trace graph link, and each variant still has its aggregated report with totals, findings with platforms and the graph link, linked on its variant card. Check: `test/test_spl.py` and `test/test_Disco.py` pass, changed only as the Scope decisions say.
- [x] The trace graph page of each report loads only files that are in that report. Check: the existing assertion in `test/test_spl.py` on the `_static` files of the page.
- [x] In a component report the graph link still opens on that component. Check: `test/test_Disco.py`.
- [x] The how-to describes the new start view and list, and links the package's docs. Check: the test on the built how-to page.
- [x] The gate passes: the unit tests, the report tests of Disco, Sleep and Spa, and the publish pipeline. Check: their exit codes.

## UAT

- [x] The human builds the publish pipeline, opens Disco's aggregated report and its trace graph: the start view shows every trace item except the test results, the list has one heading per type, a search for `SWDD_LC` finds the specs, and choosing `CR_` items shows their trace. From the Traceability Report page of the `light_controller` component report the graph opens on `ARCH_LC`.

## Plan

1. `pyproject.toml` and `poetry.lock`: add the dependency. Check: the venv installs it.
2. `conf.py`: load `sphinx_needs_trace`, drop the path line and the two local extensions. Check: one variant report builds.
3. `pipeline/aggregate_traceability.py`: import the two merge functions from the package and delete the local ones. Check: `spl_pypeline.yaml` builds the three aggregated reports.
4. Delete the copies and the moved tests; adjust `test/test_spl.py`. Check: the unit tests and `test/test_spl.py`.
5. The how-to. Check: its test.
6. The gate, then the UAT by the human.

## Handoff

- **Intent:** SPLedY takes the directives, the trace graph and the merge from `sphinx-needs-trace` and holds no copy of them.
- **Verified, with the package installed as editable from its clone at `6d35ecb`:** the unit tests (`test/test_aggregate_traceability.py`, `test/test_collect_site.py`), the report tests of Disco, Sleep and Spa (`pytest -k` with the selectors of `.github/workflows/test.yml`) and `pypeline run --config-file publish_pypeline.yaml` (35 tests of `test/test_spl.py`, then the site folder) all exit with 0, on macOS.
- **State:** `conf.py` loads `sphinx_needs_trace`; `pipeline/aggregate_traceability.py` imports `merge_trace_items` and `needs_file` from it (SPLED-015, the next commit on this branch, deletes that file); `doc/_ext/`, the graph and Cytoscape files in `doc/_static/` and the moved tests are deleted; the how-to `doc/how-to/check-traceability.md` describes the new view and links the package docs.
- **Released (2026-11-29):** `sphinx-needs-trace` 0.1.0 is on PyPI; `pyproject.toml` asks for `sphinx-needs-trace>=0.1,<1` and `poetry.lock` has 0.1.0. The gate from the lock file: the environment recreated from the lock file with no editable install (yanga 2.52.0, yanga-core 0.19.0, `sphinx-needs-trace` 0.1.0), then the unit tests, the report tests of Disco, Sleep and Spa and the publish pipeline, all exit 0, on macOS, on the tip of the branch (2026-11-29). That run is on the SPLED-015 commit, which raises yanga to 2.52; this commit alone was not run from its lock file.
- **Next step:** none. The UAT passed on 2026-11-29, on the site built with the local package.
- **Known problems:** the how-to links `github.com/yanga-project/sphinx-needs-trace/blob/main/docs/`, which exists once that repository is pushed.
