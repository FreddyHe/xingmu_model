# Round2 Need User Action

Generated: 2026-04-28 05:39:58 UTC

Credentials: Kaggle and Roboflow access are configured locally in `configs/local_credentials.env` with restricted file permissions. No token or key is written in this report. Only provide new credentials if the current ones expire or lose access.

| priority | model | missing or weak class | what to provide | why it is needed |
| --- | --- | --- | --- | --- |
| High | M2 `m2_thermal` | `thermal_boat` | Roboflow export zip/version for `njust-oxpbo/infrared-boat`, or another infrared/thermal boat detection dataset with bbox labels | Round2 still has 0 boat boxes; current Roboflow CLI versions `/1` and `/2` return 404 |
| High | M5 `m5_road_municipal` | `vehicle` | approved road/UAV vehicle detection data, Kaggle slug, Roboflow workspace/project/version, or local YOLO/COCO/VOC archive | Round2 still has 0 vehicle boxes |
| Medium | M5 `m5_road_municipal` | `traffic_marking` | road marking detection data with bbox labels and class mapping | only 30 boxes total; not enough for reliable validation/training |
| Medium | M6 `m6_water_env` | `person` | water/river/shore/boat-scene person detection data with bbox labels | Round2 still has 0 person boxes |
| Medium | M6 `m6_water_env` | `floating_debris`, `garbage_bag`, `construction_waste` | water-surface debris dataset with these labels, or approved mapping from source classes to project classes | current counts are 88, 8, and 2 boxes respectively; too weak |
| Medium | M7 `m7_solar` | `shadow` | more solar-panel shadow bbox data | only 110 boxes total; usable as cold start but still low |
| Optional | M7 `m7_solar` | true `panel_soiling` | soiling/dust/covering bbox data; classification-only dust datasets are not enough | current Round2 uses Snow as covering/soiling plus older soiling data; true soiling bbox would improve scope fidelity |

## Accepted Input Forms

Provide any of the following: direct archive URL, Google Drive link, Baidu link plus extraction code, Kaggle slug, Roboflow `workspace/project/version`, or a local archive/folder placed under `raw/`. For each source, include annotation format, class list, and license/use approval.
