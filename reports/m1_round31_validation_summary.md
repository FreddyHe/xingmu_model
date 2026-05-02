# M1 Round3.1 Validation Summary

Generated: 2026-05-02 09:15:14 UTC

| log | precision | recall | mAP50 | mAP50-95 |
| --- | --- | --- | --- | --- |
| /root/autodl-fs/xingmu_model/reports/train_logs/round31_m1_uav_rgb_general_val.log | 0.92 | 0.856 | 0.911 | 0.712 |

## Per-Class Metrics

| class | precision | recall | mAP50 | mAP50-95 |
| --- | --- | --- | --- | --- |
| person | 0.842 | 0.646 | 0.74 | 0.391 |
| vehicle | 0.905 | 0.872 | 0.918 | 0.669 |
| boat | 0.957 | 0.884 | 0.963 | 0.721 |
| engineering_vehicle | 0.93 | 0.92 | 0.954 | 0.879 |
| excavator | 0.955 | 0.946 | 0.959 | 0.822 |
| dump_truck | 0.912 | 0.783 | 0.866 | 0.686 |
| vendor_cart | 0.938 | 0.937 | 0.974 | 0.815 |

## Coverage Gate

| class_id | class | train_images | train_boxes | val_images | val_boxes | test_images | test_boxes | total_boxes | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | person | 7099 | 104911 | 881 | 12779 | 925 | 13414 | 131104 | supported |
| 1 | vehicle | 7473 | 174523 | 936 | 22195 | 961 | 22879 | 219597 | supported |
| 2 | boat | 335 | 725 | 39 | 76 | 40 | 103 | 904 | supported |
| 3 | engineering_vehicle | 962 | 1000 | 129 | 137 | 124 | 131 | 1268 | supported |
| 4 | excavator | 1097 | 1360 | 156 | 201 | 119 | 141 | 1702 | supported |
| 5 | dump_truck | 1025 | 1262 | 127 | 152 | 112 | 135 | 1549 | supported |
| 6 | vendor_cart | 1014 | 1269 | 110 | 145 | 140 | 181 | 1595 | supported |

## Decision

M1 Round3.1 is eligible for formal review if `best.pt`, `last.pt`, and `best.onnx` exist and all classes remain supported.
