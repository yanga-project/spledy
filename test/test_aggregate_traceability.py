import json
from pathlib import Path

import pytest
from sphinx.cmd.build import build_main

from aggregate_traceability import find_builds
from sphinx_needs_trace import needs_file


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
