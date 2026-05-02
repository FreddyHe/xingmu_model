from __future__ import annotations

import argparse
import shutil
from pathlib import Path
from typing import Any

import yaml
from tqdm import tqdm

from project_utils import IMAGE_SUFFIXES


def normalize(value: str) -> str:
    return value.strip().lower().replace("-", "_").replace(" ", "_")


def parse_name_map(value: str) -> dict[str, int]:
    result: dict[str, int] = {}
    if not value:
        return result
    for item in value.split(","):
        if not item.strip():
            continue
        source, target = item.split(":")
        result[normalize(source)] = int(target)
    return result


def parse_id_map(value: str) -> dict[int, int]:
    result: dict[int, int] = {}
    if not value:
        return result
    for item in value.split(","):
        if not item.strip():
            continue
        source, target = item.split(":")
        result[int(float(source.strip()))] = int(target)
    return result


def read_names(path: Path) -> dict[int, str]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    names: Any = data.get("names", {})
    if isinstance(names, list):
        return {idx: str(name) for idx, name in enumerate(names)}
    if isinstance(names, dict):
        return {int(idx): str(name) for idx, name in names.items()}
    raise SystemExit(f"Unsupported names format in {path}")


def find_dataset_yaml(root: Path, explicit: str | None) -> Path:
    if explicit:
        path = Path(explicit)
        if not path.is_absolute():
            path = root / path
        return path
    for name in ["data.yaml", "dataset.yaml"]:
        candidate = root / name
        if candidate.exists():
            return candidate
    matches = sorted(root.rglob("data.yaml"))
    if matches:
        return matches[0]
    raise SystemExit(f"Could not find data.yaml under {root}")


def image_by_stem(image_dir: Path) -> dict[str, Path]:
    return {path.stem: path for path in image_dir.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES}


def split_candidates(src_root: Path, source_splits: list[str]) -> list[tuple[Path, Path]]:
    candidates: list[tuple[Path, Path]] = []
    for source_split in source_splits:
        candidates.extend(
            [
                (src_root / source_split / "images", src_root / source_split / "labels"),
                (src_root / "images" / source_split, src_root / "labels" / source_split),
            ]
        )
    return candidates


def flat_train_candidates(src_root: Path) -> list[tuple[Path, Path]]:
    return [
        (src_root / "images", src_root / "labels"),
        (src_root / "data" / "images", src_root / "data" / "labels-YOLO"),
        (src_root / "data" / "images", src_root / "data" / "labels"),
        (src_root, src_root / "labels"),
    ]


def collect_pairs(candidates: list[tuple[Path, Path]]) -> list[tuple[Path, Path]]:
    pairs: list[tuple[Path, Path]] = []
    seen: set[tuple[Path, Path]] = set()
    seen_images: set[Path] = set()
    for image_dir, label_dir in candidates:
        if not image_dir.exists() or not label_dir.exists():
            continue
        images = image_by_stem(image_dir)
        for label_path in sorted(label_dir.rglob("*.txt")):
            image_path = images.get(label_path.stem)
            if not image_path:
                continue
            image_key = image_path.resolve()
            if image_key in seen_images:
                continue
            key = (image_path.resolve(), label_path.resolve())
            if key in seen:
                continue
            seen.add(key)
            seen_images.add(image_key)
            pairs.append((image_path, label_path))
    return pairs


def remap_label(label_path: Path, id_map: dict[int, int]) -> list[str]:
    rows: list[str] = []
    for line in label_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.strip().split()
        if len(parts) != 5:
            continue
        try:
            source_id = int(float(parts[0]))
            coords = [float(value) for value in parts[1:5]]
        except ValueError:
            continue
        x_center, y_center, width, height = coords
        if width <= 0 or height <= 0:
            continue
        if width > 1 or height > 1 or x_center < 0 or y_center < 0 or x_center > 1 or y_center > 1:
            continue
        target_id = id_map.get(source_id)
        if target_id is None:
            continue
        rows.append(" ".join([str(target_id), *[f"{value:.6f}" for value in coords]]))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Remap an existing YOLO dataset to a project model class space.")
    parser.add_argument("--src-root", required=True)
    parser.add_argument("--out-root", required=True)
    parser.add_argument("--data-yaml")
    parser.add_argument("--class-map", required=True, help="source_name:target_id,...")
    parser.add_argument("--id-map", default="", help="source_id:target_id,...; useful for flat YOLO datasets without data.yaml")
    parser.add_argument("--source-prefix", default="", help="Prefix written into output filenames to preserve source traceability.")
    parser.add_argument("--clean", action="store_true")
    args = parser.parse_args()

    src_root = Path(args.src_root)
    out_root = Path(args.out_root)
    id_map = parse_id_map(args.id_map)
    data_yaml: Path | None = None
    source_names: dict[int, str] = {}
    if args.data_yaml or not id_map:
        data_yaml = find_dataset_yaml(src_root, args.data_yaml)
        source_names = read_names(data_yaml)
    else:
        source_names = {source_id: str(source_id) for source_id in id_map}
    name_map = parse_name_map(args.class_map)
    name_id_map = {source_id: name_map[normalize(name)] for source_id, name in source_names.items() if normalize(name) in name_map}
    id_map.update(name_id_map)

    if not id_map:
        if source_names:
            print("source_names=" + ",".join(f"{idx}:{name}" for idx, name in sorted(source_names.items())))
        raise SystemExit("No source classes matched --class-map")

    if args.clean and out_root.exists():
        shutil.rmtree(out_root)

    split_aliases = {
        "train": ["train"],
        "val": ["valid", "val"],
        "test": ["test"],
    }
    total_images = 0
    total_boxes = 0
    for target_split, source_splits in split_aliases.items():
        pairs = collect_pairs(split_candidates(src_root, source_splits))
        if target_split == "train" and not pairs:
            pairs = collect_pairs(flat_train_candidates(src_root))

        out_image_dir = out_root / "images" / target_split
        out_label_dir = out_root / "labels" / target_split
        out_image_dir.mkdir(parents=True, exist_ok=True)
        out_label_dir.mkdir(parents=True, exist_ok=True)
        written = 0
        boxes = 0
        prefix = normalize(args.source_prefix) + "_" if args.source_prefix else ""
        for index, (image_path, label_path) in enumerate(tqdm(pairs, desc=target_split)):
            rows = remap_label(label_path, id_map)
            if not rows:
                continue
            new_stem = f"{prefix}{target_split}_{image_path.stem}_{index:06d}"
            shutil.copy2(image_path, out_image_dir / f"{new_stem}{image_path.suffix.lower()}")
            (out_label_dir / f"{new_stem}.txt").write_text("\n".join(rows), encoding="utf-8")
            written += 1
            boxes += len(rows)
        total_images += written
        total_boxes += boxes
        print(f"{target_split}_images={written}")
        print(f"{target_split}_boxes={boxes}")

    print("matched_classes=" + ",".join(f"{source_names[src]}->{dst}" for src, dst in sorted(id_map.items())))
    print(f"total_images={total_images}")
    print(f"total_boxes={total_boxes}")


if __name__ == "__main__":
    main()
