# M7 Round3.1 Data Report

Generated: 2026-05-01 17:44:21 UTC

This run focuses only on `shadow` and true `panel_soiling`. Snow is not mapped into `panel_soiling`; segmentation labels are converted to bbox before entering detect training.

## Downloads And Source Classes

| key | requested_dataset | actual_dataset | status | source_classes | annotation_format | row_lengths |
| --- | --- | --- | --- | --- | --- | --- |
| m7_soiling_welldone | well-done/solar-panel-dust-detection/1 | well-done/solar-panel-dust-detection/1,well-done/solar-panel-dust-detection/2,well-done/solar-panel-dust-detection/3,well-done/solar-panel-dust-detection/4,well-done/solar-panel-dust-detection/5 | download_failed | {} | unavailable | {} |
| m7_dust_detection | detection-dust-on-solar-panel/dust-object-detection-v1/1 | detection-dust-on-solar-panel/dust-object-detection-v1/1 | downloaded | {"clean": 608, "dust": 8542} | bbox_detection | {"5": 9150} |
| m7_polvosolar | dronesolares/polvosolar/1 | dronesolares/polvosolar/1,dronesolares/polvosolar/2,dronesolares/polvosolar/3,dronesolares/polvosolar/4,dronesolares/polvosolar/5 | download_failed | {} | unavailable | {} |
| m7_dust_marufhitesh | marufhitesh/dust_detection/1 | marufhitesh/dust_detection/1,marufhitesh/dust_detection/2,marufhitesh/dust_detection/3,marufhitesh/dust_detection/4,marufhitesh/dust_detection/5 | download_failed | {} | unavailable | {} |
| m7_dust_seg | solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1 | solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1 | existing | {"clean-solar-panel": 3731, "dust-solar-panel": 4078} | segmentation_polygon | {"9": 73, "11": 3949, "13": 1128, "15": 975, "17": 575, "19": 340, "21": 202, "23": 142, "25": 63, "27": 58, "29": 41, "31": 28, "33": 25, "35": 18, "37": 19, "39": 13, "41": 11, "43": 6, "45": 7, "47": 6, "49": 8, "51": 4, "53": 6, "55": 14, "57": 6, "59": 4, "61": 6, "63": 7, "65": 2, "67": 3, "69": 4, "73": 6, "77": 6, "79": 6, "81": 1, "83": 2, "85": 3, "87": 3, "89": 4, "91": 2, "93": 2, "95": 4, "97": 2, "103": 2, "105": 2, "109": 1, "113": 1, "119": 1, "121": 1, "123": 3, "127": 4, "129": 1, "137": 1, "141": 1, "143": 1, "277": 1, "289": 2, "321": 3} |
| m7_dust_ahmed_v1 | ahmed-tamer/solar-panels-dust-detection/1 | ahmed-tamer/solar-panels-dust-detection/1,ahmed-tamer/solar-panels-dust-detection/2,ahmed-tamer/solar-panels-dust-detection/3,ahmed-tamer/solar-panels-dust-detection/4,ahmed-tamer/solar-panels-dust-detection/5 | download_failed | {} | unavailable | {} |
| m7_dust_ahmed_v2 | ahmed-tamer/solar-panels-dust-detection/2 | ahmed-tamer/solar-panels-dust-detection/2,ahmed-tamer/solar-panels-dust-detection/3,ahmed-tamer/solar-panels-dust-detection/4,ahmed-tamer/solar-panels-dust-detection/5,ahmed-tamer/solar-panels-dust-detection/1 | download_failed | {} | unavailable | {} |
| m7_shadow_gcmm8 | research-yolov/solar-panel-defects-gcmm8/1 | research-yolov/solar-panel-defects-gcmm8/1 | existing | {"Shadow": 110, "Snow": 95} | bbox_detection | {"5": 205} |
| m7_shadow_graduation | graduation-project-gwg9f/solar-panels-shadow-detection/1 | graduation-project-gwg9f/solar-panels-shadow-detection/1 | downloaded | {"shadow": 1024, "solar_panel": 1380} | segmentation_polygon | {"9": 57, "11": 561, "13": 276, "15": 212, "17": 136, "19": 153, "21": 86, "23": 66, "25": 56, "27": 49, "29": 63, "31": 29, "33": 37, "35": 24, "37": 19, "39": 24, "41": 28, "43": 13, "45": 25, "47": 11, "49": 19, "51": 14, "53": 20, "55": 20, "57": 26, "59": 11, "61": 19, "63": 20, "65": 15, "67": 12, "69": 13, "71": 2, "73": 5, "75": 13, "77": 7, "79": 9, "81": 9, "83": 6, "85": 10, "87": 10, "89": 8, "91": 7, "93": 5, "95": 11, "97": 9, "99": 6, "101": 14, "103": 3, "105": 16, "107": 12, "109": 9, "113": 5, "115": 11, "117": 1, "119": 9, "121": 15, "123": 6, "125": 7, "133": 3, "137": 3, "143": 3, "145": 3, "151": 1, "153": 3, "155": 1, "165": 6, "167": 3, "169": 1, "173": 3, "185": 1, "187": 6, "193": 4, "195": 1, "199": 6, "209": 3, "229": 1, "231": 2, "233": 2, "237": 1, "249": 1, "281": 1, "283": 2, "411": 3, "419": 1} |
| m7_shadow_ks | ks-workspace/solar-panel-defect-detection/1 | ks-workspace/solar-panel-defect-detection/1,ks-workspace/solar-panel-defect-detection/2,ks-workspace/solar-panel-defect-detection/3,ks-workspace/solar-panel-defect-detection/4,ks-workspace/solar-panel-defect-detection/5 | download_failed | {} | unavailable | {} |
| m7_shadow_udes | udes/aaaaaa/1 | udes/aaaaaa/1,udes/aaaaaa/2,udes/aaaaaa/3,udes/aaaaaa/4,udes/aaaaaa/5 | download_failed | {} | unavailable | {} |

