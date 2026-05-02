from __future__ import annotations

import csv
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

from project_utils import MODEL_ORDER, count_split, ensure_project_dirs, load_yaml, markdown_table, project_root, write_report


ALL_ROW = re.compile(r"^\s*all\s+\d+\s+\d+\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)", re.MULTILINE)

RUN_PLAN = {
    "m1_uav_rgb_general": ("m1_uav_rgb_general", ""),
    "m2_thermal": ("round2_m2_thermal", "round2"),
    "m3_smoke_fire": ("formal_m3_smoke_fire", "formal"),
    "m4_ppe": ("formal_m4_ppe", "formal"),
    "m5_road_municipal": ("round2_m5_road_municipal", "round2"),
    "m6_water_env": ("round2_m6_water_env", "round2"),
    "m7_solar": ("round2_m7_solar", "round2"),
}

DATA_SOURCES = {
    "m1_uav_rgb_general": "VisDrone2019-DET train/val; COCO val2017 filtered to person/car/truck/bus/boat",
    "m2_thermal": "Round2 HIT-UAV, Kaggle FLIR YOLO, Roboflow FLIR, solar thermal hotspot supplement; fine-tuned from formal thermal_fire model",
    "m3_smoke_fire": "Roboflow D-Fire smoke/fire dataset",
    "m4_ppe": "Roboflow Hard Hat Workers head/helmet/person dataset",
    "m5_road_municipal": "Round2 road damage/manhole Kaggle, Roboflow manhole, civic issue, and road anomaly datasets",
    "m6_water_env": "Round2 oil-spill, water-hyacinth/aquatic-plant, boat, water-trash and baseline trash sources",
    "m7_solar": "Round2 solar panel detection, solar shadow/snow, thermal defects, hotspot and baseline defect datasets",
}

QUALITY_NOTES = {
    "m1_uav_rgb_general": "Previous retained model; no Round2 retraining was requested for M1, and several configured classes still have no direct class coverage.",
    "m2_thermal": "Thermal boat remains absent; person/vehicle coverage is strong but mixed across HIT-UAV and FLIR domains.",
    "m3_smoke_fire": "Demo-ready for smoke/fire; add field hard negatives if false positives appear in deployment scenes.",
    "m4_ppe": "Head/helmet are strong; person class is not an acceptance target in the frozen v0.1 diagnosis.",
    "m5_road_municipal": "Round2 is broader than v0.1, but vehicle is still absent and traffic_marking remains too small; validation peaked early, so watch overfit/source noise.",
    "m6_water_env": "Oil spill, aquatic plant and boat are now represented; person is absent and debris subtypes are still weak.",
    "m7_solar": "Whole-panel and defect coverage improved; shadow remains low and snow-to-soiling mapping is a known semantic compromise.",
}


def run_dir(root: Path, run_name: str) -> Path:
    return root / "runs" / "train" / run_name


def artifact_dir(root: Path, model: str, subdir: str) -> Path:
    base = root / "weights" / model
    return base / subdir if subdir else base


def read_best_metrics(results_csv: Path) -> dict[str, str]:
    if not results_csv.exists():
        return {}
    best: dict[str, str] = {}
    best_map = -1.0
    latest: dict[str, str] = {}
    with results_csv.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            cleaned = {key.strip(): (value or "").strip() for key, value in row.items()}
            latest = cleaned
            try:
                current_map = float(cleaned.get("metrics/mAP50-95(B)", "nan"))
            except ValueError:
                continue
            if current_map > best_map:
                best_map = current_map
                best = cleaned
    if not best:
        return {}
    return {
        "best_epoch": best.get("epoch", ""),
        "epochs_completed": latest.get("epoch", ""),
        "precision": best.get("metrics/precision(B)", ""),
        "recall": best.get("metrics/recall(B)", ""),
        "mAP50": best.get("metrics/mAP50(B)", ""),
        "mAP50-95": best.get("metrics/mAP50-95(B)", ""),
        "final_mAP50": latest.get("metrics/mAP50(B)", ""),
        "final_mAP50-95": latest.get("metrics/mAP50-95(B)", ""),
    }


