# v0.3 Class Coverage Before Round3

Generated: 2026-04-29 04:29:19 UTC

Acceptance is class-level. A model-level mAP does not imply support for every configured business class.

Rules:

- `supported`: boxes >= 500 and validation boxes > 0.
- `weak_supported`: 100 <= boxes < 500, or validation boxes are missing.
- `very_weak`: 1 <= boxes < 100.
- `not-supported`: boxes = 0.

| model | class_id | class | images | boxes | val_images | val_boxes | coverage_status | conclusion | precision | recall | mAP50 | mAP50-95 | needs_round3 | risk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| m1_uav_rgb_general | 0 | person | 8905 | 131104 | 897 | 12874 | supported | cold-start only | 0.693 | 0.477 | 0.536 | 0.247 | yes | Data exists, but validation is weak: recall=0.477, mAP50=0.536. |
| m1_uav_rgb_general | 1 | vehicle | 0 | 0 | 0 | 0 | not-supported | not-supported |  |  |  |  | yes | 0 boxes; do not claim support. |
| m1_uav_rgb_general | 2 | car | 7180 | 160823 | 739 | 16079 | supported | demo-ready | 0.813 | 0.748 | 0.791 | 0.533 | no | M1 is retained from the previous visible-light UAV run; Round3 should focus on missing business classes. |
| m1_uav_rgb_general | 3 | truck | 6169 | 40967 | 619 | 4265 | supported | demo-ready | 0.653 | 0.514 | 0.574 | 0.402 | no | M1 is retained from the previous visible-light UAV run; Round3 should focus on missing business classes. |
| m1_uav_rgb_general | 4 | bus | 2343 | 6460 | 221 | 593 | supported | demo-ready | 0.71 | 0.614 | 0.642 | 0.489 | no | M1 is retained from the previous visible-light UAV run; Round3 should focus on missing business classes. |
| m1_uav_rgb_general | 5 | boat | 121 | 424 | 11 | 63 | weak_supported | cold-start only | 0.386 | 0.0159 | 0.0797 | 0.0351 | yes | Only 424 boxes; usable only as weak cold start. |
| m1_uav_rgb_general | 6 | engineering_vehicle | 0 | 0 | 0 | 0 | not-supported | not-supported |  |  |  |  | yes | 0 boxes; do not claim support. |
| m1_uav_rgb_general | 7 | excavator | 0 | 0 | 0 | 0 | not-supported | not-supported |  |  |  |  | yes | 0 boxes; do not claim support. |
| m1_uav_rgb_general | 8 | dump_truck | 0 | 0 | 0 | 0 | not-supported | not-supported |  |  |  |  | yes | 0 boxes; do not claim support. |
| m1_uav_rgb_general | 9 | vendor_cart | 0 | 0 | 0 | 0 | not-supported | not-supported |  |  |  |  | yes | 0 boxes; do not claim support. |
| m2_thermal | 0 | thermal_person | 29656 | 105844 | 2985 | 10663 | supported | demo-ready | 0.917 | 0.911 | 0.959 | 0.64 | no | M2 Round2 is strong for thermal person/vehicle/fire but still lacks thermal boat. |
| m2_thermal | 1 | thermal_vehicle | 25059 | 132300 | 2514 | 13106 | supported | demo-ready | 0.915 | 0.93 | 0.966 | 0.706 | no | M2 Round2 is strong for thermal person/vehicle/fire but still lacks thermal boat. |
| m2_thermal | 2 | thermal_boat | 0 | 0 | 0 | 0 | not-supported | not-supported |  |  |  |  | yes | 0 boxes; do not claim support. |
| m2_thermal | 3 | thermal_hotspot | 58 | 547 | 4 | 31 | supported | cold-start only | 0.487 | 0.355 | 0.264 | 0.0866 | yes | Data exists, but validation is weak: recall=0.355, mAP50=0.264. |
| m2_thermal | 4 | thermal_fire | 2510 | 7634 | 234 | 748 | supported | demo-ready | 0.933 | 0.945 | 0.967 | 0.777 | no | M2 Round2 is strong for thermal person/vehicle/fire but still lacks thermal boat. |
| m3_smoke_fire | 0 | smoke | 9319 | 10464 | 2164 | 2418 | supported | demo-ready | 0.822 | 0.748 | 0.817 | 0.491 | no | M3 has complete configured class coverage and does not need Round3 unless field false positives require hard negatives. |
| m3_smoke_fire | 1 | fire | 5821 | 14682 | 1185 | 3025 | supported | demo-ready | 0.734 | 0.632 | 0.715 | 0.386 | no | M3 has complete configured class coverage and does not need Round3 unless field false positives require hard negatives. |
| m4_ppe | 0 | person | 517 | 1513 | 32 | 101 | supported | cold-start only | 0.0655 | 0.0594 | 0.0198 | 0.0102 | yes | Data exists, but validation is weak: recall=0.0594, mAP50=0.0198. |
| m4_ppe | 1 | head | 3123 | 15729 | 256 | 1339 | supported | demo-ready | 0.879 | 0.959 | 0.963 | 0.659 | no | M4 head/helmet are the practical acceptance targets; person is present but not the main PPE business class. |
| m4_ppe | 2 | helmet | 15439 | 47287 | 1297 | 3913 | supported | demo-ready | 0.923 | 0.972 | 0.985 | 0.675 | no | M4 head/helmet are the practical acceptance targets; person is present but not the main PPE business class. |
| m5_road_municipal | 0 | pothole | 3852 | 8185 | 373 | 797 | supported | demo-ready | 0.591 | 0.734 | 0.714 | 0.373 | no | M5 still needs vehicle and much more traffic_marking before traffic-rule scenarios can be claimed. |
| m5_road_municipal | 1 | crack | 4582 | 8004 | 456 | 780 | supported | demo-ready | 0.418 | 0.609 | 0.528 | 0.25 | no | M5 still needs vehicle and much more traffic_marking before traffic-rule scenarios can be claimed. |
| m5_road_municipal | 2 | road_damage | 580 | 1275 | 56 | 113 | supported | cold-start only | 0.397 | 0.239 | 0.28 | 0.0961 | yes | Data exists, but validation is weak: recall=0.239, mAP50=0.28. |
| m5_road_municipal | 3 | road_debris | 350 | 530 | 43 | 59 | supported | demo-ready | 0.494 | 0.576 | 0.515 | 0.253 | no | M5 still needs vehicle and much more traffic_marking before traffic-rule scenarios can be claimed. |
| m5_road_municipal | 4 | manhole | 2157 | 2590 | 205 | 242 | supported | demo-ready | 0.745 | 0.872 | 0.87 | 0.549 | no | M5 still needs vehicle and much more traffic_marking before traffic-rule scenarios can be claimed. |
| m5_road_municipal | 5 | traffic_marking | 29 | 30 | 4 | 4 | very_weak | not-supported | 0.667 | 0.25 | 0.248 | 0.0738 | yes | Only 30 boxes; too little for acceptance. |
| m5_road_municipal | 6 | waterlogging | 570 | 984 | 56 | 101 | supported | cold-start only | 0.407 | 0.505 | 0.39 | 0.143 | yes | Data exists, but validation is weak: recall=0.505, mAP50=0.39. |
| m5_road_municipal | 7 | vehicle | 0 | 0 | 0 | 0 | not-supported | not-supported |  |  |  |  | yes | 0 boxes; do not claim support. |
| m6_water_env | 0 | floating_debris | 51 | 88 | 4 | 7 | very_weak | not-supported | 1 | 0 | 0 | 0 | yes | Only 88 boxes; too little for acceptance. |
| m6_water_env | 1 | floating_trash | 4994 | 6444 | 524 | 670 | supported | demo-ready | 0.879 | 0.84 | 0.872 | 0.714 | no | M6 still needs water-scene person and stronger debris subtype evidence. |
| m6_water_env | 2 | garbage_bag | 5 | 8 | 0 | 0 | very_weak | not-supported |  |  |  |  | yes | Only 8 boxes; too little for acceptance. |
| m6_water_env | 3 | construction_waste | 2 | 2 | 0 | 0 | very_weak | not-supported |  |  |  |  | yes | Only 2 boxes; too little for acceptance. |
| m6_water_env | 4 | oil_spill | 789 | 3946 | 67 | 287 | supported | cold-start only | 0.607 | 0.373 | 0.424 | 0.23 | yes | Data exists, but validation is weak: recall=0.373, mAP50=0.424. |
| m6_water_env | 5 | aquatic_plant | 987 | 1619 | 99 | 140 | supported | demo-ready | 0.819 | 0.81 | 0.874 | 0.62 | no | M6 still needs water-scene person and stronger debris subtype evidence. |
| m6_water_env | 6 | boat | 1326 | 2785 | 112 | 237 | supported | demo-ready | 0.669 | 0.537 | 0.617 | 0.393 | no | M6 still needs water-scene person and stronger debris subtype evidence. |
| m6_water_env | 7 | person | 0 | 0 | 0 | 0 | not-supported | not-supported |  |  |  |  | yes | 0 boxes; do not claim support. |
| m7_solar | 0 | solar_panel | 904 | 11529 | 94 | 1046 | supported | demo-ready | 0.78 | 0.526 | 0.545 | 0.377 | no | M7 still needs more shadow and true soiling bbox data. |
| m7_solar | 1 | panel_damage | 946 | 6724 | 78 | 714 | supported | cold-start only | 0.701 | 0.499 | 0.568 | 0.227 | yes | Data exists, but validation is weak: recall=0.499, mAP50=0.568. |
| m7_solar | 2 | panel_soiling | 326 | 2106 | 25 | 175 | supported | cold-start only | 0.506 | 0.223 | 0.207 | 0.0993 | yes | Data exists, but validation is weak: recall=0.223, mAP50=0.207. |
| m7_solar | 3 | hotspot | 3394 | 14718 | 352 | 1438 | supported | demo-ready | 0.83 | 0.807 | 0.854 | 0.481 | no | M7 still needs more shadow and true soiling bbox data. |
| m7_solar | 4 | shadow | 110 | 110 | 13 | 13 | weak_supported | cold-start only | 0.713 | 1 | 0.99 | 0.747 | yes | Only 110 boxes; usable only as weak cold start. |
