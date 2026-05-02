from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from project_utils import MODEL_ORDER, TRAIN_RECIPES, count_split, ensure_project_dirs, load_yaml, markdown_table, project_root, write_report


ROUND3_ELIGIBILITY = {
    "m1_uav_rgb_general": "eligible: added engineering_vehicle/excavator/dump_truck/vendor_cart/boat coverage >= 200 boxes",
    "m2_thermal": "eligible: added thermal_boat coverage >= 200 boxes",
    "m3_smoke_fire": "not retrained: no Round3 missing-class target in develop_2.md",
    "m4_ppe": "not retrained: no Round3 missing-class target in develop_2.md",
    "m5_road_municipal": "eligible: added vehicle/traffic_marking/road_debris coverage >= 200 boxes",
    "m6_water_env": "eligible: added person/floating_debris/garbage_bag/construction_waste coverage >= 200 boxes",
    "m7_solar": "not trained: shadow remains below the 200-box Round3 training threshold and true soiling needs more bbox data",
}

PREFERRED_WEIGHT_DIRS = {
    "m1_uav_rgb_general": ["round3", ""],
    "m2_thermal": ["round3", "round2", "formal"],
    "m3_smoke_fire": ["formal"],
    "m4_ppe": ["formal"],
    "m5_road_municipal": ["round3", "round2", "formal"],
    "m6_water_env": ["round3", "round2", "formal"],
    "m7_solar": ["round2", "formal"],
}


def names_for(root: Path, model: str) -> dict[int, str]:
    names = load_yaml(root / "configs" / f"{model}.yaml").get("names", {})
    return {int(idx): str(name) for idx, name in names.items()}


def parse_label(path: Path) -> list[int]:
    ids: list[int] = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.split()
        if len(parts) < 5:
            continue
        try:
            ids.append(int(float(parts[0])))
        except ValueError:
            continue
    return ids


def class_counts(root: Path, model: str) -> dict[int, dict[str, int]]:
    rows: dict[int, dict[str, int]] = defaultdict(lambda: {"images": 0, "boxes": 0, "val_images": 0, "val_boxes": 0})
    image_sets: defaultdict[int, set[str]] = defaultdict(set)
    val_sets: defaultdict[int, set[str]] = defaultdict(set)
    for split in ["train", "val", "test"]:
        label_dir = root / "yolo" / model / "labels" / split
        if not label_dir.exists():
            continue
        for label in label_dir.rglob("*.txt"):
            ids = parse_label(label)
            for class_id in ids:
                rows[class_id]["boxes"] += 1
                image_sets[class_id].add(label.stem)
                if split == "val":
                    rows[class_id]["val_boxes"] += 1
                    val_sets[class_id].add(label.stem)
    for class_id, stems in image_sets.items():
        rows[class_id]["images"] = len(stems)
    for class_id, stems in val_sets.items():
        rows[class_id]["val_images"] = len(stems)
    return rows


def coverage_status(boxes: int, val_boxes: int) -> str:
    if boxes == 0:
        return "not_supported"
    if boxes < 100:
        return "very_weak"
    if boxes < 500 or val_boxes == 0:
        return "weak_supported"
    return "supported"


def selected_sources(root: Path) -> dict[str, list[str]]:
    sources: defaultdict[str, list[str]] = defaultdict(list)
    for path in sorted(root.glob("reports/round3_batch*_selected_datasets.md")):
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not line.startswith("| "):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) < 7 or cells[0] in {"model", "---"}:
                continue
            model, key, dataset, target_classes, images, boxes, _ = cells[:7]
            sources[model].append(f"{key}: {dataset} ({target_classes}, images={images}, boxes={boxes})")
    return sources


def best_training_metrics(root: Path, model: str) -> dict[str, str]:
    csv_path = root / "runs" / "train" / f"round3_{model}" / "results.csv"
    if not csv_path.exists():
        return {}
    best: dict[str, str] = {}
    best_score = -1.0
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            try:
                score = float(row.get("metrics/mAP50-95(B)", "") or -1)
            except ValueError:
                score = -1.0
            if score > best_score:
                best_score = score
                best = row
    if not best:
        return {}
    return {
        "epoch": best.get("epoch", ""),
        "precision": best.get("metrics/precision(B)", ""),
        "recall": best.get("metrics/recall(B)", ""),
        "mAP50": best.get("metrics/mAP50(B)", ""),
        "mAP50-95": best.get("metrics/mAP50-95(B)", ""),
        "source": "train_results_best_mAP50-95",
    }


