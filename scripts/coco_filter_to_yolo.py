from __future__ import annotations

import argparse
import json
import shutil
from collections import defaultdict
from pathlib import Path

from tqdm import tqdm


def parse_category_map(value: str) -> dict[str, int]:
    result = {}
    for item in value.split(","):
        if not item.strip():
            continue
        key, class_id = item.split(":")
        result[key.strip().lower()] = int(class_id)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Filter COCO annotations by category and convert to YOLO.")
    parser.add_argument("--coco-json", required=True)
    parser.add_argument("--image-dir", required=True)
    parser.add_argument("--out-image-dir", required=True)
    parser.add_argument("--out-label-dir", required=True)
    parser.add_argument("--category-map", default="", help="Example: person:0,car:2,truck:3,bus:4,boat:5")
    parser.add_argument("--category-map-file", help="JSON object mapping COCO category names to target class ids.")
    parser.add_argument("--max-images", type=int, default=0)
    args = parser.parse_args()

    if args.category_map_file:
        raw_map = json.loads(Path(args.category_map_file).read_text(encoding="utf-8"))
        category_map = {str(key).strip().lower(): int(value) for key, value in raw_map.items()}
    elif args.category_map:
        category_map = parse_category_map(args.category_map)
    else:
        raise SystemExit("Provide --category-map or --category-map-file")
    data = json.loads(Path(args.coco_json).read_text(encoding="utf-8"))
    cat_id_to_name = {category["id"]: category["name"].lower() for category in data["categories"]}
    wanted_cat_ids = {cat_id for cat_id, name in cat_id_to_name.items() if name in category_map}

    anns_by_img: dict[int, list[dict]] = defaultdict(list)
    for ann in data["annotations"]:
        if ann.get("iscrowd", 0):
            continue
        if ann.get("category_id") in wanted_cat_ids:
            anns_by_img[ann["image_id"]].append(ann)

    images_by_id = {image["id"]: image for image in data["images"]}
    selected_ids = list(anns_by_img)
    if args.max_images and len(selected_ids) > args.max_images:
        selected_ids = selected_ids[: args.max_images]

    image_dir = Path(args.image_dir)
    out_image_dir = Path(args.out_image_dir)
    out_label_dir = Path(args.out_label_dir)
    out_image_dir.mkdir(parents=True, exist_ok=True)
    out_label_dir.mkdir(parents=True, exist_ok=True)

    converted = 0
    for image_id in tqdm(selected_ids):
        image = images_by_id.get(image_id)
        if not image:
            continue
        source_image = image_dir / image["file_name"]
        if not source_image.exists():
            continue
        width, height = float(image["width"]), float(image["height"])
        lines = []
        for ann in anns_by_img[image_id]:
            name = cat_id_to_name[ann["category_id"]]
            x, y, box_width, box_height = map(float, ann["bbox"])
            if box_width <= 0 or box_height <= 0:
                continue
            x = max(0.0, x)
            y = max(0.0, y)
            box_width = min(width - x, box_width)
            box_height = min(height - y, box_height)
            x_center = (x + box_width / 2.0) / width
            y_center = (y + box_height / 2.0) / height
            lines.append(f"{category_map[name]} {x_center:.6f} {y_center:.6f} {box_width / width:.6f} {box_height / height:.6f}")
        if not lines:
            continue
        shutil.copy2(source_image, out_image_dir / source_image.name)
        (out_label_dir / f"{source_image.stem}.txt").write_text("\n".join(lines), encoding="utf-8")
        converted += 1
    print(f"converted_images={converted}")


if __name__ == "__main__":
    main()
