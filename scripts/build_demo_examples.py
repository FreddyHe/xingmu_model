from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from deploy_runtime import (
    IMAGE_SUFFIXES,
    apply_runtime_gpu_policy,
    artifact_path,
    device_for_backend,
    load_registry,
    load_thresholds,
    load_yaml,
    model_classes,
    registry_models,
    result_detections,
    threshold_for_model,
)
from project_utils import markdown_table


apply_runtime_gpu_policy()

import cv2  # noqa: E402
from ultralytics import YOLO  # noqa: E402


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def data_yaml_root(data_yaml: Path) -> tuple[Path, dict[str, Any]]:
    data = load_yaml(data_yaml)
    root_value = Path(str(data.get("path", "")))
    if not root_value.is_absolute():
        root_value = (data_yaml.parent / root_value).resolve()
    return root_value, data


def split_dirs(data_yaml: Path, split: str) -> tuple[Path, Path]:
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


def image_for_label(image_dir: Path, label_dir: Path, label_file: Path) -> Path | None:
    try:
        relative = label_file.relative_to(label_dir)
    except ValueError:
        relative = Path(label_file.name)
    for suffix in IMAGE_SUFFIXES:
        candidate = image_dir / relative.with_suffix(suffix)
        if candidate.exists():
            return candidate
    return None


def collect_candidates(
    model_meta: dict[str, Any],
    classes: dict[int, str],
    max_candidates: int,
) -> tuple[dict[int, list[Path]], dict[Path, set[int]], dict[int, str]]:
    candidates: dict[int, list[Path]] = {class_id: [] for class_id in classes}
    by_image: dict[Path, set[int]] = defaultdict(set)
    reasons: dict[int, str] = {}
    data_yaml = Path(str(model_meta.get("data_yaml", "")))
    if not data_yaml.exists():
        return candidates, by_image, {class_id: f"missing data.yaml: {data_yaml}" for class_id in classes}
    for split in ["val", "test", "train"]:
        image_dir, label_dir = split_dirs(data_yaml, split)
        if not label_dir.exists() or not image_dir.exists():
            continue
        for label_file in sorted(label_dir.rglob("*.txt")):
            image_path = image_for_label(image_dir, label_dir, label_file)
            if image_path is None:
                continue
            present: set[int] = set()
            for raw in label_file.read_text(encoding="utf-8", errors="ignore").splitlines():
                parts = raw.split()
                if len(parts) < 5:
                    continue
                try:
                    class_id = int(float(parts[0]))
                except ValueError:
                    continue
                if class_id in classes:
                    present.add(class_id)
            for class_id in sorted(present):
                if len(candidates[class_id]) < max_candidates and image_path not in candidates[class_id]:
                    candidates[class_id].append(image_path)
                    by_image[image_path].add(class_id)
    for class_id in classes:
        if not candidates[class_id]:
            reasons[class_id] = "no labeled candidate image found in val/test/train"
    return candidates, by_image, reasons


def class_thresholds(thresholds: dict[str, Any], model_group: str, classes: dict[int, str]) -> dict[int, float]:
    result = {}
    for class_id, class_name in classes.items():
        conf, _ = threshold_for_model(thresholds, model_group, class_name)
        result[class_id] = conf
    return result


def save_example(
    root: Path,
    model_group: str,
    class_id: int,
    class_name: str,
    example_index: int,
    source: Path,
    result: Any,
    detections: list[dict[str, Any]],
    output_root: Path,
) -> dict[str, Any]:
    target = output_root / model_group / class_name
    target.mkdir(parents=True, exist_ok=True)
    base = f"{example_index:03d}"
    original_path = target / f"{base}.jpg"
    annotated_path = target / f"{base}_pred.jpg"
    json_path = target / f"{base}.json"

    image = cv2.imread(str(source))
    if image is not None:
        cv2.imwrite(str(original_path), image)
    else:
        shutil.copy2(source, original_path)
    cv2.imwrite(str(annotated_path), result.plot())

    payload = {
        "model_group": model_group,
        "target_class_id": class_id,
        "target_class_name": class_name,
        "source": str(source),
        "original": str(original_path),
        "annotated": str(annotated_path),
        "detections": detections,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "source": str(source),
        "original": str(original_path.relative_to(root)),
        "annotated": str(annotated_path.relative_to(root)),
        "json": str(json_path.relative_to(root)),
        "original_url": "/demo-data/" + str(original_path.relative_to(output_root)).replace(os.sep, "/"),
        "annotated_url": "/demo-data/" + str(annotated_path.relative_to(output_root)).replace(os.sep, "/"),
        "json_url": "/demo-data/" + str(json_path.relative_to(output_root)).replace(os.sep, "/"),
        "target_detections": [det for det in detections if det["class_id"] == class_id],
    }


