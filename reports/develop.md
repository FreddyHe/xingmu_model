继续执行 /root/autodl-fs/xingmu_model 项目。

当前 M1-M7 已完成第一轮 formal 训练和 PT/ONNX 导出。下一步不要继续盲目训练，也不要覆盖现有模型。请进入 v0.1 baseline 验收和二轮数据补强阶段。

任务一：冻结当前版本
1. 创建 releases/v0.1_baseline_20260428。
2. 复制 weights、configs、formal_training_summary.md、formal_validation_summary.md、final_model_inventory.md、baseline_training_summary.md、need_user_action.md。
3. 对所有 best.pt、best.onnx 生成 sha256。
4. 写 release README，说明每个模型当前能力边界：
   - M2 只代表 thermal_fire，不能代表完整红外人车船。
   - M3 可进入 smoke/fire demo。
   - M4 可进入 head/helmet demo。
   - M5 仅 pothole/crack 冷启动。
   - M6 仅 floating_trash 冷启动。
   - M7 仅 hotspot/部分缺陷冷启动。

任务二：类别级诊断
1. 读取 runs/train/formal_* 下的 results.csv、confusion_matrix.png、PR_curve.png、F1_curve.png、val_batch 可视化图。
2. 生成 reports/class_level_diagnosis.md。
3. 每个模型必须按类别输出 precision、recall、AP50、AP50-95、样本数、是否可验收。
4. 不允许只看总 mAP。


可以。你这轮不要再“泛找数据”，而是按缺失类别补强。你当前项目已经明确：M2 缺红外人/车/船/热斑，M5 缺路面杂物/井盖/积水/车辆并且路损和标线弱，M6 缺油污/水草/船/人并且漂浮物、垃圾袋、建筑垃圾弱，M7 缺太阳能板整体框和阴影，并且面板破损/脏污验证还不均衡。

下面是我给你整理的 **Round2 数据补强清单**。这些不是让 Agent 全部混进去，而是让它按优先级下载、检查、统计，能补缺类才合并。

---

## 统一下载前检查规则

Kaggle 官方 CLI 支持先 `kaggle datasets files <DATASET>` 查看文件，再 `kaggle datasets download <DATASET> -p <PATH> --unzip` 下载；`<DATASET>` 就是 `owner/dataset-name` 这种 slug。([GitHub][1])

```bash
# Kaggle 检查
kaggle datasets files <slug>

# Kaggle 下载
kaggle datasets download -d <slug> -p <target_raw_dir> --unzip
```

Roboflow 数据不要直接盲下。先确认它是 **Object Detection**，再用 YOLOv8 格式导出；Ultralytics 文档也说明 Roboflow 可用于数据标注和以 YOLO 等格式导出。([Ultralytics Docs][2])

```bash
# Roboflow 下载，version 如果未知，让 Agent 先尝试页面显示的版本或查版本列表
roboflow download -f yolov8 -l <target_raw_dir> <workspace>/<project>/<version>
```

---

# M2 thermal 二轮补强

目标补：

```text
thermal_person, thermal_vehicle, thermal_boat, thermal_hotspot
```

## M2 优先数据源

