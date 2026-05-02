from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from PIL import Image
from tqdm import tqdm

from project_utils import IMAGE_SUFFIXES


DOTA_TO_M1 = {
    "small-vehicle": 1,
    "large-vehicle": 1,
    "ship": 5,
}


def find_image(image_dir: Path, stem: str) -> Path | None:
    for suffix in IMAGE_SUFFIXES:
        candidate = image_dir / f"{stem}{suffix}"
        if candidate.exists():
            return candidate
    matches = [p for p in image_dir.rglob(f"{stem}.*") if p.suffix.lower() in IMAGE_SUFFIXES]
    return matches[0] if matches else None


def convert_one(label_path: Path, image_path: Path) -> list[str]:
    with Image.open(image_path) as image:
        width, height = image.size
    lines = []
    for row in label_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = row.strip().split()
        if len(parts) < 9:
            continue
        try:
            coords = list(map(float, parts[:8]))
        except ValueError:
            continue
        name = parts[8].lower()
        if name not in DOTA_TO_M1:
            continue
        xs = coords[0::2]
        ys = coords[1::2]
        xmin, xmax = max(0.0, min(xs)), min(float(width), max(xs))
        ymin, ymax = max(0.0, min(ys)), min(float(height), max(ys))
        if xmax <= xmin or ymax <= ymin:
            continue
        x_center = ((xmin + xmax) / 2.0) / width
        y_center = ((ymin + ymax) / 2.0) / height
        box_width = (xmax - xmin) / width
        box_height = (ymax - ymin) / height
        lines.append(f"{DOTA_TO_M1[name]} {x_center:.6f} {y_center:.6f} {box_width:.6f} {box_height:.6f}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert DOTA OBB labels to horizontal YOLO boxes for M1.")
    parser.add_argument("--image-dir", required=True)
    parser.add_argument("--label-dir", required=True)
    parser.add_argument("--out-label-dir", required=True)
    parser.add_argument("--out-image-dir", help="Optional image output directory.")
    args = parser.parse_args()

    image_dir = Path(args.image_dir)
    label_dir = Path(args.label_dir)
    out_label_dir = Path(args.out_label_dir)
    out_label_dir.mkdir(parents=True, exist_ok=True)
    out_image_dir = Path(args.out_image_dir) if args.out_image_dir else None
    if out_image_dir:
        out_image_dir.mkdir(parents=True, exist_ok=True)

    converted = 0
    copied = 0
    for label_path in tqdm(list(label_dir.rglob("*.txt"))):
        image_path = find_image(image_dir, label_path.stem)
        if image_path is None:
            continue
        lines = convert_one(label_path, image_path)
        if not lines:
            continue
        (out_label_dir / f"{label_path.stem}.txt").write_text("\n".join(lines), encoding="utf-8")
        converted += 1
        if out_image_dir:
            shutil.copy2(image_path, out_image_dir / image_path.name)
            copied += 1
    print(f"converted_labels={converted} copied_images={copied}")


if __name__ == "__main__":
    main()

