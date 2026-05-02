P0：冻结 Round2 作为 v0.2 版本

现在你已经有 Round2 成果，需要先固化，防止后面被覆盖。

建议创建：

/root/autodl-fs/xingmu_model/releases/v0.2_round2_20260428

让 Agent 做：

1. 复制 weights/
2. 复制 configs/
3. 复制 reports/develop_completion_summary.md
4. 复制 reports/final_model_inventory.md
5. 复制 reports/round2_training_summary.md
6. 复制 reports/round2_validation_summary.md
7. 复制 reports/round2_need_user_action.md
8. 为所有 best.pt、last.pt、best.onnx 生成 sha256
9. 生成 release README

你可以给 Agent：

请冻结当前 Round2 成果为 releases/v0.2_round2_20260428。
不要覆盖 v0.1 baseline。
复制 weights、configs、reports 中与 Round2 相关的所有报告。
对所有 .pt 和 .onnx 生成 SHA256SUMS.txt。
生成 release README，说明每个模型：
- 当前支持类别
- 不支持或弱支持类别
- mAP50 / mAP50-95
- 数据来源
- 是否适合 demo
- 是否适合生产


P2：做类别级验收，而不是只看总 mAP

你现在的总指标还不够说明问题。

例如：

M6 mAP50 = 0.557

但它内部可能是：

oil_spill 很好
aquatic_plant 可以
floating_debris 很弱
garbage_bag 基本不能用
construction_waste 基本不能用

所以下一步必须生成：

reports/v02_class_acceptance_report.md

内容包括：

模型	类别	是否可验收	原因
M2	thermal_person	可测	HIT-UAV/FLIR 已覆盖
M2	thermal_boat	不可验收	0 boxes
M5	traffic_marking	不可验收	只有 30 boxes
M6	garbage_bag	不可验收	只有 8 boxes
M7	shadow	弱验收	只有 110 boxes

给 Agent：

请基于 final_model_inventory.md、round2_validation_summary.md、round2_dataset_stats.md、configs 中的类别表，生成 reports/v02_class_acceptance_report.md。

要求：
1. 不只看模型总 mAP。
2. 每个模型每个类别都要给出：
   - 样本数量
   - box 数量
   - 是否可验收
   - 当前风险
   - 是否需要 Round3 补数据
3. 结论分成：
   - demo-ready
   - cold-start only
   - not-supported
4. 明确不要把缺失类别写成已支持。

可以，你现在的下一阶段应该改成 **Round3：缺失类别覆盖专项**。
你说得对：既然目前没有真实数据，可以先跳过 P1 真实场景测试；但是 **P2 类别级验收必须做**，否则你会出现“模型总 mAP 不错，但某些业务类别其实完全没数据”的问题。

下面给你一份可以直接交给本地 Agent 的规划和数据源清单。

---

# 1. Round3 的目标重新定义

Round3 不再追求整体 mAP，而是追求：

```text
文档中配置的所有业务类别都至少有可训练数据
```

执行目标：

```text
1. 先生成类别级验收表
2. 找出 0 box / 极少 box 类别
3. 按类别引入数据
4. 只对补齐数据的模型重训
5. 输出 v0.3 模型和类别覆盖报告
```

不要再只写：

```text
M5 mAP50 = 0.506
M6 mAP50 = 0.557
```

而要写：

```text
M5.vehicle = 0 boxes，不支持
M5.traffic_marking = 30 boxes，弱支持
M6.person = 0 boxes，不支持
M7.shadow = 110 boxes，弱支持
```

---

# 2. 数据引入优先级

根据你当前结果，Round3 优先级建议是：

| 优先级 | 模型    | 要补的类别                                                                   |
| --- | ----- | ----------------------------------------------------------------------- |
| P0  | M5    | `vehicle`, `traffic_marking`                                            |
| P0  | M6    | `person`, `floating_debris`, `garbage_bag`, `construction_waste`        |
| P1  | M2    | `thermal_boat`, `thermal_hotspot`                                       |
| P1  | M7    | `shadow`, true `panel_soiling`                                          |
| P2  | M1    | `engineering_vehicle`, `excavator`, `dump_truck`, `vendor_cart`, `boat` |
| P3  | M5/M6 | `road_debris`, `construction_waste`, `garbage_bag` 细分类补强                |

---

# 3. 命令模板

Kaggle 用：

```bash
kaggle datasets files <slug>
kaggle datasets download -d <slug> -p <target_raw_dir> --unzip
```

Kaggle CLI 官方文档说明它包含 datasets 的搜索、下载和管理能力；你让 Agent 必须先 `files` 检查文件结构，再下载。([GitHub][1])

Roboflow 用：

```bash
roboflow download -f yolov8 -l <target_raw_dir> <workspace>/<project>/<version>
```

Roboflow 官方文档说明，本地训练前要下载 dataset version，并可导出训练用图像和标注；Ultralytics 文档也说明 Roboflow 支持数据标注和 YOLO 格式导出。([docs.roboflow.com][2])

---

# 4. M5 道路 / 市政：补 vehicle、traffic_marking、road_debris

## 4.1 `vehicle`

优先级最高，因为 M5 当前 `vehicle=0`，而后续交通拥堵、违停、占道等规则层都会依赖车辆检测。

### 推荐数据源

| 优先级 | 平台       | slug / Roboflow path                                      | 用途                      | 是否可直接用于 detection                                        |
| --- | -------- | --------------------------------------------------------- | ----------------------- | -------------------------------------------------------- |
| A   | Kaggle   | `hammadjavaid/vehicle-object-detection-dataset-5-classes` | 补 car/truck/bus/vehicle | 是，页面说明是 37k vehicle images in YOLO format。([Kaggle][3])  |
| A-  | Kaggle   | `a7madmostafa/bdd100k-yolo`                               | 补道路视角车辆                 | 大概率可用，但 Agent 必须检查 YOLO labels                           |
| B   | Roboflow | `yolo-iuil0/traffic-4zbse`                                | 补道路交通车辆                 | Object Detection，适合 city traffic vehicle。([Roboflow][4]) |

下载命令：

