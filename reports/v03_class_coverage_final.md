# v0.3 Class Coverage Final

Generated: 2026-05-01 14:14:31 UTC

Coverage status rules: `supported` means total boxes >= 500 and validation boxes > 0; `weak_supported` means 200 <= boxes < 500 or validation is missing; `very_weak` means 1 <= boxes < 200; `not_supported` means boxes = 0.

## Critical Checks

| model | class_id | class | train_images | train_boxes | val_images | val_boxes | test_images | test_boxes | total_boxes | coverage_status | decision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| m1_uav_rgb_general | 1 | vehicle | 0 | 0 | 0 | 0 | 0 | 0 | 0 | not_supported | do_not_claim_supported; collect/remap bbox data before training |
| m7_solar | 2 | panel_soiling | 262 | 1625 | 33 | 236 | 31 | 245 | 2106 | supported | bbox coverage is sufficient; keep true dust/dirt/bird-drop provenance in data report |
| m7_solar | 4 | shadow | 91 | 91 | 8 | 8 | 11 | 11 | 110 | very_weak | demo_only_with_review; collect more bbox data before production |

## Model Decisions

| model | demo_or_round4_decision | statuses_present |
| --- | --- | --- |
| m1_uav_rgb_general | limited_demo; unsupported/very weak classes must be hidden or labeled experimental | not_supported, supported, weak_supported |
| m2_thermal | demo_ready; no class-level data blocker found | supported |
| m3_smoke_fire | demo_ready; no class-level data blocker found | supported |
| m4_ppe | demo_ready; no class-level data blocker found | supported |
| m5_road_municipal | demo_ready; no class-level data blocker found | supported |
| m6_water_env | demo_ready; no class-level data blocker found | supported |
| m7_solar | demo_only; Round3.1/Round4 required for shadow before production claim | supported, very_weak |

## Full Class Coverage

