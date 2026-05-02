# Final Model Inventory

Generated: 2026-04-28 23:41:04 UTC

| model | run_name | covered_algorithms | train_images | val_images | class_count | best_pt | onnx | mAP50 | mAP50-95 | current_risk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| m5_road_municipal | round2_m5_road_municipal | 井盖, 交通拥堵, 路面标线, 路面破损, 路面杂物, 路面积水, 非机动车道占用, 违停区域占用, 高速应急车道占用 | 8324 | 1040 | 8 | /root/autodl-fs/xingmu_model/weights/m5_road_municipal/round2/best.pt | /root/autodl-fs/xingmu_model/weights/m5_road_municipal/round2/best.onnx | 0.506 | 0.248 | ok |
| m6_water_env | round2_m6_water_env | 船只, 垃圾包, 建筑垃圾乱堆, 水面漂浮物, 水面油污, 水面垃圾, 水面植物 | 6263 | 782 | 8 | /root/autodl-fs/xingmu_model/weights/m6_water_env/round2/best.pt | /root/autodl-fs/xingmu_model/weights/m6_water_env/round2/best.onnx | 0.557 | 0.391 | ok |
| m7_solar | round2_m7_solar | 太阳能板 | 4431 | 553 | 5 | /root/autodl-fs/xingmu_model/weights/m7_solar/round2/best.pt | /root/autodl-fs/xingmu_model/weights/m7_solar/round2/best.onnx | 0.633 | 0.386 | ok |
| m2_thermal | round2_m2_thermal | 红外人形, 红外车辆, 红外船只, 红外烟火, 非法偷盗识别 | 29864 | 3733 | 5 | /root/autodl-fs/xingmu_model/weights/m2_thermal/round2/best.pt | /root/autodl-fs/xingmu_model/weights/m2_thermal/round2/best.onnx | 0.789 | 0.553 | ok |