```bash
kaggle datasets files hammadjavaid/vehicle-object-detection-dataset-5-classes
kaggle datasets download -d hammadjavaid/vehicle-object-detection-dataset-5-classes -p raw/kaggle/m5_vehicle_5cls --unzip

kaggle datasets files a7madmostafa/bdd100k-yolo
kaggle datasets download -d a7madmostafa/bdd100k-yolo -p raw/kaggle/m5_bdd100k_vehicle --unzip

roboflow download -f yolov8 -l raw/roboflow/m5_traffic_vehicle yolo-iuil0/traffic-4zbse/1
```

类别映射建议：

```text
car / bus / truck / van / motorcycle / vehicle → vehicle
```

---

## 4.2 `traffic_marking`

当前只有 30 boxes，不能验收。要补道路标线、斑马线、箭头、禁停线、车道线。

### 推荐数据源

| 优先级 | 平台       | slug / Roboflow path                                   | 用途                                                    | 是否可直接用于 detection                                                  |
| --- | -------- | ------------------------------------------------------ | ----------------------------------------------------- | ------------------------------------------------------------------ |
| A   | Roboflow | `road-mark/road-marking-cnzo6`                         | 补 Zebra Crossing、White Line、Bus Lane、No Parking、箭头类标线 | 是，Roboflow 页面显示 2,891 张 Object Detection 图像，12 类标线。([Roboflow][5]) |
| A   | Roboflow | `markdamages/road-marking-zvq3d`                       | 补 damaged/faded/normal line                           | 是，页面显示 3,360 张 Object Detection 图像，5 类标线损坏。([Roboflow][6])         |
| B   | Roboflow | `rmdd/road-marking-damage-detection`                   | 补 road marking damage                                 | 是，页面显示 road marking damage detection。([Roboflow][6])               |
| C   | Kaggle   | `valentynsichkar/traffic-signs-dataset-in-yolo-format` | 交通标志，不是标线；只能作为交通设施扩展，不建议映射到 marking                   | 是，页面说明是 YOLO bbox，但类别是 traffic signs。([Kaggle][7])                 |

下载命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m5_road_marking road-mark/road-marking-cnzo6/1
roboflow download -f yolov8 -l raw/roboflow/m5_road_marking_damage markdamages/road-marking-zvq3d/1
roboflow download -f yolov8 -l raw/roboflow/m5_rmdd rmdd/road-marking-damage-detection/1
```

类别映射建议：

```text
Zebra Crossing / White Line / Bus Lane / No Parking / Arrow / Faded_line / Damaged_line / Normal_line → traffic_marking
```

不要把 traffic sign 映射成 traffic_marking。

---

## 4.3 `road_debris`

当前有 530 boxes，虽然不是 0，但仍偏弱，建议继续补。

### 推荐数据源

| 优先级 | 平台       | slug / Roboflow path                               | 用途                     | 是否可直接用于 detection                                |
| --- | -------- | -------------------------------------------------- | ---------------------- | ------------------------------------------------ |
| A   | Roboflow | `fallen-object/detection-of-dribes-on-roads-gzats` | 道路异物 / debris / litter | 是，页面显示 204 张 Object Detection 图像。([Roboflow][8]) |
| A-  | Roboflow | `hind-althabi/road-debris-iya6s`                   | 道路 debris              | 是，页面说明用于 road debris detection。([Roboflow][9])   |
| B   | Roboflow | `ruis-workspace-ndeeo/road-litter`                 | 道路垃圾                   | 是，但只有 100 张，适合补充。([Roboflow][10])                |
| B   | Roboflow | `kabml-images/litter-street-images`                | 街道垃圾                   | 是，可补 road_debris，但场景偏城市街景。([Roboflow][11])       |

下载命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m5_road_debris fallen-object/detection-of-dribes-on-roads-gzats/1
roboflow download -f yolov8 -l raw/roboflow/m5_road_debris2 hind-althabi/road-debris-iya6s/1
roboflow download -f yolov8 -l raw/roboflow/m5_road_litter ruis-workspace-ndeeo/road-litter/1
```

类别映射：

```text
debris / litter / garbage / road_litter / object_on_road → road_debris
```

---

# 5. M6 水面 / 环保：补 person、floating_debris、garbage_bag、construction_waste

## 5.1 `person` in water / shore / boat scene

M6 当前 `person=0`，这是水域场景里很重要的缺口，因为非法垂钓、落水、涉水、岸边人员都依赖它。

### 推荐数据源

| 优先级 | 平台       | slug / Roboflow path                                       | 用途                             | 是否可直接用于 detection                                                               |
| --- | -------- | ---------------------------------------------------------- | ------------------------------ | ------------------------------------------------------------------------------- |
| A   | Kaggle   | `jangsienicajzkowy/afo-aerial-dataset-of-floating-objects` | 水面人员/漂浮物                       | 是，页面说明包含无人机航拍视频、40,000 个手工标注的水中人员和漂浮物。([Kaggle][12])                            |
| A   | Roboflow | `drowning-detection/person-detection-in-water`             | 水中人                            | 是，页面显示 4,474 张 Object Detection 图像，类别为 human。([Roboflow][13])                   |
| A-  | Roboflow | `maritime-cumkb/wsodd_maritime`                            | 水面人、船、垃圾、浮标等                   | 是，页面显示类别含 boat、ship、person、rubbish、buoy 等。([Roboflow][14])                      |
| A-  | Roboflow | `clearwater/buoys-and-boats`                               | 水面 person / boat / buoy / ship | 是，页面显示 2,935 张 Object Detection 图像，类别含 boat、ship、person、buoy 等。([Roboflow][15]) |

下载命令：

```bash
kaggle datasets files jangsienicajzkowy/afo-aerial-dataset-of-floating-objects
kaggle datasets download -d jangsienicajzkowy/afo-aerial-dataset-of-floating-objects -p raw/kaggle/m6_afo_floating_person --unzip

roboflow download -f yolov8 -l raw/roboflow/m6_person_water drowning-detection/person-detection-in-water/1
roboflow download -f yolov8 -l raw/roboflow/m6_wsodd maritime-cumkb/wsodd_maritime/1
roboflow download -f yolov8 -l raw/roboflow/m6_buoys_boats clearwater/buoys-and-boats/1
```

类别映射：

```text
human / person / swimmer / drowning_person → person
```

---

## 5.2 `floating_debris`

### 推荐数据源

