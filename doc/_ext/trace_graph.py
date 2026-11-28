"""
The ``trace-graph`` directive: a link to the trace graph of the report, a page of its own.

The graph shows the trace items of the report build it runs in, with their links and their findings, so it
works in every report. The page is written once per report, when the build is done and the findings exist.
"""

import json
from collections.abc import Callable
from html import escape
from pathlib import Path
from typing import Any
from urllib.parse import quote

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.application import Sphinx
from sphinx.util.docutils import SphinxDirective

from sphinx_needs.api import get_needs_view
from traceability_findings import load_findings

PAGE = "trace_graph.html"
PAGE_TEMPLATE = Path(__file__).with_name("trace_graph_page.html")
# Report structure of sphinx-test-reports, not trace chain: suites and files, and the links that hold them together.
LEFT_OUT_TYPES = {"testsuite", "testfile"}
LEFT_OUT_LINKS = {"links"}
# sphinx-test-reports names its results "Test-Case", next to our own "Test Case" specs.
TYPE_LABELS = {"testcase": "Test result"}
# How the page reads the trace model (doc/trace_model.md). The page script knows no type and no link by name.
START_TITLE = "Start view: requirements and components"
START_TYPES = ["custreq", "hazard", "safetygoal", "req", "arch"]
# The starting points in the list: a heading and the type under it.
LIST_GROUPS = [["Customer requirements", "custreq"], ["Components", "arch"], ["Software requirements", "req"]]
# Shown only on request: there is one per test report, so there are many.
RESULT_TYPE = "testcase"
# A test result is linked from its test, so in the chain it sits below the test, although the link points at it.
DOWN_LINKS = ["results"]


def graph_elements(trace_items: dict[str, dict], link_types: list[str], url: Callable[[str], str], findings: dict[str, list[str]]) -> list[dict]:
    """Cytoscape elements: a node per trace item, an edge per outgoing link to another trace item; without report structure."""
    items = {item_id: item for item_id, item in trace_items.items() if item["type"] not in LEFT_OUT_TYPES}
    elements: list[dict] = [
        {
            "data": {
                "id": item_id,
                "title": item["title"],
                "type": item["type"],
                "type_name": TYPE_LABELS.get(item["type"], item.get("type_name", item["type"])),
                "platforms": list(item.get("platforms") or []),
                "result": item.get("result") or "",
                "findings": findings.get(item_id, []),
                "url": url(item_id),
            }
        }
        for item_id, item in items.items()
    ]
    elements += [
        {"data": {"id": f"{item_id}-{link}-{target}", "source": item_id, "target": target, "link": link}}
        for item_id, item in items.items()
        for link in link_types
        if link not in LEFT_OUT_LINKS
        for target in item.get(link, [])
        if target in items
    ]
    return elements


def graph_settings(need_types: list[dict[str, Any]]) -> dict[str, Any]:
    """What the page script needs to know of the trace model; the box colours are those of ``needs_types``."""
    return {
        "colors": {need_type["directive"]: need_type["color"] for need_type in need_types if need_type.get("color")},
        "start_title": START_TITLE,
        "start_types": START_TYPES,
        "list_groups": LIST_GROUPS,
        "result_type": RESULT_TYPE,
        "down_links": DOWN_LINKS,
    }


def graph_data_html(elements: list[dict], settings: dict[str, Any]) -> str:
    """The settings and the elements as a JSON data block; a title with ``</script>`` cannot end it."""
    data = json.dumps({"settings": settings, "elements": elements}).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return f'<script type="application/json" class="trace-graph-data">{data}</script>'


class TraceGraphDirective(SphinxDirective):
    """A link to the trace graph page; ``:start:`` names the trace item whose trace the page opens on, by ID or, for a component, by title."""

    option_spec = {"start": directives.unchanged}

    def run(self) -> list[nodes.Node]:
        self.env.metadata[self.env.docname]["trace_graph"] = True
        # The graph page is in the root of the output folder.
        to_root = "../" * self.env.app.builder.get_target_uri(self.env.docname).count("/")
        start = f"#start={quote(self.options['start'])}" if self.options.get("start") else ""
        return [nodes.paragraph("", "", nodes.reference("", "Open the trace graph", refuri=f"{to_root}{PAGE}{start}", internal=True))]


def write_graph_page(app: Sphinx, exception: Exception | None) -> None:
    if exception or app.builder.format != "html" or not any(meta.get("trace_graph") for meta in app.env.metadata.values()):
        return
    needs = get_needs_view(app)
    findings: dict[str, list[str]] = {}
    for finding in load_findings(app) or []:
        if finding.rule not in findings.setdefault(finding.need, []):
            findings[finding.need].append(finding.rule)

    def url(need_id: str) -> str:
        docname = needs[need_id]["docname"]
        return f"{app.builder.get_target_uri(docname)}#{need_id}" if docname else ""

    elements = graph_elements(dict(needs.items()), list(app.config.needs_links), url, findings)
    page = (
        PAGE_TEMPLATE.read_text(encoding="utf-8")
        .replace("__TITLE__", escape(app.config.project))
        # The front page of the report; the graph page is in the root of the output folder.
        .replace("__BACK__", escape(app.builder.get_target_uri(app.config.root_doc)))
        .replace("__DATA__", graph_data_html(elements, graph_settings(app.config.needs_types)))
    )
    (Path(app.outdir) / PAGE).write_text(page, encoding="utf-8")


def setup(app: Sphinx) -> dict[str, Any]:
    app.add_directive("trace-graph", TraceGraphDirective)
    app.connect("build-finished", write_graph_page)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