def validation_metrics(root: Path) -> dict[str, dict[str, str]]:
    metrics: dict[str, dict[str, str]] = {}
    for path in sorted(root.glob("reports/round3_validation_summary*.md")):
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not line.startswith("| "):
                continue
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) < 8 or cells[0] in {"model", "---"}:
                continue
            model, _, status, precision, recall, map50, map95, _ = cells[:8]
            if status.startswith("ok"):
                metrics[model] = {
                    "precision": precision,
                    "recall": recall,
                    "mAP50": map50,
                    "mAP50-95": map95,
                    "source": path.name,
                }
    return metrics


def choose_artifacts(root: Path, model: str, training_state: str = "") -> tuple[str, str, str]:
    round3_base = root / "weights" / model / "round3"
    round3_best = round3_base / "best.pt"
    round3_onnx = round3_base / "best.onnx"
    if round3_best.exists():
        return str(round3_best), str(round3_onnx) if round3_onnx.exists() else "", "round3"
    if training_state == "trained" or training_state.startswith("in_progress_"):
        run_best = root / "runs" / "train" / f"round3_{model}" / "weights" / "best.pt"
        run_onnx = run_best.with_suffix(".onnx")
        if run_best.exists():
            artifact_set = "round3_run_unexported" if training_state == "trained" else "round3_run_in_progress"
            return str(run_best), str(run_onnx) if run_onnx.exists() else "", artifact_set
    for subdir in PREFERRED_WEIGHT_DIRS.get(model, ["round3", "formal", "round2", ""]):
        if subdir == "round3":
            continue
        base = root / "weights" / model
        if subdir:
            base = base / subdir
        best_pt = base / "best.pt"
        onnx = base / "best.onnx"
        if best_pt.exists():
            return str(best_pt), str(onnx) if onnx.exists() else "", subdir or "legacy"
    return "", "", ""


def round3_training_state(root: Path, model: str) -> str:
    run_dir = root / "runs" / "train" / f"round3_{model}"
    if not run_dir.exists():
        return "not_run"
    best = run_dir / "weights" / "best.pt"
    last = run_dir / "weights" / "last.pt"
    max_epoch = 0
    csv_path = run_dir / "results.csv"
    if csv_path.exists():
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                try:
                    max_epoch = max(max_epoch, int(float(row.get("epoch", "0") or 0)))
                except ValueError:
                    continue
    expected_epochs = int(TRAIN_RECIPES.get(model, {}).get("epochs", 0))
    if best.exists() and last.exists():
        if expected_epochs and max_epoch < expected_epochs:
            return f"in_progress_{max_epoch}/{expected_epochs}"
        return "trained"
    if run_dir.exists():
        return "incomplete"
    return "not_run"


def insufficient_classes(root: Path, model: str, threshold: int = 200) -> str:
    names = names_for(root, model)
    counts = class_counts(root, model)
    weak = []
    for class_id, name in sorted(names.items()):
        boxes = counts.get(class_id, {}).get("boxes", 0)
        if boxes < threshold:
            weak.append(f"{name}={boxes}")
    return ", ".join(weak)


def build_inventory(root: Path) -> str:
    sources = selected_sources(root)
    val_metrics = validation_metrics(root)
    rows = []
    for model in MODEL_ORDER:
        train = count_split(root, model, "train")
        val = count_split(root, model, "val")
        names = names_for(root, model)
        training_state = round3_training_state(root, model)
        best_pt, onnx, artifact_set = choose_artifacts(root, model, training_state)
        metrics = val_metrics.get(model) or best_training_metrics(root, model)
        rows.append(
            [
                model,
                training_state,
                artifact_set,
                train["images"],
                val["images"],
                train["boxes"] + val["boxes"],
                len(names),
                best_pt,
                onnx,
                metrics.get("mAP50", ""),
                metrics.get("mAP50-95", ""),
                metrics.get("source", ""),
                "; ".join(sources.get(model, [])) or "no Round3 dataset selected",
                insufficient_classes(root, model),
                ROUND3_ELIGIBILITY.get(model, ""),
            ]
        )
    return "\n".join(
        [
            "# Final Model Inventory v0.3",
            "",
            f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
            "",
            "Round3 inventory keeps v0.2 artifacts intact. `artifact_set=round3` means the model was exported from `runs/train/round3_<model>`.",
            "",
            markdown_table(
                [
                    "model",
                    "round3_status",
                    "artifact_set",
                    "train_images",
                    "val_images",
                    "train_val_boxes",
                    "class_count",
                    "best_pt",
                    "onnx",
                    "mAP50",
                    "mAP50-95",
                    "metric_source",
                    "round3_data_sources",
                    "classes_below_200_boxes",
                    "decision",
                ],
                rows,
            ),
        ]
    )