| 优先级 | 平台       | slug / Roboflow path                                       | 用途                            | 是否可直接用于 detection                                                               |
| --- | -------- | ---------------------------------------------------------- | ----------------------------- | ------------------------------------------------------------------------------- |
| A   | Kaggle   | `jangsienicajzkowy/afo-aerial-dataset-of-floating-objects` | 水面漂浮物                         | 是，AFO 明确包含水中漂浮物标注。([Kaggle][12])                                                |
| A   | Roboflow | `maritime-cumkb/wsodd_maritime`                            | 水面 rubbish / floating objects | 是，类别含 rubbish、person、boat 等。([Roboflow][14])                                    |
| B   | Kaggle   | `nikitabreskanu/waste-detection-yolo`                      | drone imagery waste           | 是，页面说明是 YOLO 格式、bbox object detection，并强调 focus on drone imagery。([Kaggle][16]) |
| B   | Kaggle   | `spellsharp/garbage-data`                                  | 40+ 垃圾类                       | 是，页面说明是 YOLOv8 waste dataset，但需要检查是否能映射到水面。([Kaggle][17])                       |

下载命令：

```bash
kaggle datasets download -d nikitabreskanu/waste-detection-yolo -p raw/kaggle/m6_waste_drone --unzip
kaggle datasets download -d spellsharp/garbage-data -p raw/kaggle/m6_garbage_yolo --unzip
```

类别映射：

```text
debris / rubbish / trash / floating_object / garbage / waste → floating_debris 或 floating_trash
```

Agent 必须按类别表区分：无法明确是袋装垃圾或建筑垃圾时，不要强行映射成 `garbage_bag` / `construction_waste`。

---

## 5.3 `garbage_bag`

当前只有 8 boxes，非常弱。

### 推荐数据源

| 优先级 | 平台       | slug / Roboflow path                                      | 用途                    | 是否可直接用于 detection                                              |
| --- | -------- | --------------------------------------------------------- | --------------------- | -------------------------------------------------------------- |
| A   | Roboflow | `test-uvgnt/garbage-bag-lzonr-zlama`                      | garbage bag           | 是，页面显示 500 张 garbage-bags Object Detection 图像。([Roboflow][18]) |
| A-  | Roboflow | `garbage-bag/trashbag-finder`                             | trashbag              | 是，但只有 142 张，类别含 trashbag。([Roboflow][19])                      |
| B   | Kaggle   | `vencerlanz09/plastic-paper-garbage-bag-synthetic-images` | synthetic garbage bag | 可能是分类/合成图，Agent 必须检查 bbox，不能直接训练。([Kaggle][20])                |
| B   | Kaggle   | `viswaprakash1990/garbage-detection`                      | 6 类垃圾 YOLO            | 是，页面说明 dataset in YOLO format。([Kaggle][21])                   |

下载命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m6_garbage_bag test-uvgnt/garbage-bag-lzonr-zlama/1
roboflow download -f yolov8 -l raw/roboflow/m6_trashbag garbage-bag/trashbag-finder/1

kaggle datasets files viswaprakash1990/garbage-detection
kaggle datasets download -d viswaprakash1990/garbage-detection -p raw/kaggle/m6_garbage_detection --unzip
```

类别映射：

```text
garbage bag / trashbag / plastic bag / bag → garbage_bag
```

---

## 5.4 `construction_waste`

当前只有 2 boxes，几乎不可用。

### 推荐数据源

| 优先级 | 平台       | slug / Roboflow path                                            | 用途                          | 是否可直接用于 detection                                                                 |
| --- | -------- | --------------------------------------------------------------- | --------------------------- | --------------------------------------------------------------------------------- |
| A   | Roboflow | `josiahs-project/construction-waste-fx7td`                      | construction waste          | 是，页面显示 550 张 Object Detection 图像。([Roboflow][22])                                 |
| A-  | Roboflow | `royal-melbourne-institute-of-technology/construction-waste-id` | 建筑垃圾多类                      | 是，页面显示 14 类，包括 Brick、Concrete、Disposed Waste、Roll-Off Dumpster 等。([Roboflow][23]) |
| B   | Roboflow | `mtp-yes1o/construction-debris`                                 | brick / rebar               | 是，页面显示 Rebar、Brick 两类。([Roboflow][24])                                            |
| B   | Roboflow | `images-r8w7j/construction-and-demolition-waste`                | C&D waste                   | 是，页面显示 Construction and demolition waste detection。([Roboflow][25])               |
| C   | Roboflow | `garbageguard/construction-waste-detector`                      | construction waste detector | 是，但只有 49 张，类别名疑似不规范，慎用。([Roboflow][26])                                           |

下载命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m6_construction_waste josiahs-project/construction-waste-fx7td/1
roboflow download -f yolov8 -l raw/roboflow/m6_construction_waste_id royal-melbourne-institute-of-technology/construction-waste-id/1
roboflow download -f yolov8 -l raw/roboflow/m6_construction_debris mtp-yes1o/construction-debris/1
roboflow download -f yolov8 -l raw/roboflow/m6_cd_waste images-r8w7j/construction-and-demolition-waste/1
```

类别映射：

```text
brick / rebar / concrete / ceramic / wood / disposed waste / construction and demolition waste → construction_waste
```

---

# 6. M2 红外：补 thermal_boat、thermal_hotspot

## 6.1 `thermal_boat`

这是 M2 唯一 0 box 类别。

### 推荐数据源

| 优先级 | 平台       | slug / Roboflow path                                | 用途                           | 是否可直接用于 detection                                                             |
| --- | -------- | --------------------------------------------------- | ---------------------------- | ----------------------------------------------------------------------------- |
| A   | Roboflow | `marine-detector-yolo/thermal-objects-marine-etdae` | thermal boat/person/car/buoy | 是，页面显示 28,366 张 Object Detection 图像，类别含 Car、Boat、Person、Buoy。([Roboflow][27]) |
| A   | Roboflow | `k4s/maritime-detection-ir`                         | IR boat/person/buoy          | 是，页面显示 581 张，类别含 Boat、Person、Buoy。([Roboflow][28])                            |
| A-  | Roboflow | `ali-pxypy/thermal-ships-moctp`                     | thermal ship / vessel        | 是，类别含 Boat、Vessel、Warship、tanker 等。([Roboflow][29])                           |
| A-  | Roboflow | `ships-exh8d/thermal-ships-rl2lb`                   | thermal vessel               | 是，页面显示 692 张 Vessel 图像。([Roboflow][30])                                       |
| B   | Roboflow | `njust-oxpbo/infrared-boat`                         | infrared boat                | 是，页面显示 131 张，8 类 boat/ship。([Roboflow][31])                                   |
| B   | Roboflow | `thermal-u9s2n/ir-boat`                             | IR boat                      | 是，页面显示 131 张，类别 boat。([Roboflow][32])                                         |

