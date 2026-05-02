from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from project_utils import MODEL_ORDER, TRAIN_RECIPES, ensure_project_dirs, load_yaml, markdown_table, project_root


RELEASE_NAME = "v0.3_round3_20260501"
RELEASE_REPORTS = [
    "final_model_inventory_v03.md",
    "develop_2_completion_summary.md",
    "round3_live_monitor.md",
    "round3_need_user_action.md",
    "v03_class_coverage_after_round3.md",
    "round3_validation_summary.md",
    "round3_validation_summary_m1.md",
    "round3_validation_summary_m2.md",
    "round3_training_summary_m1.md",
    "round3_training_summary_m2.md",
    "formal_training_summary.md",
    "formal_validation_summary.md",
    "env_check.md",
]


MODEL_NOTES = {
    "m1_uav_rgb_general": "Round3 artifact. UAV RGB general detector; generic vehicle remains unsupported and needs taxonomy decision.",
    "m2_thermal": "Round3 artifact. Thermal boat was added and exported.",
    "m3_smoke_fire": "Formal artifact retained. Smoke/fire detector was not part of Round3 retraining.",
    "m4_ppe": "Formal artifact retained. PPE detector was not part of Round3 retraining.",
    "m5_road_municipal": "Round3 artifact. Vehicle, traffic marking, and road debris were added.",
    "m6_water_env": "Round3 artifact. Water-environment person/debris/garbage/construction-waste coverage was added.",
    "m7_solar": "Round2 artifact retained. Shadow remains very weak; true soiling is now present but M7 did not enter Round3 training.",
}


MODEL_ARTIFACT_PRIORITY = {
    "m1_uav_rgb_general": ["round3", ""],
    "m2_thermal": ["round3", "round2", "formal"],
    "m3_smoke_fire": ["formal"],
    "m4_ppe": ["formal"],
    "m5_road_municipal": ["round3", "round2", "formal"],
    "m6_water_env": ["round3", "round2", "formal"],
    "m7_solar": ["round2", "formal"],
}


PRODUCTION_MODEL_CANDIDATES = {"m1_uav_rgb_general", "m2_thermal"}
DEMO_MODEL_CANDIDATES = {"m3_smoke_fire", "m4_ppe", "m5_road_municipal", "m6_water_env", "m7_solar"}


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def model_names(root: Path, model: str) -> dict[int, str]:
    names = load_yaml(root / "configs" / f"{model}.yaml").get("names", {})
    if isinstance(names, list):
        return {idx: str(name) for idx, name in enumerate(names)}
    return {int(idx): str(name) for idx, name in names.items()}


def parse_label_row(line: str) -> tuple[int, list[float]] | None:
    parts = line.strip().split()
    if len(parts) < 5:
        return None
    try:
        class_id = int(float(parts[0]))
        coords = [float(value) for value in parts[1:]]
    except ValueError:
        return None
    return class_id, coords


def class_split_counts(root: Path, model: str) -> dict[int, dict[str, int]]:
    result: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    image_sets: dict[tuple[int, str], set[str]] = defaultdict(set)
    for split in ["train", "val", "test"]:
        label_dir = root / "yolo" / model / "labels" / split
        if not label_dir.exists():
            continue
        for label in sorted(label_dir.rglob("*.txt")):
            file_classes = set()
            for line in label.read_text(encoding="utf-8", errors="ignore").splitlines():
                parsed = parse_label_row(line)
                if parsed is None:
                    continue
                class_id, coords = parsed
                if len(coords) < 4:
                    continue
                result[class_id][f"{split}_boxes"] += 1
                file_classes.add(class_id)
            for class_id in file_classes:
                image_sets[(class_id, split)].add(label.stem)
    for (class_id, split), stems in image_sets.items():
        result[class_id][f"{split}_images"] = len(stems)
    for class_id in list(result):
        result[class_id]["total_boxes"] = sum(result[class_id].get(f"{split}_boxes", 0) for split in ["train", "val", "test"])
        result[class_id]["total_images"] = sum(result[class_id].get(f"{split}_images", 0) for split in ["train", "val", "test"])
    return result


