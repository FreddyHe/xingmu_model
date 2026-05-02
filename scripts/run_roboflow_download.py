from __future__ import annotations

import argparse
import os
import subprocess
import sys


def main() -> None:
    parser = argparse.ArgumentParser(description="Run roboflow download while redacting the API key from output.")
    parser.add_argument("dataset", help="workspace/project/version")
    parser.add_argument("--location", required=True)
    parser.add_argument("--format", default="yolov8")
    args = parser.parse_args()

    api_key = os.environ.get("ROBOFLOW_API_KEY", "")
    if not api_key:
        raise SystemExit("ROBOFLOW_API_KEY is not set")

    command = ["roboflow", "download", "-f", args.format, "-l", args.location, args.dataset]
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        env=os.environ.copy(),
    )
    assert process.stdout is not None
    for line in process.stdout:
        sys.stdout.write(line.replace(api_key, "<redacted>"))
        sys.stdout.flush()
    raise SystemExit(process.wait())


if __name__ == "__main__":
    main()