下载命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m2_thermal_objects_marine marine-detector-yolo/thermal-objects-marine-etdae/1
roboflow download -f yolov8 -l raw/roboflow/m2_maritime_ir k4s/maritime-detection-ir/1
roboflow download -f yolov8 -l raw/roboflow/m2_thermal_ships ali-pxypy/thermal-ships-moctp/1
roboflow download -f yolov8 -l raw/roboflow/m2_thermal_ships2 ships-exh8d/thermal-ships-rl2lb/1
roboflow download -f yolov8 -l raw/roboflow/m2_ir_boat njust-oxpbo/infrared-boat/1
```

如果 `/1` 版本不存在，让 Agent 写入 `round3_need_user_action.md`，不要假装成功。

类别映射：

```text
boat / vessel / ship / fishing boat / warship / tanker / sailboat / canoe → thermal_boat
```

注意：只能使用红外/热成像图像；可见光船不能直接混进 M2。

---

## 6.2 `thermal_hotspot`

当前不是 0，但偏少。可以补光伏热斑/热异常，但要标记来源域是光伏热成像，不是通用红外热源。

### 推荐数据源

| 优先级 | 平台       | slug / Roboflow path                                 | 用途                       | 是否可直接用于 detection                                                  |
| --- | -------- | ---------------------------------------------------- | ------------------------ | ------------------------------------------------------------------ |
| A-  | Roboflow | `thermal-images-of-solar-panels/solar-hotspot-gu8ap` | PV hotspot               | 是，页面显示 2,113 张 Object Detection 图像，类别为 PV Hotspot。([Roboflow][33]) |
| B   | Roboflow | `lexs-space/solar-panel-thermal-hotspots`            | thermal hotspot          | 是，但只有 58 张，适合补充概念。([Roboflow][27])                                 |
| B   | Kaggle   | `pkdarabi/solarpanel`                                | thermal solar PV anomaly | 需要检查是否 bbox；不能直接假设可训练。([Kaggle][34])                               |

下载命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m2_pv_hotspot thermal-images-of-solar-panels/solar-hotspot-gu8ap/1
roboflow download -f yolov8 -l raw/roboflow/m2_small_hotspot lexs-space/solar-panel-thermal-hotspots/1

kaggle datasets files pkdarabi/solarpanel
kaggle datasets download -d pkdarabi/solarpanel -p raw/kaggle/m2_thermal_hotspot_check --unzip
```

---

# 7. M7 光伏：补 shadow、真实 panel_soiling

## 7.1 `shadow`

当前 shadow=110，偏少。

### 推荐数据源

| 优先级 | 平台              | slug / Roboflow path                                     | 用途                   | 是否可直接用于 detection                                                                   |
| --- | --------------- | -------------------------------------------------------- | -------------------- | ----------------------------------------------------------------------------------- |
| A   | Roboflow        | `research-yolov/solar-panel-defects-gcmm8`               | shadow / snow        | 是，页面显示 465 张 Object Detection 图像，类别 Snow 和 Shadow。([Roboflow][35])                  |
| B   | Roboflow        | `graduation-project-gwg9f/solar-panels-shadow-detection` | solar_panel + shadow | 不是 detect，是 Instance Segmentation；可 mask-to-bbox 后使用，不能直接混入 detect。([Roboflow][35]) |
| B   | Roboflow search | `class:shadow`                                           | 泛 shadow 数据          | 需要 Agent 检查是否是太阳能板语境；泛阴影不建议直接用于 M7。([Roboflow][36])                                 |

下载命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m7_shadow research-yolov/solar-panel-defects-gcmm8/1

# segmentation 数据，只有写了 mask-to-bbox 转换脚本后才允许使用
roboflow download -f yolov8 -l raw/roboflow/m7_shadow_seg graduation-project-gwg9f/solar-panels-shadow-detection/1
```

---

## 7.2 true `panel_soiling`

你现在用了 snow/covering 作为 soiling 的语义妥协。Round3 要尽量找真实 dust/soiling/bird-drop。

### 推荐数据源

| 优先级 | 平台       | slug / Roboflow path                                       | 用途                          | 是否可直接用于 detection                                                                                                      |
| --- | -------- | ---------------------------------------------------------- | --------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| A   | Roboflow | `solarpaneldustdetection/solar-panel-dust-detection-5qnt0` | clean/dust solar panel      | 是/Seg 模型页，页面显示 3,144 张，类别 clean-solar-panel、dust-solar-panel；Agent 必须检查导出是否为 detection 或 segmentation。([Roboflow][33]) |
| A-  | Roboflow | `ahmed-tamer/solar-panels-dust-detection`                  | clean vs dusty solar panels | 页面显示 3,169 张，适合补 soiling，但需检查标注格式。([Roboflow][37])                                                                     |
| B   | Roboflow | `amr-fph1m/solar-panel-dust-and-soiling`                   | Clean-or-Dusty-or-Soiled    | 页面显示 2,464 张，但更像分类数据，不能直接 YOLO detect。([Roboflow][38])                                                                 |
| C   | Kaggle   | `hemanthsai7/solar-panel-dust-detection`                   | dust classification         | 分类数据，不可直接 detect；只能用于分类分支或后续重标注。([Kaggle][34])                                                                         |

下载命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m7_dust solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1
roboflow download -f yolov8 -l raw/roboflow/m7_dust2 ahmed-tamer/solar-panels-dust-detection/1
roboflow download -f yolov8 -l raw/roboflow/m7_dust_soiling_classification_check amr-fph1m/solar-panel-dust-and-soiling/1

kaggle datasets files hemanthsai7/solar-panel-dust-detection
kaggle datasets download -d hemanthsai7/solar-panel-dust-detection -p raw/kaggle/m7_dust_classification_check --unzip
```

