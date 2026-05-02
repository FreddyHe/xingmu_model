# m7_solar Model Card

Generated: 2026-05-02 12:31:14 UTC

## Artifact

| item | value |
| --- | --- |
| model_id | m7_solar_round31 |
| display_name | M7 solar inspection detector |
| artifact_set | round31 |
| best.pt | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/best.pt |
| best.onnx | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/best.onnx |
| data.yaml | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/data.yaml |
| classes.txt | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/classes.txt |
| imgsz | 1024 |
| status | demo_ready_field_validation_required |

## Metrics

| precision | recall | mAP50 | mAP50-95 | metric_source |
| --- | --- | --- | --- | --- |
| 0.74515 | 0.54005 | 0.61696 | 0.35883 | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/results.csv |

## Class Coverage

| class_id | class | train_boxes | val_boxes | test_boxes | total_boxes | coverage | recommended_conf |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | solar_panel | 8883 | 1239 | 1407 | 11529 | supported | 0.25 |
| 1 | panel_damage | 5545 | 607 | 572 | 6724 | supported | 0.3 |
| 2 | panel_soiling | 11883 | 1324 | 1516 | 14723 | supported | 0.3 |
| 3 | hotspot | 11915 | 1425 | 1378 | 14718 | supported | 0.25 |
| 4 | shadow | 877 | 99 | 158 | 1134 | supported | 0.35 |

## Recommended Runtime

| setting | value |
| --- | --- |
| conf | 0.25 |
| iou | 0.7 |
| backend | pt or onnx |
| device | CUDA_VISIBLE_DEVICES=0 |

## Known Limitations

- Round3.1 improves shadow and soiling coverage, but PV site imagery still needs field validation.
- This is a public-data cold-start baseline for demos, integration tests, and pre-labeling.
- Direct production deployment requires real-scene field validation, hard negatives, and a small manually corrected validation set.
