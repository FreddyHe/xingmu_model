# Conversion Summary

Generated: 2026-04-27

| source | model | status | output | counts |
| --- | --- | --- | --- | --- |
| VisDrone2019-DET train | m1_uav_rgb_general | converted | `work/visdrone_train/images`, `work/visdrone_train/labels` | 6471 images, 6471 labels |
| VisDrone2019-DET val | m1_uav_rgb_general | converted | `work/visdrone_val/images`, `work/visdrone_val/labels` | 548 images, 548 labels |
| COCO val2017 filtered | m1_uav_rgb_general | converted | `work/coco_val_m1/images`, `work/coco_val_m1/labels` | 2970 images, 2970 labels, categories person/car/truck/bus/boat |
| M1 merged split | m1_uav_rgb_general | split_done | `yolo/m1_uav_rgb_general` | total 9986, train 7988, val 998, test 1000 |
| TACO Zenodo | m6_water_env | not_converted | `raw/taco/zenodo/TACO/data` | 715 images, 2152 annotations, 60 categories; requires M6 category mapping approval before YOLO conversion |
| DOTA | m1_uav_rgb_general | not_converted | none | actual DOTA archives missing |
| LLVIP | m2_thermal | not_converted | none | image/annotation archive missing |
| D-Fire | m3_smoke_fire | not_converted | none | image/label archive missing |
| HardHat/PPE | m4_ppe | not_converted | none | archive missing |
| RDD/Road Municipal | m5_road_municipal | not_converted | none | archive missing |
| Solar/PV | m7_solar | not_converted | none | archive missing |

## M1 Class Coverage After Conversion

| class_id | class_name | status |
| --- | --- | --- |
| 0 | person | available |
| 1 | vehicle | missing |
| 2 | car | available |
| 3 | truck | available |
| 4 | bus | available |
| 5 | boat | low_data |
| 6 | engineering_vehicle | missing |
| 7 | excavator | missing |
| 8 | dump_truck | missing |
| 9 | vendor_cart | missing |

