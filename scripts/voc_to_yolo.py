from __future__ import annotations

import argparse
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

from tqdm import tqdm

from project_utils import IMAGE_SUFFIXES


def parse_class_map(value: str) -> dict[str, int]:
    result: dict[str, int] = {}
    for item in value.split(","):
        if not item.strip():
            continue
        key, class_id = item.split(":")
        result[key.strip().lower()] = int(class_id)
    return result


def convert_box(width: float, height: float, box: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    xmin, ymin, xmax, ymax = box
    x_center = ((xmin + xmax) / 2.0) / width
    y_center = ((ymin + ymax) / 2.0) / height
    box_width = (xmax - xmin) / width
    box_height = (ymax - ymin) / height
    return x_center, y_center, box_width, box_height


def find_image(image_dir: Path | None, stem: str) -> Path | None:
    if image_dir is None:
        return None
    for suffix in IMAGE_SUFFIXES:
        candidate = image_dir / f"{stem}{suffix}"
        if candidate.exists():
            return candidate
    matches = [p for p in image_dir.rglob(f"{stem}.*") if p.suffix.lower() in IMAGE_SUFFIXES]
    return matches[0] if matches else None


def convert_one(xml_path: Path, class_map: dict[str, int]) -> list[str]:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    size = root.find("size")
    if size is None:
        return []
    width = int(float(size.findtext("width", "0")))
    height = int(float(size.findtext("height", "0")))
    if width <= 0 or height <= 0:
        return []

    lines = []
    for obj in root.findall("object"):
        name = obj.findtext("name", "").strip().lower()
        if name not in class_map:
            continue
        difficult = obj.findtext("difficult", "0").strip()
        if difficult == "1":
            continue
        bnd = obj.find("bndbox")
        if bnd is None:
            continue
        xmin = max(0.0, float(bnd.findtext("xmin", "0")))
        ymin = max(0.0, float(bnd.findtext("ymin", "0")))
        xmax = min(float(width), float(bnd.findtext("xmax", "0")))
        ymax = min(float(height), float(bnd.findtext("ymax", "0")))
        if xmax <= xmin or ymax <= ymin:
            continue
        x, y, box_width, box_height = convert_box(width, height, (xmin, ymin, xmax, ymax))
        lines.append(f"{class_map[name]} {x:.6f} {y:.6f} {box_width:.6f} {box_height:.6f}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert Pascal VOC XML annotations to YOLO txt labels.")
    parser.add_argument("--xml-dir", required=True)
    parser.add_argument("--out-label-dir", required=True)
    parser.add_argument("--class-map", required=True, help="Comma separated mapping, e.g. person:0,head:1,helmet:2")
    parser.add_argument("--image-dir", help="Optional source image directory to copy from.")
    parser.add_argument("--out-image-dir", help="Optional output image directory.")
    args = parser.parse_args()

    xml_dir = Path(args.xml_dir)
    out_label_dir = Path(args.out_label_dir)
    out_label_dir.mkdir(parents=True, exist_ok=True)
    image_dir = Path(args.image_dir) if args.image_dir else None
    out_image_dir = Path(args.out_image_dir) if args.out_image_dir else None
    if out_image_dir:
        out_image_dir.mkdir(parents=True, exist_ok=True)
    class_map = parse_class_map(args.class_map)

    converted = 0
    copied = 0
    for xml_path in tqdm(list(xml_dir.rglob("*.xml"))):
        lines = convert_one(xml_path, class_map)
        if not lines:
            continue
        (out_label_dir / f"{xml_path.stem}.txt").write_text("\n".join(lines), encoding="utf-8")
        converted += 1
        if out_image_dir:
            image = find_image(image_dir, xml_path.stem)
            if image:
                shutil.copy2(image, out_image_dir / image.name)
                copied += 1
    print(f"converted_labels={converted} copied_images={copied}")


if __name__ == "__main__":
    main()

