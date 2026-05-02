from __future__ import annotations

import os
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}

MODEL_ORDER = [
    "m1_uav_rgb_general",
    "m2_thermal",
    "m3_smoke_fire",
    "m4_ppe",
    "m5_road_municipal",
    "m6_water_env",
    "m7_solar",
]

TRAIN_RECIPES = {
    "m1_uav_rgb_general": {
        "weights": "yolo11m.pt",
        "imgsz": 1024,
        "epochs": 100,
        "close_mosaic": 10,
        "priority": "phase1",
    },
    "m2_thermal": {
        "weights": "yolo11s.pt",
        "imgsz": 640,
        "epochs": 100,
        "close_mosaic": 10,
        "priority": "phase2",
    },
    "m3_smoke_fire": {
        "weights": "yolo11s.pt",
        "imgsz": 960,
        "epochs": 80,
        "close_mosaic": 10,
        "priority": "phase1",
    },
    "m4_ppe": {
        "weights": "yolo11s.pt",
        "imgsz": 960,
        "epochs": 80,
        "close_mosaic": 10,
        "priority": "phase1",
    },
    "m5_road_municipal": {
        "weights": "yolo11m.pt",
        "imgsz": 1024,
        "epochs": 100,
        "close_mosaic": 10,
        "priority": "phase1",
    },
    "m6_water_env": {
        "weights": "yolo11m.pt",
        "imgsz": 1024,
        "epochs": 100,
        "close_mosaic": 10,
        "priority": "phase2",
    },
    "m7_solar": {
        "weights": "yolo11s.pt",
        "imgsz": 1024,
        "epochs": 100,
        "close_mosaic": 10,
        "priority": "phase3",
    },
}


def project_root() -> Path:
    return Path(os.environ.get("PROJECT_ROOT", Path(__file__).resolve().parents[1])).resolve()


def ensure_project_dirs(root: Path | None = None) -> Path:
    root = root or project_root()
    for name in ["raw", "external", "work", "configs", "scripts", "runs/train", "runs/val", "reports", "logs", "weights"]:
        (root / name).mkdir(parents=True, exist_ok=True)
    for raw_name in [
        "coco",
        "openimages",
        "visdrone",
        "dota",
        "llvip",
        "dfire",
        "hardhat",
        "rdd",
        "iwhr",
        "taco",
        "ccpd",
        "roboflow",
        "bdd100k",
        "mapillary",
        "mados",
    ]:
        (root / "raw" / raw_name).mkdir(parents=True, exist_ok=True)
    for model in MODEL_ORDER:
        for split in ["train", "val", "test"]:
            (root / "yolo" / model / "images" / split).mkdir(parents=True, exist_ok=True)
            (root / "yolo" / model / "labels" / split).mkdir(parents=True, exist_ok=True)
        (root / "weights" / model).mkdir(parents=True, exist_ok=True)
        (root / "reports" / "visual_check" / model).mkdir(parents=True, exist_ok=True)
    return root


def load_yaml(path: Path) -> dict[str, Any]:
    if yaml is None:
        raise RuntimeError("PyYAML is required. Install dependencies from requirements.txt.")
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data or {}


def write_yaml(path: Path, data: dict[str, Any]) -> None:
    if yaml is None:
        raise RuntimeError("PyYAML is required. Install dependencies from requirements.txt.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


def model_names(root: Path | None = None) -> dict[str, dict[int, str]]:
    root = root or project_root()
    mapping = load_yaml(root / "configs" / "class_mapping.yaml")
    result: dict[str, dict[int, str]] = {}
    for model, value in mapping.items():
        names = value.get("names", {})
        result[model] = {int(k): str(v) for k, v in names.items()}
    return result


def image_files(path: Path) -> list[Path]:
    if not path.exists():
        return []
    return sorted(p for p in path.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES)


def label_files(path: Path) -> list[Path]:
    if not path.exists():
        return []
    return sorted(p for p in path.rglob("*.txt") if p.is_file())


def count_split(root: Path, model: str, split: str) -> dict[str, int]:
    base = root / "yolo" / model
    images = image_files(base / "images" / split)
    labels = label_files(base / "labels" / split)
    non_empty = 0
    boxes = 0
    for label in labels:
        rows = [line for line in label.read_text(encoding="utf-8", errors="ignore").splitlines() if line.strip()]
        if rows:
            non_empty += 1
            boxes += len(rows)
    return {"images": len(images), "labels": len(labels), "non_empty_labels": non_empty, "boxes": boxes}


def markdown_table(headers: list[str], rows: list[list[Any]]) -> str:
    header_line = "| " + " | ".join(headers) + " |"
    sep_line = "| " + " | ".join(["---"] * len(headers)) + " |"
    body = ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join([header_line, sep_line, *body])


def write_report(root: Path, filename: str, text: str) -> Path:
    path = root / "reports" / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")
    return path


def data_yaml_path(root: Path, model: str) -> Path:
    return root / "configs" / f"{model}.yaml"


def yolo_dataset_path(root: Path, model: str) -> Path:
    return root / "yolo" / model
