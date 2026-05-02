from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from project_utils import IMAGE_SUFFIXES, ensure_project_dirs, markdown_table, project_root


MODEL = "m1_uav_rgb_general"
RUN_NAME = "round31_m1_uav_rgb_general"
DATASET_ROOT_REL = Path("datasets/m1_uav_rgb_general_round31")
SOURCE_ROOT = Path("/data/xingmu_model_yolo_round31_sources/m1_uav_rgb_general")

NAMES = {
    0: "person",
    1: "vehicle",
    2: "boat",
    3: "engineering_vehicle",
    4: "excavator",
    5: "dump_truck",
    6: "vendor_cart",
}


@dataclass(frozen=True)
class Source:
    key: str
    root: Path
    kind: str
    required: bool
    note: str = ""


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def normalize(value: str) -> str:
    result = value.strip().lower()
    for char in ["-", " ", "/", "\\", ".", "(", ")", "[", "]"]:
        result = result.replace(char, "_")
    while "__" in result:
        result = result.replace("__", "_")
    return result.strip("_")


PERSON = {"person", "pedestrian"}
EXCAVATOR = {"excavator", "excavators"}
DUMP_TRUCK = {"dump_truck", "dumptruck", "dump_trucks"}
ENGINEERING = {
    "bulldozer",
    "loader",
    "wheel_loader",
    "front_loader",
    "front_end_loader",
    "bucket_loader_big",
    "bucket_loader_standart",
    "crane",
    "tower_crane",
    "roller",
    "concrete_mixer",
    "mixer",
    "construction_vehicle",
    "heavy_equipment",
    "heavy_equipment_vehicle",
    "skid_steer",
    "forklift",
    "lifting_equipment",
    "piling_machine",
    "motor_grader",
    "concrete_pump",
}
VENDOR = {
    "street_vendor",
    "street_vendors",
    "food_cart",
    "foodcart",
    "kiosk",
    "shop_on_wheels",
    "market_stall",
    "market_stalls",
    "vendor_cart",
}
BOAT = {"boat", "boats", "ship", "ships", "vessel", "motorboat", "sailboat", "fishing_boat"}
VEHICLE = {
    "car",
    "cars",
    "bus",
    "buses",
    "truck",
    "trucks",
    "van",
    "motorcycle",
    "motorbike",
    "bicycle",
    "ambulance",
    "vehicle",
    "vehicles",
    "trailer",
    "tractor_trailer",
    "tanker",
    "gazelle",
}


def target_for_name(name: str) -> int | None:
    n = normalize(name)
    # Mutually exclusive priority required by the user.
    if n in PERSON:
        return 0
    if n in EXCAVATOR:
        return 4
    if n in DUMP_TRUCK:
        return 5
    if n in ENGINEERING:
        return 3
    if n in VENDOR:
        return 6
    if n in BOAT:
        return 2
    if n in VEHICLE:
        return 1
    return None


OLD_M1_TO_ROUND31 = {
    0: 0,  # person
    1: 1,  # legacy generic vehicle, currently empty
    2: 1,  # car
    3: 1,  # truck
    4: 1,  # bus
    5: 2,  # boat
    6: 3,  # engineering_vehicle
    7: 4,  # excavator
    8: 5,  # dump_truck
    9: 6,  # vendor_cart
}


