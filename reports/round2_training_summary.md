# Training Summary

Generated: 2026-04-28 05:41:57 UTC
Execute mode: `True`

| model | status | detail | command |
| --- | --- | --- | --- |
| m5_road_municipal | ok | log=/root/autodl-fs/xingmu_model/reports/train_logs/round2_m5_road_municipal.log; best=/root/autodl-fs/xingmu_model/runs/train/round2_m5_road_municipal/weights/best.pt; last=/root/autodl-fs/xingmu_model/runs/train/round2_m5_road_municipal/weights/last.pt | yolo detect train model=/root/autodl-fs/xingmu_model/weights/m5_road_municipal/formal/best.pt data=/root/autodl-fs/xingmu_model/configs/m5_road_municipal.yaml imgsz=1024 epochs=100 batch=16 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=round2_m5_road_municipal exist_ok=True close_mosaic=10 |
| m6_water_env | ok | log=/root/autodl-fs/xingmu_model/reports/train_logs/round2_m6_water_env.log; best=/root/autodl-fs/xingmu_model/runs/train/round2_m6_water_env/weights/best.pt; last=/root/autodl-fs/xingmu_model/runs/train/round2_m6_water_env/weights/last.pt | yolo detect train model=/root/autodl-fs/xingmu_model/weights/m6_water_env/formal/best.pt data=/root/autodl-fs/xingmu_model/configs/m6_water_env.yaml imgsz=1024 epochs=100 batch=16 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=round2_m6_water_env exist_ok=True close_mosaic=10 |
| m7_solar | ok | log=/root/autodl-fs/xingmu_model/reports/train_logs/round2_m7_solar.log; best=/root/autodl-fs/xingmu_model/runs/train/round2_m7_solar/weights/best.pt; last=/root/autodl-fs/xingmu_model/runs/train/round2_m7_solar/weights/last.pt | yolo detect train model=/root/autodl-fs/xingmu_model/weights/m7_solar/formal/best.pt data=/root/autodl-fs/xingmu_model/configs/m7_solar.yaml imgsz=1024 epochs=100 batch=16 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=round2_m7_solar exist_ok=True close_mosaic=10 |
| m2_thermal | ok | log=/root/autodl-fs/xingmu_model/reports/train_logs/round2_m2_thermal.log; best=/root/autodl-fs/xingmu_model/runs/train/round2_m2_thermal/weights/best.pt; last=/root/autodl-fs/xingmu_model/runs/train/round2_m2_thermal/weights/last.pt | yolo detect train model=/root/autodl-fs/xingmu_model/weights/m2_thermal/formal/best.pt data=/root/autodl-fs/xingmu_model/configs/m2_thermal.yaml imgsz=640 epochs=100 batch=16 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=round2_m2_thermal exist_ok=True close_mosaic=10 |

## Logs

- `/root/autodl-fs/xingmu_model/reports/train_logs/round2_m5_road_municipal.log`
- `/root/autodl-fs/xingmu_model/reports/train_logs/round2_m6_water_env.log`
- `/root/autodl-fs/xingmu_model/reports/train_logs/round2_m7_solar.log`
- `/root/autodl-fs/xingmu_model/reports/train_logs/round2_m2_thermal.log`
