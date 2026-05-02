from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from project_utils import IMAGE_SUFFIXES, ensure_project_dirs, load_yaml, markdown_table, project_root


VERSION = "v0.3.1_full"
RELEASE_NAME = "v0.3.1_full_20260502"
DEPLOY_DIR = Path("deploy/v0.3.1_full")
RELEASE_DIR = Path("releases/v0.3.1_full_20260502")


@dataclass(frozen=True)
class ModelSpec:
    model_group: str
    model_id: str
    display_name: str
    artifact_set: str
    weight_dir: Path
    imgsz: int
    status: str
    default_conf: float
    default_iou: float
    limitation: str


MODEL_SPECS = [
    ModelSpec(
        "m1_uav_rgb_general",
        "m1_uav_rgb_general_round31",
        "M1 visible-light UAV general detector",
        "round31",
        Path("weights/m1_uav_rgb_general/round31"),
        1024,
        "demo_ready_field_validation_required",
        0.25,
        0.70,
        "Public mixed-domain cold-start data; road vehicle subtypes are intentionally folded into the coarse vehicle class.",
    ),
    ModelSpec(
        "m2_thermal",
        "m2_thermal_round3",
        "M2 thermal detector",
        "round3",
        Path("weights/m2_thermal/round3"),
        640,
        "demo_ready_field_validation_required",
        0.25,
        0.70,
        "Thermal public data baseline; field validation is required for sensor-specific calibration.",
    ),
    ModelSpec(
        "m3_smoke_fire",
        "m3_smoke_fire_formal",
        "M3 smoke/fire detector",
        "formal",
        Path("weights/m3_smoke_fire/formal"),
        960,
        "demo_ready_field_validation_required",
        0.25,
        0.70,
        "Smoke/fire appearance varies strongly by camera, time, and scene; use for demo and pre-labeling before field tuning.",
    ),
    ModelSpec(
        "m4_ppe",
        "m4_ppe_formal",
        "M4 PPE helmet detector",
        "formal",
        Path("weights/m4_ppe/formal"),
        960,
        "demo_ready_field_validation_required",
        0.25,
        0.70,
        "PPE labels are public-data baseline labels; site-specific helmet styles and occlusion require validation.",
    ),
    ModelSpec(
        "m5_road_municipal",
        "m5_road_municipal_round3",
        "M5 road and municipal detector",
        "round3",
        Path("weights/m5_road_municipal/round3"),
        1024,
        "demo_ready_field_validation_required",
        0.25,
        0.70,
        "Road damage and municipal object domains are mixed; controlled field validation is required.",
    ),
    ModelSpec(
        "m6_water_env",
        "m6_water_env_round3",
        "M6 water/environment detector",
        "round3",
        Path("weights/m6_water_env/round3"),
        1024,
        "demo_ready_field_validation_required",
        0.25,
        0.70,
        "Water surface conditions and debris categories are highly site-dependent; production use needs local validation.",
    ),
    ModelSpec(
        "m7_solar",
        "m7_solar_round31",
        "M7 solar inspection detector",
        "round31",
        Path("weights/m7_solar/round31"),
        1024,
        "demo_ready_field_validation_required",
        0.25,
        0.70,
        "Round3.1 improves shadow and soiling coverage, but PV site imagery still needs field validation.",
    ),
]


METRIC_FALLBACKS = {
    "m1_uav_rgb_general": {"precision": "0.92", "recall": "0.856", "mAP50": "0.911", "mAP50-95": "0.712"},
    "m2_thermal": {"precision": "0.823", "recall": "0.804", "mAP50": "0.818", "mAP50-95": "0.616"},
    "m3_smoke_fire": {"precision": "0.778", "recall": "0.69", "mAP50": "0.766", "mAP50-95": "0.439"},
    "m4_ppe": {"precision": "0.623", "recall": "0.663", "mAP50": "0.656", "mAP50-95": "0.448"},
    "m5_road_municipal": {"precision": "0.704", "recall": "0.659", "mAP50": "0.671", "mAP50-95": "0.421"},
    "m6_water_env": {"precision": "0.782", "recall": "0.682", "mAP50": "0.755", "mAP50-95": "0.498"},
    "m7_solar": {"precision": "0.58389", "recall": "0.57139", "mAP50": "0.61696", "mAP50-95": "0.35883"},
}