def coverage_status(total_boxes: int, val_boxes: int) -> str:
    if total_boxes <= 0:
        return "not_supported"
    if total_boxes < 200:
        return "very_weak"
    if total_boxes < 500:
        return "weak_supported"
    if val_boxes <= 0:
        return "weak_supported"
    return "supported"


def model_demo_decision(model: str, statuses: list[str]) -> str:
    unsupported = statuses.count("not_supported")
    very_weak = statuses.count("very_weak")
    weak = statuses.count("weak_supported")
    if model == "m7_solar":
        return "demo_only; Round3.1/Round4 required for shadow before production claim"
    if unsupported or very_weak:
        return "limited_demo; unsupported/very weak classes must be hidden or labeled experimental"
    if weak:
        return "demo_ready; weak classes need review-priority handling"
    return "demo_ready; no class-level data blocker found"


def build_coverage(root: Path) -> dict[str, Any]:
    rows = []
    per_model_rows: dict[str, list[list[Any]]] = defaultdict(list)
    decisions = []
    critical = []
    for model in MODEL_ORDER:
        names = model_names(root, model)
        counts = class_split_counts(root, model)
        statuses: list[str] = []
        for class_id, class_name in sorted(names.items()):
            row_counts = counts.get(class_id, {})
            train_boxes = int(row_counts.get("train_boxes", 0))
            val_boxes = int(row_counts.get("val_boxes", 0))
            test_boxes = int(row_counts.get("test_boxes", 0))
            total_boxes = train_boxes + val_boxes + test_boxes
            train_images = int(row_counts.get("train_images", 0))
            val_images = int(row_counts.get("val_images", 0))
            status = coverage_status(total_boxes, val_boxes)
            statuses.append(status)
            action = action_for_class(model, class_name, status, total_boxes, val_boxes)
            out_row = [
                model,
                class_id,
                class_name,
                train_images,
                train_boxes,
                val_images,
                val_boxes,
                int(row_counts.get("test_images", 0)),
                test_boxes,
                total_boxes,
                status,
                action,
            ]
            rows.append(out_row)
            per_model_rows[model].append(out_row)
            if (model, class_name) in {
                ("m1_uav_rgb_general", "vehicle"),
                ("m7_solar", "shadow"),
                ("m7_solar", "panel_soiling"),
            }:
                critical.append(out_row)
        decisions.append([model, model_demo_decision(model, statuses), ", ".join(sorted(set(statuses)))])
    text_lines = [
        "# v0.3 Class Coverage Final",
        "",
        f"Generated: {now_utc()}",
        "",
        "Coverage status rules: `supported` means total boxes >= 500 and validation boxes > 0; `weak_supported` means 200 <= boxes < 500 or validation is missing; `very_weak` means 1 <= boxes < 200; `not_supported` means boxes = 0.",
        "",
        "## Critical Checks",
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
                "decision",
            ],
            critical,
        ),
        "",
        "## Model Decisions",
        "",
        markdown_table(["model", "demo_or_round4_decision", "statuses_present"], decisions),
        "",
        "## Full Class Coverage",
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
                "decision",
            ],
            rows,
        ),
    ]
    report_path = root / "reports" / "v03_class_coverage_final.md"
    report_path.write_text("\n".join(text_lines) + "\n", encoding="utf-8")
    return {"rows": rows, "per_model_rows": per_model_rows, "decisions": decisions, "report": report_path}


def action_for_class(model: str, class_name: str, status: str, total_boxes: int, val_boxes: int) -> str:
    if status == "not_supported":
        return "do_not_claim_supported; collect/remap bbox data before training"
    if status == "very_weak":
        return "demo_only_with_review; collect more bbox data before production"
    if status == "weak_supported":
        return "supported_for_internal_demo; prioritize in Round4 and manual review"
    if val_boxes <= 0:
        return "not_validated; rebuild split before claim"
    if model == "m7_solar" and class_name == "panel_soiling":
        return "bbox coverage is sufficient; keep true dust/dirt/bird-drop provenance in data report"
    return "supported_for_demo_candidate"


