# m6_water_env Model Card

Generated: 2026-05-02 12:31:13 UTC

## Artifact

| item | value |
| --- | --- |
| model_id | m6_water_env_round3 |
| display_name | M6 water/environment detector |
| artifact_set | round3 |
| best.pt | /root/autodl-fs/xingmu_model/weights/m6_water_env/round3/best.pt |
| best.onnx | /root/autodl-fs/xingmu_model/weights/m6_water_env/round3/best.onnx |
| data.yaml | /root/autodl-fs/xingmu_model/weights/m6_water_env/round3/data.yaml |
| classes.txt | /root/autodl-fs/xingmu_model/weights/m6_water_env/round3/classes.txt |
| imgsz | 1024 |
| status | demo_ready_field_validation_required |

## Metrics

| precision | recall | mAP50 | mAP50-95 | metric_source |
| --- | --- | --- | --- | --- |
| 0.78373 | 0.67764 | 0.75577 | 0.49869 | /root/autodl-fs/xingmu_model/weights/m6_water_env/round3/results.csv |

## Class Coverage

| class_id | class | train_boxes | val_boxes | test_boxes | total_boxes | coverage | recommended_conf |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | floating_debris | 615 | 71 | 71 | 757 | supported | 0.25 |
| 1 | floating_trash | 5224 | 652 | 568 | 6444 | supported | 0.25 |
| 2 | garbage_bag | 515 | 63 | 63 | 641 | supported | 0.25 |
| 3 | construction_waste | 4163 | 502 | 609 | 5274 | supported | 0.25 |
| 4 | oil_spill | 3149 | 340 | 457 | 3946 | supported | 0.25 |
| 5 | aquatic_plant | 1305 | 144 | 170 | 1619 | supported | 0.25 |
| 6 | boat | 16123 | 2014 | 1942 | 20079 | supported | 0.25 |
| 7 | person | 52812 | 6324 | 6709 | 65845 | supported | 0.25 |

## Recommended Runtime

| setting | value |
| --- | --- |
| conf | 0.25 |
| iou | 0.7 |
| backend | pt or onnx |
| device | CUDA_VISIBLE_DEVICES=0 |

## Known Limitations

- Water surface conditions and debris categories are highly site-dependent; production use needs local validation.
- This is a public-data cold-start baseline for demos, integration tests, and pre-labeling.
- Direct production deployment requires real-scene field validation, hard negatives, and a small manually corrected validation set.
