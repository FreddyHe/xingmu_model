# Validation Summary

Generated: 2026-04-27 07:11:38 UTC
Execute mode: `True`

| model | status | precision | recall | mAP50 | mAP50-95 | weight | export |
| --- | --- | --- | --- | --- | --- | --- | --- |
| m1_uav_rgb_general | ok | 0.651 | 0.474 | 0.525 | 0.341 | /root/autodl-fs/xingmu_model/runs/train/m1_uav_rgb_general/weights/best.pt | /root/autodl-fs/xingmu_model/runs/train/m1_uav_rgb_general/weights/best.onnx |
| m2_thermal | missing_weight |  |  |  |  | /root/autodl-fs/xingmu_model/runs/train/m2_thermal/weights/best.pt | skipped_no_weight |
| m3_smoke_fire | missing_weight |  |  |  |  | /root/autodl-fs/xingmu_model/runs/train/m3_smoke_fire/weights/best.pt | skipped_no_weight |
| m4_ppe | missing_weight |  |  |  |  | /root/autodl-fs/xingmu_model/runs/train/m4_ppe/weights/best.pt | skipped_no_weight |
| m5_road_municipal | missing_weight |  |  |  |  | /root/autodl-fs/xingmu_model/runs/train/m5_road_municipal/weights/best.pt | skipped_no_weight |
| m6_water_env | missing_weight |  |  |  |  | /root/autodl-fs/xingmu_model/runs/train/m6_water_env/weights/best.pt | skipped_no_weight |
| m7_solar | missing_weight |  |  |  |  | /root/autodl-fs/xingmu_model/runs/train/m7_solar/weights/best.pt | skipped_no_weight |

## M1 Per-Class Metrics

| class | images | instances | precision | recall | mAP50 | mAP50-95 |
| --- | --- | --- | --- | --- | --- | --- |
| all | 998 | 33874 | 0.651 | 0.474 | 0.525 | 0.341 |
| person | 897 | 12874 | 0.693 | 0.477 | 0.536 | 0.247 |
| car | 739 | 16079 | 0.813 | 0.748 | 0.791 | 0.533 |
| truck | 619 | 4265 | 0.653 | 0.514 | 0.574 | 0.402 |
| bus | 221 | 593 | 0.710 | 0.614 | 0.642 | 0.489 |
| boat | 11 | 63 | 0.386 | 0.0159 | 0.0797 | 0.0351 |

## Logs

- Validation log: `/root/autodl-fs/xingmu_model/logs/val_m1_uav_rgb_general.log`
- Export log: `/root/autodl-fs/xingmu_model/logs/export_m1_uav_rgb_general.log`