def chosen_artifact(root: Path, model: str) -> tuple[str, Path, Path, Path, Path]:
    for subdir in MODEL_ARTIFACT_PRIORITY.get(model, ["round3", "formal", "round2", ""]):
        base = root / "weights" / model / subdir if subdir else root / "weights" / model
        best_pt = base / "best.pt"
        best_onnx = base / "best.onnx"
        data_yaml = base / "data.yaml"
        classes_txt = base / "classes.txt"
        if best_pt.exists():
            return subdir or "legacy", best_pt, best_onnx, data_yaml, classes_txt
    return "", Path(), Path(), Path(), Path()


def parse_inventory_metrics(root: Path) -> dict[str, dict[str, str]]:
    path = root / "reports" / "final_model_inventory_v03.md"
    if not path.exists():
        return {}
    result: dict[str, dict[str, str]] = {}
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if not line.startswith("| "):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 15 or cells[0] in {"model", "---"}:
            continue
        result[cells[0]] = {
            "round3_status": cells[1],
            "artifact_set": cells[2],
            "train_images": cells[3],
            "val_images": cells[4],
            "train_val_boxes": cells[5],
            "class_count": cells[6],
            "best_pt": cells[7],
            "onnx": cells[8],
            "mAP50": cells[9],
            "mAP50-95": cells[10],
            "decision": cells[14],
        }
    return result


def copytree_filtered(src: Path, dst: Path) -> None:
    if not src.exists():
        return
    def ignore(_: str, names: list[str]) -> set[str]:
        return {name for name in names if name == "local_credentials.env" or name.endswith(".cache")}
    shutil.copytree(src, dst, dirs_exist_ok=True, ignore=ignore)


def freeze_release(root: Path, coverage: dict[str, Any]) -> Path:
    release = root / "releases" / RELEASE_NAME
    release.mkdir(parents=True, exist_ok=True)
    copytree_filtered(root / "weights", release / "weights")
    copytree_filtered(root / "configs", release / "configs")
    reports_out = release / "reports"
    reports_out.mkdir(parents=True, exist_ok=True)
    for report in RELEASE_REPORTS + ["v03_class_coverage_final.md", "m1_vehicle_taxonomy_diagnosis.md"]:
        src = root / "reports" / report
        if src.exists():
            shutil.copy2(src, reports_out / report)
    checksum_rows = []
    for path in sorted(release.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".pt", ".onnx"}:
            checksum_rows.append(f"{sha256(path)}  {path.relative_to(release)}")
    (release / "SHA256SUMS.txt").write_text("\n".join(checksum_rows) + ("\n" if checksum_rows else ""), encoding="utf-8")
    write_release_readme(root, release, coverage)
    return release


def write_release_readme(root: Path, release: Path, coverage: dict[str, Any]) -> None:
    metrics = parse_inventory_metrics(root)
    rows = []
    weak_rows = []
    for model in MODEL_ORDER:
        artifact_set, best_pt, best_onnx, _, _ = chosen_artifact(root, model)
        model_rows = coverage["per_model_rows"].get(model, [])
        weak = [f"{row[2]}={row[10]}" for row in model_rows if row[10] != "supported"]
        rows.append(
            [
                model,
                artifact_set,
                metrics.get(model, {}).get("train_images", ""),
                metrics.get(model, {}).get("val_images", ""),
                metrics.get(model, {}).get("mAP50", ""),
                metrics.get(model, {}).get("mAP50-95", ""),
                str(best_pt.relative_to(root)) if best_pt else "",
                str(best_onnx.relative_to(root)) if best_onnx.exists() else "",
                MODEL_NOTES.get(model, ""),
            ]
        )
        weak_rows.append([model, ", ".join(weak) if weak else "none"])
    text = [
        "# v0.3 Round3 Release",
        "",
        f"Generated: {now_utc()}",
        "",
        "This directory freezes the current Round3 deliverable. It intentionally excludes `configs/local_credentials.env`; credentials stay only in the project-local private file.",
        "",
        "## Contents",
        "",
        "- `weights/`: selected PT/ONNX artifacts and metadata.",
        "- `configs/`: model configs and runtime GPU policy, with local credentials excluded.",
        "- `reports/`: key inventory, monitoring, coverage, and action reports.",
        "- `SHA256SUMS.txt`: checksums for every `.pt` and `.onnx` artifact in this release.",
        "",
        "## Model Inventory",
        "",
        markdown_table(
            ["model", "artifact_set", "train_images", "val_images", "mAP50", "mAP50-95", "best_pt", "onnx", "note"],
            rows,
        ),
        "",
        "## Weak Or Unsupported Classes",
        "",
        markdown_table(["model", "classes_not_supported"], weak_rows),
        "",
        "## Deployment Position",
        "",
        "- PT and ONNX are frozen for deployment evaluation.",
        "- TensorRT engine is not included because the current plan keeps TensorRT out of v0.3 deliverables.",
        "- `m1_uav_rgb_general/vehicle` and `m7_solar/shadow` must not be claimed as supported in product material.",
    ]
    (release / "README.md").write_text("\n".join(text) + "\n", encoding="utf-8")


