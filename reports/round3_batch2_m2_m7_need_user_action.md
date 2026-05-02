# Round3 Need User Action

Generated: 2026-04-29 05:42:51 UTC

This report lists only Round3 sources that were deferred, inaccessible, not bbox detection, or could not be mapped safely. Secrets are not written here.

| model | key | platform | dataset | target_classes | decision | needed_user_support |
| --- | --- | --- | --- | --- | --- | --- |
| m2_thermal | m2_thermal_objects_marine | roboflow | marine-detector-yolo/thermal-objects-marine-etdae/1,marine-detector-yolo/thermal-objects-marine-etdae/4,marine-detector-yolo/thermal-objects-marine-etdae/3,marine-detector-yolo/thermal-objects-marine-etdae/2 | ('thermal_boat',) | download_or_probe_failed | Provide a valid Roboflow Universe link/version, confirm the project is public or grant API access, and confirm it exports YOLO bbox. |
| m2_thermal | m2_ir_boat | roboflow | njust-oxpbo/infrared-boat/1,njust-oxpbo/infrared-boat/2 | ('thermal_boat',) | download_or_probe_failed | Provide a valid Roboflow Universe link/version, confirm the project is public or grant API access, and confirm it exports YOLO bbox. |
| m2_thermal | m2_pv_hotspot | roboflow | thermal-images-of-solar-panels/solar-hotspot-gu8ap/1 | ('thermal_hotspot',) | rejected_remap_failed | Confirm the source class names that should map to the target classes, or provide a dataset whose labels directly contain the needed category. |
| m2_thermal | m2_small_hotspot | roboflow | lexs-space/solar-panel-thermal-hotspots/1 | ('thermal_hotspot',) | rejected_no_mapped_boxes | Confirm the source class names that should map to the target classes, or provide a dataset whose labels directly contain the needed category. |
| m7_solar | m7_dust | roboflow | solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1 | ('panel_soiling',) | rejected_no_mapped_boxes | Confirm the source class names that should map to the target classes, or provide a dataset whose labels directly contain the needed category. |
| m7_solar | m7_dust2 | roboflow | ahmed-tamer/solar-panels-dust-detection/1,ahmed-tamer/solar-panels-dust-detection/2 | ('panel_soiling',) | download_or_probe_failed | Provide a valid Roboflow Universe link/version, confirm the project is public or grant API access, and confirm it exports YOLO bbox. |
