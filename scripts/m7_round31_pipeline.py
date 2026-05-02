from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from project_utils import IMAGE_SUFFIXES, TRAIN_RECIPES, ensure_project_dirs, load_yaml, markdown_table, project_root


ROUND31_SOURCE_ROOT = Path("/data/xingmu_model_yolo_round31_sources")
ROUND31_DATASET_ROOT = Path("/data/xingmu_model_yolo_round31/m7_solar")
MODEL = "m7_solar"
TARGET_NAMES = {
    0: "solar_panel",
    1: "panel_damage",
    2: "panel_soiling",
    3: "hotspot",
    4: "shadow",
}


@dataclass(frozen=True)
class Candidate:
    key: str
    dataset: str
    raw_dir: str
    target_classes: tuple[str, ...]
    priority: str
    note: str = ""


def candidates() -> list[Candidate]:
    return [
        Candidate("m7_soiling_welldone", "well-done/solar-panel-dust-detection/1", "raw/roboflow/m7_soiling_welldone", ("panel_soiling",), "A"),
        Candidate("m7_dust_detection", "detection-dust-on-solar-panel/dust-object-detection-v1/1", "raw/roboflow/m7_dust_detection", ("panel_soiling",), "A"),
        Candidate("m7_polvosolar", "dronesolares/polvosolar/1", "raw/roboflow/m7_polvosolar", ("panel_soiling",), "A-"),
        Candidate("m7_dust_marufhitesh", "marufhitesh/dust_detection/1", "raw/roboflow/m7_dust_marufhitesh", ("panel_soiling",), "A-"),
        Candidate("m7_dust_seg", "solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1", "raw/roboflow/m7_dust", ("panel_soiling",), "B", "YOLO segmentation export; use mask-to-bbox."),
        Candidate("m7_dust_ahmed_v1", "ahmed-tamer/solar-panels-dust-detection/1", "raw/roboflow/m7_dust_ahmed_v1", ("panel_soiling",), "B"),
        Candidate("m7_dust_ahmed_v2", "ahmed-tamer/solar-panels-dust-detection/2", "raw/roboflow/m7_dust_ahmed_v2", ("panel_soiling",), "B"),
        Candidate("m7_shadow_gcmm8", "research-yolov/solar-panel-defects-gcmm8/1", "raw/roboflow/m7_shadow", ("shadow",), "A"),
        Candidate("m7_shadow_graduation", "graduation-project-gwg9f/solar-panels-shadow-detection/1", "raw/roboflow/m7_shadow_graduation", ("shadow",), "A-", "Segmentation candidate; use mask-to-bbox if labels are polygons."),
        Candidate("m7_shadow_ks", "ks-workspace/solar-panel-defect-detection/1", "raw/roboflow/m7_shadow_ks", ("shadow", "panel_soiling", "panel_damage"), "B", "Workspace/version needs verification."),
        Candidate("m7_shadow_udes", "udes/aaaaaa/1", "raw/roboflow/m7_shadow_udes", ("shadow", "panel_soiling"), "B", "Workspace/version needs verification."),
    ]


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def normalize(value: str) -> str:
    text = value.strip().lower()
    for old in ["-", " ", "/", "\\", ".", "(", ")", "[", "]"]:
        text = text.replace(old, "_")
    while "__" in text:
        text = text.replace("__", "_")
    return text.strip("_")


SOILING_ALIASES = {
    "dust",
    "dusty",
    "dirt",
    "dirty",
    "soiling",
    "soiled",
    "stain",
    "stained",
    "bird_drop",
    "bird_dropping",
    "bird_droppings",
    "dirty_panel",
    "dust_panel",
    "dusty_panel",
    "dust_solar_panel",
    "dust_solar_panels",
    "dusty_solar_panel",
    "dusty_solar_panels",
    "dust_solarpanel",
    "dust_solarpanels",
    "dust_on_panel",
    "dirt_on_panel",
    "dirty_solar_panel",
    "dust_module",
    "polvo",
    "soiling_panel",
}

SHADOW_ALIASES = {"shadow", "shadows", "panel_shadow", "solar_panel_shadow"}

PANEL_DAMAGE_ALIASES = {"broken", "crack", "cracked", "damage", "damaged", "panel_damage", "browning"}


