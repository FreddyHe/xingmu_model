# Round2 Dataset Stats

Generated: 2026-04-28 05:39:58 UTC

Final merged Round2 datasets are in `/data/xingmu_model_yolo_round2`. Project `yolo/` entries for M2/M5/M6/M7 currently point there by symlink, so existing configs resolve to the Round2 data.

## Split Stats

| model | train_images | val_images | test_images | train_boxes | val_boxes | test_boxes | training gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| M2 `m2_thermal` | 29,864 | 3,733 | 3,734 | 197,808 | 24,548 | 23,969 | pass, except `thermal_boat` missing |
| M5 `m5_road_municipal` | 8,324 | 1,040 | 1,041 | 17,293 | 2,096 | 2,209 | pass, except `vehicle` missing and `traffic_marking` low |
| M6 `m6_water_env` | 6,263 | 782 | 784 | 11,974 | 1,341 | 1,577 | pass for filled classes; `person` missing and debris subclasses weak |
| M7 `m7_solar` | 4,431 | 553 | 555 | 27,962 | 3,386 | 3,839 | pass, `shadow` low |

## Class Coverage

| model | class coverage after Round2 |
| --- | --- |
| M2 | `thermal_person` 105,844; `thermal_vehicle` 132,300; `thermal_boat` 0; `thermal_hotspot` 547; `thermal_fire` 7,634 |
| M5 | `pothole` 8,185; `crack` 8,004; `road_damage` 1,275; `road_debris` 530; `manhole` 2,590; `traffic_marking` 30; `waterlogging` 984; `vehicle` 0 |
| M6 | `floating_debris` 88; `floating_trash` 6,444; `garbage_bag` 8; `construction_waste` 2; `oil_spill` 3,946; `aquatic_plant` 1,619; `boat` 2,785; `person` 0 |
| M7 | `solar_panel` 11,529; `panel_damage` 6,724; `panel_soiling` 2,106; `hotspot` 14,718; `shadow` 110 |

## Validation Gate Result

- Train/val/test are non-empty for M2/M5/M6/M7.
- Empty labels: 0 for all four merged Round2 datasets.
- Malformed labels: 0 after remap fixes.
- Round2 can train for M2/M5/M6/M7 as class-expansion fine-tuning, but final inventory must keep the remaining missing/low classes explicit.
