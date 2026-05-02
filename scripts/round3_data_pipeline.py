from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import yaml

from project_utils import IMAGE_SUFFIXES, ensure_project_dirs, load_yaml, markdown_table, project_root, write_report


ROUND3_ROOT = Path("/data/xingmu_model_yolo_round3")
ROUND3_SOURCE_ROOT = Path("/data/xingmu_model_yolo_round3_sources")


@dataclass(frozen=True)
class Candidate:
    key: str
    model: str
    platform: str
    dataset: str
    raw_dir: str
    target_classes: tuple[str, ...]
    class_map: dict[str, int]
    priority: str = "A"
    note: str = ""


def aliases(*names: str, target: int) -> dict[str, int]:
    return {name: target for name in names}


def candidates() -> list[Candidate]:
    m5_vehicle = aliases("car", "cars", "bus", "buses", "truck", "trucks", "van", "motorcycle", "motorbike", "vehicle", "vehicles", target=7)
    m5_marking = aliases(
        "zebra_crossing",
        "crosswalk",
        "white_line",
        "yellow_line",
        "bus_lane",
        "no_parking",
        "arrow",
        "faded_line",
        "damaged_line",
        "normal_line",
        "road_marking",
        "marking",
        "line",
        target=5,
    )
    m5_debris = aliases("debris", "litter", "garbage", "road_litter", "object_on_road", "obstacle", "trash", target=3)
    m6_person = aliases("human", "person", "swimmer", "drowning_person", "people", target=7)
    m6_debris = aliases("debris", "rubbish", "trash", "floating_object", "floating_objects", "garbage", "waste", "litter", target=0)
    m6_bag = aliases("garbage_bag", "trashbag", "trash_bag", "plastic_bag", "bag", target=2)
    m6_construction = aliases(
        "brick",
        "rebar",
        "concrete",
        "ceramic",
        "wood",
        "disposed_waste",
        "construction_waste",
        "construction_and_demolition_waste",
        "demolition_waste",
        "cd_waste",
        "roll_off_dumpster",
        target=3,
    )
    m6_boat = aliases("boat", "ship", "vessel", "buoy", target=6)
    m2_boat = aliases("boat", "vessel", "ship", "fishing_boat", "warship", "tanker", "sailboat", "canoe", target=2)
    m2_hotspot = aliases("hotspot", "hotspots", "pv_hotspot", "panel_with_hotspots", "anomaly", target=3)
    m7_shadow = aliases("shadow", "shadows", target=4)
    m7_soiling = aliases("dust", "dusty", "soiling", "soiled", "dust_solar_panel", "dust_solar_panels", "dusty_solar_panel", "snow", target=2)
    m7_panel = aliases("solar_panel", "panel", "clean_solar_panel", "clean_solar_panels", target=0)
    m1_equipment = aliases("wheel_loader", "bulldozer", "front_loader", "dozer", "crane", "concrete_mixer", "construction_vehicle", "engineering_vehicle", target=6)
    m1_excavator = aliases("excavator", "excavators", target=7)
    m1_dump = aliases("dump_truck", "dumptruck", "dump_trucks", target=8)
    m1_vehicle = aliases("truck", "trucks", "vehicle", "vehicles", "heavy_truck", "medium_truck", "light_truck", target=1)
    m1_vendor = aliases("street_vendor", "street_vendors", "market_stall", "market_stalls", "foodcart", "food_cart", "kiosk", "shop_on_wheels", target=9)
    m1_boat = aliases("boat", "boats", "ship", "vessel", "motorboat", target=5)

    return [
        Candidate("m5_vehicle_5cls", "m5_road_municipal", "kaggle", "hammadjavaid/vehicle-object-detection-dataset-5-classes", "raw/kaggle/m5_vehicle_5cls", ("vehicle",), m5_vehicle),
        Candidate("m5_bdd100k_vehicle", "m5_road_municipal", "kaggle", "a7madmostafa/bdd100k-yolo", "raw/kaggle/m5_bdd100k_vehicle", ("vehicle",), m5_vehicle, priority="A-"),
        Candidate("m5_traffic_vehicle", "m5_road_municipal", "roboflow", "yolo-iuil0/traffic-4zbse/1", "raw/roboflow/m5_traffic_vehicle", ("vehicle",), m5_vehicle, priority="B"),
        Candidate("m5_road_marking", "m5_road_municipal", "roboflow", "road-mark/road-marking-cnzo6/1", "raw/roboflow/m5_road_marking", ("traffic_marking",), m5_marking),
        Candidate("m5_road_marking_damage", "m5_road_municipal", "roboflow", "markdamages/road-marking-zvq3d/1", "raw/roboflow/m5_road_marking_damage", ("traffic_marking",), m5_marking),
        Candidate("m5_rmdd", "m5_road_municipal", "roboflow", "rmdd/road-marking-damage-detection/1", "raw/roboflow/m5_rmdd", ("traffic_marking",), m5_marking, priority="B"),
        Candidate("m5_road_debris", "m5_road_municipal", "roboflow", "fallen-object/detection-of-dribes-on-roads-gzats/1", "raw/roboflow/m5_road_debris", ("road_debris",), m5_debris),
        Candidate("m5_road_debris2", "m5_road_municipal", "roboflow", "hind-althabi/road-debris-iya6s/1", "raw/roboflow/m5_road_debris2", ("road_debris",), m5_debris, priority="A-"),
        Candidate("m5_road_litter", "m5_road_municipal", "roboflow", "ruis-workspace-ndeeo/road-litter/1", "raw/roboflow/m5_road_litter", ("road_debris",), m5_debris, priority="B"),
        Candidate("m6_afo_floating_person", "m6_water_env", "kaggle", "jangsienicajzkowy/afo-aerial-dataset-of-floating-objects", "raw/kaggle/m6_afo_floating_person", ("person", "floating_debris"), {**m6_person, **m6_debris}),
        Candidate("m6_person_water", "m6_water_env", "roboflow", "drowning-detection/person-detection-in-water/1", "raw/roboflow/m6_person_water", ("person",), m6_person),
        Candidate("m6_wsodd", "m6_water_env", "roboflow", "maritime-cumkb/wsodd_maritime/1", "raw/roboflow/m6_wsodd", ("person", "floating_debris"), {**m6_person, **m6_debris, **m6_boat}, priority="A-"),
        Candidate("m6_buoys_boats", "m6_water_env", "roboflow", "clearwater/buoys-and-boats/1", "raw/roboflow/m6_buoys_boats", ("person",), {**m6_person, **m6_boat}, priority="A-"),
        Candidate("m6_waste_drone", "m6_water_env", "kaggle", "nikitabreskanu/waste-detection-yolo", "raw/kaggle/m6_waste_drone", ("floating_debris",), m6_debris, priority="B"),
        Candidate("m6_garbage_yolo", "m6_water_env", "kaggle", "spellsharp/garbage-data", "raw/kaggle/m6_garbage_yolo", ("floating_debris",), m6_debris, priority="B"),
        Candidate("m6_garbage_bag", "m6_water_env", "roboflow", "test-uvgnt/garbage-bag-lzonr-zlama/1", "raw/roboflow/m6_garbage_bag", ("garbage_bag",), m6_bag),
        Candidate("m6_trashbag", "m6_water_env", "roboflow", "garbage-bag/trashbag-finder/1", "raw/roboflow/m6_trashbag", ("garbage_bag",), m6_bag, priority="A-"),
        Candidate("m6_garbage_detection", "m6_water_env", "kaggle", "viswaprakash1990/garbage-detection", "raw/kaggle/m6_garbage_detection", ("garbage_bag", "floating_debris"), {**m6_bag, **m6_debris}, priority="B"),
        Candidate("m6_construction_waste", "m6_water_env", "roboflow", "josiahs-project/construction-waste-fx7td/1", "raw/roboflow/m6_construction_waste", ("construction_waste",), m6_construction),
        Candidate("m6_construction_waste_id", "m6_water_env", "roboflow", "royal-melbourne-institute-of-technology/construction-waste-id/1", "raw/roboflow/m6_construction_waste_id", ("construction_waste",), m6_construction, priority="A-"),
        Candidate("m6_construction_debris", "m6_water_env", "roboflow", "mtp-yes1o/construction-debris/1", "raw/roboflow/m6_construction_debris", ("construction_waste",), m6_construction, priority="B"),
        Candidate("m6_cd_waste", "m6_water_env", "roboflow", "images-r8w7j/construction-and-demolition-waste/1", "raw/roboflow/m6_cd_waste", ("construction_waste",), m6_construction, priority="B"),
        Candidate("m2_thermal_objects_marine", "m2_thermal", "roboflow", "marine-detector-yolo/thermal-objects-marine-etdae/1", "raw/roboflow/m2_thermal_objects_marine", ("thermal_boat",), m2_boat),
        Candidate("m2_maritime_ir", "m2_thermal", "roboflow", "k4s/maritime-detection-ir/1", "raw/roboflow/m2_maritime_ir", ("thermal_boat",), m2_boat),
        Candidate("m2_thermal_ships", "m2_thermal", "roboflow", "ali-pxypy/thermal-ships-moctp/1", "raw/roboflow/m2_thermal_ships", ("thermal_boat",), m2_boat, priority="A-"),
        Candidate("m2_thermal_ships2", "m2_thermal", "roboflow", "ships-exh8d/thermal-ships-rl2lb/1", "raw/roboflow/m2_thermal_ships2", ("thermal_boat",), m2_boat, priority="A-"),
        Candidate("m2_ir_boat", "m2_thermal", "roboflow", "njust-oxpbo/infrared-boat/1", "raw/roboflow/m2_ir_boat", ("thermal_boat",), m2_boat, priority="B"),
        Candidate("m2_pv_hotspot", "m2_thermal", "roboflow", "thermal-images-of-solar-panels/solar-hotspot-gu8ap/1", "raw/roboflow/m2_pv_hotspot", ("thermal_hotspot",), m2_hotspot, priority="A-"),
        Candidate("m2_small_hotspot", "m2_thermal", "roboflow", "lexs-space/solar-panel-thermal-hotspots/1", "raw/roboflow/m2_small_hotspot", ("thermal_hotspot",), m2_hotspot, priority="B"),
        Candidate("m7_shadow", "m7_solar", "roboflow", "research-yolov/solar-panel-defects-gcmm8/1", "raw/roboflow/m7_shadow", ("shadow",), {**m7_shadow, **m7_soiling}),
        Candidate("m7_dust", "m7_solar", "roboflow", "solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1", "raw/roboflow/m7_dust", ("panel_soiling",), {**m7_soiling, **m7_panel}),
        Candidate("m7_dust2", "m7_solar", "roboflow", "ahmed-tamer/solar-panels-dust-detection/1", "raw/roboflow/m7_dust2", ("panel_soiling",), m7_soiling, priority="A-"),
        Candidate("m1_excavators", "m1_uav_rgb_general", "roboflow", "mohamed-sabek-6zmr6/excavators-cwlh0/1", "raw/roboflow/m1_excavators", ("excavator", "engineering_vehicle"), {**m1_excavator, **m1_equipment, **m1_vehicle}),
        Candidate("m1_rf100_excavators", "m1_uav_rgb_general", "roboflow", "roboflow-100/excavators-czvg9/1", "raw/roboflow/m1_rf100_excavators", ("excavator",), m1_excavator, priority="A-"),
        Candidate("m1_construction_equipment", "m1_uav_rgb_general", "roboflow", "semcons/construction-equipment-6r96y-twbv8/1", "raw/roboflow/m1_construction_equipment", ("engineering_vehicle", "excavator", "dump_truck"), {**m1_equipment, **m1_excavator, **m1_dump}),
        Candidate("m1_earthmoving", "m1_uav_rgb_general", "kaggle", "mohamad91hallak/earthmoving-equipment-tracking", "raw/kaggle/m1_earthmoving", ("engineering_vehicle", "excavator"), {**m1_equipment, **m1_excavator, **m1_vehicle}, priority="B"),
        Candidate("m1_construction_vehicle", "m1_uav_rgb_general", "kaggle", "cubeai/construction-vehicle-detection-for-yolov8", "raw/kaggle/m1_construction_vehicle", ("engineering_vehicle", "excavator", "dump_truck"), {**m1_equipment, **m1_excavator, **m1_dump}, priority="B"),
        Candidate("m1_street_vendors", "m1_uav_rgb_general", "roboflow", "project-nkh5c/street-vendors-6xixf/1", "raw/roboflow/m1_street_vendors", ("vendor_cart",), m1_vendor),
        Candidate("m1_street_vendors_public", "m1_uav_rgb_general", "roboflow", "public-2mrlb/street-vendors/1", "raw/roboflow/m1_street_vendors_public", ("vendor_cart",), m1_vendor, priority="A-"),
        Candidate("m1_vendor_geoai", "m1_uav_rgb_general", "roboflow", "geoai-projects/street-vendor-detection/1", "raw/roboflow/m1_vendor_geoai", ("vendor_cart",), m1_vendor, priority="B"),
        Candidate("m1_foodcart", "m1_uav_rgb_general", "roboflow", "1-2b31n/foodcart-qj59z/1", "raw/roboflow/m1_foodcart", ("vendor_cart",), m1_vendor, priority="B"),
        Candidate("m1_boat_yolo", "m1_uav_rgb_general", "kaggle", "samuelayman/boat-dataset", "raw/kaggle/m1_boat_yolo", ("boat",), m1_boat),
        Candidate("m1_boat_angles", "m1_uav_rgb_general", "kaggle", "aryanraj13/boats-at-different-angles-and-distancesyolo", "raw/kaggle/m1_boat_angles", ("boat",), m1_boat, priority="A-"),
        Candidate("m1_boats_voc", "m1_uav_rgb_general", "kaggle", "yamqwe/boats-boats-boats-object-detection", "raw/kaggle/m1_boats_voc", ("boat",), m1_boat, priority="A-", note="VOC candidate; remap only if YOLO labels are present."),
        Candidate("m1_wsod_boat", "m1_uav_rgb_general", "roboflow", "wsod/water-surface-object-detection/1", "raw/roboflow/m1_wsod_boat", ("boat",), m1_boat, priority="B"),
    ]


