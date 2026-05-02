# Round3 Need User Action

Generated: 2026-04-29 05:38:16 UTC

This report is derived from `round3_rejected_datasets.md`. It lists sources that were deferred, inaccessible, not detection datasets, or could not be safely remapped. Secrets are not written here.

| model | key | platform | decision | needed_user_support |
| --- | --- | --- | --- | --- |
| m5_road_municipal | m5_vehicle_5cls | kaggle | deferred_skip_platform | Kaggle source was intentionally deferred for this run; retry the slug separately when Kaggle downloads are stable, or provide an alternate bbox dataset slug/archive. |
| m5_road_municipal | m5_bdd100k_vehicle | kaggle | deferred_skip_platform | Kaggle source was intentionally deferred for this run; retry the slug separately when Kaggle downloads are stable, or provide an alternate bbox dataset slug/archive. |
| m5_road_municipal | m5_road_marking_damage | roboflow | rejected_remap_failed | Confirm source class names and target class mapping, or provide a dataset whose labels directly contain the needed category. |
| m5_road_municipal | m5_rmdd | roboflow | rejected_remap_failed | Confirm source class names and target class mapping, or provide a dataset whose labels directly contain the needed category. |
| m5_road_municipal | m5_road_debris2 | roboflow | rejected_remap_failed | Confirm source class names and target class mapping, or provide a dataset whose labels directly contain the needed category. |
| m5_road_municipal | m5_road_litter | roboflow | download_or_probe_failed | Provide a valid Roboflow Universe URL/version, confirm API access/public visibility, or share a YOLO bbox export. |
| m6_water_env | m6_afo_floating_person | kaggle | deferred_skip_platform | Kaggle source was intentionally deferred for this run; retry the slug separately when Kaggle downloads are stable, or provide an alternate bbox dataset slug/archive. |
| m6_water_env | m6_waste_drone | kaggle | deferred_skip_platform | Kaggle source was intentionally deferred for this run; retry the slug separately when Kaggle downloads are stable, or provide an alternate bbox dataset slug/archive. |
| m6_water_env | m6_garbage_yolo | kaggle | deferred_skip_platform | Kaggle source was intentionally deferred for this run; retry the slug separately when Kaggle downloads are stable, or provide an alternate bbox dataset slug/archive. |
| m6_water_env | m6_garbage_bag | roboflow | download_or_probe_failed | Provide a valid Roboflow Universe URL/version, confirm API access/public visibility, or share a YOLO bbox export. |
| m6_water_env | m6_garbage_detection | kaggle | deferred_skip_platform | Kaggle source was intentionally deferred for this run; retry the slug separately when Kaggle downloads are stable, or provide an alternate bbox dataset slug/archive. |
