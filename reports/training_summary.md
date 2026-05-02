# Training Summary

Generated: 2026-04-27 13:46:55 UTC
Execute mode: `True`

| model | status | detail | command |
| --- | --- | --- | --- |
| m3_smoke_fire | ok | log=/root/autodl-fs/xingmu_model/reports/train_logs/m3_smoke_fire.log; best=/root/autodl-fs/xingmu_model/runs/train/m3_smoke_fire/weights/best.pt; last=/root/autodl-fs/xingmu_model/runs/train/m3_smoke_fire/weights/last.pt | yolo detect train model=yolo11s.pt data=/root/autodl-fs/xingmu_model/configs/m3_smoke_fire.yaml imgsz=960 epochs=3 batch=3 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=m3_smoke_fire exist_ok=True close_mosaic=10 |
| m4_ppe | ok | log=/root/autodl-fs/xingmu_model/reports/train_logs/m4_ppe.log; best=/root/autodl-fs/xingmu_model/runs/train/m4_ppe/weights/best.pt; last=/root/autodl-fs/xingmu_model/runs/train/m4_ppe/weights/last.pt | yolo detect train model=yolo11s.pt data=/root/autodl-fs/xingmu_model/configs/m4_ppe.yaml imgsz=960 epochs=3 batch=3 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=m4_ppe exist_ok=True close_mosaic=10 |
| m5_road_municipal | ok | log=/root/autodl-fs/xingmu_model/reports/train_logs/m5_road_municipal.log; best=/root/autodl-fs/xingmu_model/runs/train/m5_road_municipal/weights/best.pt; last=/root/autodl-fs/xingmu_model/runs/train/m5_road_municipal/weights/last.pt | yolo detect train model=yolo11m.pt data=/root/autodl-fs/xingmu_model/configs/m5_road_municipal.yaml imgsz=1024 epochs=3 batch=3 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=m5_road_municipal exist_ok=True close_mosaic=10 |
| m6_water_env | ok | log=/root/autodl-fs/xingmu_model/reports/train_logs/m6_water_env.log; best=/root/autodl-fs/xingmu_model/runs/train/m6_water_env/weights/best.pt; last=/root/autodl-fs/xingmu_model/runs/train/m6_water_env/weights/last.pt | yolo detect train model=yolo11m.pt data=/root/autodl-fs/xingmu_model/configs/m6_water_env.yaml imgsz=1024 epochs=3 batch=3 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=m6_water_env exist_ok=True close_mosaic=10 |
| m7_solar | ok | log=/root/autodl-fs/xingmu_model/reports/train_logs/m7_solar.log; best=/root/autodl-fs/xingmu_model/runs/train/m7_solar/weights/best.pt; last=/root/autodl-fs/xingmu_model/runs/train/m7_solar/weights/last.pt | yolo detect train model=yolo11s.pt data=/root/autodl-fs/xingmu_model/configs/m7_solar.yaml imgsz=1024 epochs=3 batch=3 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=m7_solar exist_ok=True close_mosaic=10 |
| m2_thermal | ok | log=/root/autodl-fs/xingmu_model/reports/train_logs/m2_thermal.log; best=/root/autodl-fs/xingmu_model/runs/train/m2_thermal/weights/best.pt; last=/root/autodl-fs/xingmu_model/runs/train/m2_thermal/weights/last.pt | yolo detect train model=yolo11s.pt data=/root/autodl-fs/xingmu_model/configs/m2_thermal.yaml imgsz=640 epochs=3 batch=3 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=m2_thermal exist_ok=True close_mosaic=10 |

## Logs

- `/root/autodl-fs/xingmu_model/reports/train_logs/m3_smoke_fire.log`
- `/root/autodl-fs/xingmu_model/reports/train_logs/m4_ppe.log`
- `/root/autodl-fs/xingmu_model/reports/train_logs/m5_road_municipal.log`
- `/root/autodl-fs/xingmu_model/reports/train_logs/m6_water_env.log`
- `/root/autodl-fs/xingmu_model/reports/train_logs/m7_solar.log`
- `/root/autodl-fs/xingmu_model/reports/train_logs/m2_thermal.log`
