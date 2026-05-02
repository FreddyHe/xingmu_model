# m1_uav_rgb_general Model Card

Generated: 2026-05-02 12:31:08 UTC

## Artifact

| item | value |
| --- | --- |
| model_id | m1_uav_rgb_general_round31 |
| display_name | M1 visible-light UAV general detector |
| artifact_set | round31 |
| best.pt | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/best.pt |
| best.onnx | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/best.onnx |
| data.yaml | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/data.yaml |
| classes.txt | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/classes.txt |
| imgsz | 1024 |
| status | demo_ready_field_validation_required |

## Metrics

| precision | recall | mAP50 | mAP50-95 | metric_source |
| --- | --- | --- | --- | --- |
| 0.91918 | 0.85693 | 0.90992 | 0.71061 | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/results.csv |

## Class Coverage

| class_id | class | train_boxes | val_boxes | test_boxes | total_boxes | coverage | recommended_conf |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | person | 104911 | 12779 | 13414 | 131104 | supported | 0.25 |
| 1 | vehicle | 174523 | 22195 | 22879 | 219597 | supported | 0.25 |
| 2 | boat | 725 | 76 | 103 | 904 | supported | 0.25 |
| 3 | engineering_vehicle | 1000 | 137 | 131 | 1268 | supported | 0.3 |
| 4 | excavator | 1360 | 201 | 141 | 1702 | supported | 0.3 |
| 5 | dump_truck | 1262 | 152 | 135 | 1549 | supported | 0.3 |
| 6 | vendor_cart | 1269 | 145 | 181 | 1595 | supported | 0.3 |

## Recommended Runtime

| setting | value |
| --- | --- |
| conf | 0.25 |
| iou | 0.7 |
| backend | pt or onnx |
| device | CUDA_VISIBLE_DEVICES=0 |

## Known Limitations

- Public mixed-domain cold-start data; road vehicle subtypes are intentionally folded into the coarse vehicle class.
- This is a public-data cold-start baseline for demos, integration tests, and pre-labeling.
- Direct production deployment requires real-scene field validation, hard negatives, and a small manually corrected validation set.