def normalize(value: str) -> str:
    return value.strip().lower().replace("-", "_").replace(" ", "_").replace("/", "_")


def load_local_env(root: Path) -> dict[str, str]:
    env = os.environ.copy()
    cred = root / "configs" / "local_credentials.env"
    if not cred.exists():
        return env
    for line in cred.read_text(encoding="utf-8", errors="ignore").splitlines():
        if not line.strip() or line.strip().startswith("#") or "=" not in line:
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


def run_command(argv: list[str], root: Path, env: dict[str, str], timeout: int | None = None) -> tuple[int, str]:
    try:
        proc = subprocess.run(argv, cwd=root, env=env, text=True, capture_output=True, timeout=timeout, check=False)
        text = (proc.stdout or "") + "\n" + (proc.stderr or "")
        return_code = proc.returncode
    except subprocess.TimeoutExpired as exc:
        text = ((exc.stdout or "") if isinstance(exc.stdout, str) else "") + "\n" + ((exc.stderr or "") if isinstance(exc.stderr, str) else "")
        text += f"\nTIMEOUT after {timeout}s"
        return_code = 124
    for secret_key in ["KAGGLE_API_TOKEN", "KAGGLE_KEY", "ROBOFLOW_API_KEY"]:
        secret = env.get(secret_key)
        if secret:
            text = text.replace(secret, "<redacted>")
    return return_code, text[-5000:]


