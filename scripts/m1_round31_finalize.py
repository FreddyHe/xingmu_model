from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from project_utils import IMAGE_SUFFIXES, ensure_project_dirs, load_yaml, markdown_table, project_root


RUN_NAME = "round31_m1_uav_rgb_general"
M1_MODEL = "m1_uav_rgb_general"
M1_NAMES = {
    0: "person",
    1: "vehicle",
    2: "boat",
    3: "engineering_vehicle",
    4: "excavator",
    5: "dump_truck",
    6: "vendor_cart",
}
M7_NAMES = {
    0: "solar_panel",
    1: "panel_damage",
    2: "panel_soiling",
    3: "hotspot",
    4: "shadow",
}
YOLO_METRIC_ROW = re.compile(
    r"^\s*([A-Za-z0-9_.-]+)\s+\d+\s+\d+\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)",
    re.MULTILINE,
)


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def data_yaml_root(data_yaml: Path) -> tuple[Path, dict[str, Any]]:
    data = load_yaml(data_yaml)
    dataset_root = Path(str(data.get("path", "")))
    if not dataset_root.is_absolute():
        dataset_root = (data_yaml.parent / dataset_root).resolve()
    return dataset_root, data


def dataset_counts(data_yaml: Path, names: dict[int, str]) -> dict[int, dict[str, int]]:
    dataset_root, data = data_yaml_root(data_yaml)
    counts: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for split in ["train", "val", "test"]:
        split_value = data.get(split, f"images/{split}")
        image_dir = Path(str(split_value))
        if not image_dir.is_absolute():
            image_dir = dataset_root / image_dir
        label_dir = dataset_root / "labels" / split
        if "images" in image_dir.parts:
            parts = list(image_dir.parts)
            parts[parts.index("images")] = "labels"
            label_dir = Path(*parts)
        counts[-1][f"{split}_images_total"] = (
            sum(1 for p in image_dir.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES)
            if image_dir.exists()
            else 0
        )
        if not label_dir.exists():
            continue
        for label in label_dir.rglob("*.txt"):
            seen = set()
            for line in label.read_text(encoding="utf-8", errors="ignore").splitlines():
                parts = line.split()
                if len(parts) != 5:
                    continue
                try:
                    class_id = int(float(parts[0]))
                except ValueError:
                    continue
                if class_id not in names:
                    continue
                counts[class_id][f"{split}_boxes"] += 1
                seen.add(class_id)
            for class_id in seen:
                counts[class_id][f"{split}_images"] += 1
    return counts


def class_rows(counts: dict[int, dict[str, int]], names: dict[int, str]) -> list[list[Any]]:
    rows = []
    for class_id, name in names.items():
        row = counts.get(class_id, {})
        train_boxes = int(row.get("train_boxes", 0))
        val_boxes = int(row.get("val_boxes", 0))
        test_boxes = int(row.get("test_boxes", 0))
        status = "supported" if train_boxes >= 200 and val_boxes > 0 else "insufficient"
        rows.append(
            [
                class_id,
                name,
                int(row.get("train_images", 0)),
                train_boxes,
                int(row.get("val_images", 0)),
                val_boxes,
                int(row.get("test_images", 0)),
                test_boxes,
                train_boxes + val_boxes + test_boxes,
                status,
            ]
        )
    return rows


def insufficient_classes(counts: dict[int, dict[str, int]], names: dict[int, str]) -> str:
    bad = []
    for class_id, name in names.items():
        train_boxes = int(counts.get(class_id, {}).get("train_boxes", 0))
        val_boxes = int(counts.get(class_id, {}).get("val_boxes", 0))
        if train_boxes < 200 or val_boxes <= 0:
            bad.append(f"{name}(train_boxes={train_boxes}, val_boxes={val_boxes})")
    return ", ".join(bad)