| 优先级 | 平台       | slug / Roboflow path                                                                | 主要补类                                | bbox 判断                                                                                              | Agent 动作            |
| --- | -------- | ----------------------------------------------------------------------------------- | ----------------------------------- | ---------------------------------------------------------------------------------------------------- | ------------------- |
| A   | Kaggle   | `pandrii000/hituav-a-highaltitude-infrared-thermal-dataset`                         | `thermal_person`, `thermal_vehicle` | HIT-UAV 是 UAV 红外目标检测数据，含 2,898 张红外图像，并有标准框和旋转框标注；非常贴近你的无人机红外场景。([Kaggle][3])                         | 先下                  |
| A   | Kaggle   | `naveengumaste/flir-2024-dataset-yolov8-version`                                    | `thermal_person`, `thermal_vehicle` | 页面说明是用于自动驾驶目标检测的真实热成像数据，YOLOv8 版本。([Kaggle][4])                                                      | 先下                  |
| A-  | Roboflow | `thermal-imaging-0hwfw/flir-data-set/14` 或 `thermal-imaging-0hwfw/flir-data-set/27` | `thermal_person`, `thermal_vehicle` | Roboflow FLIR data set 是 Object Detection，页面列出多个版本，含 10k+ 到 30k+ 图像版本。([Roboflow][5])                | 选 `/14` 或 `/27` 试下载 |
| A-  | Roboflow | `dataset-io47l/yolo-models-thermal-images/1`                                        | `thermal_person`, `thermal_vehicle` | 5,350 张图，Object Detection，类别是 `car`、`person`。([Roboflow][6])                                         | 补红外人车               |
| B   | Kaggle   | `mustafayngl/kaist-dataset-yolo26-early-fusion-preview-set`                         | `thermal_person`                    | KAIST 多光谱行人数据的 YOLO 版本，偏行人。([Kaggle][7])                                                             | 只补行人                |
| B   | Kaggle   | `kausthubkannan/thermal-image-people-detection`                                     | `thermal_person`                    | 页面说明可用于 YOLO 系列 object detection。([Kaggle][8])                                                       | 只补行人                |
| B   | Kaggle   | `sikdermdsaiful/thermal-images-for-human-detection`                                 | `thermal_person`                    | 页面说明有 YOLO 格式标注，用于低能见度环境目标检测。([Kaggle][9])                                                           | 只补行人                |
| B   | Roboflow | `njust-oxpbo/infrared-boat`                                                         | `thermal_boat`                      | 131 张，Object Detection，类别含 `boat`、`sailboat`、`fishing boat`、`warship` 等，数量少但能补船类。([Roboflow][10])    | 小数据补类               |
| C   | Roboflow | `lexs-space/solar-panel-thermal-hotspots/1`                                         | `thermal_hotspot`                   | 58 张，Object Detection，类别含 `hotspots`、`panel with hotspots`，数量很少，更适合补热斑概念，不适合单独撑起 M2。([Roboflow][11]) | 仅作小样本补充             |

### M2 下载建议

第一轮只让 Agent 先下这几个：

```bash
kaggle datasets download -d pandrii000/hituav-a-highaltitude-infrared-thermal-dataset -p raw/kaggle/m2_hituav --unzip
kaggle datasets download -d naveengumaste/flir-2024-dataset-yolov8-version -p raw/kaggle/m2_flir_yolo --unzip
kaggle datasets download -d mustafayngl/kaist-dataset-yolo26-early-fusion-preview-set -p raw/kaggle/m2_kaist_yolo --unzip

roboflow download -f yolov8 -l raw/roboflow/m2_flir thermal-imaging-0hwfw/flir-data-set/14
roboflow download -f yolov8 -l raw/roboflow/m2_thermal_car_person dataset-io47l/yolo-models-thermal-images/1
roboflow download -f yolov8 -l raw/roboflow/m2_infrared_boat njust-oxpbo/infrared-boat/1
```

如果 `njust-oxpbo/infrared-boat/1` 报版本不存在，让 Agent 记录为“需在 Roboflow 页面导出”，因为该页面显示的是项目级信息，不一定已经生成可 CLI 下载的版本。

---

# M5 road / municipal 二轮补强

目标补：

```text
road_debris, manhole, waterlogging, vehicle, road_damage, traffic_marking
```

## M5 优先数据源