## Selected Sources

| key | actual_dataset | images | boxes | class_boxes | matched_classes |
| --- | --- | --- | --- | --- | --- |
| m7_dust_detection | detection-dust-on-solar-panel/dust-object-detection-v1/1 | 1391 | 8542 | {"panel_soiling": 8542} | {"dust": "panel_soiling"} |
| m7_dust_seg | solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1 | 3983 | 4078 | {"panel_soiling": 4078} | {"dust-solar-panel": "panel_soiling"} |
| m7_shadow_gcmm8 | research-yolov/solar-panel-defects-gcmm8/1 | 110 | 110 | {"shadow": 110} | {"Shadow": "shadow"} |
| m7_shadow_graduation | graduation-project-gwg9f/solar-panels-shadow-detection/1 | 343 | 1024 | {"shadow": 1024} | {"shadow": "shadow"} |

## Rejected Or Pending Sources

| key | dataset | decision | needed_user_support |
| --- | --- | --- | --- |
| m7_soiling_welldone | well-done/solar-panel-dust-detection/1,well-done/solar-panel-dust-detection/2,well-done/solar-panel-dust-detection/3,well-done/solar-panel-dust-detection/4,well-done/solar-panel-dust-detection/5 | download_or_probe_failed | Provide a valid Roboflow Universe URL/version, public/API access, or a YOLO bbox/segmentation export archive. |
| m7_polvosolar | dronesolares/polvosolar/1,dronesolares/polvosolar/2,dronesolares/polvosolar/3,dronesolares/polvosolar/4,dronesolares/polvosolar/5 | download_or_probe_failed | Provide a valid Roboflow Universe URL/version, public/API access, or a YOLO bbox/segmentation export archive. |
| m7_dust_marufhitesh | marufhitesh/dust_detection/1,marufhitesh/dust_detection/2,marufhitesh/dust_detection/3,marufhitesh/dust_detection/4,marufhitesh/dust_detection/5 | download_or_probe_failed | Provide a valid Roboflow Universe URL/version, public/API access, or a YOLO bbox/segmentation export archive. |
| m7_dust_ahmed_v1 | ahmed-tamer/solar-panels-dust-detection/1,ahmed-tamer/solar-panels-dust-detection/2,ahmed-tamer/solar-panels-dust-detection/3,ahmed-tamer/solar-panels-dust-detection/4,ahmed-tamer/solar-panels-dust-detection/5 | download_or_probe_failed | Provide a valid Roboflow Universe URL/version, public/API access, or a YOLO bbox/segmentation export archive. |
| m7_dust_ahmed_v2 | ahmed-tamer/solar-panels-dust-detection/2,ahmed-tamer/solar-panels-dust-detection/3,ahmed-tamer/solar-panels-dust-detection/4,ahmed-tamer/solar-panels-dust-detection/5,ahmed-tamer/solar-panels-dust-detection/1 | download_or_probe_failed | Provide a valid Roboflow Universe URL/version, public/API access, or a YOLO bbox/segmentation export archive. |
| m7_shadow_ks | ks-workspace/solar-panel-defect-detection/1,ks-workspace/solar-panel-defect-detection/2,ks-workspace/solar-panel-defect-detection/3,ks-workspace/solar-panel-defect-detection/4,ks-workspace/solar-panel-defect-detection/5 | download_or_probe_failed | Provide a valid Roboflow Universe URL/version, public/API access, or a YOLO bbox/segmentation export archive. |
| m7_shadow_udes | udes/aaaaaa/1,udes/aaaaaa/2,udes/aaaaaa/3,udes/aaaaaa/4,udes/aaaaaa/5 | download_or_probe_failed | Provide a valid Roboflow Universe URL/version, public/API access, or a YOLO bbox/segmentation export archive. |

## Merged Dataset

| status | detail |
| --- | --- |
| merged | total=11253
train=9002
val=1125
test=1126