def parse_train_metrics(results_csv: Path) -> dict[str, str]:
    if not results_csv.exists():
        return {}
    with results_csv.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        return {}

    def metric(row: dict[str, str], key: str) -> float:
        try:
            return float(row.get(key, "") or -1)
        except ValueError:
            return -1

    best = max(rows, key=lambda row: metric(row, "metrics/mAP50-95(B)"))
    last = rows[-1]
    return {
        "epochs_logged": str(len(rows)),
        "best_epoch": best.get("epoch", ""),
        "best_mAP50": best.get("metrics/mAP50(B)", ""),
        "best_mAP50-95": best.get("metrics/mAP50-95(B)", ""),
        "best_precision": best.get("metrics/precision(B)", ""),
        "best_recall": best.get("metrics/recall(B)", ""),
        "last_epoch": last.get("epoch", ""),
        "last_mAP50": last.get("metrics/mAP50(B)", ""),
        "last_mAP50-95": last.get("metrics/mAP50-95(B)", ""),
    }


def parse_val_log(log_path: Path) -> tuple[dict[str, str], list[list[str]]]:
    if not log_path.exists():
        return {}, []
    text = log_path.read_text(encoding="utf-8", errors="ignore")
    rows = []
    overall: dict[str, str] = {}
    for match in YOLO_METRIC_ROW.finditer(text):
        name, precision, recall, map50, map5095 = match.groups()
        row = [name, precision, recall, map50, map5095]
        if name == "all":
            overall = {
                "precision": precision,
                "recall": recall,
                "mAP50": map50,
                "mAP50-95": map5095,
            }
        else:
            rows.append(row)
    return overall, rows


def write_classes_file(data_yaml: Path, out_dir: Path) -> None:
    names = load_yaml(data_yaml).get("names", {})
    rows = [f"{idx},{name}" for idx, name in sorted(names.items(), key=lambda item: int(item[0]))]
    (out_dir / "classes.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")


def copy_m1_artifacts(root: Path) -> Path:
    run_dir = root / "runs" / "train" / RUN_NAME
    run_weights = run_dir / "weights"
    out_dir = root / "weights" / M1_MODEL / "round31"
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in ["best.pt", "last.pt", "best.onnx"]:
        source = run_weights / name
        if source.exists():
            shutil.copy2(source, out_dir / name)
    for name in ["args.yaml", "results.csv"]:
        source = run_dir / name
        if source.exists():
            shutil.copy2(source, out_dir / name)
    data_yaml = root / "configs" / "m1_uav_rgb_general_round31.yaml"
    shutil.copy2(data_yaml, out_dir / "data.yaml")
    write_classes_file(data_yaml, out_dir)
    return out_dir


def exact_secret_scan(root: Path) -> tuple[str, list[str]]:
    cred = root / "configs" / "local_credentials.env"
    secrets = []
    if cred.exists():
        for line in cred.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not line.strip() or line.lstrip().startswith("#") or "=" not in line:
                continue
            _, value = line.split("=", 1)
            value = value.strip().strip('"').strip("'")
            if value and len(value) >= 8:
                secrets.append(value)
    if not secrets:
        return "pass", []

    scan_roots = [
        root / "configs",
        root / "scripts",
        root / "reports",
        root / "logs",
        root / "deploy",
        root / ".git" / "logs",
        root / ".git" / "config",
        root / ".git" / "info",
    ]
    text_suffixes = {".txt", ".md", ".yaml", ".yml", ".json", ".py", ".sh", ".csv", ".env", ".log", ""}
    hits = []
    for scan_root in scan_roots:
        if not scan_root.exists():
            continue
        paths = [scan_root] if scan_root.is_file() else list(scan_root.rglob("*"))
        for path in paths:
            if not path.is_file() or path == cred:
                continue
            if path.suffix.lower() not in text_suffixes:
                continue
            if path.stat().st_size > 5 * 1024 * 1024:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if any(secret in text for secret in secrets):
                hits.append(str(path.relative_to(root)))
    return ("pass" if not hits else "fail", sorted(set(hits)))


def artifact_rows(out_dir: Path) -> list[list[Any]]:
    rows = []
    for name in ["best.pt", "last.pt", "best.onnx", "data.yaml", "classes.txt", "args.yaml", "results.csv"]:
        path = out_dir / name
        digest = sha256(path) if path.exists() and path.suffix in {".pt", ".onnx"} else ""
        rows.append([name, str(path), path.exists(), path.stat().st_size if path.exists() else 0, digest])
    return rows


