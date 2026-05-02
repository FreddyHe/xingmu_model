# Round3 Resume Status

Generated: 2026-04-30 03:48:39 UTC

Round3 training has resumed after the manual pause.

## GPU Policy

- Allowed host GPU: `0`
- Runtime visibility: `CUDA_VISIBLE_DEVICES=0`
- YOLO device inside the process: `device=0`
- Config file: `configs/runtime_gpu.env`
- Policy document: `configs/gpu_policy.md`
- Host GPUs `1` and `2` must remain unused by this project.

## Active Session

- Screen session: `xingmu_round3_resume`
- Screen log: `reports/train_logs/round3_screen_resume_20260430_034839.log`
- Resume script: `scripts/resume_round3_m6_then_continue.sh`

## Current Plan

1. Resume `m6_water_env` from `runs/train/round3_m6_water_env/weights/last.pt`.
2. Complete M6 from epoch `61/100` through `100/100`.
3. Run Round3 validation/export for M5 and M6.
4. Train and export M2.
5. Train and export M1.
6. Regenerate dataset stats and final Round3 documents.

M3/M4 are still not retrained for Round3. M7 is still blocked because `shadow` remains below the 200-box threshold.
