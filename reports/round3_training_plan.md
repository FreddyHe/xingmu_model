# Training Summary

Generated: 2026-04-29 05:29:44 UTC
Execute mode: `False`

| model | status | detail | command |
| --- | --- | --- | --- |
| m5_road_municipal | planned | train_images=14505 val_images=1813 | yolo detect train model=/root/autodl-fs/xingmu_model/weights/m5_road_municipal/round2/best.pt data=/root/autodl-fs/xingmu_model/configs/m5_road_municipal.yaml imgsz=1024 epochs=100 batch=16 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=round3_m5_road_municipal exist_ok=True close_mosaic=10 |
| m6_water_env | planned | train_images=24007 val_images=3000 | yolo detect train model=/root/autodl-fs/xingmu_model/weights/m6_water_env/round2/best.pt data=/root/autodl-fs/xingmu_model/configs/m6_water_env.yaml imgsz=1024 epochs=100 batch=16 device=0 workers=8 project=/root/autodl-fs/xingmu_model/runs/train name=round3_m6_water_env exist_ok=True close_mosaic=10 |

## Logs

No training logs were generated.