def target_for_source_name(name: str) -> int | None:
    normalized = normalize(name)
    if normalized in SOILING_ALIASES:
        return 2
    if normalized in SHADOW_ALIASES:
        return 4
    if normalized in PANEL_DAMAGE_ALIASES:
        return 1
    if any(token in normalized for token in ["dust", "dirty", "soiled", "soiling", "stain", "bird_drop"]):
        return 2
    if "shadow" in normalized:
        return 4
    return None


def load_local_env(root: Path) -> dict[str, str]:
    env = os.environ.copy()
    cred = root / "configs" / "local_credentials.env"
    if cred.exists():
        for line in cred.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not line.strip() or line.lstrip().startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")
    gpu_env = root / "configs" / "runtime_gpu.env"
    if gpu_env.exists():
        for line in gpu_env.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not line.strip() or line.lstrip().startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def proxy_env(env: dict[str, str]) -> dict[str, str]:
    result = env.copy()
    for key in ["http_proxy", "https_proxy", "all_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"]:
        result.pop(key, None)
    result.update(
        {
            "HTTP_PROXY": "http://127.0.0.1:7890",
            "HTTPS_PROXY": "http://127.0.0.1:7890",
            "ALL_PROXY": "socks5h://127.0.0.1:7890",
            "NO_PROXY": "127.0.0.1,localhost",
            "no_proxy": "127.0.0.1,localhost",
        }
    )
    return result


def redact(text: str, env: dict[str, str]) -> str:
    result = text
    for key in ["KAGGLE_API_TOKEN", "KAGGLE_KEY", "ROBOFLOW_API_KEY"]:
        secret = env.get(key)
        if secret:
            result = result.replace(secret, "<redacted>")
    return result


def run_command(argv: list[str], root: Path, env: dict[str, str], timeout: int | None) -> tuple[int, str]:
    try:
        proc = subprocess.run(argv, cwd=root, env=env, text=True, capture_output=True, timeout=timeout, check=False)
        text = (proc.stdout or "") + "\n" + (proc.stderr or "")
        return proc.returncode, redact(text, env)
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout if isinstance(exc.stdout, str) else ""
        stderr = exc.stderr if isinstance(exc.stderr, str) else ""
        return 124, redact(stdout + "\n" + stderr + f"\nTIMEOUT after {timeout}s", env)


def find_data_yaml(raw_root: Path) -> Path | None:
    for name in ["data.yaml", "dataset.yaml"]:
        candidate = raw_root / name
        if candidate.exists():
            return candidate
    matches = sorted(raw_root.rglob("data.yaml"))
    return matches[0] if matches else None


def read_names(data_yaml: Path | None) -> dict[int, str]:
    if not data_yaml or not data_yaml.exists():
        return {}
    data = yaml.safe_load(data_yaml.read_text(encoding="utf-8", errors="ignore")) or {}
    names = data.get("names", {})
    if isinstance(names, list):
        return {idx: str(name) for idx, name in enumerate(names)}
    if isinstance(names, dict):
        return {int(idx): str(name) for idx, name in names.items()}
    return {}


def split_dirs(root: Path, split: str) -> tuple[Path | None, Path | None]:
    aliases = {"train": ["train"], "val": ["valid", "val"], "test": ["test"]}[split]
    for alias in aliases:
        for image_dir, label_dir in [(root / alias / "images", root / alias / "labels"), (root / "images" / alias, root / "labels" / alias)]:
            if image_dir.exists() and label_dir.exists():
                return image_dir, label_dir
    return None, None


def image_by_stem(image_dir: Path) -> dict[str, Path]:
    return {path.stem: path for path in image_dir.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES}