| 优先级 | 平台       | slug / Roboflow path                                              | 主要补类                                                 | bbox 判断                                                                                                                      | Agent 动作    |
| --- | -------- | ----------------------------------------------------------------- | ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ----------- |
| A   | Kaggle   | `lorenzoarcioni/road-damage-dataset-potholes-cracks-and-manholes` | `pothole`, `crack`, `manhole`, `road_damage`         | 页面说明每张图有 YOLO 格式标注，类别包括 pothole 等；比你当前单纯 pothole/crack 更适合补 manhole。([Kaggle][12])                                           | 先下          |
| A   | Kaggle   | `aliabdelmenam/rdd-2022`                                          | `road_damage`, `crack`, `pothole`                    | RDD2022 是道路病害数据集，官方信息显示 47,420 张道路图和 55,000+ 道路损伤标注。                                                                         | 如果能下，优先     |
| A   | Roboflow | `create-dataset-for-yolo/manhole-cover-dataset-yolo`              | `manhole`                                            | 1,427 张，Object Detection，类别含 Broken/Lose/Uncovered/Good。([Roboflow][13])                                                     | 补井盖         |
| A   | Roboflow | `drone-image-detection/anomaly-detection-twtd3/1`                 | `waterlogging`, `road_damage`, `traffic_marking` 相近类 | 1,310 张，Object Detection，类别含 Alligator_cracks、Longitudinal_cracks、Potholes、Road_side_garbage、Waterlogging 等。([Roboflow][14]) | 强烈建议补       |
| A-  | Roboflow | `stark-industries-hmop4/aegis-main/6`                             | `waterlogging`, `vehicle?`, `garbage/road_debris`    | 2,736 张，Object Detection，类别含 Fire、Pothole、Garbage、Accident、Waterlogging。([Roboflow][15])                                     | 补积水/垃圾      |
| A-  | Roboflow | `harshal-5zz7n/civic-issue-yljwt/2`                               | `waterlogging`, `road_debris`, `pothole`             | 883 张，Object Detection，类别含 pothole、garbage_overflow、waterlogging。([Roboflow][16])                                            | 补市政问题       |
| B   | Roboflow | `clientvideos/detection-of-dribes-on-roads/1`                     | `road_debris`                                        | 204 张，Object Detection，类别为 Debris、Litter。([Roboflow][17])                                                                    | 小样本补 debris |
| B   | Roboflow | `road-mark/road-marking-cnzo6/4`                                  | `traffic_marking`                                    | 2,891 张，Object Detection，类别含 Bicycle、No Parking、Bus Lane、Zebra Crossing、White Line 等。([Roboflow][18])                        | 补标线         |
| B   | Roboflow | `rmdd/road-marking-damage-detection`                              | `traffic_marking`, `road_damage`                     | 1,000 张，Object Detection，12 类 road marking damage。([Roboflow][19])                                                           | 补损坏标线       |
| B   | Kaggle   | `a7madmostafa/bdd100k-yolo`                                       | `vehicle`                                            | BDD100K YOLO 版本，面向真实驾驶场景 bbox；适合补 M5 vehicle。([Kaggle][20])                                                                  | 车辆补充        |
| B   | Kaggle   | `hammadjavaid/vehicle-object-detection-dataset-5-classes`         | `vehicle`                                            | 页面说明是城市/道路环境多类车辆目标检测，YOLO 格式。([Kaggle][21])                                                                                  | 车辆补充        |

> 注：上表中 `aliabdelmenam/rdd-2022` 我在搜索结果中定位到了 Kaggle slug，但当前引用里没有打开到更完整页面；让 Agent 用 `kaggle datasets files aliabdelmenam/rdd-2022` 先验证，不要直接训练。

### M5 下载建议

```bash
kaggle datasets download -d lorenzoarcioni/road-damage-dataset-potholes-cracks-and-manholes -p raw/kaggle/m5_road_damage_manhole --unzip
kaggle datasets download -d aliabdelmenam/rdd-2022 -p raw/kaggle/m5_rdd2022 --unzip
kaggle datasets download -d a7madmostafa/bdd100k-yolo -p raw/kaggle/m5_bdd100k_vehicle --unzip
kaggle datasets download -d hammadjavaid/vehicle-object-detection-dataset-5-classes -p raw/kaggle/m5_vehicle_5cls --unzip

roboflow download -f yolov8 -l raw/roboflow/m5_manhole create-dataset-for-yolo/manhole-cover-dataset-yolo/3
roboflow download -f yolov8 -l raw/roboflow/m5_road_anomaly drone-image-detection/anomaly-detection-twtd3/1
roboflow download -f yolov8 -l raw/roboflow/m5_aegis stark-industries-hmop4/aegis-main/6
roboflow download -f yolov8 -l raw/roboflow/m5_civic_issue harshal-5zz7n/civic-issue-yljwt/2
roboflow download -f yolov8 -l raw/roboflow/m5_road_debris clientvideos/detection-of-dribes-on-roads/1
roboflow download -f yolov8 -l raw/roboflow/m5_road_marking road-mark/road-marking-cnzo6/4
roboflow download -f yolov8 -l raw/roboflow/m5_marking_damage rmdd/road-marking-damage-detection/1
```

---

# M6 water / environment 二轮补强

目标补：

```text
oil_spill, aquatic_plant, boat, person, floating_debris, garbage_bag, construction_waste
```

## M6 优先数据源

