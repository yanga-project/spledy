---
status: Done (2026-12-17)
priority: Medium
blocked_by: [YANGA-021, YCORE-008]
---

# [SPLED-019] Variant test specifications selected by features

## Summary

As a reader of a variant report, I want a variant test specification to be in the report because the variant has the feature it tests, so that the tests follow the feature model like the requirements, the architecture and the component documentation do.

## Description

Every configurable page of the reports shows a block when a feature is selected (`{% if features.BLINKING %}`). The page "Variant Test Specification" asks for the name of the variant instead (`{% if report_data.variant_name == "Disco" %}`). It has one block of specifications per variant. The page "Customer Requirements" also asks for the name, on purpose (since SPLED-009): a customer belongs to a variant, not to a feature.

The reason is in the tests. Each variant has its own test file next to its `yanga.yaml`, which imports the binding named after the variant. A specification names its test by the full ID of the test, which contains the name of the variant. So a specification can only belong to one variant.

This is clone and own in the tests:

- The power button requirements hold for every variant. Disco, Sleep and Spa each test them in their own file; "a short press does not switch the light on" exists three times.
- The other tests check what a feature selects: the colour (`COLOR_*`), manual or automatic brightness, and blinking. They are written per variant instead of per feature.
- A new variant gets no variant test and no specification until someone copies a test file and adds a block for its name.

## What exists

- [doc/variant_tests/index.md](../../doc/variant_tests/index.md): the page, with one block per variant name.
- The variant tests: `test_disco_variant.py`, `test_sleep_variant.py`, `test_spa_variant.py`. Base/Dev has none.
- [doc/software_requirements/index.md](../../doc/software_requirements/index.md): the requirements the specifications test; the power requirements for every variant, the others selected by features.
- yanga (YANGA-021): a variant test imports `variant_binding` and reads the variant's features from `variant_features`.

## Scope decisions

- **One folder of variant tests for all variants**, `variants/tests/`, one file per requirement area: power button, colour, brightness, blinking. Every variant lists all of them in its `testing` block. Reason: a test is written once; a variant's feature selection decides what it checks.
- **A test that checks a feature runs only where the feature is selected**, with `pytest.mark.skipif` on `variant_features`. A test that checks a value the features set (the colour) reads the expected value from `variant_features` and runs in every variant. Reason: the same feature names as the page's Jinja conditions, so the test and its specification are selected by the same feature.
- **The page selects specifications by features only.** A specification has one ID for all variants, without the variant name in it. Its `{% if %}` names the same feature as its test's `skipif`; a test without a condition has a specification without one.
- **The old IDs `VT_DISCO-*`, `VT_SLEEP-*` and `VT_SPA-*` are replaced, not kept.** Reason: nothing outside the reports links to them.
- **The feature page is called "Variant Feature Selection" here too.** The report test that expects the title "Variant Feature Configuration", the section "Feature Configuration" in `AGENTS.md` and the comment in `conf.py` take the new word. Reason: yanga-core renames the title of the page it generates (YCORE-008), and the report test fails with that version. It is done in this item because it is too small for an item of its own.
- **No variant-specific copies of feature tests (2026-12-17).** `variants/Disco/test_disco.cc` is deleted; `test/test_Disco.py` reads the results of the shared variant tests instead. AC 2 stays as written.
- **The shared variant tests run in Base/Dev too (2026-12-17)**, like in every variant, so the specifications its report shows get results. AC 3 stays as written. If Base/Dev cannot run them, the item is blocked again with the reason.
- **Base/Dev is deleted (2026-12-17)**, with its example components `examples_hello_gmock` and `examples_flight_controller`, its report test and its VS Code entry. Reason: it is not a SPLed product and cannot run the shared variant tests; every remaining variant runs them, so AC 3 stays as written.
- **AC 1 covers the variant test page only (2026-12-17).** The Customer Requirements page selects by the variant name on purpose (since SPLED-009).

## What users see

- **The variant reports show one set of variant test specifications, chosen by the variant's features**, with new IDs. A specification shows the result of its test in each variant that runs it. Breaking only for links to the old IDs; there are none outside the reports. UAT: yes, the human reads the variant test pages of Disco, Sleep and Spa. Why nothing existing does it: the page and the tests are written per variant today. Approved by the human (2026-12-17)
- **The feature page of every variant report is titled "Variant Feature Selection".** UAT: no, the report test checks it. Why: the same word as the configuration. Approved by the human (2026-12-17)

## Plan

1. `pyproject.toml`: yanga and yanga-core floors at the releases with YANGA-021 and YCORE-008 (local editable installs until then); relock.
2. `variants/tests/`: the shared test files, made from the three variant files: the power button tests once, the colour test reading its expected colour from `variant_features`, the brightness and blinking tests with `skipif`. Delete the three variant files and list the shared files in each variant's `testing` block. Check: `yanga run --variant <V> --platform test` for Disco, Sleep and Spa, all tests pass or skip as their features say.
3. `doc/variant_tests/index.md`: one specification per shared test, new IDs, each with the `{% if %}` of its test. Check: the report build of the three variants, and the schema rule for a specification without a result.
4. The rename: `test/test_Disco.py`, `AGENTS.md`, `conf.py`. Check: `pytest test`.

## Acceptance criteria

- [x] The variant test page selects no content by the name of a variant. Check: a search for `variant_name ==` in `doc/variant_tests/`.
- [x] Each variant test is written once and runs in every variant whose features it applies to. Check: the shared files in `variants/tests/` and no test file in a variant folder; the JUnit results of Disco, Sleep and Spa.
- [x] Every variant test specification in a variant report has a test result that is not a skip. Check: the existing schema rule in the report build of every variant, and a search for skipped results of a test whose specification is shown.
- [x] Every software requirement in a variant report that had a variant test before this change still has one. Check: the Traceability Report of Disco, Sleep and Spa shows no new finding.
- [x] The report test expects the feature page under the title "Variant Feature Selection", and `AGENTS.md` and `conf.py` use the same word. Check: `pytest test`.
