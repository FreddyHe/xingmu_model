# m2_thermal Model Card

Generated: 2026-05-02 12:31:10 UTC

## Artifact

| item | value |
| --- | --- |
| model_id | m2_thermal_round3 |
| display_name | M2 thermal detector |
| artifact_set | round3 |
| best.pt | /root/autodl-fs/xingmu_model/weights/m2_thermal/round3/best.pt |
| best.onnx | /root/autodl-fs/xingmu_model/weights/m2_thermal/round3/best.onnx |
| data.yaml | /root/autodl-fs/xingmu_model/weights/m2_thermal/round3/data.yaml |
| classes.txt | /root/autodl-fs/xingmu_model/weights/m2_thermal/round3/classes.txt |
| imgsz | 640 |
| status | demo_ready_field_validation_required |

## Metrics

| precision | recall | mAP50 | mAP50-95 | metric_source |
| --- | --- | --- | --- | --- |
| 0.83397 | 0.80226 | 0.81894 | 0.6163 | /root/autodl-fs/xingmu_model/weights/m2_thermal/round3/results.csv |

## Class Coverage

| class_id | class | train_boxes | val_boxes | test_boxes | total_boxes | coverage | recommended_conf |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | thermal_person | 84882 | 10453 | 10509 | 105844 | supported | 0.25 |
| 1 | thermal_vehicle | 105433 | 12980 | 13887 | 132300 | supported | 0.25 |
| 2 | thermal_boat | 3033 | 368 | 383 | 3784 | supported | 0.25 |
| 3 | thermal_hotspot | 320 | 191 | 36 | 547 | supported | 0.25 |
| 4 | thermal_fire | 6100 | 767 | 767 | 7634 | supported | 0.25 |

## Recommended Runtime

| setting | value |
| --- | --- |
| conf | 0.25 |
| iou | 0.7 |
| backend | pt or onnx |
| device | CUDA_VISIBLE_DEVICES=0 |

## Known Limitations

- Thermal public data baseline; field validation is required for sensor-specific calibration.
- This is a public-data cold-start baseline for demos, integration tests, and pre-labeling.
- Direct production deployment requires real-scene field validation, hard negatives, and a small manually corrected validation set.
