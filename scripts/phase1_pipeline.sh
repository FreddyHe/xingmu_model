#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
export PROJECT_ROOT

python3 "$PROJECT_ROOT/scripts/bootstrap_project.py"
python3 "$PROJECT_ROOT/scripts/env_check.py"
python3 "$PROJECT_ROOT/scripts/scene_coverage_report.py"
python3 "$PROJECT_ROOT/scripts/download_datasets.py"
python3 "$PROJECT_ROOT/scripts/dataset_stats.py"
python3 "$PROJECT_ROOT/scripts/visualize_yolo_samples.py" --models m1_uav_rgb_general m3_smoke_fire m4_ppe m5_road_municipal --samples 100
python3 "$PROJECT_ROOT/scripts/train_yolo.py"
python3 "$PROJECT_ROOT/scripts/validate_export.py"

echo "Phase 1 dry-run pipeline completed. Reports are in $PROJECT_ROOT/reports."

