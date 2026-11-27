"""
Builds a set of variants that works on every OS, then the SPL overview from them.

Run it with `pytest test/test_spl.py`, then open `.yanga/build/index.html`.
"""

import json
import re
import subprocess  # nosec
import sys
from pathlib import Path

import pytest

from yanga_core.commands.run import RunCommand, RunCommandConfig

BUILDS = [
    ("Disco", "test"),
    ("Disco", "pc_terminal"),
    ("Disco", "zephyr_esp32h2"),
    ("Sleep", "test"),
    ("Sleep", "pc_terminal"),
    ("Spa", "test"),
    ("Spa", "pc_gui"),
]


@pytest.fixture(scope="module")
def overview_file() -> Path:
    """Build in a fixture, so that selecting the test with `-k` still builds first."""
    project_dir = Path.cwd()
    build_dir = project_dir / ".yanga" / "build"
    # The overview lists every manifest on the disk; this run must list only its own builds.
    for manifest in (build_dir / "variants").rglob("publish_manifest.json"):
        manifest.unlink()

    for variant, platform in BUILDS:
        config = RunCommandConfig(
            project_dir=project_dir,
            platform=platform,
            variant_name=variant,
            not_interactive=True,
            target="report",
        )
        assert RunCommand().do_run(config) == 0, f"Building {variant} on {platform} failed"

    # This interpreter, because a pypeline outside the project venv cannot load the steps.
    subprocess.run([sys.executable, "-m", "pypeline.main", "run", "--config-file", "spl_pypeline.yaml"], cwd=project_dir, check=True)  # nosec
    return build_dir / "index.html"


def test_overview_links_every_build(overview_file: Path) -> None:
    # Arrange
    html = overview_file.read_text(encoding="utf-8")

    # Act
    relative_links = [href for href in re.findall(r'href="([^"]+)"', html) if "://" not in href]
    variant_links = [link for link in relative_links if link.startswith("variants/")]

    # Assert
    assert [link for link in relative_links if not (overview_file.parent / link).is_file()] == []
    assert len(variant_links) == len(BUILDS), variant_links
    for variant, platform in BUILDS:
        assert any(link.startswith(f"variants/{variant}/{platform}/") for link in variant_links), f"No link for {variant} on {platform}"
    assert 'class="commit-mismatch"' not in html, "Every build in this run must come from the current commit"


def test_overview_links_the_commit_and_the_footer_to_the_repository(overview_file: Path, repository_url: str, head_commit: str) -> None:
    # Arrange
    html = overview_file.read_text(encoding="utf-8")

    # Act
    footer_links = dict((text, href) for href, text in re.findall(r'<a\b[^>]*\bhref="([^"]+)"[^>]*>(README|Repository)</a>', html))

    # Assert
    assert f'href="{repository_url}/commit/{head_commit}"' in html, "The commit does not link to its commit page"
    assert footer_links.keys() == {"README", "Repository"}, footer_links
    assert all(href.startswith(repository_url) for href in footer_links.values()), footer_links
    assert not re.search(r"github\.com/cuinixam/SPLed\b", html), "The overview still links the old repository"


def test_product_line_documentation_has_the_platform_pages(overview_file: Path) -> None:
    # Arrange
    doc = overview_file.parent / "spl/reports"

    # Act
    index = (doc / "index.html").read_text(encoding="utf-8")
    platforms = (doc / "doc/platforms/index.html").read_text(encoding="utf-8")

    # Assert
    assert 'href="doc/platforms/index.html"' in index, "The product line documentation does not link the Platforms page"
    assert "tapi error" not in platforms, "The macOS troubleshooting is still on the Platforms page"
    assert (doc / "doc/how-to/fix-the-macos-tapi-error.html").is_file()


def test_overview_shows_the_product_line_documentation_above_the_variants(overview_file: Path) -> None:
    # Arrange
    html = overview_file.read_text(encoding="utf-8")

    # Act
    heading = re.search(r"<h[1-6]\b[^>]*>\s*Product line documentation\s*</h[1-6]>", html)

    # Assert
    assert heading, "The overview has no Product line documentation section"
    assert heading.start() < html.index('<article class="card"'), "Product line documentation is not above the variant cards"


