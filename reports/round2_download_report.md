# Round2 Download Report

Generated: 2026-04-28 05:39:58 UTC

All rows below were actually downloaded or probed. Credentials are configured locally but are not written in reports.

| model | source | dataset | target | size | status | inspected result |
| --- | --- | --- | --- | ---: | --- | --- |
| M2 | Kaggle | `pandrii000/hituav-a-highaltitude-infrared-thermal-dataset` | `raw/kaggle/m2_hituav` | 207M | downloaded/remapped | raw 2,866 images / 24,899 boxes; remapped 2,866 images / 24,751 boxes to `thermal_person`, `thermal_vehicle` |
| M2 | Kaggle | `naveengumaste/flir-2024-dataset-yolov8-version` | `raw/kaggle/m2_flir_yolo` | 991M | downloaded/remapped | remapped 22,391 images / 139,088 boxes to `thermal_person`, `thermal_vehicle` |
| M2 | Roboflow | `thermal-imaging-0hwfw/flir-data-set/14` | `raw/roboflow/m2_flir` | 552M | downloaded/remapped | remapped 12,563 images / 79,308 boxes to `thermal_person`, `thermal_vehicle` |
| M2 | Roboflow | `lexs-space/solar-panel-thermal-hotspots/1` | `raw/roboflow/m2_thermal_hotspots` | 2.7M | downloaded/remapped | 58 images / 547 boxes to `thermal_hotspot`; small supplement only |
| M2 | Roboflow | `njust-oxpbo/infrared-boat/1` and `/2` | `raw/roboflow/m2_infrared_boat` | - | failed | project probe exists, but CLI version download returns 404; user action required for thermal boat |
| M5 | Kaggle | `lorenzoarcioni/road-damage-dataset-potholes-cracks-and-manholes` | `raw/kaggle/m5_road_damage_manhole` | 206M | downloaded/remapped | used `data/labels-YOLO`; 2,009 images / 4,736 boxes to `pothole`, `crack`, `manhole`; polygon labels rejected |
| M5 | Roboflow | `create-dataset-for-yolo/manhole-cover-dataset-yolo/3` | `raw/roboflow/m5_manhole` | 119M | downloaded/remapped | 1,400 images / 1,636 boxes to `manhole` |
| M5 | Roboflow | `harshal-5zz7n/civic-issue-yljwt/2` | `raw/roboflow/m5_civic_issue` | 70M | downloaded/remapped | 883 images / 2,075 boxes to `pothole`, `road_debris`, `waterlogging` |
| M5 | Roboflow | `drone-image-detection/anomaly-detection-twtd3/1` | `raw/roboflow/m5_road_anomaly` | 1.2G | downloaded/remapped | 1,274 images / 3,344 boxes to `pothole`, `crack`, `road_damage`, `road_debris`, `waterlogging` |
| M6 | Roboflow | `lsgi/oil-spill-yolov8-complete-dataset/1` | `raw/roboflow/m6_oilspill` | 310M | downloaded/remapped | initial zip failed without proxy; proxy retry succeeded; 845 images / 4,272 boxes to `oil_spill`, `boat` |
| M6 | Roboflow | `hyacinth-b4pot/hyacinth-detection-model-rgek6/1` | `raw/roboflow/m6_hyacinth_big` | 698M | downloaded/remapped | YOLOv5 export used; 997 images / 1,629 boxes to `aquatic_plant` |
| M6 | Kaggle | `samuelayman/boat-dataset` | `raw/kaggle/m6_boat_yolo` | 174M | downloaded/remapped | 1,000 images / 2,459 boxes to `boat` |
| M7 | Roboflow | `testing-ulygk/solar-detect-r8icw/3` | `raw/roboflow/m7_solar_detect_v3` | 216M | downloaded/remapped | 904 images / 11,529 boxes to `solar_panel`; non-target classes skipped |
| M7 | Roboflow | `research-yolov/solar-panel-defects-gcmm8/1` | `raw/roboflow/m7_solar_shadow` | 38M | downloaded/remapped | 176 images / 205 boxes to `shadow` and `panel_soiling` via Snow |
| M7 | Roboflow | `object-detection-coa6q/solar-thermal-image-defects/1` | `raw/roboflow/m7_solar_thermal_defects` | 97M | downloaded/remapped | 1,785 images / 10,448 boxes to `panel_damage`, `hotspot` |

## Conversion Notes

- Remapped outputs are under `work/round2/remapped_v2`.
- Final merged Round2 datasets are under `/data/xingmu_model_yolo_round2`.
- Project `yolo/m2_thermal`, `yolo/m5_road_municipal`, `yolo/m6_water_env`, and `yolo/m7_solar` are symlinks to the Round2 merged datasets.
- The original v0.1 formal datasets remain under `/data/xingmu_model_yolo`.