RELEASE_REPORTS = [
    "reports/env_check.md",
    "reports/final_model_inventory_v031.md",
    "reports/v031_class_coverage_final.md",
    "reports/m1_round31_training_summary.md",
    "reports/m1_round31_validation_summary.md",
    "reports/m1_round31_dataset_stats.md",
    "reports/m1_round31_taxonomy_decision.md",
    "reports/v031_m7_class_coverage.md",
    "reports/develop0501_final_acceptance.md",
    "reports/formal_validation_summary.md",
    "reports/round3_validation_summary.md",
    "reports/round3_validation_summary_m2.md",
    "reports/model_zoo_demo_examples_v031.md",
    "reports/inference_benchmark_v031.csv",
    "reports/develop0502_completion_summary.md",
]


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_classes(path: Path) -> dict[int, str]:
    classes: dict[int, str] = {}
    if not path.exists():
        return classes
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line:
            continue
        if "," in line:
            left, right = line.split(",", 1)
        elif ":" in line:
            left, right = line.split(":", 1)
        else:
            continue
        try:
            classes[int(left.strip())] = right.strip()
        except ValueError:
            continue
    return classes


def data_yaml_root(data_yaml: Path) -> tuple[Path, dict[str, Any]]:
    data = load_yaml(data_yaml)
    root_value = Path(str(data.get("path", "")))
    if not root_value.is_absolute():
        root_value = (data_yaml.parent / root_value).resolve()
    return root_value, data


def split_image_and_label_dirs(data_yaml: Path, split: str) -> tuple[Path, Path]:
    dataset_root, data = data_yaml_root(data_yaml)
    split_value = data.get(split, f"images/{split}")
    image_dir = Path(str(split_value))
    if not image_dir.is_absolute():
        image_dir = dataset_root / image_dir
    if "images" in image_dir.parts:
        parts = list(image_dir.parts)
        parts[parts.index("images")] = "labels"
        label_dir = Path(*parts)
    else:
        label_dir = dataset_root / "labels" / split
    return image_dir, label_dir


def dataset_counts(data_yaml: Path, classes: dict[int, str]) -> dict[int, dict[str, int]]:
    counts: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for split in ["train", "val", "test"]:
        image_dir, label_dir = split_image_and_label_dirs(data_yaml, split)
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
                if len(parts) < 5:
                    continue
                try:
                    class_id = int(float(parts[0]))
                except ValueError:
                    continue
                if class_id not in classes:
                    continue
                counts[class_id][f"{split}_boxes"] += 1
                seen.add(class_id)
            for class_id in seen:
                counts[class_id][f"{split}_images"] += 1
    return counts


def coverage_status(row: dict[str, int]) -> str:
    total = sum(int(row.get(f"{split}_boxes", 0)) for split in ["train", "val", "test"])
    val_boxes = int(row.get("val_boxes", 0))
    if total >= 500 and val_boxes > 0:
        return "supported"
    if total >= 200:
        return "weak_supported"
    if total > 0:
        return "very_weak"
    return "not_supported"


def class_coverage_rows(spec: ModelSpec, root: Path) -> list[dict[str, Any]]:
    classes = read_classes(root / spec.weight_dir / "classes.txt")
    counts = dataset_counts(root / spec.weight_dir / "data.yaml", classes)
    rows = []
    for class_id, name in classes.items():
        row = counts.get(class_id, {})
        total = sum(int(row.get(f"{split}_boxes", 0)) for split in ["train", "val", "test"])
        rows.append(
            {
                "model_group": spec.model_group,
                "class_id": class_id,
                "class_name": name,
                "train_images": int(row.get("train_images", 0)),
                "train_boxes": int(row.get("train_boxes", 0)),
                "val_images": int(row.get("val_images", 0)),
                "val_boxes": int(row.get("val_boxes", 0)),
                "test_images": int(row.get("test_images", 0)),
                "test_boxes": int(row.get("test_boxes", 0)),
                "total_boxes": total,
                "coverage_status": coverage_status(row),
            }
        )
    return rows


