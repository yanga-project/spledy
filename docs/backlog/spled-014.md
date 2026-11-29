---
status: Open
priority: Low
related: [SPLED-012]
---

# [SPLED-014] Load Mermaid only with an integrity hash

## Summary

As a reader of a SPLedY report, I want every script the page loads from another host to be checked by the browser against a hash, so that a changed file on that host cannot run in the report.

## Description

The SPLedY reports draw their diagrams with `sphinxcontrib.mermaid`. Version 2.1.1 loads Mermaid with an inline `import` from `cdn.jsdelivr.net`, without a hash. Every other script of the reports is a file in the report itself.

SPLED-012 decided the way (Mermaid stays on jsdelivr, with its integrity hash in an import map the browser verifies; diagrams need internet) and found the difficulty: the extension always writes `import mermaid from "<url>"` as an ES module, and the ES module build of Mermaid loads many more files, each of which needs its own hash. The work was moved out of SPLED-012 on 2026-11-29. The details found there are in SPLED-012, Scope decisions, "Mermaid stays as it is in this change".

## Scope decisions

- A local copy of Mermaid is rejected (SPLED-012): it is an ES module, which browsers block from `file://`, and the reports are also opened from disk.
- How to cover the files the ES module build loads is open. It is the first thing to settle before this item can be Ready.

## Acceptance criteria

- [ ] No report page loads an external script or module without an integrity hash. Check: a test over the built HTML of all reports (script tags and the import map).
- [ ] The Mermaid diagrams of the existing pages still render. Check: a UAT by the human in a browser with internet.