def local_env(root: Path) -> dict[str, str]:
    env = os.environ.copy()
    for path in [root / "configs" / "local_credentials.env", root / "configs" / "runtime_gpu.env"]:
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not line.strip() or line.lstrip().startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def write_configs(root: Path) -> tuple[Path, Path]:
    config = {
        "path": str((root / DATASET_ROOT_REL).resolve()),
        "train": "images/train",
        "val": "images/val",
        "test": "images/test",
        "names": NAMES,
    }
    cfg_path = root / "configs" / "m1_uav_rgb_general_round31.yaml"
    cfg_path.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")
    map_dir = root / "configs" / "class_maps"
    map_dir.mkdir(parents=True, exist_ok=True)
    map_path = map_dir / "m1_round31_class_map.yaml"
    mapping = {
        "target_names": NAMES,
        "priority": [
            "excavator before engineering_vehicle",
            "dump_truck before vehicle",
            "engineering_vehicle before vehicle",
            "vendor_cart before vehicle",
            "boat before vehicle",
            "ordinary road vehicles map to vehicle",
        ],
        "aliases": {
            "person": sorted(PERSON),
            "vehicle": sorted(VEHICLE),
            "boat": sorted(BOAT),
            "engineering_vehicle": sorted(ENGINEERING),
            "excavator": sorted(EXCAVATOR),
            "dump_truck": sorted(DUMP_TRUCK),
            "vendor_cart": sorted(VENDOR),
        },
        "old_m1_id_map": OLD_M1_TO_ROUND31,
    }
    map_path.write_text(yaml.safe_dump(mapping, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return cfg_path, map_path


def write_taxonomy_decision(root: Path, cfg_path: Path, map_path: Path) -> Path:
    path = root / "reports" / "m1_round31_taxonomy_decision.md"
    path.write_text(
        "\n".join(
            [
                "# M1 Round3.1 Taxonomy Decision",
                "",
                f"Generated: {now_utc()}",
                "",
                "Decision: M1 adopts Plan A, a coarse UAV RGB general detector.",
                "",
                "The old M1 class table mixed a generic parent class `vehicle` with child classes `car`, `truck`, and `bus`. This left `vehicle=0` and made downstream semantics ambiguous: the same object family could be represented by both parent and child labels. In Round3.1, ordinary road vehicles are folded into a single coarse `vehicle` class, while domain-specific objects that need separate operational handling remain separate.",
                "",
                "## Target Classes",
                "",
                markdown_table(["class_id", "class"], [[idx, name] for idx, name in NAMES.items()]),
                "",
                "## Files",
                "",
                markdown_table(
                    ["file", "purpose"],
                    [
                        [str(cfg_path.relative_to(root)), "Round3.1 data YAML for YOLO training"],
                        [str(map_path.relative_to(root)), "Explicit class alias and old-id remap rules"],
                    ],
                ),
                "",
                "## Non-Goals",
                "",
                "- v0.3 artifacts are not overwritten.",
                "- The old `configs/m1_uav_rgb_general.yaml` remains unchanged.",
                "- Fine-grained road semantics are handled by M5, not by M1.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def sources(root: Path) -> list[Source]:
    return [
        Source("m1_pre_round3_existing", root / "yolo" / "m1_uav_rgb_general.pre_round3_20260429_0641", "old_m1_yolo", True, "Existing VisDrone/COCO-derived M1 data before Round3 source merge."),
        Source("m1_excavators", root / "raw" / "roboflow" / "m1_excavators", "raw_yolo", True),
        Source("m1_construction_equipment", root / "raw" / "roboflow" / "m1_construction_equipment", "raw_yolo", True),
        Source("m1_street_vendors_public", root / "raw" / "roboflow" / "m1_street_vendors_public", "raw_yolo", True),
        Source("m1_foodcart", root / "raw" / "roboflow" / "m1_foodcart", "raw_yolo", True),
        Source("m1_wsod_boat", root / "raw" / "roboflow" / "m1_wsod_boat", "raw_yolo", True),
        Source("m1_vehicle_single", root / "raw" / "roboflow" / "m1_vehicle_single", "raw_yolo", False),
        Source("m1_traffic_vehicle_existing", root / "raw" / "roboflow" / "m5_traffic_vehicle", "raw_yolo", False, "Existing yolo-iuil0/traffic source previously downloaded for M5; reused as optional vehicle source."),
        Source("m1_vendor_geoai", root / "raw" / "roboflow" / "m1_vendor_geoai", "raw_yolo", False, "Known ambiguous Fixed/UnFixed labels; expected reject unless classes are remapped later."),
        Source("m1_street_vendors_big", root / "raw" / "roboflow" / "m1_street_vendors", "raw_yolo", False, "Downloaded but no YOLO class names/labels."),
        Source("m1_apoce", root / "raw" / "roboflow" / "m1_apoce", "raw_yolo", False, "Optional APOCE download failed in this run if data.yaml is missing."),
    ]


def find_data_yaml(source_root: Path) -> Path | None:
    for name in ["data.yaml", "dataset.yaml"]:
        p = source_root / name
        if p.exists():
            return p
    matches = sorted(source_root.rglob("data.yaml"))
    return matches[0] if matches else None


def read_names(data_yaml: Path | None) -> dict[int, str]:
    if not data_yaml:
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
        for image_dir, label_dir in [
            (root / alias / "images", root / alias / "labels"),
            (root / "images" / alias, root / "labels" / alias),
        ]:
            if image_dir.exists() and label_dir.exists():
                return image_dir, label_dir
    return None, None


def image_by_stem(image_dir: Path) -> dict[str, Path]:
    return {p.stem: p for p in image_dir.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES}


def convert_row(parts: list[str], target_id: int) -> str | None:
    try:
        vals = [float(v) for v in parts[1:]]
    except ValueError:
        return None
    if len(vals) == 4:
        x, y, w, h = vals
    elif len(vals) >= 6 and len(vals) % 2 == 0:
        xs = vals[0::2]
        ys = vals[1::2]
        x_min = max(0.0, min(xs))
        y_min = max(0.0, min(ys))
        x_max = min(1.0, max(xs))
        y_max = min(1.0, max(ys))
        w = x_max - x_min
        h = y_max - y_min
        x = x_min + w / 2
        y = y_min + h / 2
    else:
        return None
    if w <= 0 or h <= 0 or w > 1 or h > 1 or x < 0 or y < 0 or x > 1 or y > 1:
        return None
    return f"{target_id} {x:.6f} {y:.6f} {w:.6f} {h:.6f}"


def remap_label(label: Path, id_map: dict[int, int]) -> list[str]:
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
        row = convert_row(parts, target_id)
        if row:
            rows.append(row)
    return rows


def remap_source(source: Source, clean: bool) -> tuple[str, Path | None, dict[str, Any], str]:
    if not source.root.exists():
        return "missing", None, {}, "source directory does not exist"
    out_root = SOURCE_ROOT / source.key
    if clean and out_root.exists():
        shutil.rmtree(out_root)
    if source.kind == "old_m1_yolo":
        id_map = OLD_M1_TO_ROUND31
        names = {idx: str(idx) for idx in id_map}
        src_root = source.root
    else:
        data_yaml = find_data_yaml(source.root)
        names = read_names(data_yaml)
        if not names:
            return "rejected_no_class_names", None, {}, "no data.yaml names were found"
        id_map = {source_id: target for source_id, name in names.items() if (target := target_for_name(name)) is not None}
        if not id_map:
            return "rejected_no_mapped_classes", None, {"source_names": names}, "no source classes matched the Plan A alias map"
        src_root = data_yaml.parent if data_yaml else source.root

    total_images = 0
    total_boxes = 0
    class_boxes: Counter[int] = Counter()
    split_counts: dict[str, dict[str, Any]] = {}
    matched = {names.get(k, str(k)): NAMES[v] for k, v in sorted(id_map.items())}
    for split in ["train", "val", "test"]:
        image_dir, label_dir = split_dirs(src_root, split)
        out_img = out_root / "images" / split
        out_lab = out_root / "labels" / split
        out_img.mkdir(parents=True, exist_ok=True)
        out_lab.mkdir(parents=True, exist_ok=True)
        written = 0
        boxes = 0
        split_class_boxes: Counter[int] = Counter()
        if not image_dir or not label_dir:
            split_counts[split] = {"images": 0, "boxes": 0, "class_boxes": {}}
            continue
        images = image_by_stem(image_dir)
        for idx, label in enumerate(sorted(label_dir.rglob("*.txt"))):
            image = images.get(label.stem)
            if not image:
                continue
            rows = remap_label(label, id_map)
            if not rows:
                continue
            safe_stem = f"{normalize(source.key)}_{split}_{normalize(image.stem)}_{idx:06d}"
            if len(safe_stem) > 140:
                safe_stem = f"{normalize(source.key)}_{split}_{idx:06d}"
            shutil.copy2(image, out_img / f"{safe_stem}{image.suffix.lower()}")
            (out_lab / f"{safe_stem}.txt").write_text("\n".join(rows), encoding="utf-8")
            written += 1
            boxes += len(rows)
            for row in rows:
                target_id = int(row.split()[0])
                class_boxes[target_id] += 1
                split_class_boxes[target_id] += 1
        total_images += written
        total_boxes += boxes
        split_counts[split] = {"images": written, "boxes": boxes, "class_boxes": {NAMES[k]: v for k, v in sorted(split_class_boxes.items())}}
    stats = {
        "images": total_images,
        "boxes": total_boxes,
        "class_boxes": {NAMES[k]: v for k, v in sorted(class_boxes.items())},
        "split_counts": split_counts,
        "matched_classes": matched,
    }
    if total_boxes <= 0:
        return "rejected_no_mapped_boxes", out_root, stats, "matched classes produced no valid labels"
    return "selected", out_root, stats, ""


def collect_split_dirs(root: Path) -> tuple[list[str], list[str]]:
    imgs = []
    labs = []
    for split in ["train", "val", "test"]:
        image_dir = root / "images" / split
        label_dir = root / "labels" / split
        if image_dir.exists() and label_dir.exists():
            imgs.append(str(image_dir))
            labs.append(str(label_dir))
    return imgs, labs


def run_command(argv: list[str], root: Path, env: dict[str, str] | None = None, timeout: int | None = None) -> tuple[int, str]:
    proc = subprocess.run(argv, cwd=root, env=env, text=True, capture_output=True, timeout=timeout, check=False)
    return proc.returncode, (proc.stdout or "") + "\n" + (proc.stderr or "")


def merge_dataset(root: Path, selected_roots: list[Path]) -> tuple[str, str]:
    dataset_root = root / DATASET_ROOT_REL
    image_dirs = []
    label_dirs = []
    for source_root in selected_roots:
        imgs, labs = collect_split_dirs(source_root)
        image_dirs.extend(imgs)
        label_dirs.extend(labs)
    if not image_dirs or len(image_dirs) != len(label_dirs):
        return "merge_failed", "no selected source dirs"
    command = [
        "python3",
        "scripts/split_yolo_dataset.py",
        "--src-image-dirs",
        *image_dirs,
        "--src-label-dirs",
        *label_dirs,
        "--out-dir",
        str(dataset_root),
        "--train-ratio",
        "0.8",
        "--val-ratio",
        "0.1",
        "--seed",
        "531",
        "--dedupe",
        "--clean",
    ]
    code, output = run_command(command, root)
    write_dataset_yaml(dataset_root)
    return ("merged" if code == 0 else f"merge_failed:{code}", output[-3000:])


def write_dataset_yaml(dataset_root: Path) -> None:
    data = {
        "path": str(dataset_root.resolve()),
        "train": "images/train",
        "val": "images/val",
        "test": "images/test",
        "names": NAMES,
    }
    dataset_root.mkdir(parents=True, exist_ok=True)
    (dataset_root / "data.yaml").write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


def dataset_counts(dataset_root: Path) -> dict[int, dict[str, int]]:
    counts: dict[int, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for split in ["train", "val", "test"]:
        image_dir = dataset_root / "images" / split
        label_dir = dataset_root / "labels" / split
        counts[-1][f"{split}_images"] = sum(1 for p in image_dir.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES) if image_dir.exists() else 0
        if not label_dir.exists():
            continue
        for label in label_dir.rglob("*.txt"):
            seen = set()
            for line in label.read_text(encoding="utf-8", errors="ignore").splitlines():
                parts = line.split()
                if len(parts) != 5:
                    continue
                try:
                    cid = int(float(parts[0]))
                except ValueError:
                    continue
                counts[cid][f"{split}_boxes"] += 1
                seen.add(cid)
            for cid in seen:
                counts[cid][f"{split}_images"] += 1
    return counts


def stats_rows(counts: dict[int, dict[str, int]]) -> list[list[Any]]:
    rows = []
    for cid, name in NAMES.items():
        row = counts.get(cid, {})
        total = sum(int(row.get(f"{split}_boxes", 0)) for split in ["train", "val", "test"])
        train_boxes = int(row.get("train_boxes", 0))
        val_boxes = int(row.get("val_boxes", 0))
        gate = "pass" if train_boxes >= 200 and val_boxes > 0 else "fail"
        rows.append(
            [
                cid,
                name,
                int(row.get("train_images", 0)),
                train_boxes,
                int(row.get("val_images", 0)),
                val_boxes,
                int(row.get("test_images", 0)),
                int(row.get("test_boxes", 0)),
                total,
                gate,
            ]
        )
    return rows


def training_ready(counts: dict[int, dict[str, int]]) -> tuple[bool, str]:
    failures = []
    for cid, name in NAMES.items():
        train_boxes = int(counts.get(cid, {}).get("train_boxes", 0))
        val_boxes = int(counts.get(cid, {}).get("val_boxes", 0))
        if train_boxes < 200 or val_boxes <= 0:
            failures.append(f"{name}: train_boxes={train_boxes}, val_boxes={val_boxes}")
    vehicle_train = int(counts.get(1, {}).get("train_boxes", 0))
    if vehicle_train <= 0:
        failures.append("vehicle is still 0 after remap")
    return not failures, "; ".join(failures)


def write_stats_report(
    root: Path,
    selected_rows: list[list[Any]],
    rejected_rows: list[list[Any]],
    merge_status: str,
    merge_detail: str,
    counts: dict[int, dict[str, int]],
    ready: bool,
    ready_reason: str,
) -> Path:
    path = root / "reports" / "m1_round31_dataset_stats.md"
    path.write_text(
        "\n".join(
            [
                "# M1 Round3.1 Dataset Stats",
                "",
                f"Generated: {now_utc()}",
                "",
                "## Selected Sources",
                "",
                markdown_table(["source", "required", "images", "boxes", "class_boxes", "matched_classes"], selected_rows) if selected_rows else "No selected sources.",
                "",
                "## Rejected Or Skipped Sources",
                "",
                markdown_table(["source", "decision", "reason"], rejected_rows) if rejected_rows else "No rejected sources.",
                "",
                "## Merge",
                "",
                markdown_table(["status", "detail"], [[merge_status, merge_detail]]),
                "",
                "## Class Gate",
                "",
                markdown_table(
                    ["class_id", "class", "train_images", "train_boxes", "val_images", "val_boxes", "test_images", "test_boxes", "total_boxes", "gate"],
                    stats_rows(counts),
                ),
                "",
                "## Training Gate",
                "",
                markdown_table(["ready", "reason"], [[ready, ready_reason or "all core classes meet train>=200 and val>0"]]),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def build_dataset(root: Path, clean: bool) -> tuple[bool, str]:
    cfg, class_map = write_configs(root)
    write_taxonomy_decision(root, cfg, class_map)
    SOURCE_ROOT.mkdir(parents=True, exist_ok=True)
    selected_roots: list[Path] = []
    selected_rows: list[list[Any]] = []
    rejected_rows: list[list[Any]] = []
    for source in sources(root):
        status, out_root, stats, reason = remap_source(source, clean)
        if status == "selected" and out_root:
            selected_roots.append(out_root)
            selected_rows.append(
                [
                    source.key,
                    source.required,
                    stats["images"],
                    stats["boxes"],
                    json.dumps(stats["class_boxes"], ensure_ascii=False, sort_keys=True),
                    json.dumps(stats["matched_classes"], ensure_ascii=False, sort_keys=True),
                ]
            )
        else:
            rejected_rows.append([source.key, status, reason])
    merge_status, merge_detail = merge_dataset(root, selected_roots)
    counts = dataset_counts(root / DATASET_ROOT_REL)
    ready, reason = training_ready(counts)
    write_stats_report(root, selected_rows, rejected_rows, merge_status, merge_detail, counts, ready, reason)
    return ready, reason


def train(root: Path, env: dict[str, str], batch: str, epochs: int) -> str:
    log_dir = root / "reports" / "train_logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"{RUN_NAME}.log"
    command = [
        "yolo",
        "detect",
        "train",
        f"model={root / 'weights' / MODEL / 'round3' / 'best.pt'}",
        f"data={root / 'configs' / 'm1_uav_rgb_general_round31.yaml'}",
        "imgsz=1024",
        f"epochs={epochs}",
        f"batch={batch}",
        "device=0",
        "workers=8",
        f"project={root / 'runs' / 'train'}",
        f"name={RUN_NAME}",
        "exist_ok=True",
        "close_mosaic=10",
    ]
    with log_path.open("w", encoding="utf-8") as handle:
        handle.write("COMMAND: " + " ".join(command) + "\n")
        handle.flush()
        proc = subprocess.Popen(command, cwd=root, env=env, stdout=handle, stderr=subprocess.STDOUT, text=True)
        while proc.poll() is None:
            time.sleep(60)
    return f"ok:{log_path}" if proc.returncode == 0 else f"failed:{proc.returncode}:{log_path}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build and optionally train M1 Round3.1 coarse vehicle taxonomy.")
    parser.add_argument("--clean", action="store_true")
    parser.add_argument("--train", action="store_true")
    parser.add_argument("--batch", default="16")
    parser.add_argument("--epochs", type=int, default=100)
    args = parser.parse_args()
    root = ensure_project_dirs(project_root())
    ready, reason = build_dataset(root, args.clean)
    print(root / "reports" / "m1_round31_taxonomy_decision.md")
    print(root / "reports" / "m1_round31_dataset_stats.md")
    if not args.train:
        print(f"training_ready={ready} reason={reason}")
        return
    if not ready:
        raise SystemExit(f"Training blocked: {reason}")
    status = train(root, local_env(root), args.batch, args.epochs)
    print(f"training_status={status}")


if __name__ == "__main__":
    main()