def parse_metrics_from_results(results_csv: Path) -> dict[str, str]:
    if not results_csv.exists():
        return {}
    with results_csv.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        return {}

    def value(row: dict[str, str], key: str) -> float:
        try:
            return float(row.get(key, "") or -1)
        except ValueError:
            return -1

    best = max(rows, key=lambda row: value(row, "metrics/mAP50-95(B)"))
    return {
        "precision": best.get("metrics/precision(B)", ""),
        "recall": best.get("metrics/recall(B)", ""),
        "mAP50": best.get("metrics/mAP50(B)", ""),
        "mAP50-95": best.get("metrics/mAP50-95(B)", ""),
        "best_epoch": best.get("epoch", ""),
        "metric_source": str(results_csv),
    }


def model_metrics(spec: ModelSpec, root: Path) -> dict[str, str]:
    metrics = parse_metrics_from_results(root / spec.weight_dir / "results.csv")
    fallback = METRIC_FALLBACKS.get(spec.model_group, {})
    merged = dict(fallback)
    merged.update({k: v for k, v in metrics.items() if v})
    merged.setdefault("metric_source", "validation_report_fallback")
    return merged


def threshold_for_class(spec: ModelSpec, class_id: int, class_name: str) -> dict[str, Any]:
    conf = spec.default_conf
    priority = False
    if spec.model_group == "m1_uav_rgb_general" and class_name in {
        "engineering_vehicle",
        "excavator",
        "dump_truck",
        "vendor_cart",
    }:
        conf = 0.30
        priority = True
    if spec.model_group == "m7_solar" and class_name == "shadow":
        conf = 0.35
        priority = True
    if spec.model_group == "m7_solar" and class_name in {"panel_damage", "panel_soiling"}:
        conf = 0.30
        priority = True
    return {
        "class_id": class_id,
        "recommended_conf": conf,
        "higher_review_priority": priority,
    }


def build_model_registry(root: Path) -> dict[str, Any]:
    models = []
    for spec in MODEL_SPECS:
        metrics = model_metrics(spec, root)
        weight_dir = (root / spec.weight_dir).resolve()
        classes = read_classes(weight_dir / "classes.txt")
        models.append(
            {
                "model_id": spec.model_id,
                "model_group": spec.model_group,
                "display_name": spec.display_name,
                "version": VERSION,
                "artifact_set": spec.artifact_set,
                "artifact_path_pt": str(weight_dir / "best.pt"),
                "artifact_path_onnx": str(weight_dir / "best.onnx"),
                "data_yaml": str(weight_dir / "data.yaml"),
                "classes_txt": str(weight_dir / "classes.txt"),
                "class_count": len(classes),
                "imgsz": spec.imgsz,
                "recommended_conf": spec.default_conf,
                "recommended_iou": spec.default_iou,
                "status": spec.status,
                "mAP50": metrics.get("mAP50", ""),
                "mAP50_95": metrics.get("mAP50-95", ""),
                "metric_source": metrics.get("metric_source", ""),
                "field_validation_required": True,
                "known_limitations": spec.limitation,
            }
        )
    return {
        "version": VERSION,
        "generated": now_utc(),
        "gpu_policy": "single-host-gpu-0-only",
        "release_type": "public-data cold-start full coverage baseline",
        "models": models,
    }


def build_threshold_config(root: Path) -> dict[str, Any]:
    models: dict[str, Any] = {}
    for spec in MODEL_SPECS:
        classes = read_classes(root / spec.weight_dir / "classes.txt")
        models[spec.model_group] = {
            "default_conf": spec.default_conf,
            "default_iou": spec.default_iou,
            "classes": {
                name: threshold_for_class(spec, class_id, name) for class_id, name in classes.items()
            },
        }
    return {"version": VERSION, "default_iou": 0.70, "models": models}


