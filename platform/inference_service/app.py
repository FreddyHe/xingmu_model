from __future__ import annotations

import json
import os
import sys
import uuid
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from deploy_runtime import (  # noqa: E402
    apply_runtime_gpu_policy,
    artifact_path,
    class_names_to_ids,
    device_for_backend,
    load_registry,
    load_router,
    load_thresholds,
    model_classes,
    result_detections,
    resolve_model,
    threshold_for_model,
)


apply_runtime_gpu_policy(ROOT)

import cv2  # noqa: E402
from fastapi import FastAPI, File, Form, HTTPException, UploadFile  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.responses import FileResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from ultralytics import YOLO  # noqa: E402


DEPLOY_DIR = ROOT / "deploy" / "v0.3.1_full"
DATA_DIR = ROOT / "platform" / "platform_data"
EXAMPLE_DIR = DATA_DIR / "demo_examples"
UPLOAD_DIR = DATA_DIR / "uploads"
RESULT_DIR = DATA_DIR / "inference_results"
FRONTEND_DIR = ROOT / "platform" / "frontend"

for directory in [EXAMPLE_DIR, UPLOAD_DIR, RESULT_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Xingmu Model Zoo Demo Platform", version="v0.3.1")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@lru_cache(maxsize=1)
def registry() -> dict[str, Any]:
    return load_registry(DEPLOY_DIR / "model_registry.yaml")


@lru_cache(maxsize=1)
def router() -> dict[str, Any]:
    return load_router(DEPLOY_DIR / "scenario_router.yaml")


@lru_cache(maxsize=1)
def thresholds() -> dict[str, Any]:
    return load_thresholds(DEPLOY_DIR / "threshold_config.yaml")


@lru_cache(maxsize=1)
def demo_index() -> dict[str, Any]:
    path = EXAMPLE_DIR / "index.json"
    if not path.exists():
        return {"generated": "", "models": []}
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=16)
def yolo_model(model_group: str, backend: str) -> YOLO:
    model_meta = resolve_model(model_group, registry(), router())
    return YOLO(str(artifact_path(model_meta, backend)))


def examples_for(model_group: str, class_name: str | None = None) -> list[dict[str, Any]]:
    result = []
    for model in demo_index().get("models", []):
        if model.get("model_group") != model_group:
            continue
        for class_entry in model.get("classes", []):
            if class_name and class_entry.get("class_name") != class_name:
                continue
            result.append(class_entry)
    return result


def model_payload(model_meta: dict[str, Any]) -> dict[str, Any]:
    classes = model_classes(model_meta)
    demo_counts = {
        item["class_name"]: item.get("verified_examples", 0)
        for item in examples_for(str(model_meta.get("model_group")))
    }
    return {
        "model_group": model_meta.get("model_group"),
        "model_id": model_meta.get("model_id"),
        "display_name": model_meta.get("display_name"),
        "status": model_meta.get("status"),
        "imgsz": model_meta.get("imgsz"),
        "mAP50": model_meta.get("mAP50"),
        "mAP50_95": model_meta.get("mAP50_95"),
        "recommended_conf": model_meta.get("recommended_conf"),
        "recommended_iou": model_meta.get("recommended_iou"),
        "known_limitations": model_meta.get("known_limitations"),
        "classes": [
            {
                "class_id": class_id,
                "class_name": class_name,
                "verified_examples": demo_counts.get(class_name, 0),
            }
            for class_id, class_name in classes.items()
        ],
    }


@app.get("/api/model-demo/models")
def list_models() -> dict[str, Any]:
    return {
        "version": registry().get("version"),
        "generated": registry().get("generated"),
        "demo_examples_generated": demo_index().get("generated", ""),
        "models": [model_payload(model) for model in registry().get("models", [])],
    }


@app.get("/api/model-demo/classes")
def list_classes(modelGroup: str) -> dict[str, Any]:
    model_meta = resolve_model(modelGroup, registry(), router())
    return {"model": model_payload(model_meta), "classes": model_payload(model_meta)["classes"]}


@app.get("/api/model-demo/examples")
def list_examples(modelGroup: str, className: str | None = None) -> dict[str, Any]:
    return {"model_group": modelGroup, "classes": examples_for(modelGroup, className)}


@app.post("/api/model-demo/predict")
async def predict_upload(
    file: UploadFile = File(...),
    model_group: str = Form(...),
    backend: str = Form("pt"),
    classes: str | None = Form(None),
    conf: float | None = Form(None),
) -> dict[str, Any]:
    if backend not in {"pt", "onnx"}:
        raise HTTPException(status_code=400, detail="backend must be pt or onnx")
    suffix = Path(file.filename or "upload.jpg").suffix.lower() or ".jpg"
    run_id = uuid.uuid4().hex[:12]
    input_path = UPLOAD_DIR / f"{run_id}{suffix}"
    input_path.write_bytes(await file.read())

    model_meta = resolve_model(model_group, registry(), router())
    class_map = model_classes(model_meta)
    class_ids = class_names_to_ids(class_map, classes)
    runtime_conf, runtime_iou = threshold_for_model(thresholds(), str(model_meta["model_group"]))
    if conf is not None:
        runtime_conf = conf
    yolo = yolo_model(str(model_meta["model_group"]), backend)
    runtime_device = device_for_backend(backend, os.environ.get("YOLO_DEVICE", "0"))
    result = yolo.predict(
        source=str(input_path),
        imgsz=int(model_meta.get("imgsz") or 640),
        conf=runtime_conf,
        iou=runtime_iou,
        classes=class_ids,
        device=runtime_device,
        save=False,
        verbose=False,
    )[0]
    detections = result_detections(result, class_map)
    annotated_path = RESULT_DIR / f"{run_id}_pred.jpg"
    json_path = RESULT_DIR / f"{run_id}.json"
    cv2.imwrite(str(annotated_path), result.plot())
    payload = {
        "model_group": model_meta.get("model_group"),
        "model_id": model_meta.get("model_id"),
        "backend": backend,
        "input": str(input_path),
        "annotated": str(annotated_path),
        "conf": runtime_conf,
        "iou": runtime_iou,
        "device": runtime_device,
        "detections": detections,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        **payload,
        "annotated_url": f"/results/{annotated_path.name}",
        "json_url": f"/results/{json_path.name}",
    }


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES", "")}


app.mount("/demo-data", StaticFiles(directory=str(EXAMPLE_DIR)), name="demo-data")
app.mount("/results", StaticFiles(directory=str(RESULT_DIR)), name="results")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
