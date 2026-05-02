from __future__ import annotations

import argparse
import csv
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from deploy_runtime import apply_runtime_gpu_policy, artifact_path, cudnn9_available, device_for_backend, load_registry, registry_models
from project_utils import markdown_table


apply_runtime_gpu_policy()

import cv2  # noqa: E402
import numpy as np  # noqa: E402
from ultralytics import YOLO  # noqa: E402


def gpu_memory_mb(index: str = "0") -> int | None:
    try:
        output = subprocess.check_output(
            [
                "nvidia-smi",
                f"--id={index}",
                "--query-gpu=memory.used",
                "--format=csv,noheader,nounits",
            ],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
    except Exception:
        return None
    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            return int(float(line))
        except ValueError:
            continue
    return None


def make_synthetic_image(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return path
    height, width = 960, 1280
    x = np.linspace(0, 255, width, dtype=np.uint8)
    y = np.linspace(0, 255, height, dtype=np.uint8)
    gradient_x = np.tile(x, (height, 1))
    gradient_y = np.tile(y[:, None], (1, width))
    image = np.stack([gradient_x, gradient_y, np.full_like(gradient_x, 96)], axis=2)
    cv2.rectangle(image, (140, 180), (460, 430), (40, 180, 220), -1)
    cv2.rectangle(image, (640, 240), (1040, 620), (220, 90, 70), -1)
    cv2.circle(image, (930, 680), 120, (40, 210, 110), -1)
    cv2.imwrite(str(path), image)
    return path


def onnx_providers() -> list[str]:
    try:
        import onnxruntime as ort

        return list(ort.get_available_providers())
    except Exception:
        return []


def mean(values: list[float]) -> float:
    return statistics.fmean(values) if values else 0.0


def run_predict(
    model: YOLO,
    image: Path,
    imgsz: int,
    device: str,
    backend: str,
) -> tuple[Any, str]:
    try:
        return model.predict(source=str(image), imgsz=imgsz, device=device, verbose=False, save=False)[0], device
    except Exception:
        if backend == "onnx" and device != "cpu":
            return model.predict(source=str(image), imgsz=imgsz, device="cpu", verbose=False, save=False)[0], "cpu"
        raise


def benchmark_one(
    model_meta: dict[str, Any],
    backend: str,
    image: Path,
    imgsz: int,
    warmup: int,
    iterations: int,
    device: str,
) -> dict[str, Any]:
    row: dict[str, Any] = {
        "model_group": model_meta.get("model_group", ""),
        "model_id": model_meta.get("model_id", ""),
        "backend": backend,
        "imgsz": imgsz,
        "device": device,
        "status": "ok",
        "error": "",
        "onnx_providers": ";".join(onnx_providers()) if backend == "onnx" else "",
        "runtime_note": "",
    }
    try:
        weight = artifact_path(model_meta, backend)
        yolo = YOLO(str(weight))
        actual_device = device_for_backend(backend, device)
        if backend == "onnx" and actual_device == "cpu" and not cudnn9_available():
            row["runtime_note"] = "libcudnn.so.9 missing; ONNX benchmark forced to CPU"
        for _ in range(warmup):
            _, actual_device = run_predict(yolo, image, imgsz, actual_device, backend)
        mem_before = gpu_memory_mb("0")
        preprocess_ms: list[float] = []
        inference_ms: list[float] = []
        postprocess_ms: list[float] = []
        wall_ms: list[float] = []
        peak_mem = mem_before or 0
        for _ in range(iterations):
            start = time.perf_counter()
            result, actual_device = run_predict(yolo, image, imgsz, actual_device, backend)
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            speed = result.speed or {}
            preprocess_ms.append(float(speed.get("preprocess", 0.0)))
            inference_ms.append(float(speed.get("inference", 0.0)))
            postprocess_ms.append(float(speed.get("postprocess", 0.0)))
            wall_ms.append(elapsed_ms)
            mem_now = gpu_memory_mb("0")
            if mem_now is not None:
                peak_mem = max(peak_mem, mem_now)
        mem_after = gpu_memory_mb("0")
        total_speed = mean(preprocess_ms) + mean(inference_ms) + mean(postprocess_ms)
        wall_mean = mean(wall_ms)
        row.update(
            {
                "artifact": str(weight),
                "device": actual_device,
                "avg_preprocess_ms": round(mean(preprocess_ms), 3),
                "avg_inference_ms": round(mean(inference_ms), 3),
                "avg_postprocess_ms": round(mean(postprocess_ms), 3),
                "avg_total_model_ms": round(total_speed, 3),
                "avg_wall_ms": round(wall_mean, 3),
                "fps_model_speed": round(1000.0 / total_speed, 2) if total_speed > 0 else 0,
                "fps_wall": round(1000.0 / wall_mean, 2) if wall_mean > 0 else 0,
                "gpu_mem_before_mb": mem_before if mem_before is not None else "",
                "gpu_mem_after_mb": mem_after if mem_after is not None else "",
                "gpu_mem_peak_observed_mb": peak_mem if peak_mem else "",
            }
        )
    except Exception as exc:
        row.update(
            {
                "status": "failed",
                "error": str(exc),
                "artifact": str(model_meta.get(f"artifact_path_{backend}", "")),
                "avg_preprocess_ms": "",
                "avg_inference_ms": "",
                "avg_postprocess_ms": "",
                "avg_total_model_ms": "",
                "avg_wall_ms": "",
                "fps_model_speed": "",
                "fps_wall": "",
                "gpu_mem_before_mb": "",
                "gpu_mem_after_mb": "",
                "gpu_mem_peak_observed_mb": "",
            }
        )
    return row


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "model_group",
        "model_id",
        "backend",
        "imgsz",
        "device",
        "status",
        "avg_preprocess_ms",
        "avg_inference_ms",
        "avg_postprocess_ms",
        "avg_total_model_ms",
        "avg_wall_ms",
        "fps_model_speed",
        "fps_wall",
        "gpu_mem_before_mb",
        "gpu_mem_after_mb",
        "gpu_mem_peak_observed_mb",
        "onnx_providers",
        "runtime_note",
        "artifact",
        "error",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def write_markdown(path: Path, rows: list[dict[str, Any]], args: argparse.Namespace) -> None:
    table_rows = [
        [
            row.get("model_group", ""),
            row.get("backend", ""),
            row.get("imgsz", ""),
            row.get("device", ""),
            row.get("status", ""),
            row.get("avg_inference_ms", ""),
            row.get("avg_total_model_ms", ""),
            row.get("fps_model_speed", ""),
            row.get("gpu_mem_peak_observed_mb", ""),
            row.get("onnx_providers", ""),
            row.get("runtime_note", ""),
            row.get("error", ""),
        ]
        for row in rows
    ]
    text = "\n".join(
        [
            "# v0.3.1 Inference Benchmark",
            "",
            "This benchmark uses the v0.3.1 full deploy registry and respects `configs/runtime_gpu.env` (`CUDA_VISIBLE_DEVICES=0`).",
            "",
            "## Run Settings",
            "",
            markdown_table(
                ["setting", "value"],
                [
                    ["warmup", args.warmup],
                    ["iterations", args.iterations],
                    ["backends", ",".join(args.backends)],
                    ["device", args.device],
                    ["synthetic_input", str(args.image)],
                ],
            ),
            "",
            "## Results",
            "",
            markdown_table(
                [
                    "model",
                    "backend",
                    "imgsz",
                    "device",
                    "status",
                    "inference_ms",
                    "total_model_ms",
                    "fps",
                    "gpu_mem_peak_mb",
                    "onnx_providers",
                    "runtime_note",
                    "error",
                ],
                table_rows,
            ),
            "",
            "## Notes",
            "",
            "- FPS is computed from Ultralytics preprocess + inference + postprocess timing where available.",
            "- ONNX may run on CPU if only CPU onnxruntime is installed; the actual device column records that fallback.",
            "- In this environment, ONNX is forced to CPU when `libcudnn.so.9` is not available, even if CUDA providers are listed.",
            "- Synthetic input is used so benchmark can run without relying on private customer images.",
        ]
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Benchmark v0.3.1 full release inference artifacts.")
    parser.add_argument("--registry", default="deploy/v0.3.1_full/model_registry.yaml")
    parser.add_argument("--output-md", default="reports/inference_benchmark_v031.md")
    parser.add_argument("--output-csv", default="reports/inference_benchmark_v031.csv")
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--iterations", type=int, default=20)
    parser.add_argument("--device", default=os.environ.get("YOLO_DEVICE", "0"))
    parser.add_argument("--backends", default="pt,onnx")
    parser.add_argument("--models", help="Optional comma-separated model_group filter.")
    parser.add_argument("--image", default="work/benchmark_inputs/synthetic_1280x960.jpg")
    parser.add_argument("--native-only", action="store_true", help="Only benchmark each model's native imgsz.")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    args.image = make_synthetic_image(root / args.image)
    args.backends = [part.strip() for part in args.backends.split(",") if part.strip()]
    wanted = {part.strip() for part in args.models.split(",")} if args.models else None
    registry = load_registry(root / args.registry)
    rows: list[dict[str, Any]] = []
    for model_meta in registry_models(registry):
        model_group = str(model_meta.get("model_group", ""))
        if wanted and model_group not in wanted:
            continue
        native_imgsz = int(model_meta.get("imgsz") or 640)
        sizes = [native_imgsz] if args.native_only or native_imgsz == 640 else [native_imgsz, 640]
        for backend in args.backends:
            for imgsz in sizes:
                rows.append(
                    benchmark_one(
                        model_meta=model_meta,
                        backend=backend,
                        image=args.image,
                        imgsz=imgsz,
                        warmup=max(args.warmup, 0),
                        iterations=max(args.iterations, 1),
                        device=args.device,
                    )
                )
    write_csv(root / args.output_csv, rows)
    write_markdown(root / args.output_md, rows, args)
    print(root / args.output_md)
    print(root / args.output_csv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
