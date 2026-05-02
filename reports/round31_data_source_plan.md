# Round3.1 Data Source Plan

Generated: 2026-05-01 17:44:21 UTC

| model | target_class | source | platform | slug | priority | expected_format | action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| m7_solar | panel_soiling | roboflow | roboflow | well-done/solar-panel-dust-detection/1 | A | bbox or segmentation-to-bbox | download/probe/remap |
| m7_solar | panel_soiling | roboflow | roboflow | detection-dust-on-solar-panel/dust-object-detection-v1/1 | A | bbox or segmentation-to-bbox | download/probe/remap |
| m7_solar | panel_soiling | roboflow | roboflow | dronesolares/polvosolar/1 | A- | bbox or segmentation-to-bbox | download/probe/remap |
| m7_solar | panel_soiling | roboflow | roboflow | marufhitesh/dust_detection/1 | A- | bbox or segmentation-to-bbox | download/probe/remap |
| m7_solar | panel_soiling | roboflow | roboflow | solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1 | B | bbox or segmentation-to-bbox | YOLO segmentation export; use mask-to-bbox. |
| m7_solar | panel_soiling | roboflow | roboflow | ahmed-tamer/solar-panels-dust-detection/1 | B | bbox or segmentation-to-bbox | download/probe/remap |
| m7_solar | panel_soiling | roboflow | roboflow | ahmed-tamer/solar-panels-dust-detection/2 | B | bbox or segmentation-to-bbox | download/probe/remap |
| m7_solar | shadow | roboflow | roboflow | research-yolov/solar-panel-defects-gcmm8/1 | A | bbox or segmentation-to-bbox | download/probe/remap |
| m7_solar | shadow | roboflow | roboflow | graduation-project-gwg9f/solar-panels-shadow-detection/1 | A- | bbox or segmentation-to-bbox | Segmentation candidate; use mask-to-bbox if labels are polygons. |
| m7_solar | shadow,panel_soiling,panel_damage | roboflow | roboflow | ks-workspace/solar-panel-defect-detection/1 | B | bbox or segmentation-to-bbox | Workspace/version needs verification. |
| m7_solar | shadow,panel_soiling | roboflow | roboflow | udes/aaaaaa/1 | B | bbox or segmentation-to-bbox | Workspace/version needs verification. |