def read_val_metrics(root: Path, run_name: str) -> dict[str, str]:
    log_path = root / "logs" / f"val_{run_name}.log"
    if not log_path.exists():
        return {}
    text = log_path.read_text(encoding="utf-8", errors="ignore")
    match = ALL_ROW.search(text)
    if not match:
        return {}
    precision, recall, map50, map95 = match.groups()
    return {"precision": precision, "recall": recall, "mAP50": map50, "mAP50-95": map95}


def format_float(value: str) -> str:
    if value == "":
        return ""
    try:
        return f"{float(value):.3f}"
    except ValueError:
        return value


def class_box_counts(root: Path, model: str) -> dict[int, int]:
    names = load_yaml(root / "configs" / f"{model}.yaml").get("names", {})
    counts = {int(class_id): 0 for class_id in names}
    label_root = root / "yolo" / model / "labels"
    if not label_root.exists():
        return counts
    for label in label_root.rglob("*.txt"):
        for line in label.read_text(encoding="utf-8", errors="ignore").splitlines():
            parts = line.split()
            if len(parts) != 5:
                continue
            try:
                class_id = int(float(parts[0]))
            except ValueError:
                continue
            if class_id in counts:
                counts[class_id] += 1
    return counts


def class_gap_text(root: Path, model: str) -> str:
    names = {int(k): str(v) for k, v in load_yaml(root / "configs" / f"{model}.yaml").get("names", {}).items()}
    counts = class_box_counts(root, model)
    zero = [names[class_id] for class_id, count in counts.items() if count == 0]
    low = [f"{names[class_id]}={count}" for class_id, count in counts.items() if 0 < count < 100]
    moderate = [f"{names[class_id]}={count}" for class_id, count in counts.items() if 100 <= count < 600]
    parts = []
    if zero:
        parts.append("zero: " + ", ".join(zero))
    if low:
        parts.append("very_low: " + ", ".join(low))
    if moderate:
        parts.append("low: " + ", ".join(moderate))
    return "; ".join(parts) if parts else "no class under 600 boxes"


def copy_if_exists(source: Path, target: Path) -> str:
    if not source.exists():
        return ""
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    return str(target)


def archive_artifacts(root: Path, model: str, run_name: str, subdir: str) -> dict[str, str]:
    current_run = run_dir(root, run_name)
    out_dir = artifact_dir(root, model, subdir)
    paths = {
        "best_pt": copy_if_exists(current_run / "weights" / "best.pt", out_dir / "best.pt"),
        "last_pt": copy_if_exists(current_run / "weights" / "last.pt", out_dir / "last.pt"),
        "onnx": str(out_dir / "best.onnx") if (out_dir / "best.onnx").exists() else "",
        "data_yaml": copy_if_exists(root / "configs" / f"{model}.yaml", out_dir / "data.yaml"),
        "args_yaml": copy_if_exists(current_run / "args.yaml", out_dir / "args.yaml"),
        "classes": "",
    }
    names = load_yaml(root / "configs" / f"{model}.yaml").get("names", {})
    if names:
        class_path = out_dir / "classes.txt"
        lines = [f"{class_id}: {name}" for class_id, name in sorted(names.items(), key=lambda item: int(item[0]))]
        class_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        paths["classes"] = str(class_path)
    return paths


def trained_status(artifacts: dict[str, str]) -> str:
    if artifacts["best_pt"] and artifacts["last_pt"] and artifacts["onnx"]:
        return "yes"
    if artifacts["best_pt"] and artifacts["last_pt"]:
        return "yes, export pending"
    if artifacts["best_pt"]:
        return "partial"
    return "no"


