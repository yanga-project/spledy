"""
Merges the trace items of all builds of a variant into one set and builds the variant aggregated report from it.

Loaded with `file:` from spl_pypeline.yaml. Built here first, moved to yanga-core once the shape of the merged
data is known.
"""

import json
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from py_app_dev.core.config import BaseConfigJSONMixin
from py_app_dev.core.exceptions import UserNotificationException
from py_app_dev.core.logging import logger
from pypeline.domain.execution_context import ExecutionContext
from pypeline.domain.pipeline import PipelineStep
from sphinx_needs_trace import merge_trace_items, needs_file
from yanga_core.domain.publish_manifest import PublishedFile, PublishKind
from yanga_core.steps.register_spl_paths import get_registered_spl_paths


def find_builds(build_dir: Path, variant: str) -> dict[str, Path]:
    """
    The `needs.json` of each build of the variant, keyed by platform name.

    A build with build types has its report one folder deeper, so the path comes from the manifest's report link.
    A build without `needs.json` has nothing to merge and is left out.
    """
    builds = {}
    variant_dir = build_dir / "variants" / variant
    for manifest_file in sorted(variant_dir.rglob("publish_manifest.json")):
        if manifest_file.relative_to(variant_dir).parts[0] == "aggregated":
            continue
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        if manifest["scope"] != "VARIANT":
            continue
        for entry in manifest["entries"]:
            if entry["kind"] == "REPORT":
                needs = (build_dir / entry["link"]).parent / "needs.json"
                if needs.is_file():
                    builds[manifest["platform"]] = needs
    return builds


@dataclass
class BuildAggregatedReportsConfig(BaseConfigJSONMixin):
    #: The variants that get an aggregated report
    variants: list[str]


class BuildAggregatedReports(PipelineStep[ExecutionContext]):
    def __init__(self, execution_context: ExecutionContext, group_name: str | None, config: dict[str, Any] | None = None) -> None:
        super().__init__(execution_context, group_name, config)
        self.user_config = BuildAggregatedReportsConfig.from_dict(config or {})

    def get_name(self) -> str:
        return self.__class__.__name__

    def get_needs_dependency_management(self) -> bool:
        # Always runs: the builds it reads change with every variant build.
        return False

    def run(self) -> int:
        build_dir = get_registered_spl_paths(self.execution_context).build_dir
        for variant in self.user_config.variants:
            versions = {
                platform: (data := json.loads(path.read_text(encoding="utf-8")))["versions"][data["current_version"]]
                for platform, path in find_builds(build_dir, variant).items()
            }
            if not versions:
                # An empty merged set would read as a report without findings.
                raise UserNotificationException(f"No build of {variant} wrote a needs.json, so there is nothing to aggregate. Build the variant first.")
            fields = {name: field.get("field_type") for version in versions.values() for name, field in version["needs_schema"]["properties"].items()}
            # sphinx-needs computes the back links again from the merged links, so a build's own back links are left out.
            builds = {
                platform: {item_id: {name: value for name, value in item.items() if fields.get(name) != "backlinks"} for item_id, item in version["needs"].items()}
                for platform, version in versions.items()
            }
            # Each needs.json names its link fields, so a link type added to conf.py is merged without a change here.
            link_types = sorted(name for name, field_type in fields.items() if field_type == "links")
            aggregated_dir = build_dir / "variants" / variant / "aggregated"
            aggregated_dir.mkdir(parents=True, exist_ok=True)
            merged_file = aggregated_dir / "needs.json"
            merged_file.write_text(json.dumps(needs_file(merge_trace_items(builds, link_types)), indent=2), encoding="utf-8")
            reports_dir = aggregated_dir / "reports"
            # Pages of an older build would be published with the new ones.
            shutil.rmtree(reports_dir, ignore_errors=True)
            executor = self.execution_context.create_process_executor(
                [sys.executable, "-m", "sphinx", "-b", "html", str(self.project_root_dir), str(reports_dir)],
                cwd=self.project_root_dir,
            )
            # Only this Sphinx run builds an aggregated report, so the variables do not go into the execution context.
            executor.env.update({"SPLED_AGGREGATED_VARIANT": variant, "SPLED_AGGREGATED_NEEDS": str(merged_file)})
            executor.execute()
            # Sphinx writes the front page at its source path.
            self.execution_context.data_registry.insert(
                PublishedFile(kind=PublishKind.REPORT, name=f"{variant} aggregated traceability report", path=reports_dir / "doc/aggregated/index.html"),
                self.get_name(),
            )
            logger.info(f"Built the aggregated traceability report of {variant} from {sorted(builds)}.")
        return 0

    def get_inputs(self) -> list[Path]:
        return []

    def get_outputs(self) -> list[Path]:
        return []

    def update_execution_context(self) -> None:
        pass