def build_class_coverage(root: Path) -> str:
    rows = []
    for model in MODEL_ORDER:
        names = names_for(root, model)
        counts = class_counts(root, model)
        for class_id, name in sorted(names.items()):
            row = counts.get(class_id, {"images": 0, "boxes": 0, "val_images": 0, "val_boxes": 0})
            rows.append(
                [
                    model,
                    class_id,
                    name,
                    row["images"],
                    row["boxes"],
                    row["val_images"],
                    row["val_boxes"],
                    coverage_status(row["boxes"], row["val_boxes"]),
                ]
            )
    return "\n".join(
        [
            "# v0.3 Class Coverage After Round3 Data Merge",
            "",
            f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
            "",
            markdown_table(["model", "class_id", "class", "images", "boxes", "val_images", "val_boxes", "coverage_status"], rows),
        ]
    )


def aggregate_need_user_action(root: Path) -> str:
    sections = [
        "# Round3 Need User Action",
        "",
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        "",
        "The following items could not be completed automatically. Secrets are intentionally not written here.",
        "",
    ]
    seen: Counter[str] = Counter()
    for path in sorted(root.glob("reports/round3_batch*_need_user_action.md")):
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
        if not text:
            continue
        sections.extend([f"## {path.name}", ""])
        for line in text.splitlines():
            redacted = line.replace("|", "|")
            if "KGAT_" in redacted or "ROBOFLOW_API_KEY" in redacted:
                continue
            if redacted in {"# Round3 Need User Action", ""}:
                continue
            if redacted.startswith("Generated:"):
                continue
            seen[redacted] += 1
            sections.append(redacted)
        sections.append("")
    if not seen:
        sections.append("No pending user action was found in batch reports.")
    return "\n".join(sections)


def build_completion_summary(root: Path) -> str:
    training_rows = []
    for model in MODEL_ORDER:
        metrics = validation_metrics(root).get(model) or best_training_metrics(root, model)
        training_rows.append(
            [
                model,
                round3_training_state(root, model),
                choose_artifacts(root, model, round3_training_state(root, model))[2],
                metrics.get("mAP50", ""),
                metrics.get("mAP50-95", ""),
                ROUND3_ELIGIBILITY.get(model, ""),
            ]
        )
    lines = [
        "# develop_2.md Completion Summary",
        "",
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        "",
        "## Completed Engineering Work",
        "",
        "- Frozen Round2 artifacts under `releases/v0.2_round2_20260428` with checksums.",
        "- Generated class-level v0.2 acceptance and v0.3 pre-Round3 coverage reports.",
        "- Added Round3 dataset pipeline for Roboflow/Kaggle probing, conversion, merge, activation, and reports.",
        "- Added M5/M6, M2/M7, and M1 Round3 data batches without overwriting v0.2 artifacts.",
        "- Kept M3/M4 out of Round3 retraining because `develop_2.md` did not identify missing classes for them.",
        "- Export/inventory docs are regenerated after each completed Round3 validation/export pass.",
        "",
        "## Current Training Status",
        "",
        markdown_table(["model", "round3_status", "artifact_set", "mAP50", "mAP50-95", "decision"], training_rows),
        "",
        "## Current Round3 Decisions",
        "",
        markdown_table(
            ["model", "decision"],
            [[model, ROUND3_ELIGIBILITY.get(model, "")] for model in MODEL_ORDER],
        ),
        "",
        "## Output Documents",
        "",
        "- `reports/final_model_inventory_v03.md`",
        "- `reports/v03_class_coverage_after_round3.md`",
        "- `reports/round3_need_user_action.md`",
        "- `reports/round3_training_summary*.md`",
        "- `reports/round3_validation_summary*.md`",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate final Round3 inventory and completion reports.")
    parser.parse_args()
    root = ensure_project_dirs(project_root())
    write_report(root, "final_model_inventory_v03.md", build_inventory(root))
    write_report(root, "v03_class_coverage_after_round3.md", build_class_coverage(root))
    write_report(root, "round3_need_user_action.md", aggregate_need_user_action(root))
    write_report(root, "develop_2_completion_summary.md", build_completion_summary(root))
    print(root / "reports" / "final_model_inventory_v03.md")
    print(root / "reports" / "v03_class_coverage_after_round3.md")
    print(root / "reports" / "round3_need_user_action.md")
    print(root / "reports" / "develop_2_completion_summary.md")


if __name__ == "__main__":
    main()
