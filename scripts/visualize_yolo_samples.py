from __future__ import annotations

import argparse
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from project_utils import IMAGE_SUFFIXES, MODEL_ORDER, ensure_project_dirs, model_names, project_root


def find_label(image_path: Path, dataset_dir: Path, split: str) -> Path:
    return dataset_dir / "labels" / split / f"{image_path.stem}.txt"


def draw_image(image_path: Path, label_path: Path, names: dict[int, str], out_path: Path) -> bool:
    rows = [row for row in label_path.read_text(encoding="utf-8", errors="ignore").splitlines() if row.strip()]
    if not rows:
        return False
    with Image.open(image_path) as image:
        image = image.convert("RGB")
        width, height = image.size
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default()
        for row in rows:
            parts = row.split()
            if len(parts) < 5:
                continue
            try:
                class_id = int(float(parts[0]))
                x_center, y_center, box_width, box_height = map(float, parts[1:5])
            except ValueError:
                continue
            xmin = (x_center - box_width / 2.0) * width
            ymin = (y_center - box_height / 2.0) * height
            xmax = (x_center + box_width / 2.0) * width
            ymax = (y_center + box_height / 2.0) * height
            label = names.get(class_id, str(class_id))
            draw.rectangle((xmin, ymin, xmax, ymax), outline=(255, 32, 32), width=max(2, width // 400))
            text_box = draw.textbbox((xmin, ymin), label, font=font)
            draw.rectangle(text_box, fill=(255, 32, 32))
            draw.text((xmin, ymin), label, fill=(255, 255, 255), font=font)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        image.save(out_path, quality=90)
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Render random YOLO label samples for visual quality control.")
    parser.add_argument("--models", nargs="+", default=MODEL_ORDER)
    parser.add_argument("--split", default="train", choices=["train", "val", "test"])
    parser.add_argument("--samples", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    names_by_model = model_names(root)
    random.seed(args.seed)

    for model in args.models:
        dataset_dir = root / "yolo" / model
        image_dir = dataset_dir / "images" / args.split
        images = [p for p in image_dir.rglob("*") if p.suffix.lower() in IMAGE_SUFFIXES]
        random.shuffle(images)
        rendered = 0
        for image_path in images:
            label_path = find_label(image_path, dataset_dir, args.split)
            if not label_path.exists():
                continue
            out_path = root / "reports" / "visual_check" / model / f"{image_path.stem}.jpg"
            if draw_image(image_path, label_path, names_by_model.get(model, {}), out_path):
                rendered += 1
            if rendered >= args.samples:
                break
        print(f"{model}: rendered={rendered}")


if __name__ == "__main__":
    main()

