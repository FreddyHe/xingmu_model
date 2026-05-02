from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from project_utils import MODEL_ORDER, ensure_project_dirs, load_yaml, markdown_table, project_root, write_report


RUN_NAMES = {
    "m1_uav_rgb_general": "m1_uav_rgb_general",
    "m2_thermal": "round2_m2_thermal",
    "m3_smoke_fire": "formal_m3_smoke_fire",
    "m4_ppe": "formal_m4_ppe",
    "m5_road_municipal": "round2_m5_road_municipal",
    "m6_water_env": "round2_m6_water_env",
    "m7_solar": "round2_m7_solar",
}

LOW_RISK_NOTES = {
    "m1_uav_rgb_general": "M1 is retained from the previous visible-light UAV run; Round3 should focus on missing business classes.",
    "m2_thermal": "M2 Round2 is strong for thermal person/vehicle/fire but still lacks thermal boat.",
    "m3_smoke_fire": "M3 has complete configured class coverage and does not need Round3 unless field false positives require hard negatives.",
    "m4_ppe": "M4 head/helmet are the practical acceptance targets; person is present but not the main PPE business class.",
    "m5_road_municipal": "M5 still needs vehicle and much more traffic_marking before traffic-rule scenarios can be claimed.",
    "m6_water_env": "M6 still needs water-scene person and stronger debris subtype evidence.",
    "m7_solar": "M7 still needs more shadow and true soiling bbox data.",
}

CLASS_ROW = re.compile(r"^\s*([A-Za-z0-9_\-/]+)\s+\d+\s+(\d+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)")


def names_for(root: Path, model: str) -> dict[int, str]:
    data = load_yaml(root / "configs" / f"{model}.yaml")
    names = data.get("names", {})
    return {int(idx): str(name) for idx, name in names.items()}


def parse_label(label: Path) -> list[int]:
    class_ids = []
    for line in label.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.split()
        if len(parts) != 5:
            continue
        try:
            class_ids.append(int(float(parts[0])))
        except ValueError:
            continue
    return class_ids


def class_counts(root: Path, model: str) -> dict[str, dict[int, int]]:
    total_boxes: Counter[int] = Counter()
    total_images: defaultdict[int, set[str]] = defaultdict(set)
    val_boxes: Counter[int] = Counter()
    val_images: defaultdict[int, set[str]] = defaultdict(set)
    base = root / "yolo" / model / "labels"
    for split in ["train", "val", "test"]:
        label_dir = base / split
        if not label_dir.exists():
            continue
        for label in label_dir.rglob("*.txt"):
            class_ids = parse_label(label)
            for class_id in class_ids:
                total_boxes[class_id] += 1
                total_images[class_id].add(label.stem)
                if split == "val":
                    val_boxes[class_id] += 1
                    val_images[class_id].add(label.stem)
    return {
        "total_boxes": dict(total_boxes),
        "total_images": {class_id: len(stems) for class_id, stems in total_images.items()},
        "val_boxes": dict(val_boxes),
        "val_images": {class_id: len(stems) for class_id, stems in val_images.items()},
    }


def normalize(name: str) -> str:
    return name.strip().lower().replace("-", "_").replace("/", "_")


def parse_val_log(root: Path, model: str) -> dict[str, dict[str, str]]:
    run_name = RUN_NAMES[model]
    candidates = [
        root / "logs" / f"val_{run_name}.log",
        root / "logs" / f"val_formal_{model}.log",
        root / "logs" / f"val_{model}.log",
    ]
    path = next((candidate for candidate in candidates if candidate.exists()), None)
    if path is None:
        return {}
    metrics = {}
    text = path.read_text(encoding="utf-8", errors="ignore")
    for line in text.splitlines():
        match = CLASS_ROW.match(line)
        if not match:
            continue
        class_name, instances, precision, recall, map50, map95 = match.groups()
        if class_name == "all":
            continue
        metrics[normalize(class_name)] = {
            "val_instances": instances,
            "precision": precision,
            "recall": recall,
            "mAP50": map50,
            "mAP50-95": map95,
        }
    return metrics


def support_status(total_boxes: int, val_boxes: int) -> tuple[str, str, bool]:
    if total_boxes == 0:
        return "not-supported", "not-supported", True
    if total_boxes < 100:
        return "very_weak", "not-supported", True
    if total_boxes < 500:
        return "weak_supported", "cold-start only", True
    if val_boxes <= 0:
        return "weak_supported", "cold-start only", True
    return "supported", "demo-ready", False


