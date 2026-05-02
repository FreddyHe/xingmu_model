# Round2 Data Plan

Generated: 2026-04-28 05:39:58 UTC

Round2 was executed as a targeted class-gap fill. It did not overwrite the v0.1 baseline release and did not mix unverified candidates into training.

## Completed Workflow

1. Verified Kaggle and Roboflow access through local project credentials.
2. Downloaded only datasets with plausible bbox coverage for missing or weak classes.
3. Inspected image, label, box, and class counts.
4. Rejected inaccessible or non-bbox sources instead of pretending success.
5. Remapped accepted datasets to project class ids under `work/round2/remapped_v2`.
6. Merged v0.1 formal data plus Round2 data into `/data/xingmu_model_yolo_round2`.
7. Repointed project `yolo/m2_thermal`, `yolo/m5_road_municipal`, `yolo/m6_water_env`, and `yolo/m7_solar` symlinks to Round2 merged data.
8. Ran `scripts/dataset_stats.py` and generated `reports/dataset_stats.md` plus `reports/class_distribution.md`.

## Trainability Decision

| model | decision | reason |
| --- | --- | --- |
| M2 | train Round2 | person, vehicle, hotspot, fire have train/val boxes; `thermal_boat` remains missing and must be documented |
| M5 | train Round2 | pothole/crack/road_damage/road_debris/manhole/waterlogging have train/val boxes; `vehicle` missing and `traffic_marking` very low |
| M6 | train Round2 | oil_spill/aquatic_plant/boat filled; `person` missing and debris subclasses weak |
| M7 | train Round2 | solar_panel/panel_damage/panel_soiling/hotspot/shadow have train/val boxes; shadow is low but non-zero |

Training should use `round2_` run names and fine-tune from `weights/<model>/formal/best.pt` using `scripts/train_yolo.py --initial-weights formal`.
