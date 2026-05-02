# M1 Round3.1 Dataset Stats

Generated: 2026-05-01 23:02:18 UTC

## Selected Sources

| source | required | images | boxes | class_boxes | matched_classes |
| --- | --- | --- | --- | --- | --- |
| m1_pre_round3_existing | True | 9986 | 339778 | {"boat": 424, "person": 131104, "vehicle": 208250} | {"0": "person", "1": "vehicle", "2": "vehicle", "3": "vehicle", "4": "vehicle", "5": "boat", "6": "engineering_vehicle", "7": "excavator", "8": "dump_truck", "9": "vendor_cart"} |
| m1_excavators | True | 2645 | 3881 | {"dump_truck": 1269, "engineering_vehicle": 1080, "excavator": 1532} | {"EXCAVATORS": "excavator", "dump truck": "dump_truck", "wheel loader": "engineering_vehicle"} |
| m1_construction_equipment | True | 456 | 737 | {"dump_truck": 280, "engineering_vehicle": 189, "excavator": 170, "vehicle": 98} | {"Dump Truck": "dump_truck", "Excavator": "excavator", "Front End Loader": "engineering_vehicle", "Skid Steer": "engineering_vehicle", "Tractor Trailer": "vehicle", "Trailer": "vehicle", "Vehicle": "vehicle"} |
| m1_street_vendors_public | True | 210 | 356 | {"vendor_cart": 356} | {"street-vendor": "vendor_cart"} |
| m1_foodcart | True | 1054 | 1239 | {"vendor_cart": 1239} | {"food cart": "vendor_cart", "kiosk": "vendor_cart", "shop on wheels": "vendor_cart"} |
| m1_wsod_boat | True | 293 | 480 | {"boat": 480} | {"boat": "boat"} |
| m1_vehicle_single | False | 81 | 726 | {"vehicle": 726} | {"vehicle": "vehicle"} |
| m1_traffic_vehicle_existing | False | 1830 | 10523 | {"vehicle": 10523} | {"bus": "vehicle", "car": "vehicle", "truck": "vehicle"} |

## Rejected Or Skipped Sources

| source | decision | reason |
| --- | --- | --- |
| m1_vendor_geoai | rejected_no_mapped_classes | no source classes matched the Plan A alias map |
| m1_street_vendors_big | rejected_no_class_names | no data.yaml names were found |
| m1_apoce | rejected_no_class_names | no data.yaml names were found |

## Merge

| status | detail |
| --- | --- |
| merged | <00:04, 1972.45it/s]
train:  30%|██▉       | 3958/13243 [00:01<00:04, 2199.85it/s]
train:  32%|███▏      | 4235/13243 [00:01<00:03, 2353.20it/s]
train:  34%|███▍      | 4516/13243 [00:01<00:03, 2478.96it/s]
train:  36%|███▌      | 4771/13243 [00:02<00:03, 2494.88it/s]
train:  38%|███▊      | 5051/13243 [00:02<00:03, 2582.61it/s]
train:  40%|████      | 5326/13243 [00:02<00:03, 2629.39it/s]
train:  42%|████▏     | 5595/13243 [00:02<00:02, 2645.45it/s]
train:  44%|████▍     | 5875/13243 [00:02<00:02, 2689.60it/s]
train:  47%|████▋     | 6160/13243 [00:02<00:02, 2736.21it/s]
train:  49%|████▊     | 6441/13243 [00:02<00:02, 2756.93it/s]
train:  51%|█████     | 6721/13243 [00:02<00:02, 2769.27it/s]
train:  53%|█████▎    | 7003/13243 [00:02<00:02, 2783.70it/s]
train:  55%|█████▍    | 7282/13243 [00:02<00:02, 2762.02it/s]
train:  57%|█████▋    | 7559/13243 [00:03<00:02, 2761.63it/s]
train:  59%|█████▉    | 7836/13243 [00:03<00:01, 2746.98it/s]
train:  61%|██████▏   | 8119/13243 [00:03<00:01, 2771.13it/s]
train:  63%|██████▎   | 8397/13243 [00:03<00:01, 2752.84it/s]
train:  66%|██████▌   | 8679/13243 [00:03<00:01, 2769.75it/s]
train:  68%|██████▊   | 8977/13243 [00:03<00:01, 2831.60it/s]
train:  70%|███████   | 9321/13243 [00:03<00:01, 3012.74it/s]
train:  73%|███████▎  | 9652/13243 [00:03<00:01, 3098.83it/s]
train:  75%|███████▌  | 9976/13243 [00:03<00:01, 3140.91it/s]
train:  78%|███████▊  | 10295/13243 [00:03<00:00, 3154.38it/s]
train:  80%|████████  | 10630/13243 [00:04<00:00, 3212.31it/s]
train:  83%|████████▎ | 10962/13243 [00:04<00:00, 3243.19it/s]
train:  85%|████████▌ | 11287/13243 [00:04<00:00, 3244.08it/s]
train:  88%|████████▊ | 11612/13243 [00:04<00:00, 3177.15it/s]
train:  90%|█████████ | 11931/13243 [00:04<00:00, 3038.77it/s]
train:  92%|█████████▏| 12237/13243 [00:04<00:00, 2947.01it/s]
train:  95%|█████████▍| 12533/13243 [00:04<00:00, 2904.45it/s]
train:  97%|█████████▋| 12825/13243 [00:04<00:00, 2871.43it/s]
train:  99%|█████████▉| 13113/13243 [00:04<00:00, 2852.28it/s]
train: 100%|██████████| 13243/13243 [00:04<00:00, 2678.65it/s]

