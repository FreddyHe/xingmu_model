from __future__ import annotations

import csv
import hashlib
import json
import os
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from project_utils import IMAGE_SUFFIXES, MODEL_ORDER, ensure_project_dirs, load_yaml, markdown_table, project_root


TARGET_M7_NAMES = {
    0: "solar_panel",
    1: "panel_damage",
    2: "panel_soiling",
    3: "hotspot",
    4: "shadow",
}


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_metrics(results_csv: Path) -> dict[str, str]:
    rows = []
    if results_csv.exists():
        with results_csv.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
    if not rows:
        return {}
    last = rows[-1]
    best = max(rows, key=lambda row: float(row.get("metrics/mAP50-95(B)") or -1))
    return {
        "epochs_logged": str(len(rows)),
        "last_epoch": last.get("epoch", ""),
        "last_mAP50": last.get("metrics/mAP50(B)", ""),
        "last_mAP50-95": last.get("metrics/mAP50-95(B)", ""),
        "best_epoch": best.get("epoch", ""),
        "best_mAP50": best.get("metrics/mAP50(B)", ""),
        "best_mAP50-95": best.get("metrics/mAP50-95(B)", ""),
        "best_precision": best.get("metrics/precision(B)", ""),
        "best_recall": best.get("metrics/recall(B)", ""),
    }


