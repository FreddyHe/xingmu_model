# Training Summary

Generated: 2026-04-28 05:37:51 UTC
Execute mode: `False`

| model | status | detail | command |
| --- | --- | --- | --- |
| m2_thermal | planned | train_images=29864 val_images=3733 | yolo detect train model=/root/autodl-fs/xingmu_model/weights/m2_thermal/formal/best.pt data=/root/autodl-fs/xingmu_model/configs/m2_thermal.yaml imgsz=640 epochs=100 batch=16 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=round2_m2_thermal exist_ok=True close_mosaic=10 |
| m5_road_municipal | planned | train_images=8324 val_images=1040 | yolo detect train model=/root/autodl-fs/xingmu_model/weights/m5_road_municipal/formal/best.pt data=/root/autodl-fs/xingmu_model/configs/m5_road_municipal.yaml imgsz=1024 epochs=100 batch=16 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=round2_m5_road_municipal exist_ok=True close_mosaic=10 |
| m6_water_env | planned | train_images=6263 val_images=782 | yolo detect train model=/root/autodl-fs/xingmu_model/weights/m6_water_env/formal/best.pt data=/root/autodl-fs/xingmu_model/configs/m6_water_env.yaml imgsz=1024 epochs=100 batch=16 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=round2_m6_water_env exist_ok=True close_mosaic=10 |
| m7_solar | planned | train_images=4431 val_images=553 | yolo detect train model=/root/autodl-fs/xingmu_model/weights/m7_solar/formal/best.pt data=/root/autodl-fs/xingmu_model/configs/m7_solar.yaml imgsz=1024 epochs=100 batch=16 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=round2_m7_solar exist_ok=True close_mosaic=10 |

## Logs

No training logs were generated.