def source_class_counts(raw_root: Path) -> dict[str, dict[str, int]]:
    result = {}
    for data_yaml in sorted(raw_root.rglob("data.yaml")):
        try:
            data = load_yaml(data_yaml)
        except Exception:
            continue
        names = data.get("names", {})
        if isinstance(names, list):
            names_by_id = {idx: str(name) for idx, name in enumerate(names)}
        else:
            names_by_id = {int(idx): str(name) for idx, name in names.items()}
        counts: Counter[int] = Counter()
        for label in data_yaml.parent.rglob("labels/*.txt"):
            for line in label.read_text(encoding="utf-8", errors="ignore").splitlines():
                parsed = parse_label_row(line)
                if parsed is not None:
                    counts[parsed[0]] += 1
        result[str(data_yaml.parent)] = {names_by_id.get(idx, str(idx)): count for idx, count in sorted(counts.items())}
    return result


def diagnose_m1(root: Path) -> Path:
    model = "m1_uav_rgb_general"
    names = model_names(root, model)
    counts = class_split_counts(root, model)
    coverage_rows = []
    for class_id, name in sorted(names.items()):
        total = int(counts.get(class_id, {}).get("total_boxes", 0))
        val = int(counts.get(class_id, {}).get("val_boxes", 0))
        coverage_rows.append([class_id, name, total, val, coverage_status(total, val)])

    raw_counts = source_class_counts(root / "raw" / "roboflow")
    m1_raw_rows = []
    for raw_path, class_counts in raw_counts.items():
        if "/m1_" not in raw_path:
            continue
        interesting = {name: count for name, count in class_counts.items() if any(token in name.lower() for token in ["vehicle", "truck", "car", "bus", "loader", "excavator"])}
        if interesting:
            m1_raw_rows.append([raw_path.replace(str(root) + "/", ""), json.dumps(interesting, ensure_ascii=False, sort_keys=True)])

    selected = root / "reports" / "round3_batch3_m1_selected_datasets.md"
    selected_text = selected.read_text(encoding="utf-8", errors="ignore").strip() if selected.exists() else "Missing selected dataset report."

    diagnosis = [
        "# M1 Vehicle Taxonomy Diagnosis",
        "",
        f"Generated: {now_utc()}",
        "",
        "## Finding",
        "",
        "`vehicle=0` is not just a raw-data absence. It is a taxonomy and mapping issue:",
        "",
        "- M1 contains both a generic parent class `vehicle` and fine-grained classes `car`, `truck`, `bus`, `engineering_vehicle`, `excavator`, and `dump_truck`.",
        "- Existing activated data already has large fine-grained vehicle coverage: car/truck/bus are supported, and engineering_vehicle/excavator/dump_truck were added in Round3.",
        "- Round3 selected M1 sources did not intentionally populate the generic `vehicle` class. One source (`m1_construction_equipment`) contains source class `Vehicle`, but that candidate mapping omitted generic vehicle; another source (`m1_excavators`) contains `dump truck`, but that source was not mapped to M1 `dump_truck` in that candidate.",
        "- Therefore the root cause is a combination of hierarchical class conflict and missed/withheld mappings, not a YOLO training failure.",
        "",
        "## Current M1 Coverage",
        "",
        markdown_table(["class_id", "class", "total_boxes", "val_boxes", "coverage_status"], coverage_rows),
        "",
        "## Relevant Source-Class Evidence",
        "",
        markdown_table(["raw_dataset", "source_class_counts"], m1_raw_rows) if m1_raw_rows else "No raw M1 source counts found.",
        "",
        "## Round3 Selected M1 Sources",
        "",
        selected_text,
        "",
        "## Recommendation",
        "",
        "Do not immediately retrain M1 with the current class table. First choose one taxonomy:",
        "",
        "### Plan A: Coarse M1 Mapping",
        "",
        "Use M1 as UAV coarse object detector: `person`, `vehicle`, `boat`, `engineering_vehicle`, `vendor_cart` plus any domain-specific non-overlapping classes. Remap `car`, `truck`, `bus`, `van`, `motorcycle`, and generic `Vehicle` into M1 `vehicle`. Keep M5 as the road/municipal fine-grained model. This requires rebuilding the M1 dataset and retraining `round31_m1_uav_rgb_general`.",
        "",
        "### Plan B: Fine M1 Without Generic Vehicle",
        "",
        "Remove or retire M1 `vehicle` and keep concrete classes: `car`, `truck`, `bus`, `boat`, `engineering_vehicle`, `excavator`, `dump_truck`, `vendor_cart`. This avoids parent/child conflict and matches the data that is already present. It requires a config/class-map version bump before retraining or deployment.",
        "",
        "### Minimal Mapping Repair If Taxonomy Is Kept Temporarily",
        "",
        "If the current class table must remain unchanged for compatibility, map only explicit generic source `Vehicle` to class 1 and do not map `car/truck/bus/dump_truck` into `vehicle`. This will still leave `vehicle` weak and semantically inconsistent, so it should not be treated as production support.",
    ]
    path = root / "reports" / "m1_vehicle_taxonomy_diagnosis.md"
    path.write_text("\n".join(diagnosis) + "\n", encoding="utf-8")
    return path


