from __future__ import annotations

import argparse
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from project_utils import MODEL_ORDER, TRAIN_RECIPES, count_split, ensure_project_dirs, load_yaml, markdown_table, project_root, write_report


METRIC_PATTERNS = {
    "precision": re.compile(r"precision[:=]\s*([0-9.]+)", re.IGNORECASE),
    "recall": re.compile(r"recall[:=]\s*([0-9.]+)", re.IGNORECASE),
    "mAP50": re.compile(r"mAP50(?:\([^)]+\))?[:=]\s*([0-9.]+)", re.IGNORECASE),
    "mAP50-95": re.compile(r"mAP50-95[:=]\s*([0-9.]+)", re.IGNORECASE),
}
YOLO_ALL_ROW = re.compile(r"^\s*all\s+\d+\s+\d+\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)", re.MULTILINE)


def train_run_name(model: str, prefix: str = "", suffix: str = "") -> str:
    return f"{prefix}{model}{suffix}"


def best_weight(root: Path, run_name: str) -> Path:
    return root / "runs" / "train" / run_name / "weights" / "best.pt"


def export_command(root: Path, model: str, run_name: str, imgsz: int | None = None) -> list[str]:
    recipe = TRAIN_RECIPES[model]
    return [
        "yolo",
        "export",
        f"model={best_weight(root, run_name)}",
        "format=onnx",
        f"imgsz={imgsz or recipe['imgsz']}",
        "dynamic=True",
        "simplify=True",
    ]


def val_command(root: Path, model: str, run_name: str, device: str, data_yaml: Path | None = None, imgsz: int | None = None) -> list[str]:
    recipe = TRAIN_RECIPES[model]
    return [
        "yolo",
        "detect",
        "val",
        f"model={best_weight(root, run_name)}",
        f"data={data_yaml or root / 'configs' / f'{model}.yaml'}",
        f"imgsz={imgsz or recipe['imgsz']}",
        f"device={device}",
        f"project={root / 'runs' / 'val'}",
        f"name={run_name}_val",
        "exist_ok=True",
    ]


def parse_metrics(text: str) -> dict[str, str]:
    values = {}
    for key, pattern in METRIC_PATTERNS.items():
        match = pattern.search(text)
        values[key] = match.group(1) if match else ""
    all_row = YOLO_ALL_ROW.search(text)
    if all_row:
        values["precision"], values["recall"], values["mAP50"], values["mAP50-95"] = all_row.groups()
    return values


def resolve_path(root: Path, value: str | None) -> Path | None:
    if not value:
        return None
    path = Path(value)
    return path if path.is_absolute() else root / path


def dataset_split_counts_from_yaml(data_yaml: Path, split: str) -> dict[str, int]:
    data = load_yaml(data_yaml)
    dataset_root = Path(str(data.get("path", "")))
    if not dataset_root.is_absolute():
        dataset_root = (data_yaml.parent / dataset_root).resolve()
    split_value = data.get(split)
    if not split_value:
        return {"images": 0, "labels": 0, "non_empty_labels": 0, "boxes": 0}
    image_dir = Path(str(split_value))
    if not image_dir.is_absolute():
        image_dir = dataset_root / image_dir
    if "images" in image_dir.parts:
        parts = list(image_dir.parts)
        parts[parts.index("images")] = "labels"
        label_dir = Path(*parts)
    else:
        label_dir = dataset_root / "labels" / split
    suffixes = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
    images = [p for p in image_dir.rglob("*") if p.is_file() and p.suffix.lower() in suffixes] if image_dir.exists() else []
    labels = [p for p in label_dir.rglob("*.txt") if p.is_file()] if label_dir.exists() else []
    boxes = 0
    non_empty = 0
    for label in labels:
        rows = [line for line in label.read_text(encoding="utf-8", errors="ignore").splitlines() if line.strip()]
        if rows:
            non_empty += 1
            boxes += len(rows)
    return {"images": len(images), "labels": len(labels), "non_empty_labels": non_empty, "boxes": boxes}


def write_classes_file(root: Path, model: str, out_dir: Path, data_yaml: Path | None = None) -> None:
    names = load_yaml(data_yaml or root / "configs" / f"{model}.yaml").get("names", {})
    rows = []
    for idx, name in sorted(names.items(), key=lambda item: int(item[0])):
        rows.append(f"{idx},{name}")
    (out_dir / "classes.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")


def copy_inventory_weights(root: Path, model: str, run_name: str, weights_subdir: str, data_yaml: Path | None = None) -> tuple[str, str]:
    weight = best_weight(root, run_name)
    if not weight.exists():
        return "", ""
    out_dir = root / "weights" / model
    if weights_subdir:
        out_dir = out_dir / weights_subdir
    out_dir.mkdir(parents=True, exist_ok=True)
    pt_out = out_dir / "best.pt"
    shutil.copy2(weight, pt_out)
    last_source = weight.with_name("last.pt")
    if last_source.exists():
        shutil.copy2(last_source, out_dir / "last.pt")
    onnx_source = weight.with_suffix(".onnx")
    onnx_out = out_dir / "best.onnx"
    if onnx_source.exists():
        shutil.copy2(onnx_source, onnx_out)
    run_dir = root / "runs" / "train" / run_name
    for metadata_name in ["args.yaml", "results.csv"]:
        metadata = run_dir / metadata_name
        if metadata.exists():
            shutil.copy2(metadata, out_dir / metadata_name)
    source_data_yaml = data_yaml or root / "configs" / f"{model}.yaml"
    if source_data_yaml.exists():
        shutil.copy2(source_data_yaml, out_dir / "data.yaml")
    write_classes_file(root, model, out_dir, source_data_yaml)
    return str(pt_out), str(onnx_out) if onnx_out.exists() else ""