| 优先级 | 平台       | slug / Roboflow path                                              | 主要补类                                | bbox 判断                                                                          | Agent 动作 |
| --- | -------- | ----------------------------------------------------------------- | ----------------------------------- | -------------------------------------------------------------------------------- | -------- |
| A   | Roboflow | `lsgi/oil-spill-yolov8-complete-dataset/1`                        | `oil_spill`, `boat/ship`            | 1,000 张，Object Detection，类别含 Ship、Land、Look-alike、Oil Spill。([Roboflow][22])     | 先下       |
| A   | Roboflow | `yolov8-udllz/csiro-oil-spill/1`                                  | `oil_spill`                         | Object Detection，类别为 oil-spill；搜索页显示有约 1.85k 图像候选。([Roboflow][23])               | 补油污      |
| A   | Kaggle   | `abhranta/narmada-river-plastic-pollution-detection`              | `floating_trash`, `aquatic_plant`   | 页面说明来自无人机拍摄的 Saigon 河图像，涉及塑料碎片和水葫芦/水生杂草。([Kaggle][24])                           | 先检查 bbox |
| A   | Kaggle   | `jangsienicajzkowy/afo-aerial-dataset-of-floating-objects`        | `floating_debris`, `boat?`, 水面漂浮物   | AFO 是无人机拍摄水面漂浮物数据集。([Kaggle][25])                                                | 先检查标注    |
| A-  | Kaggle   | `samuelayman/boat-dataset`                                        | `boat`                              | 1,000 张 boat 图片，配套 1,000 个 YOLO 格式 bbox 标注。([Kaggle][26])                        | 补船       |
| A-  | Kaggle   | `louisaberdeen/masati-v2`                                         | `boat`                              | 卫星海面/海岸图像，船只有 bounding box。([Kaggle][27])                                        | 场景偏卫星，谨慎 |
| B   | Roboflow | `plasticdetection-based-on-yolo-v8/water-hyacinth-czzwo-uw57a`    | `aquatic_plant`                     | 460 张 Water-hyacinth 图像，Roboflow 数据集。([Roboflow][28])                            | 水草补充     |
| B   | Roboflow | `hyacinth-b4pot/hyacinth-detection-model-rgek6`                   | `aquatic_plant`                     | 1,787 张，Object Detection，类别含 Water Hyacinth、Water Lettuce 等。([Roboflow][29])     | 优先于小数据   |
| B   | Roboflow | `navsci/water-hyacinth-detection-omno0`                           | `aquatic_plant`                     | 584 张 Water Hyacinth，Object Detection。([Roboflow][30])                           | 补水草      |
| B   | Kaggle   | `jocelyndumlao/seaclear-marine-debris-detection-and-segmentation` | `floating_debris`, `floating_trash` | SeaClear Marine Debris 是 marine debris 检测和实例分割数据；Agent 必须确认 detection bbox 是否存在。 | 先查文件     |
| C   | Kaggle   | `shivamb/underwater-trash-detection`                              | `floating_trash`                    | 水下/水域垃圾，可能和水面无人机场景域偏移较大。                                                         | 备用       |
| C   | Kaggle   | `mexwell/trashcan-1-0`                                            | `floating_trash`                    | underwater trash，需检查 bbox 和类别。                                                   | 备用       |

### M6 下载建议

```bash
kaggle datasets download -d abhranta/narmada-river-plastic-pollution-detection -p raw/kaggle/m6_river_plastic --unzip
kaggle datasets download -d jangsienicajzkowy/afo-aerial-dataset-of-floating-objects -p raw/kaggle/m6_afo_floating_objects --unzip
kaggle datasets download -d samuelayman/boat-dataset -p raw/kaggle/m6_boat_yolo --unzip
kaggle datasets download -d louisaberdeen/masati-v2 -p raw/kaggle/m6_masati_boat --unzip

roboflow download -f yolov8 -l raw/roboflow/m6_oilspill lsgi/oil-spill-yolov8-complete-dataset/1
roboflow download -f yolov8 -l raw/roboflow/m6_csiro_oilspill yolov8-udllz/csiro-oil-spill/1
roboflow download -f yolov8 -l raw/roboflow/m6_hyacinth plasticdetection-based-on-yolo-v8/water-hyacinth-czzwo-uw57a/1
roboflow download -f yolov8 -l raw/roboflow/m6_hyacinth_big hyacinth-b4pot/hyacinth-detection-model-rgek6/1
roboflow download -f yolov8 -l raw/roboflow/m6_hyacinth_navsci navsci/water-hyacinth-detection-omno0/1
```

