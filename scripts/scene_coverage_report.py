from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone

from project_utils import ensure_project_dirs, load_yaml, markdown_table, project_root, write_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a report mapping the 40 Excel algorithm scenes to model groups.")
    parser.parse_args()

    root = ensure_project_dirs(project_root())
    mapping = load_yaml(root / "configs" / "scene_model_mapping.yaml")
    scenes = mapping.get("scenes", [])
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    rows = []
    handling_counter = Counter()
    model_counter = Counter()
    for scene in scenes:
        handling_counter[scene["handling"]] += 1
        for model in scene.get("recommended_models", []):
            model_counter[model] += 1
        rows.append(
            [
                scene["id"],
                scene["business_scene"],
                scene["algorithm_name"],
                scene["handling"],
                ", ".join(scene.get("recommended_models", [])),
                ", ".join(scene.get("base_targets", [])),
            ]
        )

    handling_rows = [[name, count] for name, count in sorted(handling_counter.items())]
    model_rows = [[name, count] for name, count in sorted(model_counter.items())]

    write_report(
        root,
        "scene_coverage.md",
        "\n".join(
            [
                "# Scene Coverage",
                "",
                f"Generated: {now}",
                "",
                "## Handling Types",
                "",
                markdown_table(["handling", "scene_count"], handling_rows),
                "",
                "## Model References",
                "",
                markdown_table(["model_or_layer", "scene_count"], model_rows),
                "",
                "## Scene Mapping",
                "",
                markdown_table(["id", "business_scene", "algorithm_name", "handling", "recommended_models", "base_targets"], rows),
            ]
        ),
    )
    print(root / "reports" / "scene_coverage.md")


if __name__ == "__main__":
    main()

