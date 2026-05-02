# Round3 Need User Action

Generated: 2026-05-01 02:49:02 UTC

The following items could not be completed automatically. Secrets are intentionally not written here.

## round3_batch1_m5_m6_need_user_action.md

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

## round3_batch2_m2_m7_need_user_action.md

This report lists only Round3 sources that were deferred, inaccessible, not bbox detection, or could not be mapped safely. Secrets are not written here.
| model | key | platform | dataset | target_classes | decision | needed_user_support |
| --- | --- | --- | --- | --- | --- | --- |
| m2_thermal | m2_thermal_objects_marine | roboflow | marine-detector-yolo/thermal-objects-marine-etdae/1,marine-detector-yolo/thermal-objects-marine-etdae/4,marine-detector-yolo/thermal-objects-marine-etdae/3,marine-detector-yolo/thermal-objects-marine-etdae/2 | ('thermal_boat',) | download_or_probe_failed | Provide a valid Roboflow Universe link/version, confirm the project is public or grant API access, and confirm it exports YOLO bbox. |
| m2_thermal | m2_ir_boat | roboflow | njust-oxpbo/infrared-boat/1,njust-oxpbo/infrared-boat/2 | ('thermal_boat',) | download_or_probe_failed | Provide a valid Roboflow Universe link/version, confirm the project is public or grant API access, and confirm it exports YOLO bbox. |
| m2_thermal | m2_pv_hotspot | roboflow | thermal-images-of-solar-panels/solar-hotspot-gu8ap/1 | ('thermal_hotspot',) | rejected_remap_failed | Confirm the source class names that should map to the target classes, or provide a dataset whose labels directly contain the needed category. |
| m2_thermal | m2_small_hotspot | roboflow | lexs-space/solar-panel-thermal-hotspots/1 | ('thermal_hotspot',) | rejected_no_mapped_boxes | Confirm the source class names that should map to the target classes, or provide a dataset whose labels directly contain the needed category. |
| m7_solar | m7_dust | roboflow | solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1 | ('panel_soiling',) | rejected_no_mapped_boxes | Confirm the source class names that should map to the target classes, or provide a dataset whose labels directly contain the needed category. |
| m7_solar | m7_dust2 | roboflow | ahmed-tamer/solar-panels-dust-detection/1,ahmed-tamer/solar-panels-dust-detection/2 | ('panel_soiling',) | download_or_probe_failed | Provide a valid Roboflow Universe link/version, confirm the project is public or grant API access, and confirm it exports YOLO bbox. |

## round3_batch3_m1_need_user_action.md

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