def inspect_source(raw_root: Path) -> dict[str, Any]:
    data_yaml = find_data_yaml(raw_root)
    source_root = data_yaml.parent if data_yaml else raw_root
    names = read_names(data_yaml)
    row_lengths: Counter[int] = Counter()
    class_boxes: Counter[int] = Counter()
    splits = {}
    image_count = 0
    for split in ["train", "val", "test"]:
        image_dir, label_dir = split_dirs(source_root, split)
        split_images = 0
        split_boxes = 0
        split_classes: Counter[int] = Counter()
        if image_dir:
            split_images = sum(1 for path in image_dir.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES)
        if label_dir:
            for label in label_dir.rglob("*.txt"):
                for line in label.read_text(encoding="utf-8", errors="ignore").splitlines():
                    parts = line.split()
                    if len(parts) < 5:
                        continue
                    try:
                        class_id = int(float(parts[0]))
                    except ValueError:
                        continue
                    row_lengths[len(parts)] += 1
                    class_boxes[class_id] += 1
                    split_classes[class_id] += 1
                    split_boxes += 1
        splits[split] = {"images": split_images, "boxes": split_boxes, "class_boxes": {names.get(k, str(k)): v for k, v in split_classes.items()}}
        image_count += split_images
    if not row_lengths:
        annotation_format = "unknown"
    elif set(row_lengths) == {5}:
        annotation_format = "bbox_detection"
    elif all(length > 5 for length in row_lengths):
        annotation_format = "segmentation_polygon"
    else:
        annotation_format = "mixed_bbox_or_segmentation"
    return {
        "root": source_root,
        "data_yaml": data_yaml,
        "names": names,
        "images": image_count,
        "boxes": sum(class_boxes.values()),
        "class_boxes": {names.get(k, str(k)): v for k, v in sorted(class_boxes.items())},
        "row_lengths": dict(sorted(row_lengths.items())),
        "annotation_format": annotation_format,
        "splits": splits,
    }


def download_candidate(root: Path, candidate: Candidate, env: dict[str, str], execute: bool, timeout: int) -> tuple[str, str, str]:
    raw_dir = root / candidate.raw_dir
    raw_dir.mkdir(parents=True, exist_ok=True)
    if find_data_yaml(raw_dir):
        return "existing", candidate.dataset, ""
    if not execute:
        return "planned", candidate.dataset, ""
    attempts = [candidate.dataset]
    parts = candidate.dataset.strip("/").split("/")
    if len(parts) == 3 and parts[2].isdigit():
        base = "/".join(parts[:2])
        for version in [parts[2], "2", "3", "4", "5", "1"]:
            value = f"{base}/{version}"
            if value not in attempts:
                attempts.append(value)
    last_output = ""
    for dataset in attempts:
        code, output = run_command(["python3", "scripts/run_roboflow_download.py", dataset, "--location", str(raw_dir), "--format", "yolov8"], root, env, timeout)
        last_output = output
        if code == 0 and find_data_yaml(raw_dir):
            return "downloaded", dataset, output[-2000:]
        proxy_code, proxy_output = run_command(["python3", "scripts/run_roboflow_download.py", dataset, "--location", str(raw_dir), "--format", "yolov8"], root, proxy_env(env), timeout)
        last_output = output + "\nPROXY_RETRY:\n" + proxy_output
        if proxy_code == 0 and find_data_yaml(raw_dir):
            return "downloaded_proxy", dataset, proxy_output[-2000:]
    return "download_failed", ",".join(attempts), last_output[-4000:]


def convert_row_to_bbox(parts: list[str], target_id: int) -> str | None:
    try:
        values = [float(value) for value in parts[1:]]
    except ValueError:
        return None
    if len(values) == 4:
        x_center, y_center, width, height = values
    elif len(values) >= 6 and len(values) % 2 == 0:
        xs = values[0::2]
        ys = values[1::2]
        if not xs or not ys:
            return None
        x_min = max(0.0, min(xs))
        y_min = max(0.0, min(ys))
        x_max = min(1.0, max(xs))
        y_max = min(1.0, max(ys))
        width = x_max - x_min
        height = y_max - y_min
        x_center = x_min + width / 2.0
        y_center = y_min + height / 2.0
    else:
        return None
    if width <= 0 or height <= 0:
        return None
    if x_center < 0 or y_center < 0 or x_center > 1 or y_center > 1 or width > 1 or height > 1:
        return None
    return f"{target_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}"