如果水葫芦数据的版本号不存在，让 Agent 改成“Roboflow 页面导出”，不要假装成功。

---

# M7 solar 二轮补强

目标补：

```text
solar_panel, shadow, panel_damage, panel_soiling
```

## M7 优先数据源

| 优先级 | 平台       | slug / Roboflow path                                     | 主要补类                                           | bbox 判断                                                                                       | Agent 动作        |
| --- | -------- | -------------------------------------------------------- | ---------------------------------------------- | --------------------------------------------------------------------------------------------- | --------------- |
| A   | Roboflow | `testing-ulygk/solar-detect-r8icw/3` 或 `/2`              | `solar_panel`                                  | 页面显示 solar detect 有 v1/v2/v3 版本，v3 965 图、v2 964 图、v1 2210 图。([Roboflow][31])                  | 先下 v3，失败再 v2/v1 |
| A   | Roboflow | `tensrai/solar-panel-zitzr`                              | `solar_panel`, `panel_damage`, `panel_soiling` | 页面描述用于光伏板完整性监测、无人机/监控自动巡检、识别可见损坏/脏污遮挡。([Roboflow][32])                                        | 先查版本            |
| A   | Roboflow | `research-yolov/solar-panel-defects-gcmm8`               | `shadow`                                       | 465 张，Object Detection，类别是 Snow 和 Shadow。([Roboflow][33])                                     | 补 shadow        |
| A-  | Roboflow | `object-detection-coa6q/solar-thermal-image-defects`     | `hotspot`, `panel_damage`                      | Object Detection，类别含 Diode、Anomaly、Hotspot。([Roboflow][34])                                   | 补热缺陷            |
| A-  | Roboflow | `thermal-images-of-solar-panels/solar-hotspot-gu8ap`     | `hotspot`                                      | 2,113 张，Object Detection，类别为 PV Hotspot。([Roboflow][35])                                      | 如果 hotspot 需要增强 |
| B   | Roboflow | `graduation-project-gwg9f/solar-panels-shadow-detection` | `solar_panel`, `shadow`                        | 注意：这是 Instance Segmentation，不是 detect；可做 mask-to-bbox 转换，但不能直接混入 YOLO detect。([Roboflow][36]) | 仅转换后使用          |
| B   | Kaggle   | `pkdarabi/solarpanel`                                    | `hotspot`, `panel_damage`                      | ThermoSolar-PV 热成像异常数据；页面偏 anomaly，不保证有 bbox，必须先检查。([Kaggle][37])                             | 只检查，不直接训练       |
| C   | Kaggle   | `hemanthsai7/solar-panel-dust-detection`                 | `panel_soiling`                                | 页面明确是 clean/dusty 分类，不是 detect；不能直接进入 YOLO detect。([Kaggle][38])                              | 不直接使用           |

### M7 下载建议

```bash
roboflow download -f yolov8 -l raw/roboflow/m7_solar_detect_v3 testing-ulygk/solar-detect-r8icw/3
roboflow download -f yolov8 -l raw/roboflow/m7_solar_detect_v2 testing-ulygk/solar-detect-r8icw/2
roboflow download -f yolov8 -l raw/roboflow/m7_solar_panel tensrai/solar-panel-zitzr/1
roboflow download -f yolov8 -l raw/roboflow/m7_solar_shadow research-yolov/solar-panel-defects-gcmm8/1
roboflow download -f yolov8 -l raw/roboflow/m7_solar_thermal_defects object-detection-coa6q/solar-thermal-image-defects/1
roboflow download -f yolov8 -l raw/roboflow/m7_solar_hotspot thermal-images-of-solar-panels/solar-hotspot-gu8ap/1

kaggle datasets download -d pkdarabi/solarpanel -p raw/kaggle/m7_thermosolar_pv --unzip
```

其中 `graduation-project-gwg9f/solar-panels-shadow-detection` 是 Instance Segmentation，只有在 Agent 明确写了 mask-to-bbox 转换脚本后才允许进入 YOLO detect。

---

# 给 Agent 的 round2 数据计划 Prompt

你可以直接复制下面这段给本地 Agent：