| model | class_id | class | train_images | train_boxes | val_images | val_boxes | test_images | test_boxes | total_boxes | coverage_status | decision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| m1_uav_rgb_general | 0 | person | 7134 | 104264 | 873 | 13106 | 898 | 13734 | 131104 | supported | supported_for_demo_candidate |
| m1_uav_rgb_general | 1 | vehicle | 0 | 0 | 0 | 0 | 0 | 0 | 0 | not_supported | do_not_claim_supported; collect/remap bbox data before training |
| m1_uav_rgb_general | 2 | car | 5740 | 128531 | 708 | 16709 | 732 | 15583 | 160823 | supported | supported_for_demo_candidate |
| m1_uav_rgb_general | 3 | truck | 4922 | 32790 | 618 | 4128 | 629 | 4049 | 40967 | supported | supported_for_demo_candidate |
| m1_uav_rgb_general | 4 | bus | 1860 | 5187 | 255 | 662 | 228 | 611 | 6460 | supported | supported_for_demo_candidate |
| m1_uav_rgb_general | 5 | boat | 334 | 731 | 42 | 74 | 38 | 99 | 904 | supported | supported_for_demo_candidate |
| m1_uav_rgb_general | 6 | engineering_vehicle | 830 | 849 | 115 | 116 | 110 | 115 | 1080 | supported | supported_for_demo_candidate |
| m1_uav_rgb_general | 7 | excavator | 1083 | 1344 | 135 | 160 | 154 | 198 | 1702 | supported | supported_for_demo_candidate |
| m1_uav_rgb_general | 8 | dump_truck | 185 | 217 | 20 | 22 | 21 | 33 | 272 | weak_supported | supported_for_internal_demo; prioritize in Round4 and manual review |
| m1_uav_rgb_general | 9 | vendor_cart | 1023 | 1285 | 138 | 176 | 103 | 134 | 1595 | supported | supported_for_demo_candidate |
| m2_thermal | 0 | thermal_person | 23716 | 84882 | 2961 | 10453 | 2979 | 10509 | 105844 | supported | supported_for_demo_candidate |
| m2_thermal | 1 | thermal_vehicle | 20012 | 105433 | 2512 | 12980 | 2535 | 13887 | 132300 | supported | supported_for_demo_candidate |
| m2_thermal | 2 | thermal_boat | 1772 | 3033 | 208 | 368 | 231 | 383 | 3784 | supported | supported_for_demo_candidate |
| m2_thermal | 3 | thermal_hotspot | 45 | 320 | 9 | 191 | 4 | 36 | 547 | supported | supported_for_demo_candidate |
| m2_thermal | 4 | thermal_fire | 1987 | 6100 | 258 | 767 | 265 | 767 | 7634 | supported | supported_for_demo_candidate |
| m3_smoke_fire | 0 | smoke | 5897 | 6647 | 2164 | 2418 | 1258 | 1399 | 10464 | supported | supported_for_demo_candidate |
| m3_smoke_fire | 1 | fire | 3957 | 9909 | 1185 | 3025 | 679 | 1748 | 14682 | supported | supported_for_demo_candidate |
| m4_ppe | 0 | person | 462 | 1348 | 32 | 101 | 23 | 64 | 1513 | supported | supported_for_demo_candidate |
| m4_ppe | 1 | head | 2727 | 13664 | 256 | 1339 | 140 | 726 | 15729 | supported | supported_for_demo_candidate |
| m4_ppe | 2 | helmet | 13506 | 41459 | 1297 | 3913 | 636 | 1915 | 47287 | supported | supported_for_demo_candidate |
| m5_road_municipal | 0 | pothole | 3119 | 6565 | 347 | 780 | 386 | 840 | 8185 | supported | supported_for_demo_candidate |
| m5_road_municipal | 1 | crack | 3651 | 6360 | 456 | 811 | 475 | 833 | 8004 | supported | supported_for_demo_candidate |
| m5_road_municipal | 2 | road_damage | 477 | 1068 | 48 | 91 | 55 | 116 | 1275 | supported | supported_for_demo_candidate |
| m5_road_municipal | 3 | road_debris | 549 | 2640 | 77 | 341 | 62 | 260 | 3241 | supported | supported_for_demo_candidate |
| m5_road_municipal | 4 | manhole | 1735 | 2083 | 207 | 240 | 215 | 267 | 2590 | supported | supported_for_demo_candidate |
| m5_road_municipal | 5 | traffic_marking | 4466 | 19732 | 563 | 2686 | 559 | 2478 | 24896 | supported | supported_for_demo_candidate |
| m5_road_municipal | 6 | waterlogging | 456 | 770 | 55 | 102 | 59 | 112 | 984 | supported | supported_for_demo_candidate |
| m5_road_municipal | 7 | vehicle | 1446 | 8345 | 205 | 1181 | 179 | 997 | 10523 | supported | supported_for_demo_candidate |
| m6_water_env | 0 | floating_debris | 411 | 615 | 48 | 71 | 53 | 71 | 757 | supported | supported_for_demo_candidate |
| m6_water_env | 1 | floating_trash | 4034 | 5224 | 502 | 652 | 458 | 568 | 6444 | supported | supported_for_demo_candidate |
| m6_water_env | 2 | garbage_bag | 277 | 515 | 34 | 63 | 34 | 63 | 641 | supported | supported_for_demo_candidate |
| m6_water_env | 3 | construction_waste | 934 | 4163 | 110 | 502 | 115 | 609 | 5274 | supported | supported_for_demo_candidate |
| m6_water_env | 4 | oil_spill | 633 | 3149 | 66 | 340 | 90 | 457 | 3946 | supported | supported_for_demo_candidate |
| m6_water_env | 5 | aquatic_plant | 784 | 1305 | 107 | 144 | 96 | 170 | 1619 | supported | supported_for_demo_candidate |
| m6_water_env | 6 | boat | 8138 | 16123 | 1050 | 2014 | 1038 | 1942 | 20079 | supported | supported_for_demo_candidate |
| m6_water_env | 7 | person | 9289 | 52812 | 1135 | 6324 | 1185 | 6709 | 65845 | supported | supported_for_demo_candidate |
| m7_solar | 0 | solar_panel | 714 | 9038 | 87 | 1212 | 103 | 1279 | 11529 | supported | supported_for_demo_candidate |
| m7_solar | 1 | panel_damage | 777 | 5599 | 81 | 568 | 88 | 557 | 6724 | supported | supported_for_demo_candidate |
| m7_solar | 2 | panel_soiling | 262 | 1625 | 33 | 236 | 31 | 245 | 2106 | supported | bbox coverage is sufficient; keep true dust/dirt/bird-drop provenance in data report |
| m7_solar | 3 | hotspot | 2699 | 11595 | 357 | 1447 | 338 | 1676 | 14718 | supported | supported_for_demo_candidate |
| m7_solar | 4 | shadow | 91 | 91 | 8 | 8 | 11 | 11 | 110 | very_weak | demo_only_with_review; collect more bbox data before production |
