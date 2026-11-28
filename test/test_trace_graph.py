import json
import re

from trace_graph import graph_data_html, graph_elements, graph_settings

LINK_TYPES = ["implements", "tests"]

# Trace items as the aggregated report holds them, cut to the fields the graph reads.
TRACE_ITEMS = {
    "SWDD_LC-201": {"id": "SWDD_LC-201", "type": "spec", "title": "Switch the light", "implements": [], "tests": []},
    "SWDD_LC-202": {"id": "SWDD_LC-202", "type": "spec", "title": "Dim the light", "implements": [], "tests": []},
    "I_LC-201": {"id": "I_LC-201", "type": "impl", "title": "Light driver", "implements": ["SWDD_LC-201", "SWDD_LC-999"], "tests": []},
}


def url(trace_item_id: str) -> str:
    return f"index.html#{trace_item_id}"


def test_graph_has_a_node_per_trace_item_and_an_edge_per_link() -> None:
    # Arrange: I_LC-201 also links to SWDD_LC-999, which is not a trace item.

    # Act
    elements = graph_elements(TRACE_ITEMS, LINK_TYPES, url, {})

    # Assert
    nodes = [e["data"] for e in elements if "source" not in e["data"]]
    edges = [e["data"] for e in elements if "source" in e["data"]]
    assert sorted(n["id"] for n in nodes) == ["I_LC-201", "SWDD_LC-201", "SWDD_LC-202"]
    assert {n["id"]: n["title"] for n in nodes}["SWDD_LC-201"] == "Switch the light"
    assert edges == [{"id": "I_LC-201-implements-SWDD_LC-201", "source": "I_LC-201", "target": "SWDD_LC-201", "link": "implements"}]


def test_graph_nodes_link_to_their_entry() -> None:
    # Act
    elements = graph_elements(TRACE_ITEMS, LINK_TYPES, url, {})

    # Assert
    urls = {e["data"]["id"]: e["data"]["url"] for e in elements if "source" not in e["data"]}
    assert urls == {i: f"index.html#{i}" for i in TRACE_ITEMS}


def test_graph_data_cannot_end_its_script_tag() -> None:
    # Arrange
    items = {"SWDD_LC-201": {**TRACE_ITEMS["SWDD_LC-201"], "title": "</script><b>&"}}
    elements = graph_elements(items, LINK_TYPES, url, {})

    # Act
    html = graph_data_html(elements, {"result_type": "testcase"})

    # Assert
    assert html.startswith('<script type="application/json"')
    assert html.count("</script>") == 1 and html.endswith("</script>")
    content = re.fullmatch(r"<script[^>]*>(.*)</script>", html, re.DOTALL).group(1)
    assert json.loads(content) == {"settings": {"result_type": "testcase"}, "elements": elements}


def test_graph_leaves_out_report_structure_and_names_a_test_result() -> None:
    # Arrange: a test result with the suite that contains it, linked with the default link type; also to another test result, which stays.
    items = {
        **TRACE_ITEMS,
        "TR_1": {"id": "TR_1", "type": "testcase", "type_name": "Test-Case", "title": "case", "links": ["TR_SUITE", "TR_2"], "result": "passed"},
        "TR_2": {"id": "TR_2", "type": "testcase", "type_name": "Test-Case", "title": "other case", "result": "passed"},
        "TR_SUITE": {"id": "TR_SUITE", "type": "testsuite", "title": "suite"},
    }

    # Act
    elements = graph_elements(items, ["links", *LINK_TYPES], url, {})

    # Assert
    data = {e["data"]["id"]: e["data"] for e in elements}
    assert "TR_SUITE" not in data
    assert (data["TR_1"]["type_name"], data["TR_1"]["result"]) == ("Test result", "passed")
    assert [e for e in elements if e["data"].get("link") == "links"] == []


def test_graph_nodes_carry_the_rules_they_break() -> None:
    # Act
    elements = graph_elements(TRACE_ITEMS, LINK_TYPES, url, {"SWDD_LC-202": ["spec-is-tested"]})

    # Assert
    findings = {e["data"]["id"]: e["data"]["findings"] for e in elements if "source" not in e["data"]}
    assert findings == {"SWDD_LC-201": [], "SWDD_LC-202": ["spec-is-tested"], "I_LC-201": []}


def test_graph_settings_take_the_box_colours_from_the_need_types() -> None:
    # Arrange: sphinx-test-reports adds its types without a colour of ours.
    need_types = [{"directive": "req", "title": "Software Requirement", "color": "#BFD8D2"}, {"directive": "testcase", "title": "Test-Case"}]

    # Act
    settings = graph_settings(need_types)

    # Assert
    assert settings["colors"] == {"req": "#BFD8D2"}
    assert settings["result_type"] == "testcase" and settings["down_links"] == ["results"]
    assert "req" in settings["start_types"] and ["Components", "arch"] in settings["list_groups"]