train:   0%|          | 0/9002 [00:00<?, ?it/s]
train:   3%|▎         | 278/9002 [00:00<00:03, 2775.09it/s]
train:   6%|▌         | 557/9002 [00:00<00:03, 2781.30it/s]
train:   9%|▉         | 836/9002 [00:00<00:02, 2770.16it/s]
train:  12%|█▏        | 1114/9002 [00:00<00:02, 2731.52it/s]
train:  15%|█▌        | 1388/9002 [00:00<00:02, 2655.94it/s]
train:  18%|█▊        | 1661/9002 [00:00<00:02, 2679.62it/s]
train:  21%|██▏       | 1934/9002 [00:00<00:02, 2693.02it/s]
train:  24%|██▍       | 2204/9002 [00:00<00:02, 2694.05it/s]
train:  28%|██▊       | 2480/9002 [00:00<00:02, 2710.09it/s]
train:  31%|███       | 2752/9002 [00:01<00:02, 2712.58it/s]
train:  34%|███▎      | 3032/9002 [00:01<00:02, 2738.20it/s]
train:  37%|███▋      | 3306/9002 [00:01<00:02, 2723.30it/s]
train:  40%|███▉      | 3579/9002 [00:01<00:02, 2710.64it/s]
train:  43%|████▎     | 3854/9002 [00:01<00:01, 2720.35it/s]
train:  46%|████▌     | 4127/9002 [00:01<00:01, 2717.79it/s]
train:  49%|████▉     | 4399/9002 [00:01<00:01, 2652.61it/s]
train:  52%|█████▏    | 4665/9002 [00:01<00:01, 2633.21it/s]
train:  55%|█████▍    | 4943/9002 [00:01<00:01, 2669.72it/s]
train:  58%|█████▊    | 5219/9002 [00:01<00:01, 2695.55it/s]
train:  61%|██████    | 5489/9002 [00:02<00:01, 2696.31it/s]
train:  64%|██████▍   | 5764/9002 [00:02<00:01, 2711.65it/s]
train:  67%|██████▋   | 6036/9002 [00:02<00:01, 2688.74it/s]
train:  70%|███████   | 6305/9002 [00:02<00:01, 2685.21it/s]
train:  73%|███████▎  | 6578/9002 [00:02<00:00, 2697.84it/s]
train:  76%|███████▌  | 6848/9002 [00:02<00:00, 2688.60it/s]
train:  79%|███████▉  | 7117/9002 [00:02<00:00, 2686.52it/s]
train:  82%|████████▏ | 7396/9002 [00:02<00:00, 2712.14it/s]
train:  85%|████████▌ | 7668/9002 [00:02<00:00, 2714.16it/s]
train:  88%|████████▊ | 7940/9002 [00:02<00:00, 2707.59it/s]
train:  91%|█████████ | 8214/9002 [00:03<00:00, 2716.39it/s]
train:  94%|█████████▍| 8494/9002 [00:03<00:00, 2740.69it/s]
train:  97%|█████████▋| 8769/9002 [00:03<00:00, 2700.70it/s]
train: 100%|██████████| 9002/9002 [00:03<00:00, 2701.55it/s]

val:   0%|          | 0/1125 [00:00<?, ?it/s]
val:  25%|██▍       | 276/1125 [00:00<00:00, 2750.13it/s]
val:  49%|████▉     | 554/1125 [00:00<00:00, 2767.14it/s]
val:  74%|███████▍  | 837/1125 [00:00<00:00, 2792.76it/s]
val:  99%|█████████▉| 1117/1125 [00:00<00:00, 2774.91it/s]
val: 100%|██████████| 1125/1125 [00:00<00:00, 2774.68it/s]

test:   0%|          | 0/1126 [00:00<?, ?it/s]
test:  25%|██▍       | 279/1126 [00:00<00:00, 2788.93it/s]
test:  52%|█████▏    | 580/1126 [00:00<00:00, 2916.12it/s]
test:  82%|████████▏ | 918/1126 [00:00<00:00, 3127.71it/s]
test: 100%|██████████| 1126/1126 [00:00<00:00, 3101.12it/s]
 |

## Round3.1 Class Counts

| class_id | class | train_boxes | val_boxes | test_boxes | total_boxes | train_images | val_images |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | solar_panel | 8883 | 1239 | 1407 | 11529 | 697 | 104 |
| 1 | panel_damage | 5545 | 607 | 572 | 6724 | 753 | 99 |
| 2 | panel_soiling | 11883 | 1324 | 1516 | 14723 | 4544 | 580 |
| 3 | hotspot | 11915 | 1425 | 1378 | 14718 | 2759 | 316 |
| 4 | shadow | 877 | 99 | 158 | 1134 | 364 | 39 |

## Training Gate

| ready | reason | training_status |
| --- | --- | --- |
| True | thresholds met | trained_validated_exported; log=/root/autodl-fs/xingmu_model/reports/train_logs/round31_m7_solar.log |