def build_class_map(root: Path) -> dict[str, Any]:
    entries = []
    for spec in MODEL_SPECS:
        for row in class_coverage_rows(spec, root):
            entries.append(
                {
                    "business_class_name": row["class_name"],
                    "model_class_name": row["class_name"],
                    "model_group": spec.model_group,
                    "model_id": spec.model_id,
                    "class_id": row["class_id"],
                    "supported": row["coverage_status"] == "supported",
                    "coverage_status": row["coverage_status"],
                    "train_boxes": row["train_boxes"],
                    "val_boxes": row["val_boxes"],
                    "test_boxes": row["test_boxes"],
                    "total_boxes": row["total_boxes"],
                }
            )
    return {"version": VERSION, "classes": entries}


def normalize_targets(model_group: str, targets: list[str], classes: set[str]) -> list[str]:
    mapped = []
    for target in targets:
        value = target
        if model_group == "m1_uav_rgb_general" and target in {"car", "truck", "bus"}:
            value = "vehicle"
        if value in classes and value not in mapped:
            mapped.append(value)
    return mapped


def build_scenario_router(root: Path) -> dict[str, Any]:
    mapping = load_yaml(root / "configs" / "scene_model_mapping.yaml").get("scenes", [])
    class_lookup = {
        spec.model_group: set(read_classes(root / spec.weight_dir / "classes.txt").values())
        for spec in MODEL_SPECS
    }
    final_models = {spec.model_group: spec for spec in MODEL_SPECS}
    scenarios = []
    for scene in mapping:
        routed_models = []
        for model_group in scene.get("recommended_models", []):
            if model_group not in final_models:
                continue
            targets = normalize_targets(model_group, scene.get("base_targets", []), class_lookup[model_group])
            routed_models.append(
                {
                    "model_group": model_group,
                    "model_id": final_models[model_group].model_id,
                    "target_classes": targets,
                }
            )
        if not routed_models:
            continue
        scenarios.append(
            {
                "scene_id": scene.get("id"),
                "business_scene": scene.get("business_scene"),
                "algorithm_name": scene.get("algorithm_name"),
                "handling": scene.get("handling"),
                "primary_model_group": routed_models[0]["model_group"],
                "primary_model_id": routed_models[0]["model_id"],
                "models": routed_models,
            }
        )
    return {
        "version": VERSION,
        "generated": now_utc(),
        "routing_policy": "Use the first model as default; rule engines and OCR/change-detection placeholders are excluded from this release.",
        "scenarios": scenarios,
    }