# The needs that only a blinking variant has: the blinking chain without the elements other functions use too.
BLINKING_ONLY = ["CR_DISCO-001", "FEAT_BLINKING", "HAZ_BLINK-001", "SG_BLINK-001", "SWRS_BLINK-001", "SWRS_BLINK-002", "SWDD_LC-101", "SWDD_LC-104", "VT_DISCO-001"]


@pytest.mark.parametrize("variant", ["Sleep", "Spa"])
def test_variant_without_blinking_has_none_of_the_blinking_needs(overview_file: Path, variant: str) -> None:
    # Arrange
    pages = (overview_file.parent / "variants" / variant / "test/reports").rglob("*.html")

    # Act
    ids = {need_id for page in pages for need_id in re.findall(r'\bid="([^"]+)"', page.read_text(encoding="utf-8"))}

    # Assert
    assert ids, f"No report pages for {variant}"
    assert [need for need in BLINKING_ONLY if need in ids] == []


# The pages that use the variant's configuration, and the prefixes of the needs on them.
CONFIGURED_PAGES = ["customer_requirements", "features", "hazard_analysis", "software_requirements", "software_architecture"]
CONFIGURED_NEED = re.compile(r'\bid="((?:CR|FEAT|HAZ|SG|SWRS|ARCH)_[^"]+)"')


def test_product_line_documentation_has_only_the_pages_without_configuration(overview_file: Path) -> None:
    # Arrange
    doc = overview_file.parent / "spl/reports/doc"

    # Act
    ids = {need_id for page in doc.parent.rglob("*.html") for need_id in CONFIGURED_NEED.findall(page.read_text(encoding="utf-8"))}
    architecture = (doc / "product_line_architecture.html").read_text(encoding="utf-8")

    # Assert
    assert ids == set(), ids
    assert [page for page in CONFIGURED_PAGES + ["variant_tests"] if (doc / page).exists()] == []
    assert re.search(r"<h2\b[^>]*>4 Solution Strategy<", architecture), "No arc42 section 4 in the product line documentation"


def test_no_page_asks_for_the_scope() -> None:
    # Arrange
    project_dir = Path(__file__).parent.parent

    # Act
    pages = [page for page in (project_dir / "doc").rglob("*.md") if "has_spl_scope" in page.read_text(encoding="utf-8")]
    front_page_conditions = (project_dir / "index.md").read_text(encoding="utf-8").count("has_spl_scope")

    # Assert
    assert pages == [], "A page switches on the scope; split it by file in conf.py instead"
    assert front_page_conditions == 1, "index.md asks for the scope other than for its front page"


def need_ids(overview_file: Path, variant: str, platform: str = "test") -> set[str]:
    pages = (overview_file.parent / "variants" / variant / platform / "reports").rglob("*.html")
    return {need_id for page in pages for need_id in re.findall(r'\bid="([^"]+)"', page.read_text(encoding="utf-8"))}


# One need of every level of a function's chain, per variant: what the report has, and what it must not have.
POWER = ["SWRS_POWER-001", "SWRS_POWER-002", "ARCH_PB", "ARCH_PSP", "ARCH_RTE_POWER_KEY", "ARCH_RTE_POWER_STATE", "SWDD_PB-101", "SWDD_PSP-002", "IT_POWER-001", "IT_LIGHT-001"]
MANUAL_BRIGHTNESS = ["CR_SLEEP-002", "FEAT_BRIGHTNESS_MANUAL", "SWRS_BRIGHT-001", "ARCH_BC", "ARCH_RTE_BRIGHTNESS", "SWDD_BC-101", "IT_BRIGHT-001", "VT_SLEEP-003"]
AUTOMATIC_BRIGHTNESS = ["CR_SPA-002", "FEAT_BRIGHTNESS_AUTOMATIC", "FEAT_BRIGHTNESS_PERIOD", "SWRS_BRIGHT-002", "ARCH_BC", "SWDD_BC-102", "IT_BRIGHT-002", "VT_SPA-003"]
COLOUR = ["FEAT_COLOR", "SWRS_COLOR-001", "ARCH_RTE_LIGHT_VALUE", "SWDD_LC-103"]
SECOND_COLOUR = ["FEAT_COLOR_1", "SWRS_COLOR-002", "ARCH_RTE_BRIGHTNESS_COUNTER", "IT_COLOR-001"]