def build_for_model(
    root: Path,
    model_meta: dict[str, Any],
    thresholds: dict[str, Any],
    output_root: Path,
    backend: str,
    topk: int,
    max_candidates: int,
    device: str,
) -> dict[str, Any]:
    model_group = str(model_meta.get("model_group"))
    classes = model_classes(model_meta)
    candidates, by_image, reasons = collect_candidates(model_meta, classes, max_candidates)
    thresholds_by_class = class_thresholds(thresholds, model_group, classes)
    min_conf = min(thresholds_by_class.values()) if thresholds_by_class else 0.25
    _, iou = threshold_for_model(thresholds, model_group)
    runtime_device = device_for_backend(backend, device)
    model_entry = {
        "model_group": model_group,
        "model_id": model_meta.get("model_id"),
        "backend": backend,
        "device": runtime_device,
        "classes": [],
    }
    examples: dict[int, list[dict[str, Any]]] = {class_id: [] for class_id in classes}
    missing_reason = dict(reasons)

    unique_images = sorted(by_image)
    if unique_images:
        try:
            yolo = YOLO(str(artifact_path(model_meta, backend)))
            for image_path in unique_images:
                needed = [
                    class_id
                    for class_id in by_image[image_path]
                    if len(examples[class_id]) < topk and len(candidates[class_id]) > 0
                ]
                if not needed:
                    continue
                result = yolo.predict(
                    source=str(image_path),
                    imgsz=int(model_meta.get("imgsz") or 640),
                    conf=max(min_conf - 0.01, 0.01),
                    iou=iou,
                    device=runtime_device,
                    save=False,
                    verbose=False,
                )[0]
                detections = result_detections(result, classes)
                detected_by_class: dict[int, list[dict[str, Any]]] = defaultdict(list)
                for det in detections:
                    class_id = int(det["class_id"])
                    if det["confidence"] >= thresholds_by_class.get(class_id, min_conf):
                        detected_by_class[class_id].append(det)
                for class_id in needed:
                    if class_id not in detected_by_class or len(examples[class_id]) >= topk:
                        missing_reason.setdefault(class_id, "candidate images did not pass model confidence threshold")
                        continue
                    class_name = classes[class_id]
                    examples[class_id].append(
                        save_example(
                            root=root,
                            model_group=model_group,
                            class_id=class_id,
                            class_name=class_name,
                            example_index=len(examples[class_id]) + 1,
                            source=image_path,
                            result=result,
                            detections=detections,
                            output_root=output_root,
                        )
                    )
                    if len(examples[class_id]) >= topk:
                        missing_reason.pop(class_id, None)
                if all(len(values) >= topk or not candidates[class_id] for class_id, values in examples.items()):
                    break
        except Exception as exc:
            for class_id in classes:
                if not examples[class_id]:
                    missing_reason[class_id] = f"inference failed: {exc}"

    for class_id, class_name in classes.items():
        model_entry["classes"].append(
            {
                "class_id": class_id,
                "class_name": class_name,
                "recommended_conf": thresholds_by_class.get(class_id, 0.25),
                "candidate_images": len(candidates[class_id]),
                "verified_examples": len(examples[class_id]),
                "status": "ok" if examples[class_id] else "missing",
                "reason": "" if examples[class_id] else missing_reason.get(class_id, "no verified detection"),
                "examples": examples[class_id],
            }
        )
    return model_entry


def write_report(root: Path, index: dict[str, Any]) -> Path:
    rows = []
    for model in index["models"]:
        for class_entry in model["classes"]:
            rows.append(
                [
                    model["model_group"],
                    class_entry["class_name"],
                    class_entry["candidate_images"],
                    class_entry["verified_examples"],
                    class_entry["status"],
                    class_entry["reason"],
                ]
            )
    text = "\n".join(
        [
            "# v0.3.1 Model Zoo Demo Examples",
            "",
            f"Generated: {index['generated']}",
            "",
            "Examples are included only when the corresponding released model detects the target class on that image. Missing rows are explicit and are not treated as successful demo examples.",
            "",
            markdown_table(
                ["model", "class", "candidate_images", "verified_examples", "status", "reason"],
                rows,
            ),
        ]
    )
    path = root / "reports" / "model_zoo_demo_examples_v031.md"
    path.write_text(text + "\n", encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description="Build verified class examples for the model zoo demo platform.")
    parser.add_argument("--registry", default="deploy/v0.3.1_full/model_registry.yaml")
    parser.add_argument("--thresholds", default="deploy/v0.3.1_full/threshold_config.yaml")
    parser.add_argument("--output", default="platform/platform_data/demo_examples")
    parser.add_argument("--backend", choices=["pt", "onnx"], default="pt")
    parser.add_argument("--topk", type=int, default=2)
    parser.add_argument("--max-candidates", type=int, default=80)
    parser.add_argument("--device", default=os.environ.get("YOLO_DEVICE", "0"))
    parser.add_argument("--models", help="Optional comma-separated model_group filter.")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    registry = load_registry(root / args.registry)
    thresholds = load_thresholds(root / args.thresholds)
    output_root = root / args.output
    output_root.mkdir(parents=True, exist_ok=True)
    wanted = {part.strip() for part in args.models.split(",")} if args.models else None
    index = {
        "generated": now_utc(),
        "backend": args.backend,
        "topk": args.topk,
        "max_candidates": args.max_candidates,
        "models": [],
    }
    for model_meta in registry_models(registry):
        if wanted and model_meta.get("model_group") not in wanted:
            continue
        index["models"].append(
            build_for_model(
                root=root,
                model_meta=model_meta,
                thresholds=thresholds,
                output_root=output_root,
                backend=args.backend,
                topk=max(args.topk, 1),
                max_candidates=max(args.max_candidates, 1),
                device=args.device,
            )
        )
    (output_root / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report = write_report(root, index)
    print(output_root / "index.json")
    print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
