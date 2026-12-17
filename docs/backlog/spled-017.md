---
status: Done (2026-12-17)
priority: Medium
blocked_by: [YANGA-019]
---

# [SPLED-017] Variant report with the chapters Integrations and Verification Results

## Summary

As a reader of a SPLedY variant report, I want a chapter "Integrations" with only the integration components, and a chapter for the verification results that is not called "Reports", so that every chapter holds what its name says.

## Description

Readers of the variant report named two problems.

The chapter "Containers" mixes two kinds of component. A container (a component with `subcomponents`, such as `light_application`) only groups components so that a variant can select them by one name. An integration component (a component with `integrates`, such as `test_integrations_spled`) defines a subsystem that makes sense as a function and has tests of its own. Only the second kind has results worth a chapter. The name is a problem too: in the C4 model a container is a runnable part of a system.

The chapter "Reports" sits inside a document that is a report as a whole, so its name says nothing. Its content is the results of the checks: tests, coverage, static analysis and traceability.

## What exists

- `doc/containers.md`: one section per component that has report files with the tag `container`, with a line "Subcomponents" or "Integrates".
- `doc/reports.md`: the sections All components, All containers, Variant, Overall and Traceability.
- [index.md](../../index.md): the table of contents of the variant report, with `/doc/containers` and `/doc/reports`.
- [test/test_Disco.py](../../test/test_Disco.py): the checks of the chapter list, of the containers page and of the sections of the reports page.
- [doc/software_architecture/index.md](../../doc/software_architecture/index.md): line 225 says the test platform builds "the test executables of the components, the containers and the variant".
- [pyproject.toml](../../pyproject.toml): `yanga[zephyr]>=2.52,<3`.

## Scope decisions

- **The integration components move to a chapter "Integrations"**, which lists only the selected components with `integrates`, each with its line "Integrates".
- **A container appears in no chapter of the variant report, and SPLedY has no page "Containers"** (2026-12-17, decided by the human after the second architecture review of YP-002). No container of SPLedY declares documentation, so a page "Containers", its entry in the table of contents and its switch would be code that no build runs. SPLedY adds the page when a container gets documentation. The members of a container stay in the chapter "Components" under their own path. Replaces the decision of 2026-12-16, a chapter "Containers" only for a container with documentation of its own.
- **The chapter "Integrations" is in every variant report** (2026-12-17, decided by the human). Where the variant has no integration components on the platform, the page says so in one sentence: "This variant has no integration components on this platform." Reason: the reader sees that there are none, where a missing chapter leaves it open, and the page is in the table of contents on every build, so Sphinx gives no warning about it. Rejected: listing the page only where it has content, and excluding it from the build there. The page belongs to the variant report only: `conf.py` leaves it out of the component report and of the product line documentation, which do not list it, so the sentence cannot show there and Sphinx gives no warning. The kickstart template of yanga does this with a condition on the scope inside the page and `orphan`; SPLedY splits by file in `conf.py`, as its test `test_no_page_asks_for_the_scope` asks.
- **The section "All containers" becomes "All Integrations".** The sections All components, Variant, Overall and Traceability stay as they are.
- **The pages are renamed with their chapters**, so no page of the report is named `containers` or `reports`.
- **The chapter "Reports" becomes "Verification Results"**, the term of Automotive SPICE. Rejected: "Results", because it says as little as "Reports".
- **The pages read the tag `integration`** for the integration components and the merged results, because yanga names their report files so.
- **No page of SPLedY reads the tag `container`.** yanga keeps the tag for a container's own entries (decided by the human on 2026-12-16), but SPLedY has no page for them.
- **The commit is not marked as a breaking change**: no `!` after the type and no `BREAKING CHANGE` footer, although the change breaks some users. Reason: the repositories are in alpha development or on 0.x versions, so a breaking change is released as a feature and raises no major version.
- **Out of scope:** the component report and the product line documentation report, other than leaving the Integrations page out of them, and the configuration of the components.

## What users see

