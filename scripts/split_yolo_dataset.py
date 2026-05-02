from __future__ import annotations

import argparse
import hashlib
import random
import shutil
from pathlib import Path

from tqdm import tqdm

from project_utils import IMAGE_SUFFIXES


def file_hash(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha1()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def collect_pairs(image_dirs: list[str], label_dirs: list[str], dedupe: bool) -> list[tuple[Path, Path]]:
    pairs = []
    seen_hashes: set[str] = set()
    for image_dir_value, label_dir_value in zip(image_dirs, label_dirs):
        image_dir = Path(image_dir_value)
        label_dir = Path(label_dir_value)
        for image_path in sorted(image_dir.rglob("*")):
            if image_path.suffix.lower() not in IMAGE_SUFFIXES:
                continue
            label_path = label_dir / f"{image_path.stem}.txt"
            if not label_path.exists():
                continue
            if not label_path.read_text(encoding="utf-8", errors="ignore").strip():
                continue
            if dedupe:
                digest = file_hash(image_path)
                if digest in seen_hashes:
                    continue
                seen_hashes.add(digest)
            pairs.append((image_path, label_path))
    return pairs


def source_prefix(image_path: Path) -> str:
    parts = image_path.stem.split("_")
    if len(parts) >= 2 and parts[0] in {"m1", "m2", "m5", "m6", "m7"}:
        return "_".join(parts[:2])
    return image_path.parent.name.replace(" ", "_")


def output_stem(image_path: Path, index: int, max_len: int = 140) -> str:
    prefix = source_prefix(image_path)
    raw_stem = f"{prefix}_{image_path.stem}_{index:06d}"
    if len(raw_stem) <= max_len:
        return raw_stem
    digest = hashlib.sha1(str(image_path.resolve()).encode("utf-8")).hexdigest()[:16]
    return f"{prefix}_{digest}_{index:06d}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge source YOLO folders and split into train/val/test.")
    parser.add_argument("--src-image-dirs", nargs="+", required=True)
    parser.add_argument("--src-label-dirs", nargs="+", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--train-ratio", type=float, default=0.8)
    parser.add_argument("--val-ratio", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--dedupe", action="store_true", help="Drop exact duplicate images by SHA1.")
    parser.add_argument("--clean", action="store_true", help="Remove existing split images/labels under out-dir before writing.")
    args = parser.parse_args()

    if len(args.src_image_dirs) != len(args.src_label_dirs):
        raise SystemExit("--src-image-dirs and --src-label-dirs must have the same length")
    if args.train_ratio <= 0 or args.val_ratio < 0 or args.train_ratio + args.val_ratio >= 1:
        raise SystemExit("Expected 0 < train_ratio and train_ratio + val_ratio < 1")

    pairs = collect_pairs(args.src_image_dirs, args.src_label_dirs, args.dedupe)
    random.seed(args.seed)
    random.shuffle(pairs)

    total = len(pairs)
    train_count = int(total * args.train_ratio)
    val_count = int(total * args.val_ratio)
    split_pairs = {
        "train": pairs[:train_count],
        "val": pairs[train_count : train_count + val_count],
        "test": pairs[train_count + val_count :],
    }

    out_dir = Path(args.out_dir)
    if args.clean:
        for folder in [out_dir / "images", out_dir / "labels"]:
            if folder.exists():
                shutil.rmtree(folder)
    for split in ["train", "val", "test"]:
        (out_dir / "images" / split).mkdir(parents=True, exist_ok=True)
        (out_dir / "labels" / split).mkdir(parents=True, exist_ok=True)

    for split, items in split_pairs.items():
        for index, (image_path, label_path) in enumerate(tqdm(items, desc=split)):
            new_stem = output_stem(image_path, index)
            shutil.copy2(image_path, out_dir / "images" / split / f"{new_stem}{image_path.suffix.lower()}")
            shutil.copy2(label_path, out_dir / "labels" / split / f"{new_stem}.txt")

    print(f"total={total}")
    for split, items in split_pairs.items():
        print(f"{split}={len(items)}")


if __name__ == "__main__":
    main()
