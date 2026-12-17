---
status: Open
priority: Low
---

# [SPLED-018] Report builds without pages outside every table of contents

## Summary

As a developer, I want the report builds to show no warning about a page that is in no table of contents, so that a new page that was forgotten is seen at once.

## Description

Each report kind (variant report, component report, product line documentation, variant aggregated report) builds from the same source tree and picks its pages in `conf.py`. Several pages are built in a report kind that has no table of contents entry for them, and Sphinx warns "document isn't included in any toctree". In the test log of 2026-12-17 these were:

- the five pages in `doc/how-to/` (`build-in-a-container`, `build-the-spl-overview`, `check-traceability`, `fix-the-macos-tapi-error`, `publish-the-spl-overview`);
- `doc/results/index.md`;
- `doc/components.md` and `doc/verification_results.md`;
- one more of a related kind: `doc/verification_results.md:5` has a toctree entry for `doc/traceability`, which is excluded in that build.

The log does not say which report kind gave which warning. For the Integrations page the same problem is already solved: `conf.py` excludes `doc/integrations.md` from the report kinds that do not list it.

## Scope decisions

- The first step is the list of these warnings per report kind.
- Same mechanism as for the Integrations page: `conf.py` excludes a page from the report kinds that do not list it, or the page gets its entry where it belongs. No condition inside a page that asks for the scope, and no `orphan` marker: the test `test_no_page_asks_for_the_scope` keeps that rule.
- Out of scope: warnings of other kinds.

## Acceptance criteria

- [ ] No report build of the tests warns that a document is in no toctree, or that a toctree names an excluded document. Check: a test that searches the build output, as the one for the Integrations page does.
- [ ] Every page that was in a report before is still there. Check: the chapter lists in `test/test_Disco.py` and `test/test_spl.py` pass unchanged.
