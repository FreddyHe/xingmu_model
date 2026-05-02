# Final Model Inventory

Generated: 2026-04-30 09:43:38 UTC

| model | run_name | covered_algorithms | train_images | val_images | class_count | best_pt | onnx | mAP50 | mAP50-95 | current_risk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| m5_road_municipal | round3_m5_road_municipal | 井盖, 交通拥堵, 路面标线, 路面破损, 路面杂物, 路面积水, 非机动车道占用, 违停区域占用, 高速应急车道占用 | 14505 | 1813 | 8 | /root/autodl-fs/xingmu_model/weights/m5_road_municipal/round3/best.pt | /root/autodl-fs/xingmu_model/weights/m5_road_municipal/round3/best.onnx | 0.671 | 0.421 | ok |
| m6_water_env | round3_m6_water_env | 船只, 垃圾包, 建筑垃圾乱堆, 水面漂浮物, 水面油污, 水面垃圾, 水面植物 | 24007 | 3000 | 8 | /root/autodl-fs/xingmu_model/weights/m6_water_env/round3/best.pt | /root/autodl-fs/xingmu_model/weights/m6_water_env/round3/best.onnx | 0.755 | 0.498 | ok |
