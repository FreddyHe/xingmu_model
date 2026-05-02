# Training Summary

Generated: 2026-04-30 09:45:09 UTC
Execute mode: `True`

| model | status | detail | command |
| --- | --- | --- | --- |
| m2_thermal | ok | log=/root/autodl-fs/xingmu_model/reports/train_logs/round3_m2_thermal.log; best=/root/autodl-fs/xingmu_model/runs/train/round3_m2_thermal/weights/best.pt; last=/root/autodl-fs/xingmu_model/runs/train/round3_m2_thermal/weights/last.pt | yolo detect train model=/root/autodl-fs/xingmu_model/weights/m2_thermal/round2/best.pt data=/root/autodl-fs/xingmu_model/configs/m2_thermal.yaml imgsz=640 epochs=100 batch=16 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=round3_m2_thermal exist_ok=True close_mosaic=10 |

## Logs

- `/root/autodl-fs/xingmu_model/reports/train_logs/round3_m2_thermal.log`
