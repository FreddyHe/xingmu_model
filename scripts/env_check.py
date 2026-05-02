from __future__ import annotations

import argparse
import importlib
import importlib.metadata
import importlib.util
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone

from project_utils import ensure_project_dirs, markdown_table, project_root, write_report


PYTHON_MODULES = [
    "torch",
    "ultralytics",
    "fiftyone",
    "gdown",
    "kaggle",
    "roboflow",
    "pycocotools",
    "lxml",
    "tqdm",
    "cv2",
    "PIL",
    "sklearn",
    "sahi",
    "yaml",
    "pandas",
    "openpyxl",
    "imagehash",
]

BINARIES = ["git", "git-lfs", "wget", "curl", "unzip", "7z", "rsync", "jq", "tree", "yolo"]


def load_project_env() -> None:
    root = project_root()
    for path in [root / "configs" / "local_credentials.env", root / "configs" / "runtime_gpu.env"]:
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not line.strip() or line.lstrip().startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and value and key not in os.environ:
                os.environ[key] = value


def module_status(name: str) -> tuple[str, str]:
    try:
        mod = importlib.import_module(name)
    except Exception as exc:  # noqa: BLE001
        if importlib.util.find_spec(name) is not None:
            try:
                version = importlib.metadata.version(name)
            except importlib.metadata.PackageNotFoundError:
                version = ""
            return "installed_config_needed", f"{version} ({exc.__class__.__name__})"
        return "missing", exc.__class__.__name__
    version = getattr(mod, "__version__", "")
    return "ok", str(version or "")


def torch_status() -> list[list[str]]:
    try:
        import torch
    except Exception as exc:  # noqa: BLE001
        return [["torch import", "failed", exc.__class__.__name__]]

    rows = [["torch", "ok", str(torch.__version__)]]
    cuda_available = bool(torch.cuda.is_available())
    rows.append(["cuda available", str(cuda_available), ""])
    if cuda_available:
        rows.append(["gpu 0", torch.cuda.get_device_name(0), ""])
        rows.append(["cuda version", str(torch.version.cuda), ""])
    return rows


def command_version(binary: str) -> str:
    path = shutil.which(binary)
    if not path:
        return ""
    for args in ([binary, "--version"], [binary, "-version"], [binary, "version"]):
        try:
            proc = subprocess.run(args, check=False, text=True, capture_output=True, timeout=5)
        except Exception:
            continue
        output = (proc.stdout or proc.stderr).strip().splitlines()
        if output:
            return output[0][:120]
    return path


def build_report() -> str:
    root = ensure_project_dirs(project_root())
    load_project_env()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    module_rows = []
    for name in PYTHON_MODULES:
        status, version = module_status(name)
        module_rows.append([name, status, version])

    binary_rows = []
    for binary in BINARIES:
        path = shutil.which(binary)
        binary_rows.append([binary, "ok" if path else "missing", path or "", command_version(binary)])

    gpu_rows = torch_status()
    missing_modules = [name for name, status, _ in module_rows if status == "missing"]
    config_needed_modules = [name for name, status, _ in module_rows if status == "installed_config_needed"]
    missing_bins = [name for name, status, *_ in binary_rows if status != "ok"]

    lines = [
        "# Environment Check",
        "",
        f"Generated: {now}",
        f"Project root: `{root}`",
        f"Python: `{sys.version.split()[0]}`",
        f"Executable: `{sys.executable}`",
        f"Platform: `{platform.platform()}`",
        "",
        "## GPU",
        "",
        markdown_table(["item", "status", "detail"], gpu_rows),
        "",
        "## Python Modules",
        "",
        markdown_table(["module", "status", "version/error"], module_rows),
        "",
        "## Command Line Tools",
        "",
        markdown_table(["binary", "status", "path", "version"], binary_rows),
        "",
        "## Notes",
        "",
    ]
    if missing_modules:
        lines.append("- Missing Python modules: `" + "`, `".join(missing_modules) + "`.")
        lines.append("- Install with `python3 -m pip install -r requirements.txt` when network access is available.")
    else:
        lines.append("- Required Python modules are importable.")
    if config_needed_modules:
        lines.append("- Installed modules needing credentials/config: `" + "`, `".join(config_needed_modules) + "`.")
    if missing_bins:
        lines.append("- Missing command line tools: `" + "`, `".join(missing_bins) + "`.")
    else:
        lines.append("- Required command line tools are available.")
    if not any(row[0] == "cuda available" and row[1] == "True" for row in gpu_rows):
        lines.append("- CUDA is unavailable. Do not start GPU training until the driver/runtime is fixed.")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Check training environment and write reports/env_check.md.")
    parser.add_argument("--print", action="store_true", help="Also print the report to stdout.")
    args = parser.parse_args()
    root = ensure_project_dirs(project_root())
    report = build_report()
    path = write_report(root, "env_check.md", report)
    if args.print:
        print(report)
    else:
        print(path)


if __name__ == "__main__":
    main()
