---
status: Open
priority: Medium
blocked_by: [YANGA-016, YANGA-017]
---

# [SPLED-016] A variant with light_controller in Rust

## Summary

As a reader of SPLedY, I want a variant that uses a Rust `light_controller` while every other component stays in C, so that I see a product line choose the language of a component per variant, with the C variant unchanged next to it.

## Description

`light_controller` is a C component (`components/light_controller/src/light_controller.c`, header `light_controller.h`) with its own `KConfig`, gtest tests and pytest tests. The C scheduler calls it, and it calls the runtime environment (RTE) functions of the `rte` component. Spa is the only variant that selects it, and Spa builds for `pc_terminal`, `test`, Arduino and TC375. YANGA-016 lets a yanga component be written in Rust: a component whose `sources:` are `.rs` files gets the same targets as a C component and is linked into the variant as a static library. Cross compiling Rust is out of its scope.

## What exists

- [components/light_controller/](../../components/light_controller/): the C source, header, KConfig, tests and docs.
- [components/yanga.yaml](../../components/yanga.yaml): the component entries.
- [variants/Spa/yanga.yaml](../../variants/Spa/yanga.yaml): the variant that selects `light_controller`.
- yanga's YANGA-016 (Rust components) and yanga-core's YCORE-007 (the feature selection for Rust).

## Scope decisions

- **A second component next to the C one, and a new variant that selects it.** The C `light_controller` and Spa stay unchanged. The new variant is a copy of Spa with the Rust component in place of the C one and builds only for `pc_terminal` and `test`. Reason: Spa's Arduino and TC375 builds need the C code, since cross compiling Rust is out of scope, and two variants show the language as a variant choice. Rejected: replacing the C component, which breaks those builds; switching languages per platform inside Spa.
- **The Rust component exports the same C function as the C one, declared in a C header kept by hand.** The scheduler calls it unchanged. The detail design of the interface stays traced in that header through clanguru; the Rust code itself is not traced in this item. Reason: no tool reads Rust doc comments yet.
- **The Rust component is tested with Rust unit tests** through yanga's Rust test framework (YANGA-017), which this item then also waits for; the variant's pytest test checks the whole variant. Reusing the C component's gtest tests is not part of this item.

## Acceptance criteria

- [ ] The new variant builds and runs on `pc_terminal` and `test`: `yanga run` for each.
- [ ] Spa still builds on all its platforms with the C `light_controller`: the existing CI rows stay green.
- [ ] The `light_controller` feature options in its `KConfig` change the Rust component's behaviour through `cfg` flags or `autoconf.rs`: a test per option.

## Questions

- What is the new variant called, and where do the Rust component's files live (a new folder next to `components/light_controller/`)?