def find_data_yaml(raw_root: Path) -> Path | None:
    for name in ["data.yaml", "dataset.yaml"]:
        candidate = raw_root / name
        if candidate.exists():
            return candidate
    matches = sorted(raw_root.rglob("data.yaml"))
    return matches[0] if matches else None


def read_names(data_yaml: Path | None) -> dict[int, str]:
    if data_yaml is None:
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
        candidates = [
            (root / alias / "images", root / alias / "labels"),
            (root / "images" / alias, root / "labels" / alias),
        ]
        for image_dir, label_dir in candidates:
            if image_dir.exists() and label_dir.exists():
                return image_dir, label_dir
    return None, None


def inspect_yolo(root: Path) -> dict[str, object]:
    data_yaml = find_data_yaml(root)
    if data_yaml is not None:
        root = data_yaml.parent
    names = read_names(data_yaml)
    boxes = 0
    images = 0
    class_boxes: Counter[str] = Counter()
    splits = {}
    for split in ["train", "val", "test"]:
        image_dir, label_dir = split_dirs(root, split)
        split_images = 0
        split_boxes = 0
        if image_dir and image_dir.exists():
            split_images = sum(1 for path in image_dir.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES)
        if label_dir and label_dir.exists():
            for label in label_dir.rglob("*.txt"):
                for line in label.read_text(encoding="utf-8", errors="ignore").splitlines():
                    parts = line.split()
                    if len(parts) != 5:
                        continue
                    try:
                        class_id = int(float(parts[0]))
                    except ValueError:
                        continue
                    split_boxes += 1
                    class_boxes[names.get(class_id, str(class_id))] += 1
        splits[split] = {"images": split_images, "boxes": split_boxes}
        images += split_images
        boxes += split_boxes
    return {"root": str(root), "data_yaml": str(data_yaml or ""), "names": names, "images": images, "boxes": boxes, "class_boxes": dict(class_boxes), "splits": splits}