def risk_text(model: str, class_name: str, total_boxes: int, val_boxes: int, metrics: dict[str, str]) -> str:
    if total_boxes == 0:
        return "0 boxes; do not claim support."
    if total_boxes < 100:
        return f"Only {total_boxes} boxes; too little for acceptance."
    if total_boxes < 500:
        return f"Only {total_boxes} boxes; usable only as weak cold start."
    if val_boxes <= 0:
        return "No validation boxes; cannot verify class behavior."
    if not metrics:
        return LOW_RISK_NOTES[model]
    try:
        map50 = float(metrics.get("mAP50", "nan"))
        recall = float(metrics.get("recall", "nan"))
    except ValueError:
        return LOW_RISK_NOTES[model]
    if map50 < 0.5 or recall < 0.5:
        return f"Data exists, but validation is weak: recall={metrics.get('recall', '')}, mAP50={metrics.get('mAP50', '')}."
    return LOW_RISK_NOTES[model]


def conclusion_from_coverage(coverage: str, metrics: dict[str, str]) -> tuple[str, bool]:
    if coverage == "not-supported":
        return "not-supported", True
    if coverage in {"very_weak", "weak_supported"}:
        return "cold-start only" if coverage == "weak_supported" else "not-supported", True
    if metrics:
        try:
            map50 = float(metrics.get("mAP50", "nan"))
            recall = float(metrics.get("recall", "nan"))
        except ValueError:
            return "cold-start only", True
        if map50 < 0.5 or recall < 0.5:
            return "cold-start only", True
    return "demo-ready", False


def build_rows(root: Path, models: list[str]) -> list[list[str | int | bool]]:
    rows = []
    for model in models:
        names = names_for(root, model)
        counts = class_counts(root, model)
        val_metrics = parse_val_log(root, model)
        for class_id, class_name in sorted(names.items()):
            total_boxes = counts["total_boxes"].get(class_id, 0)
            total_images = counts["total_images"].get(class_id, 0)
            val_boxes = counts["val_boxes"].get(class_id, 0)
            val_images = counts["val_images"].get(class_id, 0)
            metrics = val_metrics.get(normalize(class_name), {})
            status, _, _ = support_status(total_boxes, val_boxes)
            conclusion, needs_round3 = conclusion_from_coverage(status, metrics)
            rows.append(
                [
                    model,
                    class_id,
                    class_name,
                    total_images,
                    total_boxes,
                    val_images,
                    val_boxes,
                    status,
                    conclusion,
                    metrics.get("precision", ""),
                    metrics.get("recall", ""),
                    metrics.get("mAP50", ""),
                    metrics.get("mAP50-95", ""),
                    "yes" if needs_round3 else "no",
                    risk_text(model, class_name, total_boxes, val_boxes, metrics),
                ]
            )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate class-level acceptance and Round3 coverage reports.")
    parser.add_argument("--models", nargs="+", default=MODEL_ORDER)
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    rows = build_rows(root, args.models)
    headers = [
        "model",
        "class_id",
        "class",
        "images",
        "boxes",
        "val_images",
        "val_boxes",
        "coverage_status",
        "conclusion",
        "precision",
        "recall",
        "mAP50",
        "mAP50-95",
        "needs_round3",
        "risk",
    ]
    body = "\n".join(
        [
            "# v0.2 Class Acceptance Report",
            "",
            f"Generated: {now}",
            "",
            "Acceptance is class-level. A model-level mAP does not imply support for every configured business class.",
            "",
            "Rules:",
            "",
            "- `supported`: boxes >= 500 and validation boxes > 0.",
            "- `weak_supported`: 100 <= boxes < 500, or validation boxes are missing.",
            "- `very_weak`: 1 <= boxes < 100.",
            "- `not-supported`: boxes = 0.",
            "",
            markdown_table(headers, rows),
        ]
    )
    write_report(root, "v02_class_acceptance_report.md", body)
    write_report(root, "v03_class_coverage_before_round3.md", body.replace("# v0.2 Class Acceptance Report", "# v0.3 Class Coverage Before Round3", 1))
    print(root / "reports" / "v02_class_acceptance_report.md")
    print(root / "reports" / "v03_class_coverage_before_round3.md")


if __name__ == "__main__":
    main()