def write_model_cards(root: Path, deploy_dir: Path) -> None:
    card_dir = deploy_dir / "model_cards"
    card_dir.mkdir(parents=True, exist_ok=True)
    for spec in MODEL_SPECS:
        metrics = model_metrics(spec, root)
        classes = read_classes(root / spec.weight_dir / "classes.txt")
        coverage = class_coverage_rows(spec, root)
        thresholds = build_threshold_config(root)["models"][spec.model_group]
        rows = [
            [
                row["class_id"],
                row["class_name"],
                row["train_boxes"],
                row["val_boxes"],
                row["test_boxes"],
                row["total_boxes"],
                row["coverage_status"],
                thresholds["classes"][row["class_name"]]["recommended_conf"],
            ]
            for row in coverage
        ]
        text = "\n".join(
            [
                f"# {spec.model_group} Model Card",
                "",
                f"Generated: {now_utc()}",
                "",
                "## Artifact",
                "",
                markdown_table(
                    ["item", "value"],
                    [
                        ["model_id", spec.model_id],
                        ["display_name", spec.display_name],
                        ["artifact_set", spec.artifact_set],
                        ["best.pt", str((root / spec.weight_dir / "best.pt").resolve())],
                        ["best.onnx", str((root / spec.weight_dir / "best.onnx").resolve())],
                        ["data.yaml", str((root / spec.weight_dir / "data.yaml").resolve())],
                        ["classes.txt", str((root / spec.weight_dir / "classes.txt").resolve())],
                        ["imgsz", spec.imgsz],
                        ["status", spec.status],
                    ],
                ),
                "",
                "## Metrics",
                "",
                markdown_table(
                    ["precision", "recall", "mAP50", "mAP50-95", "metric_source"],
                    [
                        [
                            metrics.get("precision", ""),
                            metrics.get("recall", ""),
                            metrics.get("mAP50", ""),
                            metrics.get("mAP50-95", ""),
                            metrics.get("metric_source", ""),
                        ]
                    ],
                ),
                "",
                "## Class Coverage",
                "",
                markdown_table(
                    ["class_id", "class", "train_boxes", "val_boxes", "test_boxes", "total_boxes", "coverage", "recommended_conf"],
                    rows,
                ),
                "",
                "## Recommended Runtime",
                "",
                markdown_table(
                    ["setting", "value"],
                    [["conf", spec.default_conf], ["iou", spec.default_iou], ["backend", "pt or onnx"], ["device", "CUDA_VISIBLE_DEVICES=0"]],
                ),
                "",
                "## Known Limitations",
                "",
                f"- {spec.limitation}",
                "- This is a public-data cold-start baseline for demos, integration tests, and pre-labeling.",
                "- Direct production deployment requires real-scene field validation, hard negatives, and a small manually corrected validation set.",
            ]
        )
        (card_dir / f"{spec.model_group}.md").write_text(text + "\n", encoding="utf-8")


