---
status: Done (2026-11-26)
priority: Medium
related: [SPLED-009]
---

# [SPLED-010] Configurable pages only in the variant report, the rest only in the product line documentation

## Summary

As someone who develops a product line, I want every page that depends on a variant's configuration to be only in that variant's report, and every page that is the same for all variants to be only in the product line documentation, so that each page is written for one scope and no page has to show every variant at once.

## Description

SPLED-009 wrote its pages for both scopes at once: each condition reads `has_spl_scope or <feature>`, so the product line documentation shows every need and the variant report the selected ones. That mixes two readings of one page: a page that uses the feature selection through Jinja cannot also show everything without a second branch in every condition.

`conf.py` already splits whole files by scope: the platform pages and the trace model are only in the product line documentation, the traceability findings and the variant tests only in the variant report. This item applies the same split to the pages of SPLED-009 and adds the first arc42 section that belongs to the product line only.

The direction is in the vault idea `spledy-full-traceability-demo`. That idea proposed the opposite for configurable pages (all of them in the product line documentation too); this item replaces that proposal.

## How a page is given its scope

- **The page uses the variant's configuration** (a feature, the variant name, the platform): it is in the variant report only. Decided by the human (2026-11-26). Reason: the variant has the feature selection, so its report shows its selection; nobody needs the union of all variants, and a page that switches on the configuration cannot show everything at the same time.
- **The page uses no configuration:** it is in the product line documentation only.

## Scope decisions

- **Split by file in `conf.py`, as today.** The pages of SPLED-009 (customer requirements, features, hazard analysis, software requirements, software architecture) are left out of the product line documentation, and their conditions lose the `has_spl_scope or` part. No condition in a page asks for the scope. The customer requirements go too: a customer's requirements are relevant only for that customer's variant (decided by the human, 2026-11-26).
- **arc42 section 4 (solution strategy) in the product line documentation.** It is the same for every variant: the feature model in KConfig, one component pool, communication only through the RTE, platform adapters behind interface components. A few paragraphs, enough to show the rule, not a full description.
- **The product line documentation keeps the pages that use no configuration:** the trace model, the platforms and section 4.

## Out of scope

- The other arc42 sections and decision records.
- A deployment view (section 7) in the variant report for its one platform.
- A link from the variant report to the product line documentation.
- Component and feature usage tables in the SPL overview.

## What users see

- **The product line documentation loses the customer requirements, features, hazard analysis, software requirements and software architecture chapters.** Breaking for readers who read the whole chain there; they read it in a variant report. UAT: yes, the product line documentation and the Disco variant report. Why: these pages depend on the configuration. Approved by the human (2026-11-26)
- **The product line documentation gets arc42 section 4, solution strategy.** Not breaking. UAT: covered by the one above. Why: the product line documentation has no architecture content that is the same for every variant yet. Approved by the human (2026-11-26)
- **The variant reports do not change.** Each condition without `has_spl_scope or` gives the same result in a variant report as before. Approved by the human (2026-11-26)

## Acceptance criteria

- [x] The product line documentation has no need of the customer requirements, features, hazard analysis, software requirements or software architecture pages, and shows section 4 of arc42, checked by a test on the built HTML.
- [x] The Disco variant report shows the same needs as before this item, checked by the existing SPLED-009 tests.
- [x] No page under `doc/` or `index.md` asks for `has_spl_scope` in a condition, other than `index.md` choosing the report's front page, checked by a test.
- [x] `pytest test` passes.
- [x] UAT: the human reads the product line documentation and the Disco variant report.

## Plan

1. `conf.py`: the product line scope also leaves out `doc/customer_requirements/**`, `doc/features/**`, `doc/hazard_analysis/**`, `doc/software_requirements/**` and `doc/software_architecture/**`; the variant scope leaves out the new product line architecture page. Check: the product line documentation builds without them.
2. The five pages drop `report_data.has_spl_scope or` from their conditions; the `light_controller` element in the architecture page keeps its two branches, now on `BLINKING` alone. Check: the Disco and Sleep reports show the same need IDs as before (`test_platform_report_has_the_blinking_chain`, `test_variant_without_blinking_has_none_of_the_blinking_needs`).
3. New page `doc/product_line_architecture.md`, titled Software Architecture, with arc42 section 4, Solution Strategy, in a few paragraphs. `index.md`: the product line toctree loses the five chapters and lists this page before the trace model.
4. `test/test_spl.py`: `test_product_line_documentation_has_the_chain_and_the_arc42_section` is replaced by a test that the product line documentation has no need of the five pages and shows `4 Solution Strategy`; a new test that no page under `doc/` asks for `has_spl_scope`, and `index.md` only for its front page. Check: `pytest test`. The human does the UAT.
