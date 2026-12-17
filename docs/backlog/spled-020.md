---
status: Done (2026-12-17)
priority: Medium
blocked_by: [YANGA-020]
related: [SPLED-019]
---

# [SPLED-020] Trace the component interfaces in their headers

## Summary

As a reader of the SPLedY reports, I want the interfaces of the components traced where they are declared, in the header files, so that the trace from the architecture's interface elements reaches the code like the trace of every component function does.

## Description

The reports have a source page for every `.c` file of a component, with its trace items. They have no page for a header, and no trace item is written in a header. So the interfaces of the product line have no trace into the code:

- The architecture names six RTE interfaces (`ARCH_RTE_POWER_KEY` to `ARCH_RTE_BRIGHTNESS_COUNTER`). They are declared in `components/rte/src/rte.h`, which no report shows.
- The RTE component has no detailed design and no tests.
- The other component headers declare only the component's main function. Its trace item is already in the `.c` file, above the definition.

yanga documents a header when the component lists it under `sources` (YANGA-020).

## What exists

- [components/yanga.yaml](../../components/yanga.yaml): the components and their `sources`; no header is listed.
- [components/rte/src/rte.h](../../components/rte/src/rte.h): the RTE interface functions.
- [doc/software_architecture/index.md](../../doc/software_architecture/index.md): the `arch` elements, the RTE interfaces tagged `interface`.
- [conf.py](../../conf.py): the trace rules. An `impl` must implement a `spec`; a `spec` must be implemented and tested.

## Scope decisions

- **Every component lists its header files under `sources`**, so each header gets a page in the component report. Reason: the reader sees the whole interface of a component, with or without trace items.
- **The RTE interfaces get a detailed design, as every other component** (chosen by the human on 2026-12-17). A design page for the RTE component with one `spec` per interface element of the architecture, each refining its `ARCH_RTE_*` element; an `impl` item above the declarations of each interface in `rte.h` implements its spec; gtest tests of RTE test the specs. Reason: the same chain as every other component (architecture, design, code, test), so the trace rules stay as they are. Rejected: an `impl` that implements the `arch` element directly, which needs an exception in the rule that an `impl` implements a `spec` and leaves the interfaces as the only code without a design and a test.
- **Only the six interfaces the architecture names are traced.** `rte.h` also declares functions outside the architecture (for example the key and abort functions); they get no trace item here.
- **The main function prototypes in the other headers get no trace item.** Reason: their trace is above the definition in the `.c` file; a second one would give the item two places.
- **The header-only components are listed in spledy (2026-12-17).** `rte_types`, `led_interface` and `button_interface` are listed as components of Disco, Sleep and Spa, so their headers get pages. AC 1 stays as written.
- **yanga writes no compile options on the INTERFACE library of a header-only component (2026-12-17)**, fixed in YANGA-020, so the header-only components can be listed as variant components.
- **`platform_types` is listed like the other header-only components (2026-12-17)**: `platforms/platform_types.h` under its `sources`, and `platform_types` as a component of Disco, Sleep and Spa, so its header gets a page. The Zephyr platforms no longer list it in their own `components`, because a component listed twice stops the build. Confirmed by the human.
- **The commit is not marked as a breaking change**: no `!` after the type and no `BREAKING CHANGE` footer.

## What users see

- **Every component report has a source page for each header of the component.** New. UAT: yes, the human reads the RTE component report. Why nothing existing does it: spledy lists no header. Approved by the human (2026-12-17)
- **The RTE component has a design page, trace items in `rte.h` and unit tests**, linked from the architecture's interface elements. New; the Traceability Report shows the interfaces traced through design to code and test. UAT: yes, with the item above. Why: the interfaces are the one part of the architecture with no trace into the code. Approved by the human (2026-12-17)

## Plan

1. `components/yanga.yaml`: list each component's headers under `sources`. Check: the report build of Disco on `test`, a source page per header.
2. `components/rte/doc/index.md`, listed under `docs_sources` of `rte`: one `spec` per `ARCH_RTE_*` element, `SWDD_RTE-NNN`, each with `refines`. Check: the report build, the specs in `needs.json`.
3. `components/rte/src/rte.h`: an `@trace` `impl` comment above the declarations of each interface, implementing its spec. Check: the RTE component report, the `impl` IDs in `needs.json`.
4. `components/rte/test/test_rte.cc`, a `gtest` block for `rte`: one test per interface that sets a value and reads it back, with an `@trace` `test` comment that tests its spec. Check: `yanga run --variant Disco --platform test`, all RTE tests pass.
5. The Traceability Report of Disco, Sleep and Spa. Check: no new finding.

## Acceptance criteria

- [x] Each component header has a source page in its component report. Check: the report build of Disco, Sleep and Spa on the `test` platform, a page per header.
- [x] Each RTE interface element of the architecture is refined by a `spec`, which an `impl` in `rte.h` implements and a gtest test tests. Check: search `needs.json` of the RTE component report and of the variant report for each ID.
- [x] The Traceability Report of Disco, Sleep and Spa shows no new finding. Check: the report build.
