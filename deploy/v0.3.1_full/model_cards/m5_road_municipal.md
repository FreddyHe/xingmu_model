# m5_road_municipal Model Card

Generated: 2026-05-02 12:31:12 UTC

## Artifact

| item | value |
| --- | --- |
| model_id | m5_road_municipal_round3 |
| display_name | M5 road and municipal detector |
| artifact_set | round3 |
| best.pt | /root/autodl-fs/xingmu_model/weights/m5_road_municipal/round3/best.pt |
| best.onnx | /root/autodl-fs/xingmu_model/weights/m5_road_municipal/round3/best.onnx |
| data.yaml | /root/autodl-fs/xingmu_model/weights/m5_road_municipal/round3/data.yaml |
| classes.txt | /root/autodl-fs/xingmu_model/weights/m5_road_municipal/round3/classes.txt |
| imgsz | 1024 |
| status | demo_ready_field_validation_required |

## Metrics

| precision | recall | mAP50 | mAP50-95 | metric_source |
| --- | --- | --- | --- | --- |
| 0.70282 | 0.65942 | 0.67123 | 0.4205 | /root/autodl-fs/xingmu_model/weights/m5_road_municipal/round3/results.csv |

## Class Coverage

| class_id | class | train_boxes | val_boxes | test_boxes | total_boxes | coverage | recommended_conf |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | pothole | 6565 | 780 | 840 | 8185 | supported | 0.25 |
| 1 | crack | 6360 | 811 | 833 | 8004 | supported | 0.25 |
| 2 | road_damage | 1068 | 91 | 116 | 1275 | supported | 0.25 |
| 3 | road_debris | 2640 | 341 | 260 | 3241 | supported | 0.25 |
| 4 | manhole | 2083 | 240 | 267 | 2590 | supported | 0.25 |
| 5 | traffic_marking | 19732 | 2686 | 2478 | 24896 | supported | 0.25 |
| 6 | waterlogging | 770 | 102 | 112 | 984 | supported | 0.25 |
| 7 | vehicle | 8345 | 1181 | 997 | 10523 | supported | 0.25 |

## Recommended Runtime

| setting | value |
| --- | --- |
| conf | 0.25 |
| iou | 0.7 |
| backend | pt or onnx |
| device | CUDA_VISIBLE_DEVICES=0 |

## Known Limitations

- Road damage and municipal object domains are mixed; controlled field validation is required.
- This is a public-data cold-start baseline for demos, integration tests, and pre-labeling.
- Direct production deployment requires real-scene field validation, hard negatives, and a small manually corrected validation set.
