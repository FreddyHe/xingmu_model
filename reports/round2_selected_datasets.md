# Round2 Selected Datasets

Generated: 2026-04-28 05:39:58 UTC

A dataset is listed here only after download, annotation inspection, class mapping, and non-empty remap checks.

| model | source_dataset | raw_path | selected classes | reason |
| --- | --- | --- | --- | --- |
| M2 | `pandrii000/hituav-a-highaltitude-infrared-thermal-dataset` | `raw/kaggle/m2_hituav` | `thermal_person`, `thermal_vehicle` | UAV thermal detection, strong person/vehicle coverage |
| M2 | `naveengumaste/flir-2024-dataset-yolov8-version` | `raw/kaggle/m2_flir_yolo` | `thermal_person`, `thermal_vehicle` | large thermal car/person YOLO dataset |
| M2 | `thermal-imaging-0hwfw/flir-data-set/14` | `raw/roboflow/m2_flir` | `thermal_person`, `thermal_vehicle` | large Roboflow FLIR export; complements Kaggle FLIR |
| M2 | `lexs-space/solar-panel-thermal-hotspots/1` | `raw/roboflow/m2_thermal_hotspots` | `thermal_hotspot` | small but valid thermal hotspot bbox supplement |
| M5 | `lorenzoarcioni/road-damage-dataset-potholes-cracks-and-manholes` | `raw/kaggle/m5_road_damage_manhole` | `pothole`, `crack`, `manhole` | adds manhole and extra road damage boxes; YOLO labels only |
| M5 | `create-dataset-for-yolo/manhole-cover-dataset-yolo/3` | `raw/roboflow/m5_manhole` | `manhole` | strong manhole supplement |
| M5 | `harshal-5zz7n/civic-issue-yljwt/2` | `raw/roboflow/m5_civic_issue` | `pothole`, `road_debris`, `waterlogging` | fills municipal issue classes |
| M5 | `drone-image-detection/anomaly-detection-twtd3/1` | `raw/roboflow/m5_road_anomaly` | `pothole`, `crack`, `road_damage`, `road_debris`, `waterlogging` | fills multiple missing/weak road classes |
| M6 | `lsgi/oil-spill-yolov8-complete-dataset/1` | `raw/roboflow/m6_oilspill` | `oil_spill`, `boat` | first usable oil spill source plus ship/boat boxes |
| M6 | `hyacinth-b4pot/hyacinth-detection-model-rgek6/1` | `raw/roboflow/m6_hyacinth_big` | `aquatic_plant` | valid plant bbox source after YOLOv5 export |
| M6 | `samuelayman/boat-dataset` | `raw/kaggle/m6_boat_yolo` | `boat` | clean YOLO boat boxes |
| M7 | `testing-ulygk/solar-detect-r8icw/3` | `raw/roboflow/m7_solar_detect_v3` | `solar_panel` | fills missing whole-panel bbox class |
| M7 | `research-yolov/solar-panel-defects-gcmm8/1` | `raw/roboflow/m7_solar_shadow` | `shadow`, `panel_soiling` | adds shadow; Snow mapped to soiling/covering with caveat |
| M7 | `object-detection-coa6q/solar-thermal-image-defects/1` | `raw/roboflow/m7_solar_thermal_defects` | `panel_damage`, `hotspot` | strengthens thermal defect classes |
