# 3 Epoch Baseline Training Summary

Generated: 2026-04-27 14:45:09 UTC

本报告汇总当前 `--epochs-override 3` smoke-test/baseline 训练结果。正式训练将使用独立 `formal_` run name，不覆盖这些 baseline 产物。

| model | train_status | train_images | val_images | non_empty_label_files/train_label_files | train_boxes | best.pt | last.pt | mAP50 | mAP50-95 | formal_ready |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M3 smoke/fire | 完成 | 6699 | 2396 | 6699/6699 | 16556 | 是 | 是 | 0.505 | 0.229 | 是 |
| M4 PPE | 完成 | 14747 | 1413 | 14747/14747 | 56471 | 是 | 是 | 0.647 | 0.375 | 是，带范围限制 |
| M5 road/municipal | 完成 | 3589 | 814 | 3589/3589 | 7302 | 是 | 是 | 0.150 | 0.060 | 是，带范围限制 |
| M6 water/environment | 完成 | 3997 | 499 | 3997/3997 | 5225 | 是 | 是 | 0.231 | 0.151 | 是，带范围限制 |
| M7 solar | 完成 | 2200 | 275 | 2200/2200 | 10420 | 是 | 是 | 0.166 | 0.069 | 是，带范围限制 |
| M2 thermal | 完成 | 1757 | 502 | 1757/1757 | 5356 | 是 | 是 | 0.875 | 0.612 | 是，带范围限制 |

## M3 smoke/fire
- best.pt: `/root/autodl-fs/xingmu_model/runs/train/m3_smoke_fire/weights/best.pt` (exists)
- last.pt: `/root/autodl-fs/xingmu_model/runs/train/m3_smoke_fire/weights/last.pt` (exists)
- train_images/val_images/labels/boxes: `6699` / `2396` / `6699` / `16556`
- mAP50/mAP50-95: `0.505` / `0.229`
- 样本不足类别: missing=无; low_data=无
- 数据质量问题: Roboflow D-Fire v2 覆盖 smoke/fire 两类，baseline 学习正常；暂无坏标签，但来源单一，正式训练后仍需外场火点/烟雾负样本验证。
- 是否进入正式训练: 可以进入正式训练。数据量和两类覆盖满足当前训练目标。

## M4 PPE
- best.pt: `/root/autodl-fs/xingmu_model/runs/train/m4_ppe/weights/best.pt` (exists)
- last.pt: `/root/autodl-fs/xingmu_model/runs/train/m4_ppe/weights/last.pt` (exists)
- train_images/val_images/labels/boxes: `14747` / `1413` / `14747` / `56471`
- mAP50/mAP50-95: `0.647` / `0.375`
- 样本不足类别: missing=无; low_data=无
- 数据质量问题: Hard Hat Workers 主要是 head/helmet/person，缺少反光衣、手套等 PPE 维度；person 验证样本少且 baseline 召回为 0，人员框不应作为当前主能力验收。
- 是否进入正式训练: 可以进入正式训练，但正式结果重点看 helmet/head；person 类需要额外数据后再作为验收项。

## M5 road/municipal
- best.pt: `/root/autodl-fs/xingmu_model/runs/train/m5_road_municipal/weights/best.pt` (exists)
- last.pt: `/root/autodl-fs/xingmu_model/runs/train/m5_road_municipal/weights/last.pt` (exists)
- train_images/val_images/labels/boxes: `3589` / `814` / `3589` / `7302`
- mAP50/mAP50-95: `0.150` / `0.060`
- 样本不足类别: missing=road_debris, manhole, waterlogging, vehicle; low_data=road_damage(37), traffic_marking(30)
- 数据质量问题: Juris road-damage 数据只覆盖 pothole/crack 为主，road_damage/traffic_marking 极少，road_debris/manhole/waterlogging/vehicle 缺失；3 epoch 指标偏低，完整市政模型需要补数据。
- 是否进入正式训练: 可以做当前覆盖类正式训练，目标限于 pothole/crack 冷启动；完整 M5 仍需补齐缺失类别。

## M6 water/environment
- best.pt: `/root/autodl-fs/xingmu_model/runs/train/m6_water_env/weights/best.pt` (exists)
- last.pt: `/root/autodl-fs/xingmu_model/runs/train/m6_water_env/weights/last.pt` (exists)
- train_images/val_images/labels/boxes: `3997` / `499` / `3997` / `5225`
- mAP50/mAP50-95: `0.231` / `0.151`
- 样本不足类别: missing=oil_spill, aquatic_plant, boat, person; low_data=floating_debris(88), garbage_bag(8), construction_waste(2)
- 数据质量问题: 水面 trash 数据有效，但 TACO 是泛垃圾补充，不是水面场景；floating_trash 学习正常，其它水面环保类别缺失或极少。
- 是否进入正式训练: 可以做当前覆盖类正式训练，目标限于 floating_trash 冷启动；完整 M6 仍需补水面油污/水草/船/人等数据。

## M7 solar
- best.pt: `/root/autodl-fs/xingmu_model/runs/train/m7_solar/weights/best.pt` (exists)
- last.pt: `/root/autodl-fs/xingmu_model/runs/train/m7_solar/weights/last.pt` (exists)
- train_images/val_images/labels/boxes: `2200` / `275` / `2200` / `10420`
- mAP50/mAP50-95: `0.166` / `0.069`
- 样本不足类别: missing=solar_panel, shadow; low_data=无
- 数据质量问题: solar-hotspot 与 panel-defect 数据已合并，但 solar_panel/shadow 缺失；hotspot 小目标占比高，panel_damage/panel_soiling 在 baseline 下几乎无召回，需更长训练和更均衡验证。
- 是否进入正式训练: 可以做当前覆盖类正式训练，优先 hotspot；panel_damage/soiling 需观察正式训练是否改善，solar_panel/shadow 仍不能训练。

## M2 thermal
- best.pt: `/root/autodl-fs/xingmu_model/runs/train/m2_thermal/weights/best.pt` (exists)
- last.pt: `/root/autodl-fs/xingmu_model/runs/train/m2_thermal/weights/last.pt` (exists)
- train_images/val_images/labels/boxes: `1757` / `502` / `1757` / `5356`
- mAP50/mAP50-95: `0.875` / `0.612`
- 样本不足类别: missing=thermal_person, thermal_vehicle, thermal_boat, thermal_hotspot; low_data=无
- 数据质量问题: 当前只下载到 thermal_fire，thermal_person/vehicle/boat/hotspot 缺失；3 epoch 指标只代表热成像火焰能力，不能代表完整热红外通用检测。
- 是否进入正式训练: 可以做 thermal_fire 正式训练；完整 M2 其它热红外类别不能训练。