val:   0%|          | 0/1655 [00:00<?, ?it/s]
val:  16%|█▌        | 268/1655 [00:00<00:00, 2675.97it/s]
val:  33%|███▎      | 544/1655 [00:00<00:00, 2720.12it/s]
val:  49%|████▉     | 817/1655 [00:00<00:00, 2701.37it/s]
val:  66%|██████▌   | 1088/1655 [00:00<00:00, 2698.14it/s]
val:  82%|████████▏ | 1358/1655 [00:00<00:00, 2693.02it/s]
val:  99%|█████████▉| 1636/1655 [00:00<00:00, 2721.29it/s]
val: 100%|██████████| 1655/1655 [00:00<00:00, 2709.61it/s]

test:   0%|          | 0/1656 [00:00<?, ?it/s]
test:  16%|█▌        | 265/1656 [00:00<00:00, 2649.76it/s]
test:  32%|███▏      | 532/1656 [00:00<00:00, 2660.78it/s]
test:  48%|████▊     | 799/1656 [00:00<00:00, 1601.01it/s]
test:  61%|██████    | 1011/1656 [00:00<00:00, 1501.94it/s]
test:  76%|███████▌  | 1253/1656 [00:00<00:00, 1736.83it/s]
test:  88%|████████▊ | 1450/1656 [00:00<00:00, 1685.05it/s]
test: 100%|██████████| 1656/1656 [00:00<00:00, 1811.99it/s]
 |

## Class Gate

| class_id | class | train_images | train_boxes | val_images | val_boxes | test_images | test_boxes | total_boxes | gate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | person | 7099 | 104911 | 881 | 12779 | 925 | 13414 | 131104 | pass |
| 1 | vehicle | 7473 | 174523 | 936 | 22195 | 961 | 22879 | 219597 | pass |
| 2 | boat | 335 | 725 | 39 | 76 | 40 | 103 | 904 | pass |
| 3 | engineering_vehicle | 962 | 1000 | 129 | 137 | 124 | 131 | 1268 | pass |
| 4 | excavator | 1097 | 1360 | 156 | 201 | 119 | 141 | 1702 | pass |
| 5 | dump_truck | 1025 | 1262 | 127 | 152 | 112 | 135 | 1549 | pass |
| 6 | vendor_cart | 1014 | 1269 | 110 | 145 | 140 | 181 | 1595 | pass |

## Training Gate

| ready | reason |
| --- | --- |
| True | all core classes meet train>=200 and val>0 |