def class_map_arg(mapping: dict[str, int]) -> str:
    return ",".join(f"{key}:{value}" for key, value in sorted(mapping.items()))


def download_kaggle(root: Path, candidate: Candidate, env: dict[str, str], execute: bool, download_timeout: int) -> tuple[str, str]:
    raw_dir = root / candidate.raw_dir
    raw_dir.mkdir(parents=True, exist_ok=True)
    files_code, files_output = run_command(["kaggle", "datasets", "files", candidate.dataset], root, env, timeout=120)
    if files_code != 0:
        proxy_code, proxy_output = run_command(["kaggle", "datasets", "files", candidate.dataset], root, proxy_env(env), timeout=120)
        if proxy_code != 0:
            return "files_failed", files_output + "\nPROXY_RETRY:\n" + proxy_output
        env = proxy_env(env)
        files_output = proxy_output
    if not execute:
        return "planned", files_output
    if any(raw_dir.rglob("*")):
        return "existing", files_output
    code, output = run_command(["kaggle", "datasets", "download", "-d", candidate.dataset, "-p", str(raw_dir), "--unzip"], root, env, timeout=download_timeout)
    if code != 0:
        proxy_code, proxy_output = run_command(["kaggle", "datasets", "download", "-d", candidate.dataset, "-p", str(raw_dir), "--unzip"], root, proxy_env(env), timeout=download_timeout)
        if proxy_code == 0:
            return "downloaded_proxy", proxy_output
        return "download_failed", output + "\nPROXY_RETRY:\n" + proxy_output
    return "downloaded", output


