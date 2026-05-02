# M1 Vehicle Taxonomy Diagnosis

Generated: 2026-05-01 14:15:07 UTC

## Finding

`vehicle=0` is not just a raw-data absence. It is a taxonomy and mapping issue:

- M1 contains both a generic parent class `vehicle` and fine-grained classes `car`, `truck`, `bus`, `engineering_vehicle`, `excavator`, and `dump_truck`.
- Existing activated data already has large fine-grained vehicle coverage: car/truck/bus are supported, and engineering_vehicle/excavator/dump_truck were added in Round3.
- Round3 selected M1 sources did not intentionally populate the generic `vehicle` class. One source (`m1_construction_equipment`) contains source class `Vehicle`, but that candidate mapping omitted generic vehicle; another source (`m1_excavators`) contains `dump truck`, but that source was not mapped to M1 `dump_truck` in that candidate.
- Therefore the root cause is a combination of hierarchical class conflict and missed/withheld mappings, not a YOLO training failure.

## Current M1 Coverage

| class_id | class | total_boxes | val_boxes | coverage_status |
| --- | --- | --- | --- | --- |
| 0 | person | 131104 | 13106 | supported |
| 1 | vehicle | 0 | 0 | not_supported |
| 2 | car | 160823 | 16709 | supported |
| 3 | truck | 40967 | 4128 | supported |
| 4 | bus | 6460 | 662 | supported |
| 5 | boat | 904 | 74 | supported |
| 6 | engineering_vehicle | 1080 | 116 | supported |
| 7 | excavator | 1702 | 160 | supported |
| 8 | dump_truck | 272 | 22 | weak_supported |
| 9 | vendor_cart | 1595 | 176 | supported |

## Relevant Source-Class Evidence

| raw_dataset | source_class_counts |
| --- | --- |
| raw/roboflow/m1_construction_equipment | {"Dump Truck": 280, "Excavator": 170, "Front End Loader": 174, "Vehicle": 85} |
| raw/roboflow/m1_excavators | {"EXCAVATORS": 1532, "dump truck": 1269, "wheel loader": 1080} |
| raw/roboflow/m1_foodcart | {"food cart": 1081} |

## Round3 Selected M1 Sources

# Round3 Selected Datasets

Generated: 2026-04-29 06:41:12 UTC

| model | key | dataset | target_classes | images | boxes | class_boxes |
| --- | --- | --- | --- | --- | --- | --- |
| m1_uav_rgb_general | m1_excavators | mohamed-sabek-6zmr6/excavators-cwlh0/1 | ('excavator', 'engineering_vehicle') | 2261 | 2612 | {'7': 1532, '6': 1080} |
| m1_uav_rgb_general | m1_construction_equipment | semcons/construction-equipment-6r96y-twbv8/1 | ('engineering_vehicle', 'excavator', 'dump_truck') | 333 | 442 | {'8': 272, '7': 170} |
| m1_uav_rgb_general | m1_street_vendors_public | public-2mrlb/street-vendors/1 | ('vendor_cart',) | 210 | 356 | {'9': 356} |
| m1_uav_rgb_general | m1_foodcart | 1-2b31n/foodcart-qj59z/1 | ('vendor_cart',) | 1054 | 1239 | {'9': 1239} |
| m1_uav_rgb_general | m1_wsod_boat | wsod/water-surface-object-detection/1 | ('boat',) | 293 | 480 | {'5': 480} |

## Recommendation

Do not immediately retrain M1 with the current class table. First choose one taxonomy:

### Plan A: Coarse M1 Mapping

Use M1 as UAV coarse object detector: `person`, `vehicle`, `boat`, `engineering_vehicle`, `vendor_cart` plus any domain-specific non-overlapping classes. Remap `car`, `truck`, `bus`, `van`, `motorcycle`, and generic `Vehicle` into M1 `vehicle`. Keep M5 as the road/municipal fine-grained model. This requires rebuilding the M1 dataset and retraining `round31_m1_uav_rgb_general`.

### Plan B: Fine M1 Without Generic Vehicle

Remove or retire M1 `vehicle` and keep concrete classes: `car`, `truck`, `bus`, `boat`, `engineering_vehicle`, `excavator`, `dump_truck`, `vendor_cart`. This avoids parent/child conflict and matches the data that is already present. It requires a config/class-map version bump before retraining or deployment.

### Minimal Mapping Repair If Taxonomy Is Kept Temporarily

If the current class table must remain unchanged for compatibility, map only explicit generic source `Vehicle` to class 1 and do not map `car/truck/bus/dump_truck` into `vehicle`. This will still leave `vehicle` weak and semantically inconsistent, so it should not be treated as production support.