```text
继续执行 /root/autodl-fs/xingmu_model 项目，进入 round2 数据补强阶段。

不要覆盖 v0.1 baseline 模型。不要把所有候选数据集直接混入训练。先下载、检查、统计、筛选，再合并。

一、当前缺口
- M2: thermal_person, thermal_vehicle, thermal_boat, thermal_hotspot
- M5: road_debris, manhole, waterlogging, vehicle, road_damage, traffic_marking
- M6: oil_spill, aquatic_plant, boat, person, floating_debris, garbage_bag, construction_waste
- M7: solar_panel, shadow, panel_damage, panel_soiling

二、下载前必须检查
Kaggle:
kaggle datasets files <slug>

Roboflow:
roboflow download -f yolov8 -l <target_dir> <workspace>/<project>/<version>
如果版本不存在，不要假装成功，写入 reports/round2_need_user_action.md。

三、M2 候选数据
Kaggle:
- pandrii000/hituav-a-highaltitude-infrared-thermal-dataset
- naveengumaste/flir-2024-dataset-yolov8-version
- mustafayngl/kaist-dataset-yolo26-early-fusion-preview-set
- kausthubkannan/thermal-image-people-detection
- sikdermdsaiful/thermal-images-for-human-detection
Roboflow:
- thermal-imaging-0hwfw/flir-data-set/14
- thermal-imaging-0hwfw/flir-data-set/27
- dataset-io47l/yolo-models-thermal-images/1
- njust-oxpbo/infrared-boat/1
- lexs-space/solar-panel-thermal-hotspots/1

四、M5 候选数据
Kaggle:
- lorenzoarcioni/road-damage-dataset-potholes-cracks-and-manholes
- aliabdelmenam/rdd-2022
- a7madmostafa/bdd100k-yolo
- hammadjavaid/vehicle-object-detection-dataset-5-classes
Roboflow:
- create-dataset-for-yolo/manhole-cover-dataset-yolo/3
- drone-image-detection/anomaly-detection-twtd3/1
- stark-industries-hmop4/aegis-main/6
- harshal-5zz7n/civic-issue-yljwt/2
- clientvideos/detection-of-dribes-on-roads/1
- road-mark/road-marking-cnzo6/4
- rmdd/road-marking-damage-detection/1

五、M6 候选数据
Kaggle:
- abhranta/narmada-river-plastic-pollution-detection
- jangsienicajzkowy/afo-aerial-dataset-of-floating-objects
- samuelayman/boat-dataset
- louisaberdeen/masati-v2
- jocelyndumlao/seaclear-marine-debris-detection-and-segmentation
- shivamb/underwater-trash-detection
- mexwell/trashcan-1-0
Roboflow:
- lsgi/oil-spill-yolov8-complete-dataset/1
- yolov8-udllz/csiro-oil-spill/1
- plasticdetection-based-on-yolo-v8/water-hyacinth-czzwo-uw57a/1
- hyacinth-b4pot/hyacinth-detection-model-rgek6/1
- navsci/water-hyacinth-detection-omno0/1

六、M7 候选数据
Kaggle:
- pkdarabi/solarpanel
Roboflow:
- testing-ulygk/solar-detect-r8icw/3
- testing-ulygk/solar-detect-r8icw/2
- tensrai/solar-panel-zitzr/1
- research-yolov/solar-panel-defects-gcmm8/1
- object-detection-coa6q/solar-thermal-image-defects/1
- thermal-images-of-solar-panels/solar-hotspot-gu8ap/1
- graduation-project-gwg9f/solar-panels-shadow-detection

七、筛选规则
1. 下载后统计图片数、标签数、类别名、标注格式。
2. 只有 YOLO/VOC/COCO/OpenImages bbox 可以直接进 detect 训练。
3. classification 数据不能进 YOLO detect。
4. segmentation 数据不能直接进 YOLO detect；如果要用，必须先 mask-to-bbox 转换，并在报告里标记。
5. 每个缺失核心类至少需要 200 boxes，最好 500+ boxes。
6. 如果某模型组新增数据后 train_images < 500 或 val_images=0，不启动 round2 训练。
7. 每个样本写 source_dataset，方便后续定位噪声来源。
8. 生成：
   - reports/round2_data_plan.md
   - reports/round2_download_report.md
   - reports/round2_dataset_stats.md
   - reports/round2_selected_datasets.md
   - reports/round2_rejected_datasets.md
   - reports/round2_need_user_action.md

八、训练启动条件
只有当某个模型组至少补齐 1 个缺失核心类，且 bbox 数达标，才启动 round2 训练。不要因为下载了分类数据或语义分割数据就启动 detect 训练。
```

---