def project_version_count(root: Path, dataset: str, env: dict[str, str]) -> int | None:
    project = "/".join(dataset.strip("/").split("/")[:2])
    code, output = run_command(["python3", "scripts/probe_roboflow_dataset.py", project], root, env, timeout=120)
    if code != 0:
        code, output = run_command(["python3", "scripts/probe_roboflow_dataset.py", project], root, proxy_env(env), timeout=120)
        if code != 0:
            return None
    try:
        payload = json.loads(output)
    except json.JSONDecodeError:
        return None
    versions = payload.get("versions")
    return versions if isinstance(versions, int) else None


def download_roboflow(root: Path, candidate: Candidate, env: dict[str, str], execute: bool, download_timeout: int) -> tuple[str, str, str]:
    raw_dir = root / candidate.raw_dir
    raw_dir.mkdir(parents=True, exist_ok=True)
    if not execute:
        return "planned", candidate.dataset, ""
    if find_data_yaml(raw_dir):
        return "existing", candidate.dataset, ""
    datasets_to_try = [candidate.dataset]
    parts = candidate.dataset.strip("/").split("/")
    if len(parts) == 3 and parts[2].isdigit():
        count = project_version_count(root, candidate.dataset, env)
        if count:
            base = "/".join(parts[:2])
            for version in range(count, 0, -1):
                candidate_id = f"{base}/{version}"
                if candidate_id not in datasets_to_try:
                    datasets_to_try.append(candidate_id)
    last_output = ""
    for dataset in datasets_to_try:
        code, output = run_command(["python3", "scripts/run_roboflow_download.py", dataset, "--location", str(raw_dir), "--format", "yolov8"], root, env, timeout=download_timeout)
        last_output = output
        if code == 0:
            return "downloaded", dataset, output
        proxy_code, proxy_output = run_command(["python3", "scripts/run_roboflow_download.py", dataset, "--location", str(raw_dir), "--format", "yolov8"], root, proxy_env(env), timeout=download_timeout)
        last_output = output + "\nPROXY_RETRY:\n" + proxy_output
        if proxy_code == 0:
            return "downloaded_proxy", dataset, proxy_output
    return "download_failed", ",".join(datasets_to_try), last_output


def remap_source(root: Path, candidate: Candidate, inspect: dict[str, object], execute: bool) -> tuple[str, str, dict[str, object]]:
    data_yaml = Path(str(inspect.get("data_yaml") or ""))
    if not data_yaml.exists():
        return "rejected_no_yolo_yaml", "No data.yaml found; conversion needed or dataset is not YOLO.", {}
    src_root = Path(str(inspect["root"]))
    out_root = ROUND3_SOURCE_ROOT / candidate.model / candidate.key
    command = [
        "python3",
        "scripts/remap_yolo_dataset.py",
        "--src-root",
        str(src_root),
        "--out-root",
        str(out_root),
        "--data-yaml",
        str(data_yaml),
        "--class-map",
        class_map_arg(candidate.class_map),
        "--source-prefix",
        candidate.key,
        "--clean",
    ]
    if not execute:
        return "planned", " ".join(command), {}
    code, output = run_command(command, root, os.environ.copy(), timeout=None)
    if code != 0:
        names = inspect.get("names", {})
        return "rejected_remap_failed", output + f"\nsource_names={names}", {}
    remapped = inspect_yolo(out_root)
    if int(remapped.get("boxes", 0)) <= 0:
        return "rejected_no_mapped_boxes", output, remapped
    return "selected", output, remapped