def write_deploy(root: Path) -> Path:
    deploy_dir = root / DEPLOY_DIR
    deploy_dir.mkdir(parents=True, exist_ok=True)
    registry = build_model_registry(root)
    thresholds = build_threshold_config(root)
    class_map = build_class_map(root)
    router = build_scenario_router(root)
    (deploy_dir / "model_registry.yaml").write_text(yaml.safe_dump(registry, allow_unicode=True, sort_keys=False), encoding="utf-8")
    (deploy_dir / "threshold_config.yaml").write_text(yaml.safe_dump(thresholds, allow_unicode=True, sort_keys=False), encoding="utf-8")
    (deploy_dir / "class_map.json").write_text(json.dumps(class_map, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (deploy_dir / "scenario_router.yaml").write_text(yaml.safe_dump(router, allow_unicode=True, sort_keys=False), encoding="utf-8")
    write_model_cards(root, deploy_dir)
    (deploy_dir / "README.md").write_text(
        "\n".join(
            [
                "# v0.3.1 Full Deploy Configuration",
                "",
                f"Generated: {now_utc()}",
                "",
                "This directory is a standalone deployment configuration for the public-data cold-start full coverage baseline. It does not inherit another deploy directory.",
                "",
                "## Files",
                "",
                "- `model_registry.yaml`: final M1-M7 artifact paths, metrics, statuses, and runtime defaults.",
                "- `class_map.json`: all released model classes with coverage status.",
                "- `threshold_config.yaml`: model and class-level confidence/IoU recommendations.",
                "- `scenario_router.yaml`: business scenario to model/class routing.",
                "- `model_cards/*.md`: model-specific metrics, classes, limitations, and validation notes.",
                "",
                "## Boundary",
                "",
                "This is not an unrestricted production release. Use it for demos, algorithm integration, pre-labeling, and real-data collection bootstrapping. Production rollout requires field validation on real business images/videos, hard negatives, and manually corrected validation data.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return deploy_dir


def copy_file_if_exists(source: Path, dest: Path) -> None:
    if not source.exists():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)


def write_release(root: Path, deploy_dir: Path) -> Path:
    release = root / RELEASE_DIR
    if release.exists():
        shutil.rmtree(release)
    release.mkdir(parents=True, exist_ok=True)

    for config in [
        "class_mapping.yaml",
        "scene_model_mapping.yaml",
        "gpu_policy.md",
        "runtime_gpu.env",
        "m1_uav_rgb_general_round31.yaml",
        "m2_thermal.yaml",
        "m3_smoke_fire.yaml",
        "m4_ppe.yaml",
        "m5_road_municipal.yaml",
        "m6_water_env.yaml",
        "m7_solar_round31.yaml",
    ]:
        copy_file_if_exists(root / "configs" / config, release / "configs" / config)
    copy_file_if_exists(root / "configs" / "class_maps" / "m1_round31_class_map.yaml", release / "configs" / "class_maps" / "m1_round31_class_map.yaml")

    shutil.copytree(deploy_dir, release / "deploy", dirs_exist_ok=True)
    for report in RELEASE_REPORTS + ["reports/inference_benchmark_v031.md", "reports/v031_release_acceptance.md"]:
        copy_file_if_exists(root / report, release / report)

    for spec in MODEL_SPECS:
        source_dir = root / spec.weight_dir
        dest_dir = release / "weights" / spec.model_group
        for name in ["best.pt", "best.onnx", "classes.txt", "data.yaml", "args.yaml", "results.csv"]:
            copy_file_if_exists(source_dir / name, dest_dir / name)

    tracked = []
    for path in sorted(release.rglob("*")):
        if path.is_file() and path.name in {"best.pt", "best.onnx", "classes.txt", "data.yaml", "args.yaml", "results.csv"}:
            tracked.append(path)
    lines = [f"{sha256(path)}  {path.relative_to(release)}" for path in tracked]
    (release / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    rows = []
    for spec in MODEL_SPECS:
        metrics = model_metrics(spec, root)
        classes = read_classes(root / spec.weight_dir / "classes.txt")
        rows.append(
            [
                spec.model_group,
                spec.artifact_set,
                len(classes),
                spec.status,
                metrics.get("mAP50", ""),
                metrics.get("mAP50-95", ""),
                f"weights/{spec.model_group}/best.pt",
                f"weights/{spec.model_group}/best.onnx",
            ]
        )
    (release / "README.md").write_text(
        "\n".join(
            [
                "# Xingmu Model v0.3.1 Full Release",
                "",
                f"Generated: {now_utc()}",
                "",
                "This release is the public-data cold-start full coverage baseline. It packages final M1-M7 artifacts, deploy metadata, model cards, and acceptance reports.",
                "",
                "## Release Boundary",
                "",
                "- Suitable for demos, algorithm integration, pre-labeling, and real-data collection bootstrap.",
                "- Not recommended for direct production deployment.",
                "- Real-scene field validation, hard negatives, and small manually corrected datasets are required before production claims.",
                "",
                "## Final Models",
                "",
                markdown_table(["model", "artifact_set", "classes", "status", "mAP50", "mAP50-95", "pt", "onnx"], rows),
                "",
                "## Integrity",
                "",
                "Use `SHA256SUMS.txt` to verify model and metadata artifacts.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return release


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
    hits = []
    if not secrets:
        return "pass", hits
    scan_roots = [root / "configs", root / "scripts", root / "reports", root / "deploy", root / ".git"]
    suffixes = {".txt", ".md", ".yaml", ".yml", ".json", ".py", ".sh", ".csv", ".env", ".log", ""}
    for scan_root in scan_roots:
        if not scan_root.exists():
            continue
        paths = [scan_root] if scan_root.is_file() else scan_root.rglob("*")
        for path in paths:
            if not path.is_file() or path == cred:
                continue
            if path.suffix.lower() not in suffixes or path.stat().st_size > 5 * 1024 * 1024:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if any(secret in text for secret in secrets):
                hits.append(str(path.relative_to(root)))
    return ("pass" if not hits else "fail", sorted(set(hits)))


def tensorrt_status() -> str:
    if shutil.which("trtexec"):
        return "trtexec available, engine export can be tested separately"
    try:
        import tensorrt as trt  # type: ignore

        return f"python tensorrt available: {trt.__version__}"
    except Exception:
        return "TensorRT runtime not available: no trtexec and no importable tensorrt module"


def onnx_runtime_status() -> str:
    try:
        import onnxruntime as ort  # type: ignore

        providers = ", ".join(ort.get_available_providers())
    except Exception as exc:
        return f"ONNX Runtime import failed: {exc}"
    try:
        output = subprocess.check_output(["ldconfig", "-p"], text=True, stderr=subprocess.DEVNULL, timeout=5)
        cudnn9 = "libcudnn.so.9" in output
    except Exception:
        cudnn9 = False
    if cudnn9:
        return f"ONNX Runtime providers: {providers}; cuDNN9 available"
    return f"ONNX Runtime providers: {providers}; cuDNN9 missing, ONNX benchmark/runtime forces CPU to avoid silent CUDA fallback"


def write_acceptance(root: Path) -> Path:
    secret_status, secret_hits = exact_secret_scan(root)
    rows = []
    for spec in MODEL_SPECS:
        metrics = model_metrics(spec, root)
        coverage = class_coverage_rows(spec, root)
        all_supported = all(row["coverage_status"] == "supported" for row in coverage)
        weight_dir = root / spec.weight_dir
        rows.append(
            [
                spec.model_group,
                spec.artifact_set,
                (weight_dir / "best.pt").exists(),
                (weight_dir / "best.onnx").exists(),
                len(coverage),
                all_supported,
                metrics.get("mAP50", ""),
                metrics.get("mAP50-95", ""),
                "demo-ready",
                "yes",
            ]
        )
    path = root / "reports" / "v031_release_acceptance.md"
    path.write_text(
        "\n".join(
            [
                "# v0.3.1 Full Release Acceptance",
                "",
                f"Generated: {now_utc()}",
                "",
                "## Summary",
                "",
                "v0.3.1 is a public-data cold-start complete coverage baseline. It is ready for demos, model routing tests, one-click inference, pre-labeling, and real-data collection. It is not approved as an unrestricted production model set.",
                "",
                "## Final Artifacts",
                "",
                markdown_table(
                    ["model", "artifact_set", "best.pt", "best.onnx", "class_count", "all_classes_supported", "mAP50", "mAP50-95", "demo_status", "field_validation_required"],
                    rows,
                ),
                "",
                "## TensorRT",
                "",
                f"- {tensorrt_status()}",
                "- PT and ONNX are the released deployable artifacts.",
                "",
                "## Inference Runtime",
                "",
                f"- {onnx_runtime_status()}",
                "- Unified CLI: `scripts/predict_scenario.py`.",
                "- Benchmark report: `reports/inference_benchmark_v031.md` and `reports/inference_benchmark_v031.csv`.",
                "- Demo example report: `reports/model_zoo_demo_examples_v031.md`.",
                "- Model Zoo platform: `platform/inference_service/app.py` + `platform/frontend/`.",
                "- Local server command: `uvicorn app:app --app-dir platform/inference_service --host 0.0.0.0 --port 18080`.",
                "",
                "## Secret Scan",
                "",
                markdown_table(["status", "hits"], [[secret_status, ", ".join(secret_hits) if secret_hits else "no exact secret hits outside configs/local_credentials.env"]]),
                "",
                "## Next Stage",
                "",
                "- Collect real business images/videos for each scenario.",
                "- Run field validation per model and per class.",
                "- Add hard negative images from false positives.",
                "- Use model outputs for pre-labeling, then apply small manual corrections.",
                "- Fine-tune only after the corrected field validation set is stable.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build v0.3.1 full deploy and release artifacts.")
    parser.add_argument("--skip-release", action="store_true")
    args = parser.parse_args()
    root = ensure_project_dirs(project_root())
    deploy = write_deploy(root)
    acceptance = write_acceptance(root)
    release = None if args.skip_release else write_release(root, deploy)
    print(deploy)
    print(acceptance)
    if release:
        print(release)


if __name__ == "__main__":
    main()
