# Round3 Pause Status

Generated: 2026-04-30 02:29:34 UTC

Training was paused intentionally before container restart / multi-GPU relaunch.

## Process State

- Active `train_yolo`, `yolo detect train`, `run_round3_remaining`, `validate_export`: none.
- GPU memory after pause: about 1.8 GB, training workload released.
- Round3 runner was stopped before interrupting M6, so M2/M1 will not start automatically during restart.

## M6 Checkpoint State

- Model: `m6_water_env`
- Run directory: `runs/train/round3_m6_water_env`
- Latest complete epoch in `results.csv`: `60/100`
- Latest epoch metrics: `mAP50=0.74541`, `mAP50-95=0.48660`
- Best checkpoint epoch by `mAP50-95`: `59`
- Best checkpoint metrics: `mAP50=0.74677`, `mAP50-95=0.48732`
- Original `last.pt`: `runs/train/round3_m6_water_env/weights/last.pt`
- Original `best.pt`: `runs/train/round3_m6_water_env/weights/best.pt`
- Backup directory: `weights/m6_water_env/round3_pause_20260430_022826`
- Backup symlink: `weights/m6_water_env/round3_pause_latest`

## Resume Notes

After the container is relaunched, resume M6 from:

```bash
cd /root/autodl-fs/xingmu_model
yolo detect train model=/root/autodl-fs/xingmu_model/runs/train/round3_m6_water_env/weights/last.pt resume=True
```

For multi-GPU resume, confirm visible GPU ids first, then use the same `last.pt` checkpoint with the intended device setting. Do not start `scripts/run_round3_remaining.py` until M6 has completed 100 epochs, otherwise M6 may be treated as incomplete.