def remap_source(candidate: Candidate, inspected: dict[str, Any], clean: bool) -> tuple[str, Path | None, dict[str, Any], str]:
    names: dict[int, str] = inspected["names"]
    if not names:
        return "not_yolo_detection", None, {}, "No data.yaml class names were found."
    id_map = {source_id: target for source_id, name in names.items() if (target := target_for_source_name(name)) is not None}
    if not id_map:
        return "rejected_no_mapped_classes", None, {}, "No source classes matched dust/dirty/soiling/bird_drop/stain or shadow aliases."
    src_root = Path(inspected["root"])
    out_root = ROUND31_SOURCE_ROOT / MODEL / candidate.key
    if clean and out_root.exists():
        shutil.rmtree(out_root)
    class_boxes: Counter[int] = Counter()
    split_counts = {}
    total_images = 0
    total_boxes = 0
    for split in ["train", "val", "test"]:
        image_dir, label_dir = split_dirs(src_root, split)
        out_image_dir = out_root / "images" / split
        out_label_dir = out_root / "labels" / split
        out_image_dir.mkdir(parents=True, exist_ok=True)
        out_label_dir.mkdir(parents=True, exist_ok=True)
        written_images = 0
        written_boxes = 0
        split_class_boxes: Counter[int] = Counter()
        if not image_dir or not label_dir:
            split_counts[split] = {"images": 0, "boxes": 0, "class_boxes": {}}
            continue
        images = image_by_stem(image_dir)
        for index, label in enumerate(sorted(label_dir.rglob("*.txt"))):
            image = images.get(label.stem)
            if not image:
                continue
            rows = []
            for line in label.read_text(encoding="utf-8", errors="ignore").splitlines():
                parts = line.split()
                if len(parts) < 5:
                    continue
                try:
                    source_id = int(float(parts[0]))
                except ValueError:
                    continue
                target_id = id_map.get(source_id)
                if target_id is None:
                    continue
                converted = convert_row_to_bbox(parts, target_id)
                if converted is None:
                    continue
                rows.append(converted)
                class_boxes[target_id] += 1
                split_class_boxes[target_id] += 1
            if not rows:
                continue
            safe_stem = f"{normalize(candidate.key)}_{split}_{normalize(image.stem)}_{index:06d}"
            if len(safe_stem) > 140:
                safe_stem = f"{normalize(candidate.key)}_{split}_{index:06d}"
            shutil.copy2(image, out_image_dir / f"{safe_stem}{image.suffix.lower()}")
            (out_label_dir / f"{safe_stem}.txt").write_text("\n".join(rows), encoding="utf-8")
            written_images += 1
            written_boxes += len(rows)
        split_counts[split] = {"images": written_images, "boxes": written_boxes, "class_boxes": {TARGET_NAMES[k]: v for k, v in sorted(split_class_boxes.items())}}
        total_images += written_images
        total_boxes += written_boxes
    stats = {
        "images": total_images,
        "boxes": total_boxes,
        "class_boxes": {TARGET_NAMES[k]: v for k, v in sorted(class_boxes.items())},
        "split_counts": split_counts,
        "matched_classes": {names[k]: TARGET_NAMES[v] for k, v in sorted(id_map.items())},
    }
    if total_boxes <= 0:
        return "rejected_no_mapped_boxes", out_root, stats, "Matched classes produced no valid bbox rows."
    return "selected", out_root, stats, ""


def collect_split_dirs(model_root: Path) -> tuple[list[str], list[str]]:
    image_dirs = []
    label_dirs = []
    for split in ["train", "val", "test"]:
        image_dir = model_root / "images" / split
        label_dir = model_root / "labels" / split
        if image_dir.exists() and label_dir.exists():
            image_dirs.append(str(image_dir))
            label_dirs.append(str(label_dir))
    return image_dirs, label_dirs


def merge_round31_dataset(root: Path, selected_roots: list[Path]) -> tuple[str, str]:
    image_dirs, label_dirs = collect_split_dirs(root / "yolo" / MODEL)
    for source_root in selected_roots:
        src_images, src_labels = collect_split_dirs(source_root)
        image_dirs.extend(src_images)
        label_dirs.extend(src_labels)
    if len(image_dirs) != len(label_dirs) or not image_dirs:
        return "merge_skipped", "No image/label source dirs were found."
    command = [
        "python3",
        "scripts/split_yolo_dataset.py",
        "--src-image-dirs",
        *image_dirs,
        "--src-label-dirs",
        *label_dirs,
        "--out-dir",
        str(ROUND31_DATASET_ROOT),
        "--train-ratio",
        "0.8",
        "--val-ratio",
        "0.1",
        "--seed",
        "431",
        "--dedupe",
        "--clean",
    ]
    code, output = run_command(command, root, os.environ.copy(), timeout=None)
    if code != 0:
        return "merge_failed", output[-3000:]
    write_source_map(ROUND31_DATASET_ROOT)
    write_round31_config(root)
    return "merged", output[-3000:]


