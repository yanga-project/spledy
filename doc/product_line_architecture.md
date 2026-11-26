# Software Architecture

The architecture follows the arc42 template. The product line documentation holds the sections that are the
same for every variant; the sections that depend on a variant's configuration are in its variant report.

## 4 Solution Strategy

**One feature model.** The product line's variability is the feature model in [`KConfig`](source:KConfig).
Each variant selects its features in `variants/<Name>/config.txt`; the build turns the selection into a
header, and the code, the pages and the tests switch on it.

**One component pool.** Every component is declared once in
[`components/yanga.yaml`](source:components/yanga.yaml). A variant lists the components it uses; no
component is copied for a variant.

**Communication only through the RTE.** Components do not call each other. They exchange values through the
RTE (Runtime Environment), so a component can be replaced or left out without changing the others.

**Platforms behind interface components.** The product code reads buttons and drives LEDs only through
`button_interface` and `led_interface`. Each platform brings its own adapters behind these interfaces, so
the product code is the same on every platform.
