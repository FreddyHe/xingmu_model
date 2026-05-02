from __future__ import annotations

import argparse
import csv
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from project_utils import TRAIN_RECIPES, ensure_project_dirs, markdown_table, project_root, write_report


TRACKED_MODELS = ["m5_road_municipal", "m6_water_env", "m2_thermal", "m1_uav_rgb_general"]
PROCESS_PATTERN = "resume_round3_m6_then_continue|yolo detect train|train_yolo|run_round3_remaining|validate_export"


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def run_text(command: list[str]) -> tuple[int, str]:
    proc = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    return proc.returncode, proc.stdout.strip()


def max_epoch_and_metrics(root: Path, model: str) -> dict[str, str]:
    path = root / "runs" / "train" / f"round3_{model}" / "results.csv"
    if not path.exists():
        return {"epoch": "0", "best_epoch": "", "mAP50": "", "mAP50-95": "", "last_mAP50": "", "last_mAP50-95": ""}
    max_epoch = 0
    best_epoch = ""
    best_map95 = -1.0
    best_map50 = ""
    last_map50 = ""
    last_map95 = ""
    with path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            try:
                epoch = int(float(row.get("epoch", "0") or 0))
            except ValueError:
                continue
            max_epoch = max(max_epoch, epoch)
            last_map50 = row.get("metrics/mAP50(B)", "")
            last_map95 = row.get("metrics/mAP50-95(B)", "")
            try:
                score = float(row.get("metrics/mAP50-95(B)", "") or -1)
            except ValueError:
                score = -1.0
            if score > best_map95:
                best_map95 = score
                best_epoch = str(epoch)
                best_map50 = row.get("metrics/mAP50(B)", "")
    return {
        "epoch": str(max_epoch),
        "best_epoch": best_epoch,
        "mAP50": best_map50,
        "mAP50-95": f"{best_map95:.5f}" if best_map95 >= 0 else "",
        "last_mAP50": last_map50,
        "last_mAP50-95": last_map95,
    }


def train_complete(root: Path, model: str) -> bool:
    metrics = max_epoch_and_metrics(root, model)
    expected = int(TRAIN_RECIPES[model]["epochs"])
    run_dir = root / "runs" / "train" / f"round3_{model}" / "weights"
    return int(metrics["epoch"]) >= expected and (run_dir / "best.pt").exists() and (run_dir / "last.pt").exists()


def export_complete(root: Path, model: str) -> bool:
    out = root / "weights" / model / "round3"
    return (out / "best.pt").exists() and (out / "last.pt").exists() and (out / "best.onnx").exists()


def active_processes() -> list[str]:
    code, text = run_text(["pgrep", "-af", PROCESS_PATTERN])
    if code != 0 or not text:
        return []
    return [line for line in text.splitlines() if "monitor_round3_plan.py" not in line]


def screen_state() -> str:
    _, text = run_text(["screen", "-ls"])
    for line in text.splitlines():
        if "xingmu_round3_resume" in line:
            return line.strip()
    return "not_running"


def gpu_state() -> str:
    code, text = run_text(
        [
            "nvidia-smi",
            "--query-gpu=index,memory.used,utilization.gpu,temperature.gpu,power.draw",
            "--format=csv,noheader",
        ]
    )
    return text if code == 0 else f"nvidia-smi failed: {text}"


def model_rows(root: Path) -> list[list[str]]:
    rows: list[list[str]] = []
    for model in TRACKED_MODELS:
        metrics = max_epoch_and_metrics(root, model)
        expected = str(TRAIN_RECIPES[model]["epochs"])
        rows.append(
            [
                model,
                f"{metrics['epoch']}/{expected}",
                "yes" if train_complete(root, model) else "no",
                "yes" if export_complete(root, model) else "no",
                metrics["best_epoch"],
                metrics["mAP50"],
                metrics["mAP50-95"],
                metrics["last_mAP50"],
                metrics["last_mAP50-95"],
            ]
        )
    return rows


def all_done(root: Path) -> bool:
    return all(train_complete(root, model) and export_complete(root, model) for model in TRACKED_MODELS)


def write_monitor(root: Path) -> None:
    processes = active_processes()
    runner_status = root / "reports" / "round3_runner_status.md"
    runner_text = runner_status.read_text(encoding="utf-8", errors="ignore").strip() if runner_status.exists() else ""
    report = "\n".join(
        [
            "# Round3 Live Monitor",
            "",
            f"Generated: {now()}",
            "",
            "## Completion",
            "",
            f"- all_required_models_trained_and_exported: `{all_done(root)}`",
            f"- active_round3_processes: `{len(processes)}`",
            f"- screen_session: `{screen_state()}`",
            "",
            "## GPU State",
            "",
            "```text",
            gpu_state(),
            "```",
            "",
            "## Model State",
            "",
            markdown_table(
                [
                    "model",
                    "epoch",
                    "train_complete",
                    "export_complete",
                    "best_epoch",
                    "best_mAP50",
                    "best_mAP50-95",
                    "last_mAP50",
                    "last_mAP50-95",
                ],
                model_rows(root),
            ),
            "",
            "## Active Processes",
            "",
            "```text",
            "\n".join(processes[:40]) if processes else "none",
            "```",
            "",
            "## Runner Status",
            "",
            runner_text,
        ]
    )
    write_report(root, "round3_live_monitor.md", report)


def main() -> None:
    parser = argparse.ArgumentParser(description="Monitor Round3 training/export until the current plan is complete.")
    parser.add_argument("--interval", type=int, default=300)
    parser.add_argument("--until-complete", action="store_true")
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    while True:
        write_monitor(root)
        processes = active_processes()
        done = all_done(root)
        print(f"{now()} done={done} active_processes={len(processes)}", flush=True)
        if done:
            raise SystemExit(0)
        if args.until_complete and not processes:
            raise SystemExit(2)
        if not args.until_complete:
            raise SystemExit(0)
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
