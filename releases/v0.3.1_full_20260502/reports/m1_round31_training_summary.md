# M1 Round3.1 Training Summary

Generated: 2026-05-02 09:15:13 UTC

## Run

| item | value |
| --- | --- |
| run_name | round31_m1_uav_rgb_general |
| source_weight | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round3/best.pt |
| data_yaml | /root/autodl-fs/xingmu_model/configs/m1_uav_rgb_general_round31.yaml |
| output_dir | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31 |
| train_images | 13243 |
| val_images | 1655 |
| epochs_logged | 100 |
| effective_batch | 8 |
| batch_decision | batch=16 was attempted first, but CUDA OOM fallback in TaskAlignedAssigner made it unstable; training resumed from last.pt with batch=8. |
| batch16_probe_archive | /root/autodl-fs/xingmu_model/reports/train_logs/batch_probe_archive/round31_m1_uav_rgb_general_b16_unstable_before_interrupt.log |
| device | 0 with CUDA_VISIBLE_DEVICES=0 |

## Best Metrics From Training Results

| best_epoch | precision | recall | mAP50 | mAP50-95 | last_epoch | last_mAP50 | last_mAP50-95 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.91918 | 0.85693 | 0.90992 | 0.71061 | 100 | 0.86471 | 0.65316 |

## Class Coverage

| class_id | class | train_images | train_boxes | val_images | val_boxes | test_images | test_boxes | total_boxes | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | person | 7099 | 104911 | 881 | 12779 | 925 | 13414 | 131104 | supported |
| 1 | vehicle | 7473 | 174523 | 936 | 22195 | 961 | 22879 | 219597 | supported |
| 2 | boat | 335 | 725 | 39 | 76 | 40 | 103 | 904 | supported |
| 3 | engineering_vehicle | 962 | 1000 | 129 | 137 | 124 | 131 | 1268 | supported |
| 4 | excavator | 1097 | 1360 | 156 | 201 | 119 | 141 | 1702 | supported |
| 5 | dump_truck | 1025 | 1262 | 127 | 152 | 112 | 135 | 1549 | supported |
| 6 | vendor_cart | 1014 | 1269 | 110 | 145 | 140 | 181 | 1595 | supported |

## Dataset Quality Notes

| source | decision | note |
| --- | --- | --- |
| m1_vendor_geoai | rejected | Fixed/UnFixed labels do not map to the Plan A taxonomy. |
| m1_street_vendors_big | rejected | Downloaded source has no usable YOLO class names. |
| m1_apoce | rejected | Optional Roboflow download produced no usable data.yaml in this run. |
| public mixed-domain sources | accepted_with_caution | Useful for cold-start coverage; field validation is still required before strict production thresholds. |

## Artifacts

| file | path | exists | bytes | sha256_for_model_artifacts |
| --- | --- | --- | --- | --- |
| best.pt | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/best.pt | True | 40574117 | e0c1f512a52e2d120b7248d2286438500427a18b2e671bbbad4f73d3cb7d1e10 |
| last.pt | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/last.pt | True | 40574181 | 4efbdd7197fb6bcbefdd0462406fa89357a0299e600f8e2d1cf25e1dda9b9d11 |
| best.onnx | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/best.onnx | True | 80760216 | 4122f854b4d33c08fbfc603599de7e30e44e6cd38ba3db3c80d595cb85e8e58a |
| data.yaml | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/data.yaml | True | 240 |  |
| classes.txt | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/classes.txt | True | 87 |  |
| args.yaml | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/args.yaml | True | 1861 |  |
| results.csv | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/results.csv | True | 16354 |  |

## Secret Scan

| status | hits |
| --- | --- |
| pass | no exact secret hits outside configs/local_credentials.env |
