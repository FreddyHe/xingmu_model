from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from datetime import datetime, timezone

from project_utils import MODEL_ORDER, TRAIN_RECIPES, count_split, ensure_project_dirs, markdown_table, project_root, write_report


def build_command(
    root,
    model: str,
    run_name: str,
    device: str,
    workers: int,
    batch: str,
    epochs: int | None,
    imgsz: int | None,
    weights: str | None,
) -> list[str]:
    recipe = TRAIN_RECIPES[model]
    train_epochs = epochs if epochs is not None else recipe["epochs"]
    train_imgsz = imgsz if imgsz is not None else recipe["imgsz"]
    train_weights = weights if weights is not None else recipe["weights"]
    return [
        "yolo",
        "detect",
        "train",
        f"model={train_weights}",
        f"data={root / 'configs' / f'{model}.yaml'}",
        f"imgsz={train_imgsz}",
        f"epochs={train_epochs}",
        f"batch={batch}",
        f"device={device}",
        f"workers={workers}",
        f"project={root / 'runs' / 'train'}",
        f"name={run_name}",
        "exist_ok=True",
        f"close_mosaic={recipe['close_mosaic']}",
    ]


def run_streaming(command: list[str], log_paths) -> int:
    handles = [path.open("w", encoding="utf-8") for path in log_paths]
    try:
        proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        assert proc.stdout is not None
        for line in proc.stdout:
            sys.stdout.write(line)
            sys.stdout.flush()
            for handle in handles:
                handle.write(line)
                handle.flush()
        return proc.wait()
    finally:
        for handle in handles:
            handle.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Train YOLO models using recipes from kaifa.md.")
    parser.add_argument("--models", nargs="+", default=["m1_uav_rgb_general", "m3_smoke_fire", "m4_ppe", "m5_road_municipal"])
    parser.add_argument("--execute", action="store_true", help="Actually launch YOLO training. Default writes a plan only.")
    parser.add_argument("--device", default="0")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--batch", default="-1")
    parser.add_argument("--min-train-images", type=int, default=500)
    parser.add_argument("--epochs-override", type=int, default=None, help="Override recipe epochs for this run.")
    parser.add_argument("--imgsz-override", type=int, default=None, help="Override recipe image size for this run.")
    parser.add_argument("--run-prefix", default="", help="Prefix for Ultralytics run names and log filenames.")
    parser.add_argument("--run-suffix", default="", help="Suffix for Ultralytics run names and log filenames.")
    parser.add_argument("--summary-name", default="training_summary.md", help="Report filename under reports/.")
    parser.add_argument(
        "--initial-weights",
        choices=["recipe", "formal", "round2", "legacy"],
        default="recipe",
        help="Use recipe pretrained weights, weights/<model>/<formal|round2>/best.pt, or legacy weights/<model>/best.pt when available.",
    )
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    (root / "reports" / "train_logs").mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    rows = []
    logs = []

    if args.execute and not shutil.which("yolo"):
        raise SystemExit("The `yolo` executable was not found. Install ultralytics before training.")

    for model in args.models:
        run_name = f"{args.run_prefix}{model}{args.run_suffix}"
        if model not in MODEL_ORDER:
            rows.append([model, "skipped", "unknown model", ""])
            continue
        train_counts = count_split(root, model, "train")
        val_counts = count_split(root, model, "val")
        weights = None
        if args.initial_weights in {"formal", "round2", "legacy"}:
            if args.initial_weights == "legacy":
                previous_weights = root / "weights" / model / "best.pt"
            else:
                previous_weights = root / "weights" / model / args.initial_weights / "best.pt"
            if previous_weights.exists():
                weights = str(previous_weights)
            else:
                rows.append([model, f"skipped_missing_{args.initial_weights}_weights", f"missing={previous_weights}", ""])
                continue
        command = build_command(root, model, run_name, args.device, args.workers, args.batch, args.epochs_override, args.imgsz_override, weights)
        command_text = " ".join(command)
        if train_counts["images"] < args.min_train_images:
            rows.append([model, "skipped_low_data", f"train_images={train_counts['images']}", command_text])
            continue
        if val_counts["images"] == 0:
            rows.append([model, "skipped_no_val", "validation split is empty", command_text])
            continue
        if not args.execute:
            rows.append([model, "planned", f"train_images={train_counts['images']} val_images={val_counts['images']}", command_text])
            continue

        log_path = root / "logs" / f"train_{run_name}.log"
        report_log_path = root / "reports" / "train_logs" / f"{run_name}.log"
        return_code = run_streaming(command, [log_path, report_log_path])
        status = "ok" if return_code == 0 else f"failed:{return_code}"
        best_path = root / "runs" / "train" / run_name / "weights" / "best.pt"
        last_path = root / "runs" / "train" / run_name / "weights" / "last.pt"
        rows.append(
            [
                model,
                status,
                f"log={report_log_path}; best={best_path if best_path.exists() else ''}; last={last_path if last_path.exists() else ''}",
                command_text,
            ]
        )
        logs.append(str(report_log_path))

    write_report(
        root,
        args.summary_name,
        "\n".join(
            [
                "# Training Summary",
                "",
                f"Generated: {now}",
                f"Execute mode: `{args.execute}`",
                "",
                markdown_table(["model", "status", "detail", "command"], rows),
                "",
                "## Logs",
                "",
                "\n".join(f"- `{path}`" for path in logs) if logs else "No training logs were generated.",
            ]
        ),
    )
    print(root / "reports" / args.summary_name)


if __name__ == "__main__":
    main()