def model_class_ids(root: Path, model: str) -> dict[str, int]:
    names = load_yaml(root / "configs" / f"{model}.yaml").get("names", {})
    return {str(name): int(idx) for idx, name in names.items()}


def collect_split_pairs(model_root: Path) -> tuple[list[str], list[str]]:
    image_dirs = []
    label_dirs = []
    for split in ["train", "val", "test"]:
        image_dir = model_root / "images" / split
        label_dir = model_root / "labels" / split
        if image_dir.exists() and label_dir.exists():
            image_dirs.append(str(image_dir))
            label_dirs.append(str(label_dir))
    return image_dirs, label_dirs


def merge_model(root: Path, model: str, source_roots: list[Path], activate: bool) -> tuple[str, str]:
    out_dir = ROUND3_ROOT / model
    image_dirs, label_dirs = collect_split_pairs(root / "yolo" / model)
    for source_root in source_roots:
        src_images, src_labels = collect_split_pairs(source_root)
        image_dirs.extend(src_images)
        label_dirs.extend(src_labels)
    if len(image_dirs) != len(label_dirs) or not image_dirs:
        return "merge_skipped", "No source image/label dirs"
    command = [
        "python3",
        "scripts/split_yolo_dataset.py",
        "--src-image-dirs",
        *image_dirs,
        "--src-label-dirs",
        *label_dirs,
        "--out-dir",
        str(out_dir),
        "--train-ratio",
        "0.8",
        "--val-ratio",
        "0.1",
        "--dedupe",
        "--clean",
    ]
    code, output = run_command(command, root, os.environ.copy(), timeout=None)
    if code != 0:
        return "merge_failed", output
    write_source_map(out_dir)
    if activate:
        link = root / "yolo" / model
        if link.is_symlink():
            link.unlink()
            link.symlink_to(out_dir, target_is_directory=True)
        elif not link.exists():
            link.symlink_to(out_dir, target_is_directory=True)
        else:
            return "merged_not_activated", f"{output}\nExisting yolo/{model} is not a symlink; left unchanged."
    return "merged", output


def write_source_map(model_root: Path) -> None:
    rows = ["split,image,label,source_dataset"]
    for split in ["train", "val", "test"]:
        image_dir = model_root / "images" / split
        label_dir = model_root / "labels" / split
        if not image_dir.exists():
            continue
        for image in sorted(path for path in image_dir.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES):
            label = label_dir / f"{image.stem}.txt"
            stem_parts = image.stem.split("_")
            source = "_".join(stem_parts[:2]) if stem_parts and stem_parts[0] in {"m1", "m2", "m5", "m6", "m7"} else "round2_existing"
            rows.append(f"{split},{image.relative_to(model_root)},{label.relative_to(model_root)},{source}")
    (model_root / "source_dataset_map.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")


def class_box_counts(model_root: Path) -> Counter[int]:
    counts: Counter[int] = Counter()
    for label in (model_root / "labels").rglob("*.txt"):
        for line in label.read_text(encoding="utf-8", errors="ignore").splitlines():
            parts = line.split()
            if len(parts) != 5:
                continue
            try:
                counts[int(float(parts[0]))] += 1
            except ValueError:
                continue
    return counts


def action_for_rejection(candidate: Candidate, decision: str, reason: str) -> str:
    if decision == "deferred_skip_platform":
        if candidate.platform == "kaggle":
            return "Retry this Kaggle slug separately when large Kaggle downloads are stable, or provide an alternate bbox dataset slug."
        return "Retry this platform separately, or provide an accessible dataset URL/version."
    if decision == "download_or_probe_failed":
        if candidate.platform == "roboflow":
            return "Provide a valid Roboflow Universe link/version, confirm the project is public or grant API access, and confirm it exports YOLO bbox."
        if candidate.platform == "kaggle":
            return "Provide a valid Kaggle dataset slug, confirm account access/license acceptance, or provide a direct downloadable archive."
        return "Provide a reachable dataset URL and access instructions."
    if decision in {"not_yolo_detection", "rejected_no_yolo_yaml"}:
        return "Provide a detection bbox export in YOLO/COCO/VOC/OpenImages/VisDrone/DOTA/xView format, or provide conversion instructions."
    if decision in {"rejected_remap_failed", "rejected_no_mapped_boxes"}:
        return "Confirm the source class names that should map to the target classes, or provide a dataset whose labels directly contain the needed category."
    if "classification" in reason.lower() or "segmentation" in reason.lower():
        return "Provide bbox annotations, or approve/define a mask-to-bbox conversion for segmentation sources."
    return "Provide a replacement dataset link, access credentials if needed, and bbox label format details."


