# Scene Coverage

Generated: 2026-04-27 05:51:12 UTC

## Handling Types

| handling | scene_count |
| --- | --- |
| detection_or_segmentation | 4 |
| detection_roi_behavior_rule | 1 |
| detection_roi_rule | 5 |
| detection_roi_temporal_rule | 2 |
| detection_rule | 1 |
| detection_tracking_rule | 2 |
| license_plate_ocr | 1 |
| low_data_object_detection | 1 |
| object_detection | 17 |
| ocr | 1 |
| remote_sensing_change_detection | 1 |
| segmentation_or_anomaly | 1 |
| segmentation_or_detection | 1 |
| segmentation_preferred | 1 |
| thermal_detection_intrusion_rule | 1 |

## Model References

| model_or_layer | scene_count |
| --- | --- |
| m10_change_detection | 1 |
| m1_uav_rgb_general | 16 |
| m2_thermal | 5 |
| m3_smoke_fire | 3 |
| m4_ppe | 2 |
| m5_road_municipal | 9 |
| m6_water_env | 7 |
| m7_solar | 1 |
| m8_ocr_plate | 2 |
| m9_event_rules | 12 |

## Scene Mapping

| id | business_scene | algorithm_name | handling | recommended_models | base_targets |
| --- | --- | --- | --- | --- | --- |
| 1 | 通用场景 | 人形 | object_detection | m1_uav_rgb_general | person |
| 2 | 通用场景 | 红外人形 | object_detection | m2_thermal | thermal_person |
| 3 | 通用场景 | 车辆 | object_detection | m1_uav_rgb_general | vehicle, car, truck, bus |
| 4 | 通用场景 | 红外车辆 | object_detection | m2_thermal | thermal_vehicle |
| 5 | 通用场景 | 人群聚集 | detection_tracking_rule | m1_uav_rgb_general, m9_event_rules | person |
| 6 | 通用场景 | 船只 | object_detection | m1_uav_rgb_general, m6_water_env | boat |
| 7 | 通用场景 | 红外船只 | object_detection | m2_thermal | thermal_boat |
| 8 | 通用场景 | 通用文字OCR识别 | ocr | m8_ocr_plate | text_detection, text_recognition |
| 9 | 消防场景 | 烟火 | object_detection | m3_smoke_fire | smoke, fire |
| 10 | 消防场景 | 红外烟火 | object_detection | m2_thermal, m3_smoke_fire | thermal_hotspot, thermal_fire |
| 11 | 工地场景 | 安全帽 | object_detection | m4_ppe | helmet |
| 12 | 工地场景 | 安全帽未佩戴 | detection_rule | m4_ppe, m9_event_rules | person, head, helmet |
| 13 | 工地场景 | 工程车辆 | object_detection | m1_uav_rgb_general | engineering_vehicle, truck |
| 14 | 工地场景 | 挖掘机 | object_detection | m1_uav_rgb_general | excavator |
| 15 | 城管场景 | 渣土车 | object_detection | m1_uav_rgb_general | dump_truck, truck |
| 16 | 城管场景 | 垃圾包 | object_detection | m6_water_env | garbage_bag |
| 17 | 城管场景 | 小吃车 | low_data_object_detection | m1_uav_rgb_general | vendor_cart |
| 18 | 城管场景 | 违规摆摊 | detection_roi_rule | m1_uav_rgb_general, m9_event_rules | person, vendor_cart, vehicle |
| 19 | 城管场景 | 建筑垃圾乱堆 | detection_or_segmentation | m6_water_env | construction_waste |
| 20 | 市政场景 | 井盖 | object_detection | m5_road_municipal | manhole |
| 21 | 能源场景 | 太阳能板 | detection_or_segmentation | m7_solar | solar_panel, panel_damage, hotspot |
| 22 | 水利场景 | 非法垂钓 | detection_roi_behavior_rule | m1_uav_rgb_general, m9_event_rules | person |
| 23 | 水利场景 | 水面漂浮物 | object_detection | m6_water_env | floating_debris |
| 24 | 水利场景 | 水面油污 | segmentation_or_anomaly | m6_water_env | oil_spill |
| 25 | 水利场景 | 水面垃圾 | object_detection | m6_water_env | floating_trash |
| 26 | 水利场景 | 水面植物 | segmentation_preferred | m6_water_env | aquatic_plant |
| 27 | 水利场景 | 涉水识别 | detection_roi_rule | m1_uav_rgb_general, m9_event_rules | person, vehicle |
| 28 | 环保场景 | 东西焚烧 | detection_roi_rule | m3_smoke_fire, m9_event_rules | smoke, fire |
| 29 | 交通场景 | 交通拥堵 | detection_tracking_rule | m1_uav_rgb_general, m5_road_municipal, m9_event_rules | vehicle |
| 30 | 交通场景 | 路面标线 | segmentation_or_detection | m5_road_municipal | traffic_marking |
| 31 | 交通场景 | 路面破损 | detection_or_segmentation | m5_road_municipal | pothole, crack, road_damage |
| 32 | 交通场景 | 路面杂物 | object_detection | m5_road_municipal | road_debris |
| 33 | 交通场景 | 路面积水 | detection_or_segmentation | m5_road_municipal | waterlogging |
| 34 | 交通场景 | 非机动车道占用 | detection_roi_rule | m1_uav_rgb_general, m5_road_municipal, m9_event_rules | vehicle |
| 35 | 交通场景 | 违停区域占用 | detection_roi_temporal_rule | m1_uav_rgb_general, m5_road_municipal, m9_event_rules | vehicle |
| 36 | 交通场景 | 近景车牌号码识别 | license_plate_ocr | m8_ocr_plate | plate_detection, plate_recognition |
| 37 | 交通场景 | 高速应急车道占用 | detection_roi_temporal_rule | m1_uav_rgb_general, m5_road_municipal, m9_event_rules | vehicle |
| 38 | 交通场景 | 行人闯入高速公路 | detection_roi_rule | m1_uav_rgb_general, m9_event_rules | person |
| 39 | 林业场景 | 林场违建识别 | remote_sensing_change_detection | m10_change_detection | building_change |
| 40 | 林业场景 | 非法偷盗识别 | thermal_detection_intrusion_rule | m2_thermal, m9_event_rules | thermal_person, thermal_vehicle |
