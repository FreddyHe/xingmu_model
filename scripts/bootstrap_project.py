from __future__ import annotations

import argparse
from datetime import datetime, timezone

from project_utils import MODEL_ORDER, ensure_project_dirs, load_yaml, project_root, write_report, write_yaml


def sync_data_yamls() -> None:
    root = ensure_project_dirs(project_root())
    mapping = load_yaml(root / "configs" / "class_mapping.yaml")
    for model in MODEL_ORDER:
        names = mapping.get(model, {}).get("names", {})
        payload = {
            "path": str(root / "yolo" / model),
            "train": "images/train",
            "val": "images/val",
            "test": "images/test",
            "names": {int(k): v for k, v in names.items()},
        }
        write_yaml(root / "configs" / f"{model}.yaml", payload)


def write_placeholders() -> None:
    root = ensure_project_dirs(project_root())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    placeholders = {
        "download_summary.md": f"# Download Summary\n\nGenerated: {now}\n\nNo dataset download has been executed yet.\n",
        "download_failures.md": f"# Download Failures\n\nGenerated: {now}\n\nNo failures recorded yet.\n",
        "download_manual_required.md": (
            "# Manual Download Required\n\n"
            f"Generated: {now}\n\n"
            "- BDD100K / Mapillary Vistas: require official account, agreement, or API token.\n"
            "- Roboflow / Kaggle datasets: require verified dataset slug/license and credentials when private.\n"
            "- VisDrone / DOTA / LLVIP / CCPD may require manual link confirmation if direct links change.\n"
        ),
        "conversion_summary.md": f"# Conversion Summary\n\nGenerated: {now}\n\nNo conversion has been executed yet.\n",
        "training_summary.md": f"# Training Summary\n\nGenerated: {now}\n\nNo training has been executed yet.\n",
        "validation_summary.md": f"# Validation Summary\n\nGenerated: {now}\n\nNo validation has been executed yet.\n",
        "final_model_inventory.md": f"# Final Model Inventory\n\nGenerated: {now}\n\nNo trained weights are available yet.\n",
    }
    for filename, content in placeholders.items():
        path = root / "reports" / filename
        if not path.exists():
            write_report(root, filename, content)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create project directories and synchronize YOLO data YAML files.")
    parser.add_argument("--no-placeholders", action="store_true", help="Do not create placeholder report files.")
    args = parser.parse_args()
    sync_data_yamls()
    if not args.no_placeholders:
        write_placeholders()
    print(f"Project bootstrapped at {project_root()}")


if __name__ == "__main__":
    main()

