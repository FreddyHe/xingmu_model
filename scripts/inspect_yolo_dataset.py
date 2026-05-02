from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml

from project_utils import IMAGE_SUFFIXES


def find_data_yaml(root: Path) -> Path | None:
    for name in ["data.yaml", "dataset.yaml"]:
        path = root / name
        if path.exists():
            return path
    matches = sorted(root.rglob("data.yaml"))
    return matches[0] if matches else None


def read_names(path: Path | None) -> dict[int, str]:
    if path is None:
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8", errors="ignore")) or {}
    names: Any = data.get("names", {})
    if isinstance(names, list):
        return {idx: str(name) for idx, name in enumerate(names)}
    if isinstance(names, dict):
        return {int(idx): str(name) for idx, name in names.items()}
    return {}


def split_dirs(root: Path, split: str) -> tuple[Path | None, Path | None]:
    candidates = [
        (root / split / "images", root / split / "labels"),
        (root / "images" / split, root / "labels" / split),
    ]
    aliases = {"val": ["valid", "val"], "train": ["train"], "test": ["test"]}
    for alias in aliases.get(split, [split]):
        candidates.extend(
            [
                (root / alias / "images", root / alias / "labels"),
                (root / "images" / alias, root / "labels" / alias),
            ]
        )
    for image_dir, label_dir in candidates:
        if image_dir.exists() or label_dir.exists():
            return image_dir, label_dir
    return None, None


def inspect(root: Path) -> dict[str, Any]:
    data_yaml = find_data_yaml(root)
    names = read_names(data_yaml)
    total_images = 0
    total_labels = 0
    total_boxes = 0
    malformed = 0
    class_boxes = {idx: 0 for idx in names}
    splits: dict[str, Any] = {}

    for split in ["train", "val", "test"]:
        image_dir, label_dir = split_dirs(root, split)
        images = []
        labels = []
        if image_dir and image_dir.exists():
            images = [p for p in image_dir.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES]
        if label_dir and label_dir.exists():
            labels = [p for p in label_dir.rglob("*.txt") if p.is_file()]
        split_boxes = 0
        split_malformed = 0
        for label in labels:
            for line in label.read_text(encoding="utf-8", errors="ignore").splitlines():
                parts = line.strip().split()
                if not parts:
                    continue
                if len(parts) < 5:
                    malformed += 1
                    split_malformed += 1
                    continue
                try:
                    class_id = int(float(parts[0]))
                    coords = [float(value) for value in parts[1:5]]
                except ValueError:
                    malformed += 1
                    split_malformed += 1
                    continue
                if coords[2] <= 0 or coords[3] <= 0:
                    malformed += 1
                    split_malformed += 1
                    continue
                class_boxes[class_id] = class_boxes.get(class_id, 0) + 1
                split_boxes += 1
        splits[split] = {
            "images": len(images),
            "labels": len(labels),
            "boxes": split_boxes,
            "malformed": split_malformed,
        }
        total_images += len(images)
        total_labels += len(labels)
        total_boxes += split_boxes

    return {
        "root": str(root),
        "data_yaml": str(data_yaml) if data_yaml else "",
        "names": names,
        "splits": splits,
        "images": total_images,
        "label_files": total_labels,
        "boxes": total_boxes,
        "malformed": malformed,
        "class_boxes": {names.get(idx, str(idx)): count for idx, count in sorted(class_boxes.items())},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect a YOLO-format dataset directory.")
    parser.add_argument("root")
    args = parser.parse_args()
    print(json.dumps(inspect(Path(args.root)), ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