def write_source_map(model_root: Path) -> None:
    rows = ["split,image,label,source_prefix"]
    for split in ["train", "val", "test"]:
        image_dir = model_root / "images" / split
        label_dir = model_root / "labels" / split
        for image in sorted(path for path in image_dir.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES):
            label = label_dir / f"{image.stem}.txt"
            prefix = "_".join(image.stem.split("_")[:3])
            rows.append(f"{split},{image.relative_to(model_root)},{label.relative_to(model_root)},{prefix}")
    (model_root / "source_dataset_map.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")


def write_round31_config(root: Path) -> Path:
    cfg = load_yaml(root / "configs" / "m7_solar.yaml")
    cfg["path"] = str(ROUND31_DATASET_ROOT)
    cfg["train"] = "images/train"
    cfg["val"] = "images/val"
    cfg["test"] = "images/test"
    path = root / "configs" / "m7_solar_round31.yaml"
    path.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return path


def dataset_class_counts(dataset_root: Path) -> dict[int, dict[str, int]]:
    counts: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for split in ["train", "val", "test"]:
        label_dir = dataset_root / "labels" / split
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
    for class_id in list(counts):
        counts[class_id]["total_boxes"] = sum(counts[class_id].get(f"{split}_boxes", 0) for split in ["train", "val", "test"])
    return counts


def train_ready(counts: dict[int, dict[str, int]], min_boxes: int) -> tuple[bool, str]:
    missing = []
    for class_id, name in [(2, "panel_soiling"), (4, "shadow")]:
        total = int(counts.get(class_id, {}).get("total_boxes", 0))
        val = int(counts.get(class_id, {}).get("val_boxes", 0))
        if total < min_boxes or val <= 0:
            missing.append(f"{name}: total={total}, val={val}, required_total>={min_boxes}, required_val>0")
    return not missing, "; ".join(missing)


