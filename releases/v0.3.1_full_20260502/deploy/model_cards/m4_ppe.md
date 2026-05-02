# m4_ppe Model Card

Generated: 2026-05-02 12:31:11 UTC

## Artifact

| item | value |
| --- | --- |
| model_id | m4_ppe_formal |
| display_name | M4 PPE helmet detector |
| artifact_set | formal |
| best.pt | /root/autodl-fs/xingmu_model/weights/m4_ppe/formal/best.pt |
| best.onnx | /root/autodl-fs/xingmu_model/weights/m4_ppe/formal/best.onnx |
| data.yaml | /root/autodl-fs/xingmu_model/weights/m4_ppe/formal/data.yaml |
| classes.txt | /root/autodl-fs/xingmu_model/weights/m4_ppe/formal/classes.txt |
| imgsz | 960 |
| status | demo_ready_field_validation_required |

## Metrics

| precision | recall | mAP50 | mAP50-95 | metric_source |
| --- | --- | --- | --- | --- |
| 0.623 | 0.663 | 0.656 | 0.448 | validation_report_fallback |

## Class Coverage

| class_id | class | train_boxes | val_boxes | test_boxes | total_boxes | coverage | recommended_conf |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | person | 1348 | 101 | 64 | 1513 | supported | 0.25 |
| 1 | head | 13664 | 1339 | 726 | 15729 | supported | 0.25 |
| 2 | helmet | 41459 | 3913 | 1915 | 47287 | supported | 0.25 |

## Recommended Runtime

| setting | value |
| --- | --- |
| conf | 0.25 |
| iou | 0.7 |
| backend | pt or onnx |
| device | CUDA_VISIBLE_DEVICES=0 |

## Known Limitations

- PPE labels are public-data baseline labels; site-specific helmet styles and occlusion require validation.
- This is a public-data cold-start baseline for demos, integration tests, and pre-labeling.
- Direct production deployment requires real-scene field validation, hard negatives, and a small manually corrected validation set.
