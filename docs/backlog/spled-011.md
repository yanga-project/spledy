---
status: Done (2026-11-27)
priority: Medium
related: [SPLED-009, SPLED-010]
---

# [SPLED-011] Every variant and platform report shows the full documentation of its functions

## Summary

As someone who shows how to document a product line, I want every variant report on every platform to hold the full chain for the functions that variant has and the architecture bound for that platform, so that I can open any report and show the method, not only the Disco report with its blinking chain.

## Description

SPLED-009 built the chain for one function, blinking, which only Disco has. The Sleep and Spa reports have the chapters Customer Requirements, Features, Hazard Analysis and Software Requirements with a heading and no need.

The other functions have no chain: switching the light on and off with the power button (every variant), manual brightness (Sleep), automatic brightness with a period (Spa), and the light colours (a second colour only in Spa). Their components have detailed design specs, implementations and unit tests, but no spec refines an architecture element, so each shows a warning on the Traceability Report page.

Only Disco has variant tests. Between the unit tests and the variant tests there is one integration test container, and its tests have no test spec.

Nothing in a variant report depends on its platform except the build results.

The direction is in the vault idea `spledy-full-traceability-demo`, section "Widening".

## Scope decisions

- **One item for all of it** (decided by the human, 2026-11-27). The four parts below are the steps of the plan, ordered so that each leaves every report buildable.
- **Part 1, power on and off.** The function every variant has. Customer requirements for all three customers, software requirements, the architecture elements (`power_button`, `power_signal_processing`, `spled`, their RTE interfaces), the refine links of the existing specs, and one variant test per variant. After this part no report has an empty chapter.
- **Part 2, brightness adjustment.** Manual for Sleep, automatic with its period for Spa. It shows a choice and a feature with a value, which blinking (a switch) does not.
- **Part 3, light colours.** The colour of each variant and Spa's second colour.
- **Part 4, the platform in the variant report.** arc42 section 7, deployment view, for the one platform of the report (toolchain, target, built artefact), and the platform's own selection where it has one (Disco's Zephyr options). The other parts are the same on every platform.
- **Diagrams in the architecture** (asked by the human, 2026-11-27). Section 5 gets a building block diagram of the variant's components and RTE interfaces, section 7 a deployment diagram, section 4 in the product line documentation a strategy diagram, and the variant report gets arc42 section 6, runtime view, with a sequence diagram of one task cycle. All follow the variant's features.
- **A container and an integration test per function** (decided by the human, 2026-11-27). Each function gets its own container, for example power: `power_button`, `power_signal_processing` and `rte`, with an integration test that exercises the RTE interfaces between its parts.
- **An integration test spec tests an architecture element** (decided by the human, 2026-11-27). A new need type, integration test spec, links with `tests` to the interface it exercises and with `results` to its test results. It is the test level between the unit test spec (tests a spec) and the variant test spec (tests a software requirement). The Trace Model page shows it.
- **Hazards only where real.** A hazard and a safety goal are written only where a function really brings one. No function gets one for the sake of the demo, so the Hazard Analysis chapter of a variant without one says that the analysis found none.
- **Variability as before.** Every need sits inside the condition of its feature or its variant, as SPLED-009 and SPLED-010 decided. No page asks for the scope.
- **The gaps on purpose stay.** The gap of SPLED-009 stays as it is; this item adds none.

## Out of scope

- The other arc42 sections of the variant report (1, 2, 3, 10).
- Generating feature or architecture needs from KConfig or `components/yanga.yaml`.
- Component and feature usage tables in the SPL overview.
- Tests on real hardware. The variant tests run on the `test` and `pc_gui` platforms as today.
- Integration tests on `zephyr_sim`: a later item.

## What users see

- **Every variant report gets needs in the chapters Customer Requirements, Features, Software Requirements and Software Architecture**, for the functions of its variant. Not breaking. UAT: yes, one report per variant. Why: these chapters are empty for Sleep and Spa. Approved by the human (2026-11-27)
- **A new need type, integration test spec, and two rules:** an integration test spec tests an architecture element (violation), and an architecture element that is an interface is tested by an integration test spec (warning). Not breaking: existing needs keep their links. UAT: no, covered by the tests. Why: sphinx-needs knows only the types a project declares. Approved by the human (2026-11-27)
- **New containers and integration tests, one per function,** in the Containers chapter of the variant reports that select their parts. Not breaking. UAT: covered by the first. Why: the one container today mixes all functions. Approved by the human (2026-11-27)
- **Variant tests for Sleep and Spa.** Not breaking. UAT: no, they run in `pytest test`. Why: only Disco has them. Approved by the human (2026-11-27)
- **The variant report gets arc42 section 7, deployment view, for its platform.** Not breaking. UAT: yes, one report on `pc_gui` and one on a Zephyr platform. Why: nothing in the report describes its platform. Approved by the human (2026-11-27)
- **Fewer warnings on the Traceability Report page:** the specs of the covered components refine an architecture element. Not breaking. Approved by the human (2026-11-27)

## Acceptance criteria

- [x] The Disco, Sleep and Spa reports on `test` each show at least one need of every level of the chain for power on and off, checked by their IDs in the built HTML.
- [x] The Sleep report shows the needs of manual brightness and none of automatic brightness, and the Spa report the opposite; the Disco report shows neither. Checked by their IDs in the built HTML.
- [x] Each variant report shows the colour needs of its own selection only, checked by their IDs in the built HTML.
- [x] Every integration test spec links to at least one test result and to an architecture element, checked by the schema rules: the Traceability Report page of each variant shows no finding of the two new rules and no `test-results-required` finding.
- [x] The Traceability Report page of each variant shows no `spec-refines-arch` warning for the components of the four functions, checked by a test.
- [x] The variant report on `pc_gui` shows section 7 with the `pc_gui` platform only, and the Disco report on `zephyr_esp32h2` shows it with Disco's Zephyr selection, checked by a test on the built HTML.
- [x] No page under `doc/` asks for `has_spl_scope` (the existing test passes).
- [x] `pytest test` passes.
- [x] UAT: the human opens one report per variant, and one on `pc_gui` and one on a Zephyr platform, and can show the chain of each function and the platform.

## Plan

1. `conf.py` and `doc/trace_model.md`: the integration test spec type and its two rules. Check: a report build writes the rules into `schema_violations.json`.
2. Power on and off: the needs on the five chain pages, the refine links in the component docs, a power container with its integration test and test spec, a variant test for Sleep and for Spa. Check: criterion 1, and `pytest test`.
3. Brightness adjustment: the same for manual and automatic, with a brightness container. Check: criterion 2.
4. Light colours: the same, with the colour features of `light_controller`. Check: criterion 3.
5. `doc/software_architecture/index.md`: section 7 in the architecture page, switched by `platform_name`, with the platform's selection file where the variant has one. Check: criterion 6.
6. `test/`: the tests of the criteria, parametrized over the variants. Check: `pytest test`. The human does the UAT.
