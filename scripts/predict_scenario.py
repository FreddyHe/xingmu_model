from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path
from typing import Any

from deploy_runtime import (
    apply_runtime_gpu_policy,
    artifact_path,
    class_names_to_ids,
    device_for_backend,
    discover_sources,
    load_registry,
    load_router,
    load_thresholds,
    model_classes,
    result_detections,
    resolve_model,
    threshold_for_model,
)


apply_runtime_gpu_policy()

import cv2  # noqa: E402
from ultralytics import YOLO  # noqa: E402


def write_label_file(path: Path, detections: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for det in detections:
        xywhn = det["xywhn"]
        rows.append(
            f"{det['class_id']} {xywhn[0]:.6f} {xywhn[1]:.6f} {xywhn[2]:.6f} {xywhn[3]:.6f} {det['confidence']:.6f}"
        )
    path.write_text("\n".join(rows) + ("\n" if rows else ""), encoding="utf-8")


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def predict_images(
    yolo: YOLO,
    images: list[Path],
    output: Path,
    model_meta: dict[str, Any],
    classes: dict[int, str],
    class_ids: list[int] | None,
    conf: float,
    iou: float,
    imgsz: int,
    device: str,
    backend: str,
) -> list[dict[str, Any]]:
    summary: list[dict[str, Any]] = []
    if not images:
        return summary
    image_out = output / "images"
    label_out = output / "labels"
    json_out = output / "json"
    image_out.mkdir(parents=True, exist_ok=True)
    label_out.mkdir(parents=True, exist_ok=True)
    json_out.mkdir(parents=True, exist_ok=True)

    for result in yolo.predict(
        source=[str(path) for path in images],
        imgsz=imgsz,
        conf=conf,
        iou=iou,
        classes=class_ids,
        device=device,
        stream=True,
        save=False,
        verbose=False,
    ):
        source_path = Path(result.path)
        detections = result_detections(result, classes)
        annotated = result.plot()
        stem = source_path.stem
        out_image = image_out / f"{stem}_pred.jpg"
        out_label = label_out / f"{stem}.txt"
        out_json = json_out / f"{stem}.json"
        cv2.imwrite(str(out_image), annotated)
        write_label_file(out_label, detections)
        payload = {
            "model_group": model_meta.get("model_group"),
            "model_id": model_meta.get("model_id"),
            "backend": backend,
            "source": str(source_path),
            "output_image": str(out_image),
            "detections": detections,
        }
        write_json(out_json, payload)
        for det in detections:
            summary.append(
                {
                    "media_type": "image",
                    "source": str(source_path),
                    "frame": "",
                    "class_id": det["class_id"],
                    "class_name": det["class_name"],
                    "confidence": det["confidence"],
                    "xyxy": json.dumps(det["xyxy"]),
                    "output": str(out_image),
                }
            )
        if not detections:
            summary.append(
                {
                    "media_type": "image",
                    "source": str(source_path),
                    "frame": "",
                    "class_id": "",
                    "class_name": "",
                    "confidence": "",
                    "xyxy": "",
                    "output": str(out_image),
                }
            )
    return summary


def video_meta(path: Path) -> tuple[float, int, int]:
    capture = cv2.VideoCapture(str(path))
    fps = capture.get(cv2.CAP_PROP_FPS) or 25.0
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    capture.release()
    return fps, width, height


def predict_videos(
    yolo: YOLO,
    videos: list[Path],
    output: Path,
    model_meta: dict[str, Any],
    classes: dict[int, str],
    class_ids: list[int] | None,
    conf: float,
    iou: float,
    imgsz: int,
    device: str,
    backend: str,
) -> list[dict[str, Any]]:
    summary: list[dict[str, Any]] = []
    if not videos:
        return summary
    video_out = output / "videos"
    label_out = output / "labels"
    json_out = output / "json"
    video_out.mkdir(parents=True, exist_ok=True)
    label_out.mkdir(parents=True, exist_ok=True)
    json_out.mkdir(parents=True, exist_ok=True)

    for video in videos:
        fps, width, height = video_meta(video)
        out_video = video_out / f"{video.stem}_pred.mp4"
        writer: cv2.VideoWriter | None = None
        all_frames: list[dict[str, Any]] = []
        for frame_idx, result in enumerate(
            yolo.predict(
                source=str(video),
                imgsz=imgsz,
                conf=conf,
                iou=iou,
                classes=class_ids,
                device=device,
                stream=True,
                save=False,
                verbose=False,
            )
        ):
            annotated = result.plot()
            if writer is None:
                height_out, width_out = annotated.shape[:2]
                width = width or width_out
                height = height or height_out
                writer = cv2.VideoWriter(
                    str(out_video),
                    cv2.VideoWriter_fourcc(*"mp4v"),
                    fps,
                    (width_out, height_out),
                )
            writer.write(annotated)
            detections = result_detections(result, classes)
            write_label_file(label_out / f"{video.stem}_{frame_idx:06d}.txt", detections)
            frame_payload = {
                "frame": frame_idx,
                "detections": detections,
            }
            all_frames.append(frame_payload)
            for det in detections:
                summary.append(
                    {
                        "media_type": "video",
                        "source": str(video),
                        "frame": frame_idx,
                        "class_id": det["class_id"],
                        "class_name": det["class_name"],
                        "confidence": det["confidence"],
                        "xyxy": json.dumps(det["xyxy"]),
                        "output": str(out_video),
                    }
                )
        if writer:
            writer.release()
        payload = {
            "model_group": model_meta.get("model_group"),
            "model_id": model_meta.get("model_id"),
            "backend": backend,
            "source": str(video),
            "output_video": str(out_video),
            "frames": all_frames,
        }
        write_json(json_out / f"{video.stem}.json", payload)
    return summary


def write_summary(output: Path, rows: list[dict[str, Any]]) -> None:
    path = output / "summary.csv"
    fieldnames = ["media_type", "source", "frame", "class_id", "class_name", "confidence", "xyxy", "output"]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a deployed Xingmu model by business scenario or model group.")
    parser.add_argument("--scenario", required=True, help="Model group, model_id, scene id, or algorithm name.")
    parser.add_argument("--source", required=True, help="Image file, image folder, or video file.")
    parser.add_argument("--output", required=True, help="Output directory for annotated media and result files.")
    parser.add_argument("--backend", choices=["pt", "onnx"], default="pt")
    parser.add_argument("--registry", default="deploy/v0.3.1_full/model_registry.yaml")
    parser.add_argument("--router", default="deploy/v0.3.1_full/scenario_router.yaml")
    parser.add_argument("--thresholds", default="deploy/v0.3.1_full/threshold_config.yaml")
    parser.add_argument("--classes", help="Optional comma-separated class names or ids.")
    parser.add_argument("--conf", type=float, help="Override confidence threshold.")
    parser.add_argument("--iou", type=float, help="Override IoU threshold.")
    parser.add_argument("--imgsz", type=int, help="Override image size.")
    parser.add_argument("--device", default=os.environ.get("YOLO_DEVICE", "0"))
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    registry = load_registry(root / args.registry)
    router = load_router(root / args.router)
    thresholds = load_thresholds(root / args.thresholds)
    model_meta = resolve_model(args.scenario, registry, router)
    classes = model_classes(model_meta)
    class_ids = class_names_to_ids(classes, args.classes)
    conf, iou = threshold_for_model(thresholds, str(model_meta["model_group"]))
    if args.conf is not None:
        conf = args.conf
    if args.iou is not None:
        iou = args.iou
    imgsz = int(args.imgsz or model_meta.get("imgsz") or 640)

    source = Path(args.source).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    images, videos = discover_sources(source)
    if not images and not videos:
        raise RuntimeError(f"No supported images or videos found under {source}")

    weight = artifact_path(model_meta, args.backend)
    runtime_device = device_for_backend(args.backend, args.device)
    yolo = YOLO(str(weight))
    summary = []
    summary.extend(
        predict_images(
            yolo,
            images,
            output,
            model_meta,
            classes,
            class_ids,
            conf,
            iou,
            imgsz,
            runtime_device,
            args.backend,
        )
    )
    summary.extend(
        predict_videos(
            yolo,
            videos,
            output,
            model_meta,
            classes,
            class_ids,
            conf,
            iou,
            imgsz,
            runtime_device,
            args.backend,
        )
    )
    write_summary(output, summary)
    (output / "run_meta.json").write_text(
        json.dumps(
            {
                "scenario": args.scenario,
                "model_group": model_meta.get("model_group"),
                "model_id": model_meta.get("model_id"),
                "backend": args.backend,
                "artifact": str(weight),
                "source": str(source),
                "imgsz": imgsz,
                "conf": conf,
                "iou": iou,
                "classes": class_ids,
                "device": runtime_device,
                "image_count": len(images),
                "video_count": len(videos),
                "summary_csv": str(output / "summary.csv"),
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