## 我建议你让 Agent 的优先执行顺序

第一批先跑这些，收益最大：

```text
M5:
- lorenzoarcioni/road-damage-dataset-potholes-cracks-and-manholes
- create-dataset-for-yolo/manhole-cover-dataset-yolo
- drone-image-detection/anomaly-detection-twtd3
- harshal-5zz7n/civic-issue-yljwt

M6:
- lsgi/oil-spill-yolov8-complete-dataset
- abhranta/narmada-river-plastic-pollution-detection
- samuelayman/boat-dataset
- hyacinth-b4pot/hyacinth-detection-model-rgek6

M7:
- testing-ulygk/solar-detect-r8icw
- research-yolov/solar-panel-defects-gcmm8
- object-detection-coa6q/solar-thermal-image-defects

M2:
- pandrii000/hituav-a-highaltitude-infrared-thermal-dataset
- naveengumaste/flir-2024-dataset-yolov8-version
- thermal-imaging-0hwfw/flir-data-set
```

不要先追求全量下载。二轮目标是：**每个缺失类先补到可训练，而不是让数据越堆越乱。**

[1]: https://github.com/Kaggle/kaggle-cli/blob/main/docs/datasets.md?utm_source=chatgpt.com "kaggle-cli/docs/datasets.md at main"
[2]: https://docs.ultralytics.com/integrations/roboflow/?utm_source=chatgpt.com "Roboflow - Ultralytics YOLO Docs"
[3]: https://www.kaggle.com/datasets/pandrii000/hituav-a-highaltitude-infrared-thermal-dataset?utm_source=chatgpt.com "HIT-UAV: A High-altitude Infrared Thermal Dataset"
[4]: https://www.kaggle.com/datasets/naveengumaste/flir-2024-dataset-yolov8-version?utm_source=chatgpt.com "FLIR 2024 Dataset Yolov8 Version"
[5]: https://universe.roboflow.com/thermal-imaging-0hwfw/flir-data-set/dataset/8 "FLIR data set Object Detection Model (v8, 2021-09-26 9:10am) by Thermal Imaging"
[6]: https://universe.roboflow.com/dataset-io47l/yolo-models-thermal-images "YOLO Models Thermal Images Object Detection Model by Dataset"
[7]: https://www.kaggle.com/datasets/mustafayngl/kaist-dataset-yolo26-early-fusion-preview-set?utm_source=chatgpt.com "KAIST Dataset for YOLO26 Early Fusion(Preview Set)"
[8]: https://www.kaggle.com/datasets/kausthubkannan/thermal-image-people-detection?utm_source=chatgpt.com "People Detection - Thermal Image"
[9]: https://www.kaggle.com/datasets/sikdermdsaiful/thermal-images-for-human-detection?utm_source=chatgpt.com "Thermal Images for Human Detection"
[10]: https://universe.roboflow.com/njust-oxpbo/infrared-boat?utm_source=chatgpt.com "infrared-boat Object Detection Dataset by NJUST"
[11]: https://universe.roboflow.com/lexs-space/solar-panel-thermal-hotspots?utm_source=chatgpt.com "Solar Panel Thermal Hotspots Computer Vision Model"
[12]: https://www.kaggle.com/datasets/lorenzoarcioni/road-damage-dataset-potholes-cracks-and-manholes?utm_source=chatgpt.com "Road Damage Dataset: Potholes, Cracks and Manholes"
[13]: https://universe.roboflow.com/create-dataset-for-yolo/manhole-cover-dataset-yolo?utm_source=chatgpt.com "Manhole Cover Dataset YOLO Object Detection ..."
[14]: https://universe.roboflow.com/drone-image-detection/anomaly-detection-twtd3 "Anomaly Detection Object Detection Dataset by Drone Image Detection"
[15]: https://universe.roboflow.com/stark-industries-hmop4/aegis-main "AEGIS-Main Object Detection Model by Stark Industries"
[16]: https://universe.roboflow.com/harshal-5zz7n/civic-issue-yljwt "Civic Issue Object Detection Model by Harshal"
[17]: https://universe.roboflow.com/clientvideos/detection-of-dribes-on-roads "Detection of Dribes On roads Object Detection Model by clientvideos"
[18]: https://universe.roboflow.com/road-mark/road-marking-cnzo6?utm_source=chatgpt.com "Road Marking Object Detection Model by Road Mark"
[19]: https://universe.roboflow.com/rmdd/road-marking-damage-detection?utm_source=chatgpt.com "Road Marking Damage Detection Computer Vision Model"
[20]: https://www.kaggle.com/datasets/a7madmostafa/bdd100k-yolo?utm_source=chatgpt.com "bdd100k Yolo-Format Dataset"
[21]: https://www.kaggle.com/datasets/hammadjavaid/vehicle-object-detection-dataset-5-classes?utm_source=chatgpt.com "Vehicle Object Detection Dataset (5 Classes)"
[22]: https://universe.roboflow.com/lsgi/oil-spill-yolov8-complete-dataset?utm_source=chatgpt.com "Oil Spill YOLOv8 Complete dataset Computer Vision Model"
[23]: https://universe.roboflow.com/yolov8-udllz/csiro-oil-spill?utm_source=chatgpt.com "CSIRO oil spill Object Detection Dataset by YoloV8"
[24]: https://www.kaggle.com/datasets/abhranta/narmada-river-plastic-pollution-detection?utm_source=chatgpt.com "River Plastic Pollution Detection"
[25]: https://www.kaggle.com/datasets/jangsienicajzkowy/afo-aerial-dataset-of-floating-objects?utm_source=chatgpt.com "AFO - Aerial dataset of floating objects"
[26]: https://www.kaggle.com/datasets/samuelayman/boat-dataset?utm_source=chatgpt.com "Boat dataset"
[27]: https://www.kaggle.com/datasets/louisaberdeen/masati-v2/data?utm_source=chatgpt.com "Boat detection in satellite imagery MASATI-V2"
[28]: https://universe.roboflow.com/plasticdetection-based-on-yolo-v8/water-hyacinth-czzwo-uw57a?utm_source=chatgpt.com "Water hyacinth Computer Vision Dataset"
[29]: https://universe.roboflow.com/hyacinth-b4pot/hyacinth-detection-model-rgek6?utm_source=chatgpt.com "Hyacinth Detection Model Computer Vision Model"
[30]: https://universe.roboflow.com/navsci/water-hyacinth-detection-omno0?utm_source=chatgpt.com "Water Hyacinth Detection Object Detection Model by Navsci"
[31]: https://universe.roboflow.com/testing-ulygk/solar-detect-r8icw/dataset/2 "solar detect Object Detection Model (v2, 2025-12-27 5:34pm) by testing"
[32]: https://universe.roboflow.com/tensrai/solar-panel-zitzr "Solar Panel Object Detection Dataset by TENSRAI"
[33]: https://universe.roboflow.com/research-yolov/solar-panel-defects-gcmm8 "Solar Panel Defects Object Detection Model by Research YOLOv"
[34]: https://universe.roboflow.com/object-detection-coa6q/solar-thermal-image-defects?utm_source=chatgpt.com "Solar thermal image defects Object Detection Dataset by ..."
[35]: https://universe.roboflow.com/thermal-images-of-solar-panels/solar-hotspot-gu8ap?utm_source=chatgpt.com "Solar Hotspot Object Detection Model by thermal images of ..."
[36]: https://universe.roboflow.com/graduation-project-gwg9f/solar-panels-shadow-detection?utm_source=chatgpt.com "solar panels shadow detection Computer Vision Model"
[37]: https://www.kaggle.com/datasets/pkdarabi/solarpanel?utm_source=chatgpt.com "Thermal Solar PV Anomaly Detection Dataset"
[38]: https://www.kaggle.com/datasets/hemanthsai7/solar-panel-dust-detection?utm_source=chatgpt.com "Solar Panel dust detection"



我的kaggle信息为：[REDACTED_KAGGLE_API_TOKEN],To use this token, set the KAGGLE_API_TOKEN environment variable: export KAGGLE_API_TOKEN=[REDACTED] After setting KAGGLE_API_TOKEN, you can use the client as follows: kaggle competitions list，我的用户名是[REDACTED_KAGGLE_USERNAME]。

4. 检查 Roboflow API Key 是否存在： - echo $ROBOFLOW_API_KEY 如果不存在的话使用我这个key:[REDACTED_ROBOFLOW_API_KEY]，我的roboflow用户名是[REDACTED_ROBOFLOW_USERNAME] [REDACTED_ROBOFLOW_EMAIL]，我还额外需要提供给他roboflow的数据链接是吗？kaggle的链接不用吗