- **The chapter "Integrations" replaces "Containers"** in every variant report, with the integration components only. `light_application` has no section any more. On a platform where the variant has no integration components, the chapter holds the sentence "This variant has no integration components on this platform." Breaking: no for a reader; a saved link to `doc/containers.html` no longer opens. UAT: yes, with the check below. Why nothing existing does it: the page lists every component with container level results. Approved by the human (2026-12-17)
- **The chapter "Verification Results" replaces "Reports"**, and its section "All containers" becomes "All Integrations". Breaking: no for a reader; a saved link to `doc/reports.html` no longer opens. UAT: yes, with the check below. Why nothing existing does it: the names are fixed in the page. Approved by the human (2026-12-16)

## Acceptance criteria

- [x] The variant report of Disco on the test platform has a chapter "Integrations" and no chapter "Containers". Check: the chapter list in `test/test_Disco.py`.
- [x] The chapter "Integrations" has a section for `test_integrations_spled` with its line "Integrates", and no section for `light_application`. Check: a test of the built page.
- [x] The variant report has no chapter "Reports"; the chapter "Verification Results" has the sections All components, All Integrations, Variant, Overall and Traceability. Check: the section list in `test/test_Disco.py`.
- [x] No built page of the variant report is named `containers.html` or `reports.html`, no page holds the heading "Containers" or "All containers", and the repository has no file `doc/containers.md`. Check: a search of the built pages in a test, and the file list.
- [x] No page source of the report reads the tag `container`. Check: a search of `doc/`, `index.md` and `conf.py` finds no `"container"`.
- [x] The variant report of Disco on pc_terminal, where Disco has no integration components, has the chapter "Integrations" with the sentence "This variant has no integration components on this platform." and no section. The component report and the product line documentation do not build the page. No build gives the warning that `doc/integrations.md` is not included in any toctree. Check: a test of the built page and of the chapter list on pc_terminal, a test that the component report of `light_controller` and the product line documentation have no such page, and a search of the log of `pytest test`.
- [x] The report builds on every platform without a warning about a missing page. Check: `pytest test`.
- [x] The tests pass with yanga installed as editable from the change that writes the tag `integration`. Check: the exit code of `pytest test`.
- [x] `pyproject.toml` asks for a yanga version that writes the tag `integration`, the lock file has it, and the gate passes from the lock file. Check: both files and the gate's exit code. Done after the release.

## UAT

- [x] The human opens the variant report of Disco on the test platform: the contents list "Integrations" and "Verification Results", the chapter "Integrations" shows `test_integrations_spled` with its pages and no `light_application`, there is no chapter "Containers", and "Verification Results" shows All components, All Integrations, Variant, Overall and Traceability. In the report of Disco on pc_terminal the chapter "Integrations" holds the sentence that the variant has no integration components on this platform.

## Plan

1. Install yanga as editable from the local change. Check: a report build of Disco on the test platform writes files with the tag `integration`.
2. `doc/containers.md` becomes `doc/integrations.md`: the title, the tag `integration`, no line "Subcomponents", and the sentence where the variant has no integration components on the platform. Check: the page test in `test/test_Disco.py`, changed to the new page and without `light_application`, and a test of the page on pc_terminal.
3. `doc/reports.md` becomes `doc/verification_results.md`: the title and the section "All Integrations" with the tag `integration`. Check: the section test in `test/test_Disco.py`.
4. `index.md`: the two entries of the table of contents, `/doc/integrations` without a condition. `conf.py` leaves `doc/integrations.md` out of the component report and of the product line documentation. Check: the chapter list tests on the test platform and on pc_terminal, and the tests in `test/test_Disco.py` and `test/test_spl.py` that these two reports have no such page.
5. `test/test_Disco.py`: the other tests that name `doc/containers.html`, and the search for the old page names and headings. Check: `pytest test/test_Disco.py`.
6. `doc/software_architecture/index.md`: "the integrations" in place of "the containers" in line 225. Check: the page reads right in the built report.
7. `pytest test` with yanga as editable, then the UAT by the human.
8. After the release: the version floor, the lock file, the full gate.
