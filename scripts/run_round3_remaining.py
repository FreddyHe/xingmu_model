from __future__ import annotations

import argparse
import csv
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from project_utils import TRAIN_RECIPES, ensure_project_dirs, project_root


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def is_alive(pid: int) -> bool:
    stat_path = Path("/proc") / str(pid) / "stat"
    if stat_path.exists():
        try:
            fields = stat_path.read_text(encoding="utf-8", errors="ignore").split()
        except OSError:
            fields = []
        if len(fields) >= 3 and fields[2] == "Z":
            return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def max_epoch(root: Path, model: str) -> int:
    path = root / "runs" / "train" / f"round3_{model}" / "results.csv"
    if not path.exists():
        return 0
    value = 0
    with path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            try:
                value = max(value, int(float(row.get("epoch", "0") or 0)))
            except ValueError:
                continue
    return value


def train_complete(root: Path, model: str) -> bool:
    run_dir = root / "runs" / "train" / f"round3_{model}"
    best = run_dir / "weights" / "best.pt"
    last = run_dir / "weights" / "last.pt"
    expected = int(TRAIN_RECIPES[model]["epochs"])
    return best.exists() and last.exists() and max_epoch(root, model) >= expected


def write_status(root: Path, message: str) -> None:
    path = root / "reports" / "round3_runner_status.md"
    path.write_text(f"# Round3 Runner Status\n\nGenerated: {now()}\n\n{message}\n", encoding="utf-8")


def run_command(root: Path, command: list[str], log: Path, label: str) -> int:
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8") as handle:
        handle.write(f"\n\n## {label}\n")
        handle.write(f"Started: {now()}\n")
        handle.write("Command: " + " ".join(command) + "\n\n")
        handle.flush()
        proc = subprocess.Popen(command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        assert proc.stdout is not None
        for line in proc.stdout:
            sys.stdout.write(line)
            sys.stdout.flush()
            handle.write(line)
            handle.flush()
        code = proc.wait()
        handle.write(f"\nFinished: {now()}\nReturn code: {code}\n")
        handle.flush()
    return code


def resume_incomplete_run(root: Path, log: Path, model: str) -> bool:
    run_dir = root / "runs" / "train" / f"round3_{model}"
    last = run_dir / "weights" / "last.pt"
    current_epoch = max_epoch(root, model)
    expected = int(TRAIN_RECIPES[model]["epochs"])
    if not last.exists() or current_epoch <= 0 or current_epoch >= expected:
        return False
    write_status(root, f"Resuming incomplete `{model}` round3 run from `{last}` at epoch {current_epoch}/{expected}.")
    code = run_command(
        root,
        ["yolo", "detect", "train", f"model={last}", "resume=True"],
        log,
        f"resume {model} from last.pt",
    )
    if code == 0 and train_complete(root, model):
        return True
    write_status(root, f"`{model}` resume ended before completion; not starting a fresh run from earlier weights.")
    return False


def train_with_fallback(root: Path, log: Path, model: str, initial_weights: str, summary_name: str) -> bool:
    if train_complete(root, model):
        write_status(root, f"`{model}` already has a complete round3 run; skipping retrain.")
        return True
    if resume_incomplete_run(root, log, model):
        return True
    if (root / "runs" / "train" / f"round3_{model}" / "weights" / "last.pt").exists():
        return False
    for batch in ["16", "8"]:
        code = run_command(
            root,
            [
                "python3",
                "scripts/train_yolo.py",
                "--models",
                model,
                "--execute",
                "--run-prefix",
                "round3_",
                "--summary-name",
                summary_name,
                "--batch",
                batch,
                "--initial-weights",
                initial_weights,
            ],
            log,
            f"train {model} batch={batch}",
        )
        if code == 0 and train_complete(root, model):
            return True
        write_status(root, f"`{model}` did not complete with batch={batch}; next fallback will run if available.")
    write_status(root, f"`{model}` failed to complete after batch fallback.")
    return False


def validate_export(root: Path, log: Path, models: list[str], report_suffix: str) -> None:
    runnable = [model for model in models if train_complete(root, model)]
    if not runnable:
        write_status(root, f"No complete models to validate/export for `{report_suffix}`.")
        return
    run_command(
        root,
        [
            "python3",
            "scripts/validate_export.py",
            "--models",
            *runnable,
            "--execute",
            "--run-prefix",
            "round3_",
            "--weights-subdir",
            "round3",
            "--validation-report-name",
            f"round3_validation_summary{report_suffix}.md",
            "--inventory-report-name",
            f"round3_model_inventory{report_suffix}.md",
        ],
        log,
        f"validate/export {','.join(runnable)}",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Finish Round3 training/export/reporting after the current M5/M6 run exits.")
    parser.add_argument("--wait-pid", type=int, default=0)
    parser.add_argument("--poll-seconds", type=int, default=60)
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    log = root / "reports" / "train_logs" / "round3_remaining_runner.log"
    write_status(root, "Round3 remaining runner started.")

    if args.wait_pid:
        while is_alive(args.wait_pid):
            write_status(root, f"Waiting for existing M5/M6 training pid `{args.wait_pid}` to finish.")
            time.sleep(args.poll_seconds)

    if not train_complete(root, "m5_road_municipal"):
        if not train_with_fallback(root, log, "m5_road_municipal", "round2", "round3_training_summary_m5_retry.md"):
            write_status(root, "`m5_road_municipal` is incomplete; stopping Round3 runner before downstream work.")
            return

    validate_export(root, log, ["m5_road_municipal", "m6_water_env"], "")

    if not train_complete(root, "m6_water_env"):
        if not train_with_fallback(root, log, "m6_water_env", "round2", "round3_training_summary_m6_retry.md"):
            write_status(root, "`m6_water_env` is incomplete; stopping Round3 runner before M2/M1.")
            return
        validate_export(root, log, ["m6_water_env"], "_m6_retry")

    train_with_fallback(root, log, "m2_thermal", "round2", "round3_training_summary_m2.md")
    validate_export(root, log, ["m2_thermal"], "_m2")

    train_with_fallback(root, log, "m1_uav_rgb_general", "legacy", "round3_training_summary_m1.md")
    validate_export(root, log, ["m1_uav_rgb_general"], "_m1")

    run_command(root, ["python3", "scripts/dataset_stats.py"], log, "dataset stats")
    run_command(root, ["python3", "scripts/generate_round3_final_docs.py"], log, "final docs")
    run_command(
        root,
        [
            "grep",
            "-R",
            "--exclude=local_credentials.env",
            "-n",
            "KGAT_\\|[REDACTED_ROBOFLOW_API_KEY]",
            "reports",
            "configs",
            "README.md",
        ],
        log,
        "secret scan",
    )
    write_status(root, "Round3 remaining runner finished. Check `reports/develop_2_completion_summary.md` and `reports/final_model_inventory_v03.md`.")


if __name__ == "__main__":
    main()