def write_data_report(
    root: Path,
    plan_rows: list[list[Any]],
    download_rows: list[list[Any]],
    selected_rows: list[list[Any]],
    rejected_rows: list[list[Any]],
    merge_status: str,
    merge_detail: str,
    counts: dict[int, dict[str, int]],
    ready: bool,
    ready_reason: str,
    training_status: str,
) -> None:
    coverage_rows = []
    for class_id, name in TARGET_NAMES.items():
        row = counts.get(class_id, {})
        coverage_rows.append(
            [
                class_id,
                name,
                int(row.get("train_boxes", 0)),
                int(row.get("val_boxes", 0)),
                int(row.get("test_boxes", 0)),
                int(row.get("total_boxes", 0)),
                int(row.get("train_images", 0)),
                int(row.get("val_images", 0)),
            ]
        )
    (root / "reports" / "round31_data_source_plan.md").write_text(
        "\n".join(
            [
                "# Round3.1 Data Source Plan",
                "",
                f"Generated: {now_utc()}",
                "",
                markdown_table(
                    ["model", "target_class", "source", "platform", "slug", "priority", "expected_format", "action"],
                    plan_rows,
                ),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (root / "reports" / "m7_round31_data_report.md").write_text(
        "\n".join(
            [
                "# M7 Round3.1 Data Report",
                "",
                f"Generated: {now_utc()}",
                "",
                "This run focuses only on `shadow` and true `panel_soiling`. Snow is not mapped into `panel_soiling`; segmentation labels are converted to bbox before entering detect training.",
                "",
                "## Downloads And Source Classes",
                "",
                markdown_table(["key", "requested_dataset", "actual_dataset", "status", "source_classes", "annotation_format", "row_lengths"], download_rows),
                "",
                "## Selected Sources",
                "",
                markdown_table(["key", "actual_dataset", "images", "boxes", "class_boxes", "matched_classes"], selected_rows) if selected_rows else "No selected sources.",
                "",
                "## Rejected Or Pending Sources",
                "",
                markdown_table(["key", "dataset", "decision", "needed_user_support"], rejected_rows) if rejected_rows else "No rejected sources.",
                "",
                "## Merged Dataset",
                "",
                markdown_table(["status", "detail"], [[merge_status, merge_detail]]),
                "",
                "## Round3.1 Class Counts",
                "",
                markdown_table(["class_id", "class", "train_boxes", "val_boxes", "test_boxes", "total_boxes", "train_images", "val_images"], coverage_rows),
                "",
                "## Training Gate",
                "",
                markdown_table([ "ready", "reason", "training_status" ], [[ready, ready_reason or "thresholds met", training_status]]),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (root / "reports" / "m7_round31_need_user_action.md").write_text(
        "\n".join(
            [
                "# M7 Round3.1 Need User Action",
                "",
                f"Generated: {now_utc()}",
                "",
                "Secrets are intentionally not written here.",
                "",
                markdown_table(["key", "dataset", "decision", "needed_user_support"], rejected_rows) if rejected_rows else "No user action is currently required for M7 Round3.1.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def train_round31(root: Path, env: dict[str, str], batch: str, epochs: int) -> tuple[str, str]:
    run_name = "round31_m7_solar"
    log_dir = root / "reports" / "train_logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"{run_name}.log"
    cfg = write_round31_config(root)
    previous = root / "weights" / MODEL / "round2" / "best.pt"
    if not previous.exists():
        previous = root / "yolo11s.pt"
    command = [
        "yolo",
        "detect",
        "train",
        f"model={previous}",
        f"data={cfg}",
        f"imgsz={TRAIN_RECIPES[MODEL]['imgsz']}",
        f"epochs={epochs}",
        f"batch={batch}",
        "device=0",
        "workers=8",
        f"project={root / 'runs' / 'train'}",
        f"name={run_name}",
        "exist_ok=True",
        f"close_mosaic={TRAIN_RECIPES[MODEL]['close_mosaic']}",
    ]
    with log_path.open("w", encoding="utf-8") as handle:
        handle.write("COMMAND: " + " ".join(command) + "\n")
        handle.flush()
        proc = subprocess.Popen(command, cwd=root, env=env, stdout=handle, stderr=subprocess.STDOUT, text=True)
        while proc.poll() is None:
            time.sleep(60)
        return_code = proc.returncode
    if return_code != 0:
        return f"train_failed:{return_code}", str(log_path)
    val_export_status = validate_export_copy(root, env, run_name)
    return val_export_status, str(log_path)


def validate_export_copy(root: Path, env: dict[str, str], run_name: str) -> str:
    log_dir = root / "reports" / "train_logs"
    best = root / "runs" / "train" / run_name / "weights" / "best.pt"
    if not best.exists():
        return "train_finished_missing_best"
    cfg = root / "configs" / "m7_solar_round31.yaml"
    val_cmd = [
        "yolo",
        "detect",
        "val",
        f"model={best}",
        f"data={cfg}",
        f"imgsz={TRAIN_RECIPES[MODEL]['imgsz']}",
        "device=0",
        f"project={root / 'runs' / 'val'}",
        f"name={run_name}_val",
        "exist_ok=True",
    ]
    export_cmd = ["yolo", "export", f"model={best}", "format=onnx", f"imgsz={TRAIN_RECIPES[MODEL]['imgsz']}", "dynamic=True", "simplify=True"]
    val_code, val_output = run_command(val_cmd, root, env, timeout=None)
    (log_dir / f"{run_name}_val.log").write_text(val_output, encoding="utf-8")
    export_code, export_output = run_command(export_cmd, root, env, timeout=None)
    (log_dir / f"{run_name}_export.log").write_text(export_output, encoding="utf-8")
    out_dir = root / "weights" / MODEL / "round31"
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(best, out_dir / "best.pt")
    last = best.with_name("last.pt")
    if last.exists():
        shutil.copy2(last, out_dir / "last.pt")
    onnx = best.with_suffix(".onnx")
    if onnx.exists():
        shutil.copy2(onnx, out_dir / "best.onnx")
    run_dir = root / "runs" / "train" / run_name
    for name in ["args.yaml", "results.csv"]:
        src = run_dir / name
        if src.exists():
            shutil.copy2(src, out_dir / name)
    shutil.copy2(cfg, out_dir / "data.yaml")
    (out_dir / "classes.txt").write_text("\n".join(f"{idx},{name}" for idx, name in TARGET_NAMES.items()) + "\n", encoding="utf-8")
    write_v031_inventory(root, val_output)
    if val_code == 0 and export_code == 0:
        return "trained_validated_exported"
    return f"trained_export_or_val_failed:val={val_code},export={export_code}"


def parse_best_metrics(results_csv: Path) -> dict[str, str]:
    if not results_csv.exists():
        return {}
    best = {}
    best_score = -1.0
    with results_csv.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            try:
                score = float(row.get("metrics/mAP50-95(B)", "") or -1)
            except ValueError:
                score = -1.0
            if score > best_score:
                best_score = score
                best = row
    return {
        "epoch": best.get("epoch", ""),
        "mAP50": best.get("metrics/mAP50(B)", ""),
        "mAP50-95": best.get("metrics/mAP50-95(B)", ""),
        "precision": best.get("metrics/precision(B)", ""),
        "recall": best.get("metrics/recall(B)", ""),
    } if best else {}


def write_v031_inventory(root: Path, val_output: str = "") -> Path:
    source = root / "reports" / "final_model_inventory_v03.md"
    base_text = source.read_text(encoding="utf-8", errors="ignore") if source.exists() else ""
    metrics = parse_best_metrics(root / "runs" / "train" / "round31_m7_solar" / "results.csv")
    counts = dataset_class_counts(ROUND31_DATASET_ROOT)
    m7_counts = {
        "train_images": sum(1 for path in (ROUND31_DATASET_ROOT / "images" / "train").rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES),
        "val_images": sum(1 for path in (ROUND31_DATASET_ROOT / "images" / "val").rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES),
        "boxes": sum(int(row.get("train_boxes", 0)) + int(row.get("val_boxes", 0)) for row in counts.values()),
    }
    path = root / "reports" / "final_model_inventory_v031.md"
    row = [
        "m7_solar",
        "round31_trained",
        "round31",
        m7_counts["train_images"],
        m7_counts["val_images"],
        m7_counts["boxes"],
        len(TARGET_NAMES),
        str(root / "weights" / MODEL / "round31" / "best.pt"),
        str(root / "weights" / MODEL / "round31" / "best.onnx"),
        metrics.get("mAP50", ""),
        metrics.get("mAP50-95", ""),
        "round31_train_results_best_mAP50-95",
        "M7 Round3.1 shadow/soiling remapped bbox data",
        "",
        "eligible: shadow and panel_soiling thresholds met",
    ]
    path.write_text(
        "\n".join(
            [
                "# Final Model Inventory v0.3.1",
                "",
                f"Generated: {now_utc()}",
                "",
                "This report extends v0.3 only if M7 Round3.1 training completed. v0.3 inventory is preserved below for reference.",
                "",
                "## Round3.1 Delta",
                "",
                markdown_table(
                    [
                        "model",
                        "status",
                        "artifact_set",
                        "train_images",
                        "val_images",
                        "train_val_boxes",
                        "class_count",
                        "best_pt",
                        "onnx",
                        "mAP50",
                        "mAP50-95",
                        "metric_source",
                        "data_sources",
                        "classes_below_threshold",
                        "decision",
                    ],
                    [row],
                ),
                "",
                "## v0.3 Reference",
                "",
                base_text,
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="M7 Round3.1 data probe/remap/train pipeline.")
    parser.add_argument("--execute-downloads", action="store_true")
    parser.add_argument("--train-if-ready", action="store_true")
    parser.add_argument("--min-boxes", type=int, default=300)
    parser.add_argument("--download-timeout", type=int, default=900)
    parser.add_argument("--batch", default="16")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--clean-remap", action="store_true")
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    env = load_local_env(root)
    ROUND31_SOURCE_ROOT.mkdir(parents=True, exist_ok=True)
    plan_rows = []
    download_rows = []
    selected_rows = []
    rejected_rows = []
    selected_roots = []
    for candidate in candidates():
        plan_rows.append(["m7_solar", ",".join(candidate.target_classes), "roboflow", "roboflow", candidate.dataset, candidate.priority, "bbox or segmentation-to-bbox", candidate.note or "download/probe/remap"])
        status, actual_dataset, detail = download_candidate(root, candidate, env, args.execute_downloads, args.download_timeout)
        raw_dir = root / candidate.raw_dir
        inspected = inspect_source(raw_dir) if find_data_yaml(raw_dir) else {
            "names": {},
            "annotation_format": "unavailable",
            "row_lengths": {},
            "class_boxes": {},
        }
        download_rows.append(
            [
                candidate.key,
                candidate.dataset,
                actual_dataset,
                status,
                json.dumps(inspected.get("class_boxes", {}), ensure_ascii=False, sort_keys=True),
                inspected.get("annotation_format", ""),
                json.dumps(inspected.get("row_lengths", {}), sort_keys=True),
            ]
        )
        if status not in {"existing", "downloaded", "downloaded_proxy"}:
            rejected_rows.append([candidate.key, actual_dataset, "download_or_probe_failed", "Provide a valid Roboflow Universe URL/version, public/API access, or a YOLO bbox/segmentation export archive."])
            continue
        remap_status, out_root, stats, reason = remap_source(candidate, inspected, args.clean_remap)
        if remap_status == "selected" and out_root:
            selected_roots.append(out_root)
            selected_rows.append(
                [
                    candidate.key,
                    actual_dataset,
                    stats["images"],
                    stats["boxes"],
                    json.dumps(stats["class_boxes"], ensure_ascii=False, sort_keys=True),
                    json.dumps(stats["matched_classes"], ensure_ascii=False, sort_keys=True),
                ]
            )
        else:
            rejected_rows.append([candidate.key, actual_dataset, remap_status, reason or "Confirm source classes and annotation format."])

    merge_status, merge_detail = merge_round31_dataset(root, selected_roots) if selected_roots else ("merge_skipped", "No selected sources.")
    counts = dataset_class_counts(ROUND31_DATASET_ROOT) if ROUND31_DATASET_ROOT.exists() else dataset_class_counts(root / "yolo" / MODEL)
    ready, ready_reason = train_ready(counts, args.min_boxes)
    training_status = "not_requested"
    if args.train_if_ready:
        if ready:
            training_status, log_path = train_round31(root, env, args.batch, args.epochs)
            training_status = f"{training_status}; log={log_path}"
            counts = dataset_class_counts(ROUND31_DATASET_ROOT)
        else:
            training_status = "skipped_not_ready"
            write_v031_not_trained(root, counts, ready_reason)
    else:
        write_v031_not_trained(root, counts, "training not requested")

    write_data_report(root, plan_rows, download_rows, selected_rows, rejected_rows, merge_status, merge_detail, counts, ready, ready_reason, training_status)
    print(root / "reports" / "round31_data_source_plan.md")
    print(root / "reports" / "m7_round31_data_report.md")
    print(root / "reports" / "m7_round31_need_user_action.md")
    if (root / "reports" / "final_model_inventory_v031.md").exists():
        print(root / "reports" / "final_model_inventory_v031.md")


def write_v031_not_trained(root: Path, counts: dict[int, dict[str, int]], reason: str) -> Path:
    rows = []
    for class_id, name in TARGET_NAMES.items():
        row = counts.get(class_id, {})
        rows.append([name, int(row.get("total_boxes", 0)), int(row.get("val_boxes", 0))])
    path = root / "reports" / "final_model_inventory_v031.md"
    path.write_text(
        "\n".join(
            [
                "# Final Model Inventory v0.3.1",
                "",
                f"Generated: {now_utc()}",
                "",
                "M7 Round3.1 did not produce a new trained artifact in this run.",
                "",
                markdown_table(["class", "total_boxes", "val_boxes"], rows),
                "",
                f"Failure or hold reason: {reason}",
                "",
                "v0.3 artifacts remain the deployable checkpoint.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


if __name__ == "__main__":
    main()