def main() -> None:
    root = ensure_project_dirs(project_root())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    inventory_rows = []
    completion_rows = []
    gap_rows = []

    for model in MODEL_ORDER:
        run_name, subdir = RUN_PLAN[model]
        current_run = run_dir(root, run_name)
        artifacts = archive_artifacts(root, model, run_name, subdir)
        train_counts = count_split(root, model, "train")
        val_counts = count_split(root, model, "val")
        class_count = len(load_yaml(root / "configs" / f"{model}.yaml").get("names", {}))
        train_metrics = read_best_metrics(current_run / "results.csv")
        val_metrics = read_val_metrics(root, run_name)
        metrics = val_metrics or train_metrics
        gaps = class_gap_text(root, model)
        status = trained_status(artifacts)
        risk = QUALITY_NOTES[model]
        if gaps != "no class under 600 boxes":
            risk = f"{risk} Class gaps: {gaps}."

        inventory_rows.append(
            [
                model,
                status,
                DATA_SOURCES[model],
                train_counts["images"],
                val_counts["images"],
                train_counts["labels"],
                train_counts["boxes"],
                class_count,
                artifacts["best_pt"],
                artifacts["last_pt"],
                artifacts["onnx"],
                format_float(metrics.get("mAP50", "")),
                format_float(metrics.get("mAP50-95", "")),
                risk,
            ]
        )
        completion_rows.append(
            [
                model,
                run_name,
                train_metrics.get("epochs_completed", ""),
                train_metrics.get("best_epoch", ""),
                format_float(train_metrics.get("mAP50", "")),
                format_float(train_metrics.get("mAP50-95", "")),
                artifacts["best_pt"] != "",
                artifacts["last_pt"] != "",
                artifacts["onnx"] != "",
            ]
        )
        gap_rows.append([model, gaps, QUALITY_NOTES[model]])

    write_report(
        root,
        "final_model_inventory.md",
        "\n".join(
            [
                "# Final Model Inventory",
                "",
                f"Generated: {now}",
                "",
                "This inventory preserves the frozen v0.1 baseline/retained artifacts and adds Round2 artifacts for M2/M5/M6/M7.",
                "PT and ONNX are the deployable exports in this environment; TensorRT engine export is not available unless TensorRT is installed later.",
                "",
                markdown_table(
                    [
                        "model",
                        "trained",
                        "data_sources",
                        "train_images",
                        "val_images",
                        "train_labels",
                        "train_boxes",
                        "class_count",
                        "best_pt",
                        "last_pt",
                        "onnx",
                        "mAP50",
                        "mAP50-95",
                        "failure_reason_or_pending_action",
                    ],
                    inventory_rows,
                ),
            ]
        ),
    )

    write_report(
        root,
        "develop_completion_summary.md",
        "\n".join(
            [
                "# Develop Completion Summary",
                "",
                f"Generated: {now}",
                "",
                "## Completed Work",
                "",
                "- Frozen v0.1 baseline release artifacts under `releases/v0.1_baseline_20260428`.",
                "- Wrote class-level v0.1 diagnosis in `reports/class_level_diagnosis.md`.",
                "- Downloaded, inspected, selected, remapped, split, and counted Round2 datasets for M2/M5/M6/M7.",
                "- Preserved 3-epoch smoke-test results separately from formal training.",
                "- Ran formal Round2 training with `batch=16` for M2/M5/M6/M7 without overwriting v0.1 formal artifacts.",
                "- Validated/exported deployable PT and ONNX artifacts where trained weights are present.",
                "",
                "## Training Outcome",
                "",
                markdown_table(
                    [
                        "model",
                        "run_name",
                        "epochs_completed",
                        "best_epoch",
                        "best_mAP50",
                        "best_mAP50-95",
                        "best.pt",
                        "last.pt",
                        "onnx",
                    ],
                    completion_rows,
                ),
                "",
                "## Remaining Data Gaps And Quality Notes",
                "",
                markdown_table(["model", "sample_gap", "quality_note"], gap_rows),
                "",
                "## Follow-up Inputs Needed",
                "",
                "- See `reports/need_user_action.md` and `reports/round2_need_user_action.md` for the remaining data support required from the user.",
                "- Highest priority remains thermal boat data for M2, road/UAV vehicle data for M5, water-scene person data for M6, and additional solar shadow/true soiling bbox data for M7.",
            ]
        ),
    )

    print(root / "reports" / "final_model_inventory.md")
    print(root / "reports" / "develop_completion_summary.md")


if __name__ == "__main__":
    main()
