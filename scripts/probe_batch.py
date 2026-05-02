from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone

from project_utils import MODEL_ORDER, TRAIN_RECIPES, ensure_project_dirs, markdown_table, project_root, write_report


GPU_MEM_RE = re.compile(r"\b(\d+(?:\.\d+)?)G\b")


def run_streaming(command: list[str], log_path):
    log_path.parent.mkdir(parents=True, exist_ok=True)
    max_gpu_mem = 0.0
    with log_path.open("w", encoding="utf-8") as handle:
        proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        assert proc.stdout is not None
        for line in proc.stdout:
            sys.stdout.write(line)
            sys.stdout.flush()
            handle.write(line)
            handle.flush()
            for match in GPU_MEM_RE.finditer(line):
                max_gpu_mem = max(max_gpu_mem, float(match.group(1)))
        return proc.wait(), max_gpu_mem


def main() -> None:
    parser = argparse.ArgumentParser(description="Probe safe YOLO batch sizes before formal training.")
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--batches", nargs="+", default=["8", "16"])
    parser.add_argument("--fraction", default="0.1")
    parser.add_argument("--device", default="0")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    if not shutil.which("yolo"):
        raise SystemExit("The `yolo` executable was not found. Install ultralytics before probing.")

    rows = []
    recommendations = []
    for model in args.models:
        if model not in MODEL_ORDER:
            rows.append([model, "", "skipped_unknown_model", "", ""])
            recommendations.append([model, ""])
            continue
        recipe = TRAIN_RECIPES[model]
        recommended = ""
        can_try_next = True
        for batch in args.batches:
            if not can_try_next:
                rows.append([model, batch, "skipped_after_failure", "", ""])
                continue
            run_name = f"batch_probe_{model}_b{batch}"
            log_path = root / "reports" / "train_logs" / f"{run_name}.log"
            command = [
                "yolo",
                "detect",
                "train",
                f"model={recipe['weights']}",
                f"data={root / 'configs' / f'{model}.yaml'}",
                f"imgsz={recipe['imgsz']}",
                "epochs=1",
                f"batch={batch}",
                f"device={args.device}",
                f"workers={args.workers}",
                f"project={root / 'runs' / 'train'}",
                f"name={run_name}",
                "exist_ok=True",
                "save=False",
                "val=False",
                "plots=False",
                f"fraction={args.fraction}",
                f"close_mosaic={recipe['close_mosaic']}",
            ]
            return_code, max_gpu_mem = run_streaming(command, log_path)
            status = "ok" if return_code == 0 else f"failed:{return_code}"
            if return_code == 0:
                recommended = batch
            else:
                can_try_next = False
            rows.append([model, batch, status, f"{max_gpu_mem:.2f}G", log_path])
        recommendations.append([model, recommended or "fallback_required"])

    write_report(
        root,
        "batch_probe_summary.md",
        "\n".join(
            [
                "# Batch Probe Summary",
                "",
                f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
                f"Probe fraction: `{args.fraction}`",
                "",
                "## Results",
                "",
                markdown_table(["model", "batch", "status", "max_gpu_mem", "log"], rows),
                "",
                "## Recommended Batch",
                "",
                markdown_table(["model", "recommended_batch"], recommendations),
            ]
        ),
    )
    print(root / "reports" / "batch_probe_summary.md")


if __name__ == "__main__":
    main()