Agent 规则：

```text
classification-only → 不进 YOLO detect
instance segmentation → mask-to-bbox 后才能进 YOLO detect
detection bbox → 可映射到 panel_soiling
```

---

# 8. M1 通用无人机：补工程车、挖掘机、渣土车、摊贩车、船

如果你的目标是“文档所有类别覆盖”，M1 也必须补。你当前 M1 仍缺：

```text
vehicle, engineering_vehicle, excavator, dump_truck, vendor_cart
```

## 8.1 `engineering_vehicle` / `excavator` / `dump_truck`

### 推荐数据源

| 优先级 | 平台             | slug / Roboflow path                               | 用途                                      | 是否可直接用于 detection                                                                                                                                                           |
| --- | -------------- | -------------------------------------------------- | --------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A   | 官方/Ultralytics | xView                                              | 航拍/遥感车辆、工程车、挖掘机、dump truck、motorboat    | 是，xView 是 overhead imagery object detection 数据，类别覆盖非常广；Dataset Ninja 列出 dump truck、front loader/bulldozer、excavator、engineering vehicle、motorboat 等类别。([Dataset Ninja][39]) |
| A   | Roboflow       | `mohamed-sabek-6zmr6/excavators-cwlh0`             | excavator / truck / wheel loader        | 是，页面说明面向 construction equipment detection，三类为 excavators、trucks、wheel loaders。([Roboflow][40])                                                                              |
| A-  | Roboflow       | `roboflow-100/excavators-czvg9`                    | excavator                               | 是，RF100 中的 excavator 数据集。([Roboflow][41])                                                                                                                                   |
| A-  | Roboflow       | `semcons/construction-equipment-6r96y-twbv8`       | Dump Truck、Excavator、Front End Loader 等 | 是，页面列出 Construction Equipment Object Detection，含 Dump Truck、Excavator、Front End Loader 等。([Roboflow][42])                                                                   |
| B   | Kaggle         | `mohamad91hallak/earthmoving-equipment-tracking`   | excavator / truck                       | 页面说明提供 YOLOv8 excavator detection 和 truck detection pipeline；Agent 必须检查 labels。([Kaggle][43])                                                                               |
| B   | Kaggle         | `dataclusterlabs/jcb-image-dataset`                | excavator image                         | 可能只是图像分类/图像集，不能直接训练 detect，需检查。([Kaggle][44])                                                                                                                               |
| B   | Kaggle         | `cubeai/construction-vehicle-detection-for-yolov8` | construction vehicle                    | 候选数据，Agent 先 `kaggle datasets files` 检查。([Kaggle][45])                                                                                                                      |

下载命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m1_excavators mohamed-sabek-6zmr6/excavators-cwlh0/1
roboflow download -f yolov8 -l raw/roboflow/m1_rf100_excavators roboflow-100/excavators-czvg9/1
roboflow download -f yolov8 -l raw/roboflow/m1_construction_equipment semcons/construction-equipment-6r96y-twbv8/1

kaggle datasets files mohamad91hallak/earthmoving-equipment-tracking
kaggle datasets download -d mohamad91hallak/earthmoving-equipment-tracking -p raw/kaggle/m1_earthmoving --unzip

kaggle datasets files cubeai/construction-vehicle-detection-for-yolov8
kaggle datasets download -d cubeai/construction-vehicle-detection-for-yolov8 -p raw/kaggle/m1_construction_vehicle --unzip
```

类别映射：

```text
excavator / EXCAVATORS → excavator
dump truck / dump-truck / Dump Truck → dump_truck
wheel loader / bulldozer / front loader / dozer / crane / concrete mixer / construction vehicle → engineering_vehicle
truck / heavy-truck / medium-truck / light-truck → vehicle 或 engineering_vehicle，视项目定义
```

---

## 8.2 `vendor_cart`

这个类别开源数据比较少，只能先用 street vendor / food cart / kiosk 类数据做冷启动。

### 推荐数据源

| 优先级 | 平台       | slug / Roboflow path                     | 用途                                 | 是否可直接用于 detection                                                  |
| --- | -------- | ---------------------------------------- | ---------------------------------- | ------------------------------------------------------------------ |
| A   | Roboflow | `project-nkh5c/street-vendors-6xixf`     | street vendor / market stalls      | 是，页面显示 2,996 张 open source market-stalls images。([Roboflow][46])   |
| A-  | Roboflow | `public-2mrlb/street-vendors`            | street vendor                      | 是，页面显示 495 张 Object Detection 图像，类别 street-vendor。([Roboflow][47]) |
| B   | Roboflow | `geoai-projects/street-vendor-detection` | street vendor                      | 是，但只有 217 张，适合作为补充。([Roboflow][48])                                |
| B   | Roboflow | `1-2b31n/foodcart-qj59z`                 | food cart / kiosk / shop on wheels | 是，页面显示 food cart、kiosk、shop on wheels detection。([Roboflow][49])   |

下载命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m1_street_vendors project-nkh5c/street-vendors-6xixf/1
roboflow download -f yolov8 -l raw/roboflow/m1_street_vendors_public public-2mrlb/street-vendors/1
roboflow download -f yolov8 -l raw/roboflow/m1_vendor_geoai geoai-projects/street-vendor-detection/1
roboflow download -f yolov8 -l raw/roboflow/m1_foodcart 1-2b31n/foodcart-qj59z/1
```

类别映射：

```text
street-vendor / market-stall / foodcart / kiosk / shop-on-wheels → vendor_cart
```

注意：这只是冷启动，不等于“城管摊贩车”真实场景完全覆盖。

---

## 8.3 `boat`

M1 的 boat 不是 0，但偏弱。可补普通可见光 boat。

### 推荐数据源

