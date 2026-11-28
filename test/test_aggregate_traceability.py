import json
from pathlib import Path

import pytest
from sphinx.cmd.build import build_main

from aggregate_traceability import find_builds, merge_trace_items, needs_file

LINK_TYPES = ["tests", "links"]


def trace_item(title: str = "Control light", **links: list[str]) -> dict:
    return {"id": "SWDD_LC-101", "type": "swdd", "title": title, "tests": [], "links": [], **links}


def test_same_trace_item_in_two_builds_merges_links_and_platforms() -> None:
    # Arrange
    builds = {
        "test": {"SWDD_LC-101": trace_item(tests=["T_A"])},
        "pc_terminal": {"SWDD_LC-101": trace_item(tests=["T_A", "T_B"])},
    }

    # Act
    merged = merge_trace_items(builds, LINK_TYPES)

    # Assert
    assert list(merged) == ["SWDD_LC-101"]
    assert merged["SWDD_LC-101"]["tests"] == ["T_A", "T_B"]
    assert merged["SWDD_LC-101"]["platforms"] == ["pc_terminal", "test"]
    assert "conflicting_fields" not in merged["SWDD_LC-101"]


def test_trace_item_of_one_build_keeps_only_its_platform() -> None:
    # Arrange
    builds = {
        "test": {"SWDD_LC-101": trace_item(), "TEST_LC-001": {"id": "TEST_LC-001", "type": "testcase", "title": "t"}},
        "pc_terminal": {"SWDD_LC-101": trace_item()},
    }

    # Act
    merged = merge_trace_items(builds, LINK_TYPES)

    # Assert
    assert merged["TEST_LC-001"]["platforms"] == ["test"]
    assert merged["SWDD_LC-101"]["platforms"] == ["pc_terminal", "test"]


def test_differing_field_comes_from_first_platform_and_is_noted() -> None:
    # Arrange
    builds = {
        "test": {"SWDD_LC-101": trace_item(title="From test")},
        "pc_terminal": {"SWDD_LC-101": trace_item(title="From pc_terminal")},
    }

    # Act
    merged = merge_trace_items(builds, LINK_TYPES)

    # Assert
    assert merged["SWDD_LC-101"]["title"] == "From pc_terminal"
    assert merged["SWDD_LC-101"]["conflicting_fields"] == ["title"]


def test_needs_file_has_the_format_needimport_reads() -> None:
    # Arrange
    needs = {"SWDD_LC-101": trace_item()}

    # Act
    written = needs_file(needs)

    # Assert: the keys needs_build_json writes and needimport reads
    assert written["current_version"] == ""
    assert written["versions"][""]["needs"] == needs


def write_build(build_dir: Path, variant: str, platform: str, report_dir: str, scope: str = "VARIANT", needs: bool = True) -> None:
    folder = build_dir / "variants" / variant / report_dir
    (folder / "reports").mkdir(parents=True)
    if needs:
        (folder / "reports/needs.json").write_text(json.dumps(needs_file({})), encoding="utf-8")
    link = f"variants/{variant}/{report_dir}/reports/index.html"
    manifest = {"scope": scope, "variant": variant, "platform": platform, "entries": [{"kind": "REPORT", "name": "Variant report", "link": link}]}
    (folder / "publish_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


def test_find_builds_reads_the_manifests_and_skips_builds_without_needs(tmp_path: Path) -> None:
    # Arrange
    write_build(tmp_path, "Disco", "test", "test")
    write_build(tmp_path, "Disco", "pc_terminal", "pc_terminal/Debug")
    write_build(tmp_path, "Disco", "zephyr_esp32h2", "zephyr_esp32h2", needs=False)
    write_build(tmp_path, "Disco", "aggregated", "aggregated")
    write_build(tmp_path, "Sleep", "test", "test")

    # Act
    builds = find_builds(tmp_path, "Disco")

    # Assert
    assert builds == {
        "test": tmp_path / "variants/Disco/test/reports/needs.json",
        "pc_terminal": tmp_path / "variants/Disco/pc_terminal/Debug/reports/needs.json",
    }


def test_imported_spec_without_test_link_is_a_finding(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    spec = {"id": "SWDD_X-001", "type": "spec", "title": "Untested spec", "content": "", "docname": "", "refines": [], "tests": [], "links": []}
    merged = tmp_path / "needs.json"
    merged.write_text(json.dumps(needs_file({spec["id"]: spec})), encoding="utf-8")
    project_dir = Path(__file__).parent.parent
    monkeypatch.setenv("SPLED_AGGREGATED_VARIANT", "Disco")
    monkeypatch.setenv("SPLED_AGGREGATED_NEEDS", str(merged))

    # Act
    assert build_main(["-b", "html", str(project_dir), str(tmp_path / "out")]) == 0

    # Assert
    findings = json.loads((tmp_path / "out/schema_violations.json").read_text(encoding="utf-8"))["validation_warnings"]
    assert "SWDD_X-001" in findings