@pytest.mark.parametrize(
    ("variant", "has", "has_not"),
    [
        ("Disco", POWER + COLOUR + ["CR_DISCO-002", "CR_DISCO-003", "VT_DISCO-002", "VT_DISCO-003"], MANUAL_BRIGHTNESS + AUTOMATIC_BRIGHTNESS + SECOND_COLOUR),
        ("Sleep", POWER + COLOUR + MANUAL_BRIGHTNESS + ["CR_SLEEP-001", "CR_SLEEP-003", "VT_SLEEP-001", "VT_SLEEP-004"], sorted(set(AUTOMATIC_BRIGHTNESS) - {"ARCH_BC"}) + SECOND_COLOUR),
        ("Spa", POWER + COLOUR + AUTOMATIC_BRIGHTNESS + SECOND_COLOUR + ["CR_SPA-001", "CR_SPA-003", "VT_SPA-001", "VT_SPA-004"], sorted(set(MANUAL_BRIGHTNESS) - {"ARCH_BC", "ARCH_RTE_BRIGHTNESS"})),
    ],
)
def test_variant_report_has_the_chains_of_its_functions_only(overview_file: Path, variant: str, has: list[str], has_not: list[str]) -> None:
    # Act
    ids = need_ids(overview_file, variant)

    # Assert
    assert [need for need in has if need not in ids] == []
    assert [need for need in has_not if need in ids] == []


@pytest.mark.parametrize("variant", ["Disco", "Sleep", "Spa"])
def test_variant_has_every_interface_tested_and_every_spec_refining_an_element(overview_file: Path, variant: str) -> None:
    # Arrange
    findings_file = overview_file.parent / "variants" / variant / "test/reports/schema_violations.json"

    # Act
    findings = json.loads(findings_file.read_text(encoding="utf-8"))["validation_warnings"]
    rules = {(need, re.sub(r"\[\d+\]$", "", warning["details"]["schema_path"].split(" > ")[0])) for need, warnings in findings.items() for warning in warnings}

    # Assert
    assert [finding for finding in sorted(rules) if finding[1] in {"itest-traces-to-arch", "interface-is-tested", "test-results-required", "spec-refines-arch"}] == []


@pytest.mark.parametrize(
    ("variant", "platform", "expected"),
    [
        ("Spa", "pc_gui", "the variant as a shared library"),
        ("Disco", "test", "no product binary"),
        ("Disco", "zephyr_esp32h2", "variants/Disco/zephyr_esp32h2.txt"),
    ],
)
def test_variant_report_has_the_deployment_view_of_its_platform_only(overview_file: Path, variant: str, platform: str, expected: str) -> None:
    # Arrange
    # A platform with build types has the report one folder deeper.
    page = next((overview_file.parent / "variants" / variant / platform).rglob("reports/doc/software_architecture/index.html"))

    # Act
    html = page.read_text(encoding="utf-8")
    section = html[html.rindex("7 Deployment View") :]
    other_platforms = {"test", "pc_terminal", "pc_gui", "arduino_uno_r3", "tc375", "zephyr_sim", "zephyr_esp32h2", "zephyr_esp32h2_waveshare"} - {platform}

    # Assert
    assert expected in section
    assert f'<span class="pre">{platform}</span>' in section
    assert [other for other in other_platforms if f'<span class="pre">{other}</span>' in section] == []


@pytest.mark.parametrize(("variant", "has_brightness_controller"), [("Disco", False), ("Sleep", True), ("Spa", True)])
def test_runtime_view_shows_the_task_cycle_of_the_variant(overview_file: Path, variant: str, has_brightness_controller: bool) -> None:
    # Arrange
    page = overview_file.parent / "variants" / variant / "test/reports/doc/software_architecture/index.html"

    # Act
    html = page.read_text(encoding="utf-8")
    # The headings are also in the sidebar; the section itself is their last occurrence.
    section = html[html.rindex("6 Runtime View") : html.rindex("7 Deployment View")]

    # Assert
    assert "sequenceDiagram" in section
    assert ("brightnessController()" in section) == has_brightness_controller

