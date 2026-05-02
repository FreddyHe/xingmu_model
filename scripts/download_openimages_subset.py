from __future__ import annotations

import argparse

import fiftyone.zoo as foz

from project_utils import ensure_project_dirs, project_root


DEFAULT_CLASSES = [
    "Person",
    "Car",
    "Truck",
    "Bus",
    "Boat",
    "Motorcycle",
    "Bicycle",
    "Traffic sign",
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Download an Open Images V7 detection subset with FiftyOne.")
    parser.add_argument("--classes", nargs="+", default=DEFAULT_CLASSES)
    parser.add_argument("--train-max", type=int, default=8000)
    parser.add_argument("--val-max", type=int, default=1500)
    parser.add_argument("--splits", nargs="+", default=["train", "validation"], choices=["train", "validation", "test"])
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    dataset_dir = str(root / "raw" / "openimages")

    for split in args.splits:
        max_samples = args.train_max if split == "train" else args.val_max
        print(f"Downloading Open Images V7 split={split}, max_samples={max_samples}")
        foz.load_zoo_dataset(
            "open-images-v7",
            split=split,
            label_types=["detections"],
            classes=args.classes,
            max_samples=max_samples,
            only_matching=True,
            dataset_dir=dataset_dir,
            overwrite=False,
        )


if __name__ == "__main__":
    main()