def scene_coverage(root: Path, model: str) -> str:
    mapping = load_yaml(root / "configs" / "scene_model_mapping.yaml").get("scenes", [])
    names = [row["algorithm_name"] for row in mapping if model in row.get("recommended_models", [])]
    return ", ".join(names)


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate trained YOLO models, export ONNX, and write inventory reports.")
    parser.add_argument("--models", nargs="+", default=MODEL_ORDER)
    parser.add_argument("--execute", action="store_true", help="Actually run validation/export. Default writes an inventory plan.")
    parser.add_argument("--device", default="0")
    parser.add_argument("--run-prefix", default="", help="Prefix of Ultralytics run names to validate/export.")
    parser.add_argument("--run-suffix", default="", help="Suffix of Ultralytics run names to validate/export.")
    parser.add_argument("--run-name-override", default="", help="Exact run name to use. Only valid with one model.")
    parser.add_argument("--data-yaml-override", default="", help="Use this data YAML instead of configs/<model>.yaml. Only valid with one model.")
    parser.add_argument("--imgsz-override", type=int, default=0, help="Override recipe image size for validation/export.")
    parser.add_argument("--weights-subdir", default="", help="Optional subdirectory under weights/<model>/ for copied artifacts.")
    parser.add_argument("--log-dir", default="logs", help="Directory for validation/export logs, relative to project root unless absolute.")
    parser.add_argument("--validation-report-name", default="validation_summary.md")
    parser.add_argument("--inventory-report-name", default="final_model_inventory.md")
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    validation_rows = []
    inventory_rows = []

    if args.execute and not shutil.which("yolo"):
        raise SystemExit("The `yolo` executable was not found. Install ultralytics before validation/export.")
    if args.run_name_override and len(args.models) != 1:
        raise SystemExit("--run-name-override requires exactly one model.")
    if args.data_yaml_override and len(args.models) != 1:
        raise SystemExit("--data-yaml-override requires exactly one model.")
    log_dir = resolve_path(root, args.log_dir) or (root / "logs")
    log_dir.mkdir(parents=True, exist_ok=True)

    for model in args.models:
        if model not in MODEL_ORDER:
            continue
        run_name = args.run_name_override or train_run_name(model, args.run_prefix, args.run_suffix)
        data_yaml = resolve_path(root, args.data_yaml_override) if args.data_yaml_override else root / "configs" / f"{model}.yaml"
        imgsz = args.imgsz_override or TRAIN_RECIPES[model]["imgsz"]
        weight = best_weight(root, run_name)
        if args.data_yaml_override:
            counts_train = dataset_split_counts_from_yaml(data_yaml, "train")
            counts_val = dataset_split_counts_from_yaml(data_yaml, "val")
        else:
            counts_train = count_split(root, model, "train")
            counts_val = count_split(root, model, "val")
        class_count = len(load_yaml(data_yaml).get("names", {}))
        metrics = {"precision": "", "recall": "", "mAP50": "", "mAP50-95": ""}
        status = "missing_weight"
        val_text = ""

        if weight.exists() and args.execute:
            val_proc = subprocess.run(val_command(root, model, run_name, args.device, data_yaml, imgsz), text=True, capture_output=True, check=False)
            val_text = (val_proc.stdout or "") + "\n" + (val_proc.stderr or "")
            (log_dir / f"{run_name}_val.log").write_text(val_text, encoding="utf-8")
            metrics = parse_metrics(val_text)
            export_proc = subprocess.run(export_command(root, model, run_name, imgsz), text=True, capture_output=True, check=False)
            (log_dir / f"{run_name}_export.log").write_text((export_proc.stdout or "") + "\n" + (export_proc.stderr or ""), encoding="utf-8")
            status = "ok" if val_proc.returncode == 0 and export_proc.returncode == 0 else f"failed:val={val_proc.returncode},export={export_proc.returncode}"
        elif weight.exists():
            status = "planned"

        pt_path, onnx_path = copy_inventory_weights(root, model, run_name, args.weights_subdir, data_yaml) if weight.exists() else ("", "")
        validation_rows.append([model, run_name, status, metrics["precision"], metrics["recall"], metrics["mAP50"], metrics["mAP50-95"], str(weight)])
        inventory_rows.append(
            [
                model,
                run_name,
                scene_coverage(root, model),
                counts_train["images"],
                counts_val["images"],
                class_count,
                pt_path,
                onnx_path,
                metrics["mAP50"],
                metrics["mAP50-95"],
                "low_data_or_not_trained" if not weight.exists() else status,
            ]
        )

    write_report(
        root,
        args.validation_report_name,
        "\n".join(
            [
                "# Validation Summary",
                "",
                f"Generated: {now}",
                f"Execute mode: `{args.execute}`",
                "",
                markdown_table(["model", "run_name", "status", "precision", "recall", "mAP50", "mAP50-95", "weight"], validation_rows),
            ]
        ),
    )
    write_report(
        root,
        args.inventory_report_name,
        "\n".join(
            [
                "# Final Model Inventory",
                "",
                f"Generated: {now}",
                "",
                markdown_table(
                    [
                        "model",
                        "run_name",
                        "covered_algorithms",
                        "train_images",
                        "val_images",
                        "class_count",
                        "best_pt",
                        "onnx",
                        "mAP50",
                        "mAP50-95",
                        "current_risk",
                    ],
                    inventory_rows,
                ),
            ]
        ),
    )
    print(root / "reports" / args.validation_report_name)
    print(root / "reports" / args.inventory_report_name)


if __name__ == "__main__":
    main()
