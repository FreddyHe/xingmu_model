# m3_smoke_fire Model Card

Generated: 2026-05-02 12:31:10 UTC

## Artifact

| item | value |
| --- | --- |
| model_id | m3_smoke_fire_formal |
| display_name | M3 smoke/fire detector |
| artifact_set | formal |
| best.pt | /root/autodl-fs/xingmu_model/weights/m3_smoke_fire/formal/best.pt |
| best.onnx | /root/autodl-fs/xingmu_model/weights/m3_smoke_fire/formal/best.onnx |
| data.yaml | /root/autodl-fs/xingmu_model/weights/m3_smoke_fire/formal/data.yaml |
| classes.txt | /root/autodl-fs/xingmu_model/weights/m3_smoke_fire/formal/classes.txt |
| imgsz | 960 |
| status | demo_ready_field_validation_required |

## Metrics

| precision | recall | mAP50 | mAP50-95 | metric_source |
| --- | --- | --- | --- | --- |
| 0.778 | 0.69 | 0.766 | 0.439 | validation_report_fallback |

## Class Coverage

| class_id | class | train_boxes | val_boxes | test_boxes | total_boxes | coverage | recommended_conf |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | smoke | 6647 | 2418 | 1399 | 10464 | supported | 0.25 |
| 1 | fire | 9909 | 3025 | 1748 | 14682 | supported | 0.25 |

## Recommended Runtime

| setting | value |
| --- | --- |
| conf | 0.25 |
| iou | 0.7 |
| backend | pt or onnx |
| device | CUDA_VISIBLE_DEVICES=0 |

## Known Limitations

- Smoke/fire appearance varies strongly by camera, time, and scene; use for demo and pre-labeling before field tuning.
- This is a public-data cold-start baseline for demos, integration tests, and pre-labeling.
- Direct production deployment requires real-scene field validation, hard negatives, and a small manually corrected validation set.