def dataset_stats_rows(root: Path, models: list[str]) -> list[list[object]]:
    rows = []
    for model in models:
        model_root = root / "yolo" / model
        names = load_yaml(root / "configs" / f"{model}.yaml").get("names", {})
        class_counts = class_box_counts(model_root)
        for split in ["train", "val", "test"]:
            image_dir = model_root / "images" / split
            label_dir = model_root / "labels" / split
            images = sum(1 for path in image_dir.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES) if image_dir.exists() else 0
            labels = sum(1 for _ in label_dir.rglob("*.txt")) if label_dir.exists() else 0
            boxes = 0
            if label_dir.exists():
                for label in label_dir.rglob("*.txt"):
                    boxes += sum(1 for line in label.read_text(encoding="utf-8", errors="ignore").splitlines() if len(line.split()) == 5)
            rows.append([model, split, images, labels, boxes, ""])
        for class_id, name in sorted(names.items(), key=lambda item: int(item[0])):
            rows.append([model, "class", "", "", class_counts[int(class_id)], name])
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Download, inspect, remap, and merge Round3 missing-class datasets.")
    parser.add_argument("--models", nargs="+", default=["m5_road_municipal", "m6_water_env"])
    parser.add_argument("--execute-downloads", action="store_true")
    parser.add_argument("--activate", action="store_true", help="Point yolo/<model> symlinks to Round3 merged data after merge.")
    parser.add_argument("--min-new-boxes", type=int, default=200)
    parser.add_argument("--prefer-proxy", action="store_true", help="Use the local proxy environment first for dataset downloads.")
    parser.add_argument("--download-timeout", type=int, default=1800)
    parser.add_argument("--skip-platforms", nargs="*", default=[])
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    ROUND3_ROOT.mkdir(parents=True, exist_ok=True)
    ROUND3_SOURCE_ROOT.mkdir(parents=True, exist_ok=True)
    env = load_local_env(root)
    if args.prefer_proxy:
        env = proxy_env(env)
    selected_candidates = [candidate for candidate in candidates() if candidate.model in set(args.models)]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    download_rows = []
    selected_rows = []
    rejected_rows = []
    action_rows = []
    mapping_rows = []
    source_roots_by_model: dict[str, list[Path]] = {model: [] for model in args.models}

    for candidate in selected_candidates:
        raw_dir = root / candidate.raw_dir
        if candidate.platform in set(args.skip_platforms):
            decision = "deferred_skip_platform"
            reason = f"Skipped platform `{candidate.platform}` for this run; retry separately."
            download_rows.append([candidate.model, candidate.key, candidate.platform, candidate.dataset, candidate.raw_dir, decision])
            rejected_rows.append([candidate.model, candidate.key, decision, reason])
            action_rows.append([candidate.model, candidate.key, candidate.platform, candidate.dataset, candidate.target_classes, decision, action_for_rejection(candidate, decision, reason)])
            continue
        if candidate.platform == "kaggle":
            download_status, download_detail = download_kaggle(root, candidate, env, args.execute_downloads, args.download_timeout)
            actual_dataset = candidate.dataset
        else:
            download_status, actual_dataset, download_detail = download_roboflow(root, candidate, env, args.execute_downloads, args.download_timeout)
        download_rows.append([candidate.model, candidate.key, candidate.platform, actual_dataset, candidate.raw_dir, download_status])
        if download_status not in {"downloaded", "downloaded_proxy", "existing"}:
            decision = "download_or_probe_failed"
            reason = download_detail.replace("\n", "<br>")
            rejected_rows.append([candidate.model, candidate.key, decision, reason])
            action_rows.append([candidate.model, candidate.key, candidate.platform, actual_dataset, candidate.target_classes, decision, action_for_rejection(candidate, decision, reason)])
            continue

        inspected = inspect_yolo(raw_dir)
        source_names = inspected.get("names", {})
        if not source_names:
            decision = "not_yolo_detection"
            reason = f"inspect={inspected}"
            rejected_rows.append([candidate.model, candidate.key, decision, reason])
            action_rows.append([candidate.model, candidate.key, candidate.platform, actual_dataset, candidate.target_classes, decision, action_for_rejection(candidate, decision, reason)])
            continue
        remap_status, remap_detail, remapped = remap_source(root, candidate, inspected, args.execute_downloads)
        for source_name, target_id in sorted(candidate.class_map.items()):
            mapping_rows.append([candidate.model, candidate.key, source_name, target_id])
        if remap_status != "selected":
            reason = remap_detail.replace("\n", "<br>")
            rejected_rows.append([candidate.model, candidate.key, remap_status, reason])
            action_rows.append([candidate.model, candidate.key, candidate.platform, actual_dataset, candidate.target_classes, remap_status, action_for_rejection(candidate, remap_status, reason)])
            continue
        out_root = ROUND3_SOURCE_ROOT / candidate.model / candidate.key
        source_roots_by_model[candidate.model].append(out_root)
        selected_rows.append(
            [
                candidate.model,
                candidate.key,
                actual_dataset,
                candidate.target_classes,
                remapped.get("images", 0),
                remapped.get("boxes", 0),
                remapped.get("class_boxes", {}),
            ]
        )

    merge_rows = []
    for model, source_roots in source_roots_by_model.items():
        if not source_roots:
            merge_rows.append([model, "skipped_no_selected_sources", ""])
            continue
        status, detail = merge_model(root, model, source_roots, args.activate)
        merge_rows.append([model, status, detail.replace("\n", "<br>")[-2000:]])

    stats_rows = dataset_stats_rows(root, args.models)
    write_report(
        root,
        "round3_download_report.md",
        "\n".join(
            [
                "# Round3 Download Report",
                "",
                f"Generated: {now}",
                f"Execute downloads: `{args.execute_downloads}`",
                "",
                markdown_table(["model", "key", "platform", "dataset", "raw_dir", "status"], download_rows),
            ]
        ),
    )
    write_report(
        root,
        "round3_selected_datasets.md",
        "\n".join(
            [
                "# Round3 Selected Datasets",
                "",
                f"Generated: {now}",
                "",
                markdown_table(["model", "key", "dataset", "target_classes", "images", "boxes", "class_boxes"], selected_rows)
                if selected_rows
                else "No selected datasets.",
            ]
        ),
    )
    write_report(
        root,
        "round3_rejected_datasets.md",
        "\n".join(
            [
                "# Round3 Rejected Or Deferred Datasets",
                "",
                f"Generated: {now}",
                "",
                markdown_table(["model", "key", "decision", "reason"], rejected_rows) if rejected_rows else "No rejected datasets.",
            ]
        ),
    )
    write_report(
        root,
        "round3_need_user_action.md",
        "\n".join(
            [
                "# Round3 Need User Action",
                "",
                f"Generated: {now}",
                "",
                "This report lists only Round3 sources that were deferred, inaccessible, not bbox detection, or could not be mapped safely. Secrets are not written here.",
                "",
                markdown_table(["model", "key", "platform", "dataset", "target_classes", "decision", "needed_user_support"], action_rows)
                if action_rows
                else "No user action is currently required for the selected models.",
            ]
        ),
    )
    write_report(
        root,
        "round3_class_mapping.md",
        "\n".join(
            [
                "# Round3 Class Mapping",
                "",
                f"Generated: {now}",
                "",
                markdown_table(["model", "source_key", "source_alias", "target_class_id"], mapping_rows),
            ]
        ),
    )
    write_report(
        root,
        "round3_merge_report.md",
        "\n".join(
            [
                "# Round3 Merge Report",
                "",
                f"Generated: {now}",
                "",
                markdown_table(["model", "status", "detail"], merge_rows),
            ]
        ),
    )
    write_report(
        root,
        "round3_dataset_stats.md",
        "\n".join(
            [
                "# Round3 Dataset Stats",
                "",
                f"Generated: {now}",
                "",
                markdown_table(["model", "split_or_class", "images", "labels", "boxes", "class_name"], stats_rows),
            ]
        ),
    )
    print(root / "reports" / "round3_download_report.md")
    print(root / "reports" / "round3_selected_datasets.md")
    print(root / "reports" / "round3_dataset_stats.md")


if __name__ == "__main__":
    main()