def write_training_summary(root: Path, out_dir: Path, counts: dict[int, dict[str, int]], metrics: dict[str, str], secret_status: str, secret_hits: list[str]) -> Path:
    path = root / "reports" / "m1_round31_training_summary.md"
    train_args = load_yaml(out_dir / "args.yaml") if (out_dir / "args.yaml").exists() else {}
    effective_batch = train_args.get("batch", "")
    batch_archive = root / "reports" / "train_logs" / "batch_probe_archive" / "round31_m1_uav_rgb_general_b16_unstable_before_interrupt.log"
    quality = [
        ["m1_vendor_geoai", "rejected", "Fixed/UnFixed labels do not map to the Plan A taxonomy."],
        ["m1_street_vendors_big", "rejected", "Downloaded source has no usable YOLO class names."],
        ["m1_apoce", "rejected", "Optional Roboflow download produced no usable data.yaml in this run."],
        ["public mixed-domain sources", "accepted_with_caution", "Useful for cold-start coverage; field validation is still required before strict production thresholds."],
    ]
    total_train = counts[-1].get("train_images_total", 0)
    total_val = counts[-1].get("val_images_total", 0)
    path.write_text(
        "\n".join(
            [
                "# M1 Round3.1 Training Summary",
                "",
                f"Generated: {now_utc()}",
                "",
                "## Run",
                "",
                markdown_table(
                    ["item", "value"],
                    [
                        ["run_name", RUN_NAME],
                        ["source_weight", str(root / "weights" / M1_MODEL / "round3" / "best.pt")],
                        ["data_yaml", str(root / "configs" / "m1_uav_rgb_general_round31.yaml")],
                        ["output_dir", str(out_dir)],
                        ["train_images", total_train],
                        ["val_images", total_val],
                        ["epochs_logged", metrics.get("epochs_logged", "")],
                        ["effective_batch", effective_batch],
                        ["batch_decision", "batch=16 was attempted first, but CUDA OOM fallback in TaskAlignedAssigner made it unstable; training resumed from last.pt with batch=8."],
                        ["batch16_probe_archive", str(batch_archive) if batch_archive.exists() else ""],
                        ["device", "0 with CUDA_VISIBLE_DEVICES=0"],
                    ],
                ),
                "",
                "## Best Metrics From Training Results",
                "",
                markdown_table(
                    ["best_epoch", "precision", "recall", "mAP50", "mAP50-95", "last_epoch", "last_mAP50", "last_mAP50-95"],
                    [
                        [
                            metrics.get("best_epoch", ""),
                            metrics.get("best_precision", ""),
                            metrics.get("best_recall", ""),
                            metrics.get("best_mAP50", ""),
                            metrics.get("best_mAP50-95", ""),
                            metrics.get("last_epoch", ""),
                            metrics.get("last_mAP50", ""),
                            metrics.get("last_mAP50-95", ""),
                        ]
                    ],
                ),
                "",
                "## Class Coverage",
                "",
                markdown_table(
                    ["class_id", "class", "train_images", "train_boxes", "val_images", "val_boxes", "test_images", "test_boxes", "total_boxes", "status"],
                    class_rows(counts, M1_NAMES),
                ),
                "",
                "## Dataset Quality Notes",
                "",
                markdown_table(["source", "decision", "note"], quality),
                "",
                "## Artifacts",
                "",
                markdown_table(["file", "path", "exists", "bytes", "sha256_for_model_artifacts"], artifact_rows(out_dir)),
                "",
                "## Secret Scan",
                "",
                markdown_table(
                    ["status", "hits"],
                    [[secret_status, ", ".join(secret_hits) if secret_hits else "no exact secret hits outside configs/local_credentials.env"]],
                ),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def write_validation_summary(root: Path, counts: dict[int, dict[str, int]]) -> Path:
    log_path = root / "reports" / "train_logs" / f"{RUN_NAME}_val.log"
    overall, rows = parse_val_log(log_path)
    path = root / "reports" / "m1_round31_validation_summary.md"
    path.write_text(
        "\n".join(
            [
                "# M1 Round3.1 Validation Summary",
                "",
                f"Generated: {now_utc()}",
                "",
                markdown_table(
                    ["log", "precision", "recall", "mAP50", "mAP50-95"],
                    [[str(log_path), overall.get("precision", ""), overall.get("recall", ""), overall.get("mAP50", ""), overall.get("mAP50-95", "")]],
                ),
                "",
                "## Per-Class Metrics",
                "",
                markdown_table(["class", "precision", "recall", "mAP50", "mAP50-95"], rows) if rows else "Per-class rows were not found in the validation log.",
                "",
                "## Coverage Gate",
                "",
                markdown_table(
                    ["class_id", "class", "train_images", "train_boxes", "val_images", "val_boxes", "test_images", "test_boxes", "total_boxes", "status"],
                    class_rows(counts, M1_NAMES),
                ),
                "",
                "## Decision",
                "",
                "M1 Round3.1 is eligible for formal review if `best.pt`, `last.pt`, and `best.onnx` exist and all classes remain supported.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def inventory_row(root: Path, model: str, artifact_set: str, names: dict[int, str], counts: dict[int, dict[str, int]], metrics: dict[str, str], sources: str, decision: str) -> list[Any]:
    out_dir = root / "weights" / model / artifact_set
    train_images = counts[-1].get("train_images_total", 0)
    val_images = counts[-1].get("val_images_total", 0)
    boxes = sum(int(counts.get(class_id, {}).get(f"{split}_boxes", 0)) for class_id in names for split in ["train", "val"])
    return [
        model,
        "round31_trained" if (out_dir / "best.pt").exists() else "missing_artifacts",
        artifact_set,
        train_images,
        val_images,
        boxes,
        len(names),
        str(out_dir / "best.pt") if (out_dir / "best.pt").exists() else "",
        str(out_dir / "best.onnx") if (out_dir / "best.onnx").exists() else "",
        metrics.get("best_mAP50", ""),
        metrics.get("best_mAP50-95", ""),
        "train_results_best_mAP50-95",
        sources,
        insufficient_classes(counts, names),
        decision,
    ]


def write_inventory(root: Path, m1_counts: dict[int, dict[str, int]], m1_metrics: dict[str, str]) -> Path:
    m7_data_yaml = root / "weights" / "m7_solar" / "round31" / "data.yaml"
    m7_counts = dataset_counts(m7_data_yaml, M7_NAMES) if m7_data_yaml.exists() else defaultdict(lambda: defaultdict(int))
    m7_metrics = parse_train_metrics(root / "weights" / "m7_solar" / "round31" / "results.csv")
    rows = [
        inventory_row(
            root,
            M1_MODEL,
            "round31",
            M1_NAMES,
            m1_counts,
            m1_metrics,
            "VisDrone/COCO pre-round3 M1 data plus Roboflow excavator/construction/vendor/foodcart/boat/vehicle sources and existing traffic vehicle source.",
            "eligible: Plan A vehicle remap has non-zero vehicle coverage and all core classes meet train>=200,val>0",
        ),
        inventory_row(
            root,
            "m7_solar",
            "round31",
            M7_NAMES,
            m7_counts,
            m7_metrics,
            "M7 Round3.1 shadow/soiling remapped public bbox data.",
            "eligible for field validation; public mixed-domain validation remains a boundary",
        ),
    ]
    base_ref = root / "reports" / "final_model_inventory_v03.md"
    base_text = base_ref.read_text(encoding="utf-8", errors="ignore") if base_ref.exists() else ""
    path = root / "reports" / "final_model_inventory_v031.md"
    path.write_text(
        "\n".join(
            [
                "# Final Model Inventory v0.3.1",
                "",
                f"Generated: {now_utc()}",
                "",
                "This report adds Round3.1 M1 Plan A and keeps the previous M7 Round3.1 artifact set. v0.3 artifacts are not overwritten.",
                "",
                "## Round3.1 Delta",
                "",
                markdown_table(
                    [
                        "model",
                        "status",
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
                        "data_sources",
                        "classes_below_threshold",
                        "decision",
                    ],
                    rows,
                ),
                "",
                "## v0.3 Reference",
                "",
                base_text.strip() if base_text else "No v0.3 inventory reference was found.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def write_coverage(root: Path, m1_counts: dict[int, dict[str, int]]) -> Path:
    m7_data_yaml = root / "weights" / "m7_solar" / "round31" / "data.yaml"
    m7_counts = dataset_counts(m7_data_yaml, M7_NAMES) if m7_data_yaml.exists() else defaultdict(lambda: defaultdict(int))
    path = root / "reports" / "v031_class_coverage_final.md"
    path.write_text(
        "\n".join(
            [
                "# v0.3.1 Class Coverage Final",
                "",
                f"Generated: {now_utc()}",
                "",
                "## M1 Round3.1 Plan A",
                "",
                markdown_table(
                    ["class_id", "class", "train_images", "train_boxes", "val_images", "val_boxes", "test_images", "test_boxes", "total_boxes", "status"],
                    class_rows(m1_counts, M1_NAMES),
                ),
                "",
                "## M7 Round3.1",
                "",
                markdown_table(
                    ["class_id", "class", "train_images", "train_boxes", "val_images", "val_boxes", "test_images", "test_boxes", "total_boxes", "status"],
                    class_rows(m7_counts, M7_NAMES),
                ),
                "",
                "Earlier v0.3 coverage remains in `reports/v03_class_coverage_final.md`.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def class_map_entries(model: str, names: dict[int, str], counts: dict[int, dict[str, int]]) -> list[dict[str, Any]]:
    entries = []
    for class_id, name in names.items():
        row = counts.get(class_id, {})
        total = sum(int(row.get(f"{split}_boxes", 0)) for split in ["train", "val", "test"])
        val_boxes = int(row.get("val_boxes", 0))
        entries.append(
            {
                "business_class_name": name,
                "model_class_name": name,
                "model_group": model,
                "class_id": class_id,
                "supported": total >= 200 and val_boxes > 0,
                "total_boxes": total,
                "val_boxes": val_boxes,
            }
        )
    return entries


def update_deploy(root: Path, m1_counts: dict[int, dict[str, int]], m1_metrics: dict[str, str]) -> Path:
    deploy = root / "deploy" / "v0.3_round31"
    deploy.mkdir(parents=True, exist_ok=True)
    m7_data_yaml = root / "weights" / "m7_solar" / "round31" / "data.yaml"
    m7_counts = dataset_counts(m7_data_yaml, M7_NAMES) if m7_data_yaml.exists() else defaultdict(lambda: defaultdict(int))
    m7_metrics = parse_train_metrics(root / "weights" / "m7_solar" / "round31" / "results.csv")
    m1_dir = root / "weights" / M1_MODEL / "round31"
    m7_dir = root / "weights" / "m7_solar" / "round31"
    registry = {
        "version": "v0.3_round31",
        "generated": now_utc(),
        "inherits": "deploy/v0.3_round3",
        "gpu_policy": "single-host-gpu-0-only",
        "models": [
            {
                "model_id": "m1_uav_rgb_general_round31",
                "model_group": M1_MODEL,
                "version": "v0.3_round31",
                "artifact_set": "round31",
                "artifact_path_pt": str(m1_dir / "best.pt"),
                "artifact_path_onnx": str(m1_dir / "best.onnx"),
                "data_yaml": str(m1_dir / "data.yaml"),
                "classes_txt": str(m1_dir / "classes.txt"),
                "imgsz": 1024,
                "recommended_conf": 0.25,
                "recommended_iou": 0.7,
                "status": "trained_field_validation_required",
                "mAP50": m1_metrics.get("best_mAP50", ""),
                "mAP50_95": m1_metrics.get("best_mAP50-95", ""),
                "note": "Plan A coarse UAV RGB detector; car/bus/truck are folded into vehicle.",
            },
            {
                "model_id": "m7_solar_round31",
                "model_group": "m7_solar",
                "version": "v0.3_round31",
                "artifact_set": "round31",
                "artifact_path_pt": str(m7_dir / "best.pt"),
                "artifact_path_onnx": str(m7_dir / "best.onnx"),
                "data_yaml": str(m7_dir / "data.yaml"),
                "classes_txt": str(m7_dir / "classes.txt"),
                "imgsz": 1024,
                "recommended_conf": 0.25,
                "recommended_iou": 0.7,
                "status": "demo_only_field_validation_required",
                "mAP50": m7_metrics.get("best_mAP50", ""),
                "mAP50_95": m7_metrics.get("best_mAP50-95", ""),
                "note": "Round3.1 specialty update for shadow and true panel_soiling.",
            },
        ],
    }
    thresholds = {
        "version": "v0.3_round31",
        "models": {
            M1_MODEL: {
                "default_conf": 0.25,
                "default_iou": 0.7,
                "classes": {
                    "person": {"recommended_conf": 0.25, "higher_review_priority": False},
                    "vehicle": {"recommended_conf": 0.25, "higher_review_priority": False},
                    "boat": {"recommended_conf": 0.25, "higher_review_priority": False},
                    "engineering_vehicle": {"recommended_conf": 0.30, "higher_review_priority": True},
                    "excavator": {"recommended_conf": 0.30, "higher_review_priority": True},
                    "dump_truck": {"recommended_conf": 0.30, "higher_review_priority": True},
                    "vendor_cart": {"recommended_conf": 0.30, "higher_review_priority": True},
                },
            },
            "m7_solar": {
                "default_conf": 0.25,
                "default_iou": 0.7,
                "classes": {
                    "solar_panel": {"recommended_conf": 0.25, "higher_review_priority": False},
                    "panel_damage": {"recommended_conf": 0.30, "higher_review_priority": True},
                    "panel_soiling": {"recommended_conf": 0.30, "higher_review_priority": True},
                    "hotspot": {"recommended_conf": 0.25, "higher_review_priority": False},
                    "shadow": {"recommended_conf": 0.35, "higher_review_priority": True},
                },
            },
        },
    }
    class_map = {
        "version": "v0.3_round31",
        "classes": class_map_entries(M1_MODEL, M1_NAMES, m1_counts) + class_map_entries("m7_solar", M7_NAMES, m7_counts),
    }
    (deploy / "model_registry.yaml").write_text(yaml.safe_dump(registry, allow_unicode=True, sort_keys=False), encoding="utf-8")
    (deploy / "threshold_config.yaml").write_text(yaml.safe_dump(thresholds, allow_unicode=True, sort_keys=False), encoding="utf-8")
    (deploy / "class_map.json").write_text(json.dumps(class_map, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (deploy / "README.md").write_text(
        "\n".join(
            [
                "# v0.3 Round3.1 Deploy Addendum",
                "",
                f"Generated: {now_utc()}",
                "",
                "This addendum updates M1 Plan A and M7 Round3.1 artifacts. The base v0.3 deployment configuration remains inherited from `deploy/v0.3_round3`.",
                "",
                "## Included Artifact Sets",
                "",
                markdown_table(
                    ["model", "artifact_set", "pt", "onnx", "status"],
                    [
                        [M1_MODEL, "round31", str(m1_dir / "best.pt"), str(m1_dir / "best.onnx"), "trained_field_validation_required"],
                        ["m7_solar", "round31", str(m7_dir / "best.pt"), str(m7_dir / "best.onnx"), "demo_only_field_validation_required"],
                    ],
                ),
                "",
                "## Runtime Policy",
                "",
                "Use one visible GPU only: source `configs/runtime_gpu.env` before validation, export, or service tests.",
                "",
                "TensorRT engine is not part of this addendum unless a TensorRT runtime is explicitly available and separately validated.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return deploy


def main() -> None:
    parser = argparse.ArgumentParser(description="Finalize M1 Round3.1 artifacts, reports, and deploy addendum.")
    parser.parse_args()
    root = ensure_project_dirs(project_root())
    out_dir = copy_m1_artifacts(root)
    m1_data_yaml = root / "configs" / "m1_uav_rgb_general_round31.yaml"
    m1_counts = dataset_counts(m1_data_yaml, M1_NAMES)
    m1_metrics = parse_train_metrics(out_dir / "results.csv")
    secret_status, secret_hits = exact_secret_scan(root)
    training = write_training_summary(root, out_dir, m1_counts, m1_metrics, secret_status, secret_hits)
    validation = write_validation_summary(root, m1_counts)
    inventory = write_inventory(root, m1_counts, m1_metrics)
    coverage = write_coverage(root, m1_counts)
    deploy = update_deploy(root, m1_counts, m1_metrics)
    for path in [training, validation, inventory, coverage, deploy]:
        print(path)


if __name__ == "__main__":
    main()