def model_status_for_deploy(model: str, class_rows: list[list[Any]]) -> str:
    if not class_rows:
        return "not_supported"
    statuses = [row[10] for row in class_rows]
    if model == "m7_solar":
        return "cold_start"
    if "not_supported" in statuses or "very_weak" in statuses:
        return "demo_only"
    if model in PRODUCTION_MODEL_CANDIDATES:
        return "production_candidate"
    if model in DEMO_MODEL_CANDIDATES:
        return "demo_only"
    return "demo_only"


def generate_deploy_config(root: Path, coverage: dict[str, Any]) -> Path:
    deploy = root / "deploy" / "v0.3_round3"
    deploy.mkdir(parents=True, exist_ok=True)
    registry = {"version": "v0.3_round3", "generated": now_utc(), "gpu_policy": "single-host-gpu-0-only", "models": []}
    thresholds = {"version": "v0.3_round3", "default_iou": 0.7, "models": {}}
    class_map = {"version": "v0.3_round3", "classes": []}
    metrics = parse_inventory_metrics(root)
    for model in MODEL_ORDER:
        artifact_set, best_pt, best_onnx, data_yaml, classes_txt = chosen_artifact(root, model)
        rows = coverage["per_model_rows"].get(model, [])
        status = model_status_for_deploy(model, rows)
        recipe = TRAIN_RECIPES.get(model, {})
        conf = 0.25 if status in {"production_candidate", "demo_only"} else 0.35
        registry["models"].append(
            {
                "model_id": f"{model}_{artifact_set or 'missing'}",
                "model_group": model,
                "version": "v0.3_round3",
                "artifact_set": artifact_set,
                "artifact_path_pt": str(best_pt) if best_pt else "",
                "artifact_path_onnx": str(best_onnx) if best_onnx.exists() else "",
                "data_yaml": str(data_yaml) if data_yaml.exists() else str(root / "configs" / f"{model}.yaml"),
                "classes_txt": str(classes_txt) if classes_txt.exists() else "",
                "imgsz": recipe.get("imgsz", ""),
                "recommended_conf": conf,
                "recommended_iou": 0.7,
                "status": status,
                "mAP50": metrics.get(model, {}).get("mAP50", ""),
                "mAP50_95": metrics.get(model, {}).get("mAP50-95", ""),
            }
        )
        per_class = {}
        for row in rows:
            class_status = row[10]
            class_conf = conf
            if class_status in {"weak_supported", "very_weak"}:
                class_conf = max(conf, 0.35)
            if class_status == "not_supported":
                class_conf = 0.99
            per_class[str(row[2])] = {
                "class_id": row[1],
                "coverage_status": class_status,
                "recommended_conf": class_conf,
                "higher_review_priority": class_status != "supported",
            }
            class_map["classes"].append(
                {
                    "business_class_name": row[2],
                    "model_class_name": row[2],
                    "model_group": model,
                    "class_id": row[1],
                    "supported": class_status == "supported",
                    "coverage_status": class_status,
                    "train_boxes": row[4],
                    "val_boxes": row[6],
                    "total_boxes": row[9],
                }
            )
        thresholds["models"][model] = {"default_conf": conf, "default_iou": 0.7, "classes": per_class}

    try:
        import yaml
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("PyYAML is required for deploy config generation") from exc
    (deploy / "model_registry.yaml").write_text(yaml.safe_dump(registry, allow_unicode=True, sort_keys=False), encoding="utf-8")
    (deploy / "threshold_config.yaml").write_text(yaml.safe_dump(thresholds, allow_unicode=True, sort_keys=False), encoding="utf-8")
    (deploy / "class_map.json").write_text(json.dumps(class_map, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    deploy_readme = [
        "# v0.3 Round3 Deploy Config",
        "",
        f"Generated: {now_utc()}",
        "",
        "This directory contains deployment-prep metadata only. It does not start services and does not export TensorRT engines.",
        "",
        "## Files",
        "",
        "- `model_registry.yaml`: artifact paths, image sizes, metrics, and model-level deployment status.",
        "- `threshold_config.yaml`: default and per-class confidence recommendations.",
        "- `class_map.json`: class-level support status from `reports/v03_class_coverage_final.md`.",
        "",
        "## Status Notes",
        "",
        "- `production_candidate` means the model can proceed to controlled field validation, not unrestricted production.",
        "- `demo_only` means useful for demos or internal evaluation with manual review.",
        "- `cold_start` means core gaps remain; M7 is cold-start because `shadow` is very weak.",
        "- `not_supported` classes use high confidence placeholders and must not be claimed as supported.",
        "",
        "TensorRT is intentionally not generated for v0.3; PT and ONNX are the deployable artifacts for this checkpoint.",
    ]
    (deploy / "README.md").write_text("\n".join(deploy_readme) + "\n", encoding="utf-8")
    return deploy


def write_completion_summary(root: Path, release: Path, coverage: dict[str, Any], deploy: Path, m1_report: Path) -> Path:
    path = root / "reports" / "develop0501_completion_summary.md"
    rows = [
        ["v0.3 release freeze", str(release), "done"],
        ["final class coverage", str(coverage["report"]), "done"],
        ["M1 vehicle diagnosis", str(m1_report), "done"],
        ["deploy config", str(deploy), "done"],
    ]
    path.write_text(
        "\n".join(
            [
                "# develop0501 Completion Summary",
                "",
                f"Generated: {now_utc()}",
                "",
                markdown_table(["item", "path", "status"], rows),
                "",
                "M7 Round3.1 data probing/training is tracked separately in `reports/m7_round31_data_report.md`, `reports/m7_round31_need_user_action.md`, and if training runs, `reports/final_model_inventory_v031.md`.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate develop0501 release, coverage, diagnosis, and deploy deliverables.")
    parser.add_argument("--all", action="store_true", help="Generate all deliverables.")
    args = parser.parse_args()
    root = ensure_project_dirs(project_root())
    coverage = build_coverage(root)
    m1_report = diagnose_m1(root)
    release = freeze_release(root, coverage)
    deploy = generate_deploy_config(root, coverage)
    summary = write_completion_summary(root, release, coverage, deploy, m1_report)
    print(coverage["report"])
    print(m1_report)
    print(release)
    print(deploy)
    print(summary)


if __name__ == "__main__":
    main()