def dataset_counts(dataset_root: Path) -> dict[int, dict[str, int]]:
    counts: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for split in ["train", "val", "test"]:
        image_dir = dataset_root / "images" / split
        label_dir = dataset_root / "labels" / split
        if image_dir.exists():
            counts[-1][f"{split}_images_total"] = sum(
                1 for path in image_dir.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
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
                counts[class_id][f"{split}_boxes"] += 1
                seen.add(class_id)
            for class_id in seen:
                counts[class_id][f"{split}_images"] += 1
    return counts


def write_v031_coverage(root: Path) -> Path:
    dataset_root = Path("/data/xingmu_model_yolo_round31/m7_solar")
    counts = dataset_counts(dataset_root)
    rows = []
    for class_id, name in TARGET_M7_NAMES.items():
        row = counts.get(class_id, {})
        total = sum(int(row.get(f"{split}_boxes", 0)) for split in ["train", "val", "test"])
        status = "supported" if total >= 500 and int(row.get("val_boxes", 0)) > 0 else "weak_supported" if total >= 200 else "very_weak" if total else "not_supported"
        rows.append(
            [
                "m7_solar",
                class_id,
                name,
                int(row.get("train_images", 0)),
                int(row.get("train_boxes", 0)),
                int(row.get("val_images", 0)),
                int(row.get("val_boxes", 0)),
                int(row.get("test_images", 0)),
                int(row.get("test_boxes", 0)),
                total,
                status,
            ]
        )
    path = root / "reports" / "v031_m7_class_coverage.md"
    path.write_text(
        "\n".join(
            [
                "# v0.3.1 M7 Class Coverage",
                "",
                f"Generated: {now_utc()}",
                "",
                markdown_table(
                    [
                        "model",
                        "class_id",
                        "class",
                        "train_images",
                        "train_boxes",
                        "val_images",
                        "val_boxes",
                        "test_images",
                        "test_boxes",
                        "total_boxes",
                        "coverage_status",
                    ],
                    rows,
                ),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def build_deploy_round31(root: Path, coverage_path: Path) -> Path:
    deploy = root / "deploy" / "v0.3_round31"
    deploy.mkdir(parents=True, exist_ok=True)
    metrics = parse_metrics(root / "weights" / "m7_solar" / "round31" / "results.csv")
    m7_dir = root / "weights" / "m7_solar" / "round31"
    registry = {
        "version": "v0.3_round31",
        "generated": now_utc(),
        "inherits": "deploy/v0.3_round3",
        "gpu_policy": "single-host-gpu-0-only",
        "models": [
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
                "status": "demo_only",
                "mAP50": metrics.get("best_mAP50", ""),
                "mAP50_95": metrics.get("best_mAP50-95", ""),
                "note": "Round3.1 specialty update for shadow and true panel_soiling. Field validation still required.",
            }
        ],
    }
    thresholds = {
        "version": "v0.3_round31",
        "models": {
            "m7_solar": {
                "default_conf": 0.25,
                "default_iou": 0.7,
                "classes": {
                    "solar_panel": {"recommended_conf": 0.25, "higher_review_priority": False},
                    "panel_damage": {"recommended_conf": 0.3, "higher_review_priority": True},
                    "panel_soiling": {"recommended_conf": 0.3, "higher_review_priority": True},
                    "hotspot": {"recommended_conf": 0.25, "higher_review_priority": False},
                    "shadow": {"recommended_conf": 0.35, "higher_review_priority": True},
                },
            }
        },
    }
    (deploy / "model_registry.yaml").write_text(yaml.safe_dump(registry, allow_unicode=True, sort_keys=False), encoding="utf-8")
    (deploy / "threshold_config.yaml").write_text(yaml.safe_dump(thresholds, allow_unicode=True, sort_keys=False), encoding="utf-8")
    class_map = []
    counts = dataset_counts(Path("/data/xingmu_model_yolo_round31/m7_solar"))
    for class_id, name in TARGET_M7_NAMES.items():
        row = counts.get(class_id, {})
        total = sum(int(row.get(f"{split}_boxes", 0)) for split in ["train", "val", "test"])
        class_map.append(
            {
                "business_class_name": name,
                "model_class_name": name,
                "model_group": "m7_solar",
                "class_id": class_id,
                "supported": total >= 500 and int(row.get("val_boxes", 0)) > 0,
                "total_boxes": total,
                "val_boxes": int(row.get("val_boxes", 0)),
            }
        )
    (deploy / "class_map.json").write_text(json.dumps({"version": "v0.3_round31", "classes": class_map}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (deploy / "README.md").write_text(
        "\n".join(
            [
                "# v0.3 Round3.1 Deploy Addendum",
                "",
                f"Generated: {now_utc()}",
                "",
                "This addendum updates only M7 solar artifacts after Round3.1. The base v0.3 deployment configuration remains in `deploy/v0.3_round3`.",
                "",
                f"Coverage report: `{coverage_path}`",
                "",
                "Use PT/ONNX only. TensorRT engine is intentionally not generated in this plan.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return deploy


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
    scan_roots = [
        root / "configs",
        root / "scripts",
        root / "reports",
        root / "deploy",
        root / "releases" / "v0.3_round3_20260501",
    ]
    text_suffixes = {
        ".txt",
        ".md",
        ".yaml",
        ".yml",
        ".json",
        ".py",
        ".sh",
        ".csv",
        ".env",
    }
    skip_dirs = {".git", "__pycache__", "weights"}
    paths: list[Path] = []
    for scan_root in scan_roots:
        if scan_root.exists():
            paths.extend(scan_root.rglob("*"))
    for path in paths:
        if not path.is_file():
            continue
        if any(part in skip_dirs for part in path.parts):
            continue
        if path == cred:
            continue
        if path.suffix.lower() not in text_suffixes:
            continue
        if path.stat().st_size > 5 * 1024 * 1024:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for secret in secrets:
            if secret in text:
                hits.append(str(path.relative_to(root)))
                break
    return ("pass" if not hits else "fail", sorted(hits))


def write_acceptance(root: Path, coverage_path: Path, deploy_path: Path) -> Path:
    metrics = parse_metrics(root / "weights" / "m7_solar" / "round31" / "results.csv")
    m7_dir = root / "weights" / "m7_solar" / "round31"
    secret_status, secret_hits = exact_secret_scan(root)
    artifact_rows = []
    for name in ["best.pt", "last.pt", "best.onnx", "data.yaml", "classes.txt", "results.csv", "args.yaml"]:
        path = m7_dir / name
        artifact_rows.append([name, str(path), path.exists(), path.stat().st_size if path.exists() else 0, sha256(path) if path.exists() and path.suffix in {".pt", ".onnx"} else ""])
    completed_rows = [
        ["v0.3 release freeze", "done", "releases/v0.3_round3_20260501"],
        ["v0.3 final class coverage", "done", "reports/v03_class_coverage_final.md"],
        ["M1 vehicle diagnosis", "done", "reports/m1_vehicle_taxonomy_diagnosis.md"],
        ["M7 Round3.1 data report", "done", "reports/m7_round31_data_report.md"],
        ["M7 Round3.1 training/export", "done", "weights/m7_solar/round31"],
        ["deploy v0.3 config", "done", "deploy/v0.3_round3"],
        ["deploy v0.3.1 M7 addendum", "done", str(deploy_path.relative_to(root))],
        ["secret scan", secret_status, ", ".join(secret_hits) if secret_hits else "no exact secret hits outside configs/local_credentials.env"],
    ]
    path = root / "reports" / "develop0501_final_acceptance.md"
    path.write_text(
        "\n".join(
            [
                "# develop0501 Final Acceptance",
                "",
                f"Generated: {now_utc()}",
                "",
                "## Completed Items",
                "",
                markdown_table(["item", "status", "evidence"], completed_rows),
                "",
                "## M7 Round3.1 Metrics",
                "",
                markdown_table(
                    ["epochs_logged", "best_epoch", "best_mAP50", "best_mAP50-95", "last_epoch", "last_mAP50", "last_mAP50-95"],
                    [[metrics.get("epochs_logged", ""), metrics.get("best_epoch", ""), metrics.get("best_mAP50", ""), metrics.get("best_mAP50-95", ""), metrics.get("last_epoch", ""), metrics.get("last_mAP50", ""), metrics.get("last_mAP50-95", "")]],
                ),
                "",
                "## M7 Artifacts",
                "",
                markdown_table(["file", "path", "exists", "bytes", "sha256_for_model_artifacts"], artifact_rows),
                "",
                "## Remaining Boundaries",
                "",
                "- M1 `vehicle` remains unsupported in v0.3 until the taxonomy choice in `reports/m1_vehicle_taxonomy_diagnosis.md` is implemented.",
                "- M7 Round3.1 improves shadow/soiling cold-start coverage, but remains `demo_only` until field validation because validation data is still public-source mixed-domain data.",
                "- Roboflow sources that failed are listed in `reports/m7_round31_need_user_action.md`.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def main() -> None:
    root = ensure_project_dirs(project_root())
    coverage = write_v031_coverage(root)
    deploy = build_deploy_round31(root, coverage)
    acceptance = write_acceptance(root, coverage, deploy)
    print(coverage)
    print(deploy)
    print(acceptance)


if __name__ == "__main__":
    main()
