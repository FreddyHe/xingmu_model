from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone

from project_utils import MODEL_ORDER, count_split, ensure_project_dirs, markdown_table, model_names, project_root, write_report


def parse_label_line(line: str) -> tuple[int, float] | None:
    parts = line.strip().split()
    if len(parts) < 5:
        return None
    try:
        class_id = int(float(parts[0]))
        width = float(parts[3])
        height = float(parts[4])
    except ValueError:
        return None
    if width <= 0 or height <= 0:
        return None
    return class_id, width * height


def collect_model_distribution(root, model: str) -> dict:
    names = model_names(root).get(model, {})
    class_boxes: Counter[int] = Counter()
    class_images: defaultdict[int, set[str]] = defaultdict(set)
    area_sum: Counter[int] = Counter()
    small_boxes: Counter[int] = Counter()
    empty_labels = 0
    malformed_rows = 0

    for split in ["train", "val", "test"]:
        label_dir = root / "yolo" / model / "labels" / split
        if not label_dir.exists():
            continue
        for label in label_dir.rglob("*.txt"):
            rows = [row for row in label.read_text(encoding="utf-8", errors="ignore").splitlines() if row.strip()]
            if not rows:
                empty_labels += 1
                continue
            seen_in_image = set()
            for row in rows:
                parsed = parse_label_line(row)
                if parsed is None:
                    malformed_rows += 1
                    continue
                class_id, area = parsed
                class_boxes[class_id] += 1
                area_sum[class_id] += area
                if area < 0.01:
                    small_boxes[class_id] += 1
                seen_in_image.add(class_id)
            for class_id in seen_in_image:
                class_images[class_id].add(label.stem)

    rows = []
    for class_id, name in sorted(names.items()):
        boxes = class_boxes[class_id]
        images = len(class_images[class_id])
        avg_area = (area_sum[class_id] / boxes) if boxes else 0.0
        small_ratio = (small_boxes[class_id] / boxes) if boxes else 0.0
        status = "low_data_class" if boxes and boxes < 200 else ("missing" if boxes == 0 else "ok")
        rows.append([class_id, name, boxes, images, f"{avg_area:.4f}", f"{small_ratio:.2%}", status])
    return {
        "rows": rows,
        "empty_labels": empty_labels,
        "malformed_rows": malformed_rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate YOLO dataset statistics and class distribution reports.")
    parser.add_argument("--models", nargs="+", default=MODEL_ORDER)
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    split_rows = []
    distribution_sections = []
    for model in args.models:
        for split in ["train", "val", "test"]:
            counts = count_split(root, model, split)
            split_rows.append([model, split, counts["images"], counts["labels"], counts["non_empty_labels"], counts["boxes"]])

        dist = collect_model_distribution(root, model)
        distribution_sections.extend(
            [
                f"## {model}",
                "",
                markdown_table(
                    ["class_id", "class_name", "bbox_count", "image_count", "avg_bbox_area", "small_target_ratio", "status"],
                    dist["rows"],
                ),
                "",
                f"- Empty labels: `{dist['empty_labels']}`",
                f"- Malformed label rows: `{dist['malformed_rows']}`",
                "",
            ]
        )

    dataset_stats_text = "\n".join(
        [
            "# Dataset Statistics",
            "",
            f"Generated: {now}",
            "",
            markdown_table(["model", "split", "images", "labels", "non_empty_labels", "boxes"], split_rows),
        ]
    )
    write_report(
        root,
        "dataset_statistics.md",
        dataset_stats_text,
    )
    write_report(root, "dataset_stats.md", dataset_stats_text)
    write_report(
        root,
        "class_distribution.md",
        "\n".join(["# Class Distribution", "", f"Generated: {now}", "", *distribution_sections]),
    )
    print(root / "reports" / "dataset_statistics.md")
    print(root / "reports" / "dataset_stats.md")
    print(root / "reports" / "class_distribution.md")


if __name__ == "__main__":
    main()
