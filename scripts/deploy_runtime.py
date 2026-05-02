from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any

import yaml


PROJECT_ROOT = Path(os.environ.get("PROJECT_ROOT", Path(__file__).resolve().parents[1])).resolve()
DEFAULT_DEPLOY_DIR = PROJECT_ROOT / "deploy" / "v0.3.1_full"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
VIDEO_SUFFIXES = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".m4v"}


def apply_runtime_gpu_policy(root: Path | None = None) -> None:
    root = root or PROJECT_ROOT
    policy = root / "configs" / "runtime_gpu.env"
    if policy.exists():
        for raw in policy.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
    os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")
    os.environ.setdefault("YOLO_DEVICE", "0")


def cudnn9_available() -> bool:
    try:
        output = subprocess.check_output(["ldconfig", "-p"], text=True, stderr=subprocess.DEVNULL, timeout=5)
    except Exception:
        return False
    return "libcudnn.so.9" in output


def device_for_backend(backend: str, requested_device: str = "0") -> str:
    if backend == "onnx" and not cudnn9_available():
        return "cpu"
    return requested_device


def load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return data if isinstance(data, dict) else {}


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def load_registry(path: Path | None = None) -> dict[str, Any]:
    return load_yaml(path or DEFAULT_DEPLOY_DIR / "model_registry.yaml")


def load_router(path: Path | None = None) -> dict[str, Any]:
    return load_yaml(path or DEFAULT_DEPLOY_DIR / "scenario_router.yaml")


def load_thresholds(path: Path | None = None) -> dict[str, Any]:
    return load_yaml(path or DEFAULT_DEPLOY_DIR / "threshold_config.yaml")


def read_classes(classes_txt: Path | str) -> dict[int, str]:
    path = Path(classes_txt)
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


def registry_models(registry: dict[str, Any]) -> list[dict[str, Any]]:
    models = registry.get("models", [])
    return models if isinstance(models, list) else []


def normalize_key(value: Any) -> str:
    return str(value).strip().lower().replace("-", "_").replace(" ", "_")


def resolve_model(
    scenario: str,
    registry: dict[str, Any],
    router: dict[str, Any] | None = None,
) -> dict[str, Any]:
    key = normalize_key(scenario)
    models = registry_models(registry)
    for model in models:
        candidates = {
            normalize_key(model.get("model_group", "")),
            normalize_key(model.get("model_id", "")),
            normalize_key(model.get("display_name", "")),
        }
        if key in candidates:
            return model

    router = router or {}
    for scene in router.get("scenarios", []) or []:
        candidates = {
            normalize_key(scene.get("scene_id", "")),
            normalize_key(scene.get("algorithm_name", "")),
            normalize_key(scene.get("business_scene", "")),
        }
        if key in candidates:
            primary = scene.get("primary_model_group") or scene.get("primary_model_id")
            if primary:
                return resolve_model(str(primary), registry, {})

    known = sorted({str(m.get("model_group")) for m in models if m.get("model_group")})
    raise ValueError(f"Unknown scenario/model '{scenario}'. Known model groups: {', '.join(known)}")


def model_classes(model: dict[str, Any]) -> dict[int, str]:
    classes = read_classes(model.get("classes_txt", ""))
    if classes:
        return classes
    data = load_yaml(Path(str(model.get("data_yaml", ""))))
    names = data.get("names", {})
    if isinstance(names, dict):
        return {int(k): str(v) for k, v in names.items()}
    if isinstance(names, list):
        return {idx: str(name) for idx, name in enumerate(names)}
    return {}


def class_names_to_ids(classes: dict[int, str], values: str | list[str] | None) -> list[int] | None:
    if values is None:
        return None
    if isinstance(values, str):
        raw_values = [part.strip() for part in values.split(",") if part.strip()]
    else:
        raw_values = [str(part).strip() for part in values if str(part).strip()]
    if not raw_values:
        return None

    by_name = {normalize_key(name): class_id for class_id, name in classes.items()}
    result: list[int] = []
    for value in raw_values:
        class_id: int | None = None
        try:
            class_id = int(value)
        except ValueError:
            class_id = by_name.get(normalize_key(value))
        if class_id is None or class_id not in classes:
            raise ValueError(f"Unknown class '{value}'. Available: {', '.join(classes.values())}")
        if class_id not in result:
            result.append(class_id)
    return result


def threshold_for_model(
    thresholds: dict[str, Any],
    model_group: str,
    class_name: str | None = None,
) -> tuple[float, float]:
    model_cfg = (thresholds.get("models") or {}).get(model_group, {})
    conf = float(model_cfg.get("default_conf", 0.25))
    iou = float(model_cfg.get("default_iou", thresholds.get("default_iou", 0.7)))
    if class_name:
        class_cfg = (model_cfg.get("classes") or {}).get(class_name, {})
        conf = float(class_cfg.get("recommended_conf", conf))
    return conf, iou


def artifact_path(model: dict[str, Any], backend: str) -> Path:
    key = f"artifact_path_{backend}"
    path = Path(str(model.get(key, "")))
    if not path.exists():
        raise FileNotFoundError(f"Missing {backend} artifact for {model.get('model_group')}: {path}")
    return path


def discover_sources(source: Path) -> tuple[list[Path], list[Path]]:
    if source.is_file():
        suffix = source.suffix.lower()
        if suffix in IMAGE_SUFFIXES:
            return [source], []
        if suffix in VIDEO_SUFFIXES:
            return [], [source]
        raise ValueError(f"Unsupported source file type: {source}")
    if not source.exists():
        raise FileNotFoundError(source)
    images = sorted(p for p in source.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES)
    videos = sorted(p for p in source.rglob("*") if p.is_file() and p.suffix.lower() in VIDEO_SUFFIXES)
    return images, videos


def xyxy_to_xywhn(xyxy: list[float], width: int, height: int) -> list[float]:
    x1, y1, x2, y2 = xyxy
    box_w = max(0.0, x2 - x1)
    box_h = max(0.0, y2 - y1)
    cx = x1 + box_w / 2.0
    cy = y1 + box_h / 2.0
    return [
        cx / max(width, 1),
        cy / max(height, 1),
        box_w / max(width, 1),
        box_h / max(height, 1),
    ]


def result_detections(result: Any, classes: dict[int, str]) -> list[dict[str, Any]]:
    height, width = result.orig_shape[:2]
    detections: list[dict[str, Any]] = []
    if result.boxes is None:
        return detections
    boxes = result.boxes.cpu()
    xyxy_values = boxes.xyxy.tolist()
    conf_values = boxes.conf.tolist()
    cls_values = boxes.cls.tolist()
    for xyxy, conf, cls_id in zip(xyxy_values, conf_values, cls_values):
        class_id = int(cls_id)
        detections.append(
            {
                "class_id": class_id,
                "class_name": classes.get(class_id, str(class_id)),
                "confidence": round(float(conf), 6),
                "xyxy": [round(float(value), 3) for value in xyxy],
                "xywhn": [round(float(value), 6) for value in xyxy_to_xywhn([float(v) for v in xyxy], width, height)],
            }
        )
    return detections
