# Training Summary

Generated: 2026-04-30 18:52:42 UTC
Execute mode: `True`

| model | status | detail | command |
| --- | --- | --- | --- |
| m1_uav_rgb_general | ok | log=/root/autodl-fs/xingmu_model/reports/train_logs/round3_m1_uav_rgb_general.log; best=/root/autodl-fs/xingmu_model/runs/train/round3_m1_uav_rgb_general/weights/best.pt; last=/root/autodl-fs/xingmu_model/runs/train/round3_m1_uav_rgb_general/weights/last.pt | yolo detect train model=/root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/best.pt data=/root/autodl-fs/xingmu_model/configs/m1_uav_rgb_general.yaml imgsz=1024 epochs=100 batch=16 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=round3_m1_uav_rgb_general exist_ok=True close_mosaic=10 |

## Logs

- `/root/autodl-fs/xingmu_model/reports/train_logs/round3_m1_uav_rgb_general.log`