| 优先级 | 平台       | slug / Roboflow path                                     | 用途                 | 是否可直接用于 detection                                                                     |
| --- | -------- | -------------------------------------------------------- | ------------------ | ------------------------------------------------------------------------------------- |
| A   | Kaggle   | `samuelayman/boat-dataset`                               | boat               | 是，页面说明 1000 JPEG + 1000 YOLO bbox txt。([Kaggle][50])                                  |
| A-  | Kaggle   | `aryanraj13/boats-at-different-angles-and-distancesyolo` | boat               | 是，页面说明为 YOLOv8 object detection 结构。([Kaggle][51])                                     |
| A-  | Kaggle   | `yamqwe/boats-boats-boats-object-detection`              | boat               | 是，页面说明 1000 images with PASCAL VOC bbox。([Kaggle][52])                                |
| B   | Kaggle   | `louisaberdeen/masati-v2`                                | satellite boat     | 是，4522 labelled ocean/coastline images with boat bbox；但偏卫星，不是无人机/可见光近景。([Kaggle][53]) |
| B   | Roboflow | `wsod/water-surface-object-detection`                    | water surface boat | 是，341 张 Object Detection boat 图像。([Roboflow][54])                                     |

下载命令：

```bash
kaggle datasets download -d samuelayman/boat-dataset -p raw/kaggle/m1_boat_yolo --unzip
kaggle datasets download -d aryanraj13/boats-at-different-angles-and-distancesyolo -p raw/kaggle/m1_boat_angles --unzip
kaggle datasets download -d yamqwe/boats-boats-boats-object-detection -p raw/kaggle/m1_boats_voc --unzip
kaggle datasets download -d louisaberdeen/masati-v2 -p raw/kaggle/m1_masati_boat --unzip

roboflow download -f yolov8 -l raw/roboflow/m1_wsod_boat wsod/water-surface-object-detection/1
```

---

# 9. Agent 的 Round3 执行规则

你可以直接把下面这段给 Agent。

```text
继续执行 /root/autodl-fs/xingmu_model 项目，进入 Round3 缺失类别覆盖专项。

本阶段跳过真实场景 field test，因为用户当前没有真实数据。但必须执行类别级验收，不允许只看总 mAP。

一、先做类别级验收
1. 读取 configs 中所有模型类别表。
2. 读取 final_model_inventory.md、round2_dataset_stats.md、round2_validation_summary.md。
3. 生成 reports/v03_class_coverage_before_round3.md。
4. 每个类别标记：
   - supported: boxes >= 500 且 val boxes > 0
   - weak_supported: 100 <= boxes < 500
   - very_weak: 1 <= boxes < 100
   - not_supported: boxes = 0
5. 不允许把 boxes=0 的类别写成已支持。

二、Round3 数据引入目标
优先补：
- M5: vehicle, traffic_marking, road_debris
- M6: person, floating_debris, garbage_bag, construction_waste
- M2: thermal_boat, thermal_hotspot
- M7: shadow, true panel_soiling
- M1: engineering_vehicle, excavator, dump_truck, vendor_cart, boat

三、下载前必须检查
Kaggle:
kaggle datasets files <slug>

Roboflow:
先尝试 roboflow download -f yolov8 -l <target> <workspace>/<project>/<version>
如果 version 不存在，尝试查看项目可用版本；如果仍不可用，写入 reports/round3_need_user_action.md，不要假装成功。

四、数据筛选规则
1. 只有 YOLO/VOC/COCO/OpenImages/VisDrone/DOTA/xView bbox 可以直接进 detect。
2. classification-only 不进 YOLO detect。
3. segmentation-only 需要 mask-to-bbox 转换后才能进 YOLO detect。
4. 每个新增类别至少需要 200 boxes 才能启动对应模型 Round3 训练。
5. 如果某类别只能找到 <200 boxes，也可以合并进数据集，但该类别标记为 weak_supported。
6. 每个样本必须写 source_dataset。
7. 类别映射必须写入 reports/round3_class_mapping.md。
8. 下载失败、版本不存在、license 不明确、标注格式不符，写入 reports/round3_rejected_datasets.md。

五、数据源候选

M5 vehicle:
- Kaggle: hammadjavaid/vehicle-object-detection-dataset-5-classes
- Kaggle: a7madmostafa/bdd100k-yolo
- Roboflow: yolo-iuil0/traffic-4zbse/1

M5 traffic_marking:
- Roboflow: road-mark/road-marking-cnzo6/1
- Roboflow: markdamages/road-marking-zvq3d/1
- Roboflow: rmdd/road-marking-damage-detection/1

M5 road_debris:
- Roboflow: fallen-object/detection-of-dribes-on-roads-gzats/1
- Roboflow: hind-althabi/road-debris-iya6s/1
- Roboflow: ruis-workspace-ndeeo/road-litter/1

M6 person/floating_debris:
- Kaggle: jangsienicajzkowy/afo-aerial-dataset-of-floating-objects
- Roboflow: drowning-detection/person-detection-in-water/1
- Roboflow: maritime-cumkb/wsodd_maritime/1
- Roboflow: clearwater/buoys-and-boats/1

M6 garbage_bag:
- Roboflow: test-uvgnt/garbage-bag-lzonr-zlama/1
- Roboflow: garbage-bag/trashbag-finder/1
- Kaggle: viswaprakash1990/garbage-detection

M6 construction_waste:
- Roboflow: josiahs-project/construction-waste-fx7td/1
- Roboflow: royal-melbourne-institute-of-technology/construction-waste-id/1
- Roboflow: mtp-yes1o/construction-debris/1
- Roboflow: images-r8w7j/construction-and-demolition-waste/1

M2 thermal_boat:
- Roboflow: marine-detector-yolo/thermal-objects-marine-etdae/1
- Roboflow: k4s/maritime-detection-ir/1
- Roboflow: ali-pxypy/thermal-ships-moctp/1
- Roboflow: ships-exh8d/thermal-ships-rl2lb/1
- Roboflow: njust-oxpbo/infrared-boat/1
- Roboflow: thermal-u9s2n/ir-boat/1

M2 thermal_hotspot:
- Roboflow: thermal-images-of-solar-panels/solar-hotspot-gu8ap/1
- Roboflow: lexs-space/solar-panel-thermal-hotspots/1
- Kaggle: pkdarabi/solarpanel

M7 shadow:
- Roboflow: research-yolov/solar-panel-defects-gcmm8/1
- Roboflow segmentation candidate: graduation-project-gwg9f/solar-panels-shadow-detection/1

M7 panel_soiling:
- Roboflow: solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1
- Roboflow: ahmed-tamer/solar-panels-dust-detection/1
- Roboflow classification/format-check only: amr-fph1m/solar-panel-dust-and-soiling/1
- Kaggle classification/format-check only: hemanthsai7/solar-panel-dust-detection

M1 engineering_vehicle/excavator/dump_truck:
- Roboflow: mohamed-sabek-6zmr6/excavators-cwlh0/1
- Roboflow: roboflow-100/excavators-czvg9/1
- Roboflow: semcons/construction-equipment-6r96y-twbv8/1
- Kaggle: mohamad91hallak/earthmoving-equipment-tracking
- Kaggle: cubeai/construction-vehicle-detection-for-yolov8
- Official/xView: use xView only if license/download is available and conversion script exists

M1 vendor_cart:
- Roboflow: project-nkh5c/street-vendors-6xixf/1
- Roboflow: public-2mrlb/street-vendors/1
- Roboflow: geoai-projects/street-vendor-detection/1
- Roboflow: 1-2b31n/foodcart-qj59z/1

M1 boat:
- Kaggle: samuelayman/boat-dataset
- Kaggle: aryanraj13/boats-at-different-angles-and-distancesyolo
- Kaggle: yamqwe/boats-boats-boats-object-detection
- Kaggle: louisaberdeen/masati-v2
- Roboflow: wsod/water-surface-object-detection/1

六、训练启动条件
1. 先下载、检查、转换、合并、统计。
2. 生成 reports/round3_dataset_stats.md。
3. 只有某模型至少补齐一个 not_supported 类别，并且该类别 boxes >= 200，才启动该模型 round3 训练。
4. 不要重训 M3/M4，除非发现类别缺失。
5. Round3 run name 使用 round3_<model>，不要覆盖 v0.2。
6. 训练完成后导出 PT 和 ONNX，生成 final_model_inventory_v03.md。
```

