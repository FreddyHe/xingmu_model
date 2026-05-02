#!/usr/bin/env bash
set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [ -f configs/runtime_gpu.env ]; then
  set -a
  # shellcheck disable=SC1091
  source configs/runtime_gpu.env
  set +a
fi

export CUDA_VISIBLE_DEVICES="${CUDA_VISIBLE_DEVICES:-0}"
export YOLO_DEVICE="${YOLO_DEVICE:-0}"

RUN_NAME="round3_m6_water_env"
LAST_PT="$ROOT/runs/train/${RUN_NAME}/weights/last.pt"

write_status() {
  {
    echo "# Round3 Runner Status"
    echo
    date -u "+Generated: %Y-%m-%d %H:%M:%S UTC"
    echo
    echo "$1"
  } > "$ROOT/reports/round3_runner_status.md"
}

echo "## Resume M6 then continue Round3"
date -u "+Started: %Y-%m-%d %H:%M:%S UTC"
echo "ROOT=$ROOT"
echo "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES"
echo "YOLO_DEVICE=$YOLO_DEVICE"
echo "LAST_PT=$LAST_PT"

if [ ! -f "$LAST_PT" ]; then
  write_status "Cannot resume M6 because last checkpoint is missing: \`$LAST_PT\`."
  echo "Missing checkpoint: $LAST_PT"
  exit 2
fi

if pgrep -af 'train_yolo|yolo detect train|run_round3_remaining|validate_export' >/dev/null 2>&1; then
  write_status "Refusing to start because a training/export/runner process is already active."
  echo "Active training/export/runner process found; not starting a duplicate."
  pgrep -af 'train_yolo|yolo detect train|run_round3_remaining|validate_export' || true
  exit 3
fi

write_status "Resuming M6 Round3 on host GPU \`${XINGMU_ALLOWED_HOST_GPU:-0}\` only with \`CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES\`."
yolo detect train "model=$LAST_PT" resume=True "device=$YOLO_DEVICE"
resume_code=$?
date -u "+M6 resume finished: %Y-%m-%d %H:%M:%S UTC"
echo "M6 resume return code: $resume_code"

if [ "$resume_code" -ne 0 ]; then
  write_status "M6 resume stopped with return code \`$resume_code\`; downstream M2/M1 work was not started."
  python3 scripts/generate_round3_final_docs.py
  exit "$resume_code"
fi

write_status "M6 completed; starting Round3 validate/export and downstream M2/M1 plan on host GPU \`${XINGMU_ALLOWED_HOST_GPU:-0}\` only."
python3 scripts/run_round3_remaining.py
runner_code=$?
date -u "+Round3 continuation finished: %Y-%m-%d %H:%M:%S UTC"
echo "Round3 runner return code: $runner_code"
exit "$runner_code"
