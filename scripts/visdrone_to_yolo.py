from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from PIL import Image
from tqdm import tqdm

from project_utils import IMAGE_SUFFIXES


VISDRONE_TO_M1 = {
    1: 0,  # pedestrian -> person
    2: 0,  # people -> person
    4: 2,  # car
    5: 3,  # van -> truck-like
    6: 3,  # truck
    9: 4,  # bus
}


def convert_label(anno_path: Path, width: int, height: int) -> list[str]:
    lines: list[str] = []
    for row in anno_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = [part.strip() for part in row.split(",")]
        if len(parts) < 6:
            continue
        try:
            x, y, box_width, box_height = map(float, parts[:4])
            category = int(float(parts[5]))
        except ValueError:
            continue
        if category not in VISDRONE_TO_M1:
            continue
        x = max(0.0, x)
        y = max(0.0, y)
        box_width = min(float(width) - x, box_width)
        box_height = min(float(height) - y, box_height)
        if box_width <= 0 or box_height <= 0:
            continue
        x_center = (x + box_width / 2.0) / width
        y_center = (y + box_height / 2.0) / height
        lines.append(f"{VISDRONE_TO_M1[category]} {x_center:.6f} {y_center:.6f} {box_width / width:.6f} {box_height / height:.6f}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert VisDrone DET annotations to YOLO labels for M1.")
    parser.add_argument("--image-dir", required=True)
    parser.add_argument("--anno-dir", required=True)
    parser.add_argument("--out-label-dir", required=True)
    parser.add_argument("--out-image-dir", help="Optional image output directory.")
    args = parser.parse_args()

    image_dir = Path(args.image_dir)
    anno_dir = Path(args.anno_dir)
    out_label_dir = Path(args.out_label_dir)
    out_label_dir.mkdir(parents=True, exist_ok=True)
    out_image_dir = Path(args.out_image_dir) if args.out_image_dir else None
    if out_image_dir:
        out_image_dir.mkdir(parents=True, exist_ok=True)

    converted = 0
    copied = 0
    image_paths = [p for p in image_dir.rglob("*") if p.suffix.lower() in IMAGE_SUFFIXES]
    for image_path in tqdm(image_paths):
        anno_path = anno_dir / f"{image_path.stem}.txt"
        if not anno_path.exists():
            continue
        with Image.open(image_path) as image:
            width, height = image.size
        lines = convert_label(anno_path, width, height)
        if not lines:
            continue
        (out_label_dir / f"{image_path.stem}.txt").write_text("\n".join(lines), encoding="utf-8")
        converted += 1
        if out_image_dir:
            shutil.copy2(image_path, out_image_dir / image_path.name)
            copied += 1
    print(f"converted_labels={converted} copied_images={copied}")


if __name__ == "__main__":
    main()