---

# 10. 我的建议：Round3 先训练哪些模型？

你想覆盖所有类别，可以全部补，但训练顺序不要全一起乱跑。建议：

```text
第一批：M5 + M6
```

原因：它们缺失类最多，而且这些类是业务事件规则的基础。

```text
第二批：M2 + M7
```

原因：M2 主要缺 thermal_boat，M7 主要缺 shadow/soiling，补完后模型边界会更完整。

```text
第三批：M1
```

原因：M1 的工程车辆、摊贩车、船类会比较杂，数据域差异大，建议等 M5/M6/M2/M7 先稳定。

一句话总结：
**Round3 的目标不是继续追 mAP，而是补齐类别覆盖；Agent 必须先做类别级验收，再按缺失类下载数据，只有新增类别达到最低 box 数量后才允许启动对应模型的 Round3 训练。**

[1]: https://github.com/Kaggle/kaggle-cli/blob/main/docs/README.md?utm_source=chatgpt.com "kaggle-cli/docs/README.md at main"
[2]: https://docs.roboflow.com/datasets/download-a-dataset?utm_source=chatgpt.com "Download a Dataset"
[3]: https://www.kaggle.com/datasets/hammadjavaid/vehicle-object-detection-dataset-5-classes?utm_source=chatgpt.com "Vehicle Object Detection Dataset (5 Classes)"
[4]: https://universe.roboflow.com/yolo-iuil0/traffic-4zbse?utm_source=chatgpt.com "Traffic Object Detection Dataset by YOLO"
[5]: https://universe.roboflow.com/road-mark/road-marking-cnzo6?utm_source=chatgpt.com "Road Marking Object Detection Model by Road Mark"
[6]: https://universe.roboflow.com/markdamages/road-marking-zvq3d?utm_source=chatgpt.com "Road-marking Object Detection Model by MarkDamages"
[7]: https://www.kaggle.com/datasets/valentynsichkar/traffic-signs-dataset-in-yolo-format/data?utm_source=chatgpt.com "Traffic Signs Dataset in YOLO format"
[8]: https://universe.roboflow.com/fallen-object/detection-of-dribes-on-roads-gzats?utm_source=chatgpt.com "Detection of Dribes On roads Computer Vision Model"
[9]: https://universe.roboflow.com/hind-althabi/road-debris-iya6s?utm_source=chatgpt.com "Road Debris Object Detection Model by Hind Althabi"
[10]: https://universe.roboflow.com/ruis-workspace-ndeeo/road-litter?utm_source=chatgpt.com "Road litter Object Detection Dataset by ruis Workspace"
[11]: https://universe.roboflow.com/kabml-images/litter-street-images?utm_source=chatgpt.com "Litter Street Images Object Detection Model by KABML ..."
[12]: https://www.kaggle.com/datasets/jangsienicajzkowy/afo-aerial-dataset-of-floating-objects/data?utm_source=chatgpt.com "AFO - Aerial dataset of floating objects"
[13]: https://universe.roboflow.com/drowning-detection/person-detection-in-water?utm_source=chatgpt.com "Person Detection in Water Computer Vision Model"
[14]: https://universe.roboflow.com/maritime-cumkb/wsodd_maritime?utm_source=chatgpt.com "WSODD_MARITIME Object Detection Dataset by Maritime"
[15]: https://universe.roboflow.com/clearwater/buoys-and-boats?utm_source=chatgpt.com "Buoys and Boats Object Detection Model by ClearWater"
[16]: https://www.kaggle.com/datasets/nikitabreskanu/waste-detection-yolo?utm_source=chatgpt.com "Waste-Detection-YOLO"
[17]: https://www.kaggle.com/datasets/spellsharp/garbage-data?utm_source=chatgpt.com "Waste Classification - YOLOv8 dataset"
[18]: https://universe.roboflow.com/test-uvgnt/garbage-bag-lzonr-zlama?utm_source=chatgpt.com "Garbage Bag Object Detection Dataset by test"
[19]: https://universe.roboflow.com/garbage-bag/trashbag-finder?utm_source=chatgpt.com "trashbag finder Object Detection Model by garbage bag"
[20]: https://www.kaggle.com/datasets/vencerlanz09/plastic-paper-garbage-bag-synthetic-images?utm_source=chatgpt.com "Plastic - Paper - Garbage Bag Synthetic Images"
[21]: https://www.kaggle.com/datasets/viswaprakash1990/garbage-detection?utm_source=chatgpt.com "Garbage Detection – 6 Waste Categories"
[22]: https://universe.roboflow.com/josiahs-project/construction-waste-fx7td?utm_source=chatgpt.com "construction waste Object Detection Dataset by josiahs project"
[23]: https://universe.roboflow.com/royal-melbourne-institute-of-technology/construction-waste-id?utm_source=chatgpt.com "Construction Waste ID Object Detection Model by Royal ..."
[24]: https://universe.roboflow.com/mtp-yes1o/construction-debris?utm_source=chatgpt.com "Construction Debris Object Detection Model by MTP"
[25]: https://universe.roboflow.com/images-r8w7j/construction-and-demolition-waste?utm_source=chatgpt.com "Construction and demolition waste Computer Vision Dataset"
[26]: https://universe.roboflow.com/garbageguard/construction-waste-detector?utm_source=chatgpt.com "construction-waste-detector Object Detection Dataset by ..."
[27]: https://universe.roboflow.com/marine-detector-yolo/thermal-objects-marine-etdae?utm_source=chatgpt.com "Thermal Objects Marine Computer Vision Model"
[28]: https://universe.roboflow.com/k4s/maritime-detection-ir?utm_source=chatgpt.com "Maritime detection IR Object Detection Dataset by K4S"
[29]: https://universe.roboflow.com/ali-pxypy/thermal-ships-moctp?utm_source=chatgpt.com "Thermal ships Object Detection Dataset by ali"
[30]: https://universe.roboflow.com/ships-exh8d/thermal-ships-rl2lb?utm_source=chatgpt.com "Thermal ships Object Detection Dataset by ships"
[31]: https://universe.roboflow.com/njust-oxpbo/infrared-boat?utm_source=chatgpt.com "infrared-boat Object Detection Dataset by NJUST"
[32]: https://universe.roboflow.com/thermal-u9s2n/ir-boat?utm_source=chatgpt.com "Ir boat Object Detection Dataset by thermal"
[33]: https://universe.roboflow.com/solarpaneldustdetection/solar-panel-dust-detection-5qnt0?utm_source=chatgpt.com "Solar Panel Dust Detection Computer Vision Model"
[34]: https://www.kaggle.com/datasets/hemanthsai7/solar-panel-dust-detection?utm_source=chatgpt.com "Solar Panel dust detection"
[35]: https://universe.roboflow.com/graduation-project-gwg9f/solar-panels-shadow-detection?utm_source=chatgpt.com "solar panels shadow detection Computer Vision Model"
[36]: https://universe.roboflow.com/search?q=class%3Ashadow&utm_source=chatgpt.com "Top Shadow Datasets and Models"
[37]: https://universe.roboflow.com/ahmed-tamer/solar-panels-dust-detection?utm_source=chatgpt.com "Solar Panels Dust Detection Computer Vision Model"
[38]: https://universe.roboflow.com/amr-fph1m/solar-panel-dust-and-soiling?utm_source=chatgpt.com "Solar Panel Dust and Soiling Classification Dataset by amr"
[39]: https://datasetninja.com/xview?utm_source=chatgpt.com "xView 2018 Dataset"
[40]: https://universe.roboflow.com/mohamed-sabek-6zmr6/excavators-cwlh0?utm_source=chatgpt.com "Excavators Object Detection Model by Mohamed Sabek"
[41]: https://universe.roboflow.com/roboflow-100/excavators-czvg9?utm_source=chatgpt.com "excavators Object Detection Model by Roboflow 100"
[42]: https://universe.roboflow.com/semcons/construction-equipment-6r96y-twbv8?utm_source=chatgpt.com "Construction Equipment Object Detection Dataset by ..."
[43]: https://www.kaggle.com/datasets/mohamad91hallak/earthmoving-equipment-tracking?utm_source=chatgpt.com "earthmoving equipment tracking"
[44]: https://www.kaggle.com/datasets/dataclusterlabs/jcb-image-dataset?utm_source=chatgpt.com "Excavator Image Dataset | Construction Vehicle"
[45]: https://www.kaggle.com/datasets/cubeai/construction-vehicle-detection-for-yolov8?utm_source=chatgpt.com "Construction vehicle detection for YOLOv8"
[46]: https://universe.roboflow.com/project-nkh5c/street-vendors-6xixf?utm_source=chatgpt.com "street vendors Object Detection Model by project-nkh5c"
[47]: https://universe.roboflow.com/public-2mrlb/street-vendors?utm_source=chatgpt.com "street vendors Object Detection Dataset by Public"
[48]: https://universe.roboflow.com/geoai-projects/street-vendor-detection?utm_source=chatgpt.com "Street vendor detection Computer Vision Model"
[49]: https://universe.roboflow.com/1-2b31n/foodcart-qj59z?utm_source=chatgpt.com "foodcart Object Detection Dataset by 1"
[50]: https://www.kaggle.com/datasets/samuelayman/boat-dataset?utm_source=chatgpt.com "Boat dataset"
[51]: https://www.kaggle.com/datasets/aryanraj13/boats-at-different-angles-and-distancesyolo?utm_source=chatgpt.com "Boats at different Angles and Distances(Yolo)"
[52]: https://www.kaggle.com/datasets/yamqwe/boats-boats-boats-object-detection?utm_source=chatgpt.com "Boats Boats Boats (Object Detection)"
[53]: https://www.kaggle.com/datasets/louisaberdeen/masati-v2?utm_source=chatgpt.com "Boat detection in satellite imagery MASATI-V2"
[54]: https://universe.roboflow.com/wsod/water-surface-object-detection?utm_source=chatgpt.com "Water Surface Object Detection Computer Vision Model"


我的kaggle信息为：[REDACTED_KAGGLE_API_TOKEN],To use this token, set the KAGGLE_API_TOKEN environment variable: export KAGGLE_API_TOKEN=[REDACTED] After setting KAGGLE_API_TOKEN, you can use the client as follows: kaggle competitions list，我的用户名是[REDACTED_KAGGLE_USERNAME]。

检查 Roboflow API Key 是否存在： - echo $ROBOFLOW_API_KEY 如果不存在的话使用我这个key:[REDACTED_ROBOFLOW_API_KEY]，我的roboflow用户名是[REDACTED_ROBOFLOW_USERNAME] [REDACTED_ROBOFLOW_EMAIL]，我还额外需要提供给他roboflow的数据链接是吗？kaggle的链接不用吗
