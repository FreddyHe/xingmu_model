# Round3 Need User Action

Generated: 2026-04-29 06:41:12 UTC

This report lists only Round3 sources that were deferred, inaccessible, not bbox detection, or could not be mapped safely. Secrets are not written here.

| model | key | platform | dataset | target_classes | decision | needed_user_support |
| --- | --- | --- | --- | --- | --- | --- |
| m1_uav_rgb_general | m1_rf100_excavators | roboflow | roboflow-100/excavators-czvg9/1,roboflow-100/excavators-czvg9/2 | ('excavator',) | download_or_probe_failed | Provide a valid Roboflow Universe link/version, confirm the project is public or grant API access, and confirm it exports YOLO bbox. |
| m1_uav_rgb_general | m1_earthmoving | kaggle | mohamad91hallak/earthmoving-equipment-tracking | ('engineering_vehicle', 'excavator') | deferred_skip_platform | Retry this Kaggle slug separately when large Kaggle downloads are stable, or provide an alternate bbox dataset slug. |
| m1_uav_rgb_general | m1_construction_vehicle | kaggle | cubeai/construction-vehicle-detection-for-yolov8 | ('engineering_vehicle', 'excavator', 'dump_truck') | deferred_skip_platform | Retry this Kaggle slug separately when large Kaggle downloads are stable, or provide an alternate bbox dataset slug. |
| m1_uav_rgb_general | m1_street_vendors | roboflow | project-nkh5c/street-vendors-6xixf/1 | ('vendor_cart',) | not_yolo_detection | Provide a detection bbox export in YOLO/COCO/VOC/OpenImages/VisDrone/DOTA/xView format, or provide conversion instructions. |
| m1_uav_rgb_general | m1_vendor_geoai | roboflow | geoai-projects/street-vendor-detection/1 | ('vendor_cart',) | rejected_remap_failed | Confirm the source class names that should map to the target classes, or provide a dataset whose labels directly contain the needed category. |
| m1_uav_rgb_general | m1_boat_yolo | kaggle | samuelayman/boat-dataset | ('boat',) | deferred_skip_platform | Retry this Kaggle slug separately when large Kaggle downloads are stable, or provide an alternate bbox dataset slug. |
| m1_uav_rgb_general | m1_boat_angles | kaggle | aryanraj13/boats-at-different-angles-and-distancesyolo | ('boat',) | deferred_skip_platform | Retry this Kaggle slug separately when large Kaggle downloads are stable, or provide an alternate bbox dataset slug. |
| m1_uav_rgb_general | m1_boats_voc | kaggle | yamqwe/boats-boats-boats-object-detection | ('boat',) | deferred_skip_platform | Retry this Kaggle slug separately when large Kaggle downloads are stable, or provide an alternate bbox dataset slug. |
