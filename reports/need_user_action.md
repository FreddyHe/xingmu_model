# Need User Action

Generated: 2026-04-28 05:39:58 UTC
Project root: `/root/autodl-fs/xingmu_model`

Kaggle and Roboflow credentials are now configured locally in `configs/local_credentials.env` with restricted file permissions and are excluded by `.gitignore`. No token or API key is stored in this report.

## Current Status After Round2 Data Build

| model | executable status | Round2 data status | user action still needed |
| --- | --- | --- | --- |
| M1 `m1_uav_rgb_general` | v0.1 trained/exported | unchanged | optional extra data for `vehicle`, `engineering_vehicle`, `excavator`, `dump_truck`, `vendor_cart`; more `boat` validation data |
| M2 `m2_thermal` | v0.1 trained/exported; Round2 trainable | person/vehicle/hotspot/fire ready; train 29,864 / val 3,733 | provide `thermal_boat` bbox data; Roboflow `njust-oxpbo/infrared-boat` needs a downloadable version/export |
| M3 `m3_smoke_fire` | v0.1 trained/exported | unchanged | optional deployment-scene hard negatives and independent validation data |
| M4 `m4_ppe` | v0.1 trained/exported | unchanged | no extra data required for current person/head/helmet scope |
| M5 `m5_road_municipal` | v0.1 trained/exported; Round2 trainable | road_debris/manhole/waterlogging improved; train 8,324 / val 1,040 | provide `vehicle` bbox data and much more `traffic_marking` data |
| M6 `m6_water_env` | v0.1 trained/exported; Round2 trainable | oil_spill/aquatic_plant/boat improved; train 6,263 / val 782 | provide water-scene `person`; add `floating_debris`, `garbage_bag`, `construction_waste` bbox data |
| M7 `m7_solar` | v0.1 trained/exported; Round2 trainable | solar_panel/panel_damage/panel_soiling/hotspot/shadow present; train 4,431 / val 553 | add more `shadow`; optional true soiling/dust bbox data |

## Highest Priority Data Support

| priority | needed data | acceptable support |
| --- | --- | --- |
| 1 | M2 `thermal_boat` | Roboflow export zip/version for `njust-oxpbo/infrared-boat`, another thermal boat bbox dataset, or local YOLO/COCO/VOC archive |
| 2 | M5 `vehicle` | road/UAV municipal vehicle detection dataset with license approval |
| 3 | M5 `traffic_marking` | road marking bbox dataset; classification or segmentation-only data is not enough unless converted with a verified mask-to-bbox step |
| 4 | M6 `person` in water scenes | river/lake/shore/boat person bbox dataset |
| 5 | M6 debris subclasses | water-surface floating debris, garbage bag, and construction waste bbox data |
| 6 | M7 `shadow` | additional solar-panel shadow bbox data |

## Where To Put Manual Data

Place archives or extracted datasets under the matching `raw/` subfolder, or provide exact Kaggle slug / Roboflow `workspace/project/version` / Google Drive URL / Baidu URL plus extraction code. Include annotation format, class names, target mapping, and license/use approval.
