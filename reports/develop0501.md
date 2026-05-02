你现在的状态已经很好了：**Round3 已经把 M1、M2、M5、M6 的关键缺失类补起来并完成训练导出**。下一步不要再简单说“继续训练”，而要分成两条线：

```text
A 线：把 v0.3 固化成可交付版本
B 线：继续补剩余没覆盖/弱覆盖类别，做 Round3.1 或 Round4
```

从你给的结果看，当前最重要的问题只有 3 类：

```text
1. M7 没有进入 Round3 训练：shadow 仍不足，true panel_soiling 仍不足
2. M1 仍然显示 vehicle=0，需要先判断这是类别设计问题还是数据缺口
3. 还有一批 Kaggle/Roboflow 数据源被跳过、下载失败或映射失败，需要单独补救
```

`round3_need_user_action.md` 也说明，仍有不少源是因为 Kaggle 暂缓、Roboflow 版本不可用、不是检测数据、或类别映射失败而没有进入训练。

---

# 你下一步应该做什么

## 第一步：冻结 v0.3，作为当前最完整版本

现在 M1、M2、M5、M6 已经 Round3 训练完成，M3/M4 保留 formal，M7 保留 round2。你应该先把它固化成一个正式版本：

```bash
cd /root/autodl-fs/xingmu_model

mkdir -p releases/v0.3_round3_20260501

cp -r weights configs reports/final_model_inventory_v03.md \
  reports/develop_2_completion_summary.md \
  reports/round3_live_monitor.md \
  reports/round3_need_user_action.md \
  releases/v0.3_round3_20260501/

find releases/v0.3_round3_20260501/weights \
  \( -name "*.pt" -o -name "*.onnx" \) \
  -exec sha256sum {} \; \
  > releases/v0.3_round3_20260501/SHA256SUMS.txt
```

让 Agent 生成：

```text
releases/v0.3_round3_20260501/README.md
```

里面必须写清楚：

```text
M1：Round3，可见光无人机通用检测，但 vehicle 类仍需核查
M2：Round3，thermal_boat 已补齐
M3：formal，烟火检测
M4：formal，安全帽/head/person
M5：Round3，vehicle / traffic_marking / road_debris 已补齐
M6：Round3，person / floating_debris / garbage_bag / construction_waste 已补齐
M7：仍是 Round2，shadow 和 true soiling 不足，未进入 Round3
```

---

## 第二步：立刻做“类别级覆盖表”，这是下一轮训练的依据

你现在不能只看模型级 mAP。比如：

```text
M1 mAP50 = 0.773
```

但它仍然显示：

```text
vehicle = 0
```

这说明它不是“所有类都覆盖完整”。所以你下一步必须让 Agent 生成：

```text
reports/v03_class_coverage_final.md
```

规则：

```text
supported: boxes >= 500 且 val boxes > 0
weak_supported: 200 <= boxes < 500
very_weak: 1 <= boxes < 200
not_supported: boxes = 0
```

给 Agent 这段：

```text
请基于 final_model_inventory_v03.md、v03_class_coverage_after_round3.md、configs 下所有 data.yaml/classes.txt、各模型 labels 统计结果，生成 reports/v03_class_coverage_final.md。

要求：
1. 每个模型每个类别都要列出 train boxes、val boxes、总 boxes。
2. 标记 supported / weak_supported / very_weak / not_supported。
3. 不允许只看模型 mAP。
4. 不允许把 boxes=0 的类别写成已支持。
5. 特别核查：
   - M1 vehicle=0
   - M7 shadow
   - M7 panel_soiling
6. 输出每个模型当前是否可以进入 demo、是否还需要 Round4。
```

---

# 第三步：重点处理 M1 的 `vehicle=0`

这是现在最值得先查的问题。

M1 里同时有：

```text
vehicle
engineering_vehicle
excavator
dump_truck
vendor_cart
boat
```

但你的 Round3 已经给 M5 加了 vehicle，M1 却仍然显示 `vehicle=0`。这可能有两种情况：

## 情况 A：`vehicle` 是重复类别，应该被删除或合并

如果 M1 已经有：

```text
car / truck / bus / engineering_vehicle / dump_truck
```

那 `vehicle` 作为一个泛类就会和子类冲突。YOLO 不适合在同一个模型里同时训练：

```text
vehicle 泛类
car/truck/bus 子类
```

这样会造成类别重叠，模型不知道一辆车到底应该标成 vehicle 还是 car/truck/bus。

如果是这种情况，下一步不是补数据，而是改类别体系：

```text
方案 1：删除 M1 vehicle，只保留具体类别
方案 2：把 car/truck/bus/motorcycle 全部统一映射为 vehicle
方案 3：保留 M1 做通用 vehicle，人车船粗粒度；M5 做道路细粒度
```

我建议你选：

```text
M1：无人机通用粗粒度 person / vehicle / boat / engineering_vehicle / vendor_cart
M5：道路市政细粒度 pothole / manhole / traffic_marking / road_debris / waterlogging / vehicle
```

但不要在同一个 M1 里既有泛 vehicle，又有很多车辆子类。

给 Agent：

```text
请核查 M1 的类别设计。重点检查 configs/m1_uav_rgb_general.yaml、classes.txt、class mapping 脚本和数据统计。

判断 vehicle=0 是因为：
A. 数据源没有 vehicle 标签；
B. source class 被映射到 car/truck/bus 而没有映射到 vehicle；
C. vehicle 是重复泛类，不应该存在；
D. 转换脚本漏映射。

输出 reports/m1_vehicle_taxonomy_diagnosis.md。

如果 vehicle 与 car/truck/bus/engineering_vehicle/dump_truck 存在层级冲突，请给出两套修正方案：
1. 粗粒度 M1：把 car/truck/bus/van 等统一映射为 vehicle；
2. 细粒度 M1：删除 vehicle，保留具体车辆类别。
不要立即重训，先生成诊断和推荐方案。
```

---

# 第四步：针对 M7 做 Round3.1

M7 是当前唯一没有进入 Round3 的模型。原因很明确：

```text
shadow 不足
true panel_soiling 不足
```

而 `round3_need_user_action.md` 里也写了，M7 dust/soiling 相关 Roboflow 源要么没有映射到目标类，要么下载/探测失败。

你下一步应该专门做：

```text
Round3.1_M7_solar_shadow_soiling
```

目标：

```text
shadow boxes >= 300
true panel_soiling boxes >= 300
```

不要再把 snow 强行当 soiling。可以保留为 `covering` 或 `panel_occlusion`，但如果文档里是 `panel_soiling`，最好找真实 dust / dirt / bird-drop / stain / soiling bbox。

给 Agent：

```text
进入 M7 Round3.1 数据专项，不要训练其它模型。

目标：
1. shadow boxes >= 300
2. true panel_soiling boxes >= 300
3. 不能用 classification-only 数据进入 YOLO detect
4. segmentation 数据只有完成 mask-to-bbox 后才能进入 detect

任务：
1. 重新检查已经失败的 M7 数据源：
   - solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1
   - ahmed-tamer/solar-panels-dust-detection/1
   - ahmed-tamer/solar-panels-dust-detection/2
   - research-yolov/solar-panel-defects-gcmm8/1
   - graduation-project-gwg9f/solar-panels-shadow-detection/1
2. 对每个数据源输出 source classes。
3. 如果 source class 是 dust / dusty / soiled / dirt / bird_drop / stain / dirty-panel，映射到 panel_soiling。
4. 如果 source class 是 shadow / panel_shadow，映射到 shadow。
5. 如果是 segmentation，写 mask-to-bbox 转换脚本。
6. 生成 reports/m7_round31_data_report.md。
7. 只有 shadow 和 panel_soiling 都 >= 200 boxes，才启动 round31_m7_solar 训练。
```

---

# 第五步：补救被跳过的数据源，但不要全部重新跑

这次 Round3 中有很多数据源被跳过。下一步不要把所有 rejected 数据源都重新跑一遍，而是只处理对当前缺口有价值的。

## 优先补救清单

### M7 最优先

```text
m7_dust
m7_dust2
m7_shadow
```

原因：M7 没进 Round3。

### M1 次优先

```text
m1_vehicle taxonomy
m1_earthmoving
m1_construction_vehicle
m1_boat_yolo
m1_boat_angles
m1_boats_voc
```

原因：M1 的 vehicle=0 需要先确认；如果确认是数据缺口，再补。

### M5/M6 暂时不用急

M5/M6 已经训练成功，mAP 提升明显：

```text
M5: 0.671 / 0.421
M6: 0.755 / 0.498
```

除非你想进一步提指标，否则现在不用优先处理它们的 rejected 数据源。

---

# 第六步：准备 v0.3 的部署前材料

既然现在已经有：

```text
best.pt
last.pt
best.onnx
data.yaml
args.yaml
classes.txt
```

下一步可以让 Agent 生成部署材料：

```text
deploy/
  model_registry.yaml
  infer_config/
  README.md
  class_map.json
  threshold_config.yaml
```

给 Agent：

```text
请为 v0.3 生成部署前配置，不启动服务，不改业务系统。

输出目录：
deploy/v0.3_round3/

内容：
1. model_registry.yaml
   - model_id
   - model_group
   - version
   - artifact_path_pt
   - artifact_path_onnx
   - data_yaml
   - classes_txt
   - imgsz
   - recommended_conf
   - recommended_iou
   - status: production_candidate / demo_only / cold_start / not_supported

2. threshold_config.yaml
   - 每个模型默认 conf
   - 如果已有类别级 AP，则给每类建议 conf
   - 对弱类别设置 higher_review_priority

3. class_map.json
   - 业务类别名
   - 模型类别名
   - 模型组
   - 是否 supported

4. README.md
   - 当前 v0.3 哪些模型可演示
   - 哪些类别仍不建议宣称支持
   - TensorRT 暂未导出原因
```

---

# 第七步：是否需要继续训练？

我的建议是：

## 现在不要立刻重训 M5/M6/M2/M1

因为它们刚完成 Round3，且指标明显提升。

继续训练的收益不一定大，反而可能因为混入更多低质量开源数据导致退化。

## 现在只建议做两个专项

```text
专项 1：M7 Round3.1，补 shadow + true soiling
专项 2：M1 vehicle taxonomy 诊断
```

只有诊断完成后，才决定是否训练：

```text
如果 M1 vehicle 是重复类 → 改类别表，不重训或重建 M1 taxonomy
如果 M1 vehicle 是漏映射 → 修映射后重训 M1 round3.1
如果 M7 数据补够 → 训练 round31_m7_solar
```

---

# 给 Agent 的下一条完整 Prompt

你可以直接复制：

```text
继续执行 /root/autodl-fs/xingmu_model 项目。

当前 Round3 已完成：
- M1/M2/M5/M6 已完成 100 epochs 训练和 PT/ONNX 导出
- M3/M4 保留 formal
- M7 未训练，仍保留 round2，因为 shadow 和 true panel_soiling 数据不足
- final_model_inventory_v03.md 和 develop_2_completion_summary.md 已生成

下一步不要盲目继续全量训练。请执行以下任务。

任务一：冻结 v0.3
1. 创建 releases/v0.3_round3_20260501。
2. 复制 weights、configs、reports/final_model_inventory_v03.md、reports/develop_2_completion_summary.md、reports/round3_live_monitor.md、reports/round3_need_user_action.md。
3. 对所有 .pt 和 .onnx 生成 SHA256SUMS.txt。
4. 生成 release README，说明每个模型的版本、状态、支持类别、弱支持类别、不支持类别、mAP50/mAP50-95、导出文件路径。

任务二：生成最终类别级覆盖表
1. 读取 configs、classes.txt、final_model_inventory_v03.md、v03_class_coverage_after_round3.md。
2. 生成 reports/v03_class_coverage_final.md。
3. 每个类别标记 supported / weak_supported / very_weak / not_supported。
4. 不允许只看模型 mAP。
5. 特别核查 M1 vehicle、M7 shadow、M7 panel_soiling。

任务三：M1 vehicle 类别体系诊断
1. 检查 M1 的类别表、映射脚本和数据统计。
2. 判断 vehicle=0 是数据缺口、映射漏掉，还是和 car/truck/bus/engineering_vehicle/dump_truck 等类别发生层级冲突。
3. 输出 reports/m1_vehicle_taxonomy_diagnosis.md。
4. 不要立即训练，先给出推荐方案。

任务四：M7 Round3.1 数据专项
1. 重新检查 M7 的 shadow 和 panel_soiling 数据源。
2. 重新处理：
   - research-yolov/solar-panel-defects-gcmm8/1
   - graduation-project-gwg9f/solar-panels-shadow-detection/1
   - solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1
   - ahmed-tamer/solar-panels-dust-detection/1
   - ahmed-tamer/solar-panels-dust-detection/2
3. 输出每个源的 source class names。
4. dust / dusty / dirty / soiled / bird_drop / stain 映射到 panel_soiling。
5. shadow / panel_shadow 映射到 shadow。
6. segmentation 数据必须 mask-to-bbox 后才能进入 detect。
7. 生成 reports/m7_round31_data_report.md。
8. 只有 shadow 和 panel_soiling 都 >= 200 boxes，才启动 round31_m7_solar 训练。

任务五：生成部署前配置
1. 创建 deploy/v0.3_round3。
2. 生成 model_registry.yaml、threshold_config.yaml、class_map.json、README.md。
3. 标记每个模型和类别的 status：
   - production_candidate
   - demo_only
   - cold_start
   - not_supported
4. TensorRT 暂不处理，保持 PT/ONNX 部署。
```

---

一句话总结：

**你现在已经完成了“公开数据冷启动训练闭环”。下一步不要再全量乱训，而是先冻结 v0.3，再做类别级覆盖表；然后只处理两个关键缺口：M7 的 shadow/true soiling，以及 M1 的 vehicle 类别体系问题。**


根据你上传的 `Round3 Need User Action`，现在真正还值得补的数据不是全模型重跑，而是这几类：**M7 的 shadow / true panel_soiling，M1 的 vehicle 类别体系与可见光车辆补充，M1 的工程车/摊贩/船的备用来源，M2 thermal_boat/thermal_hotspot 的备用来源，以及 M5/M6 里之前下载失败或映射失败的数据源补救**。报告里也明确列出：部分 Kaggle 源被 deferred，部分 Roboflow 源下载失败、不是检测集或类别映射失败。

Roboflow 命令行下载格式用：

```bash
roboflow download -f yolov8 -l <target_dir> <workspace>/<project>/<version>
```

Roboflow 官方说明，只有项目已经生成 dataset version 时，才能通过命令行下载图像和标注。([Roboflow 文档][1])
Kaggle 继续用：

```bash
kaggle datasets files <slug>
kaggle datasets download -d <slug> -p <target_dir> --unzip
```

Kaggle CLI 支持 dataset 的列出、下载等操作。([GitHub][2])

---

# 一、最高优先级：M7 solar 继续补 shadow / true panel_soiling

M7 是这次 Round3 里唯一没有训练的模型，原因是 `shadow` 不足、true `panel_soiling` 不足。下一步最应该专项处理 M7。

## 1.1 true `panel_soiling` / dust / bird-drop 数据

优先找 **Object Detection**，其次找 **Instance Segmentation 可转 bbox**。不要直接用 classification-only。

| 优先级 | 数据源                                                                 | 类型                    | 可补类别             | Agent 动作                                                                                              |
| --- | ------------------------------------------------------------------- | --------------------- | ---------------- | ----------------------------------------------------------------------------------------------------- |
| A   | Roboflow `well done/solar panel dust detection`                     | Object Detection      | `panel_soiling`  | 搜索页显示 791 images，类别含 `Clean`、`Dirty`、`solar-panel`，建议下载并把 `Dirty` 映射到 `panel_soiling`。([Roboflow][3]) |
| A   | Roboflow `Detection Dust on solar Panel/dust object detection v1`   | Object Detection      | `panel_soiling`  | 搜索页显示 572 images，类别含 `clean`、`dust`，建议把 `dust` 映射到 `panel_soiling`。([Roboflow][4])                    |
| A-  | Roboflow `DronesSolares/PolvoSolar`                                 | Object Detection      | `panel_soiling`  | 搜索页显示 800 images，类别含 `Clean`、`Dust`，适合补 dust 类。([Roboflow][4])                                        |
| A-  | Roboflow `Marufhitesh/Dust_Detection`                               | Object Detection      | `panel_soiling`  | 搜索页显示 2.22k images，项目名为 solar panel dirt detection，适合让 Agent 探测 source class。([Roboflow][4])          |
| B   | Roboflow `SolarPanelDustDetection/solar-panel-dust-detection-5qnt0` | Instance Segmentation | `panel_soiling`  | 3,144 images，类为 `clean-solar-panel`、`dust-solar-panel`，需要 mask-to-bbox 后再进 detect。([Roboflow][5])     |
| B   | Roboflow `elma7e/solar-panel-dust-detection-5qnt0-csxoa`            | 需检查                   | `panel_soiling`  | 同类镜像源，Agent 先下载探测，不能直接假设是 bbox。([Roboflow][6])                                                        |
| C   | Kaggle `hemanthsai7/solar-panel-dust-detection`                     | Classification 倾向     | 不直接进 YOLO detect | 只作为重标注候选，不要直接训练检测模型。                                                                                  |

给 Agent 的 M7 soiling 探测命令：

```bash
# 这些 workspace/project/version 可能需要 Agent 先通过 Roboflow 页面或 SDK 查版本；
# 如果 /1 不存在，就记录到 need_user_action，不要假装成功。

roboflow download -f yolov8 -l raw/roboflow/m7_soiling_welldone well-done/solar-panel-dust-detection/1
roboflow download -f yolov8 -l raw/roboflow/m7_dust_detection detection-dust-on-solar-panel/dust-object-detection-v1/1
roboflow download -f yolov8 -l raw/roboflow/m7_polvosolar dronesolares/polvosolar/1
roboflow download -f yolov8 -l raw/roboflow/m7_dust_marufhitesh marufhitesh/dust_detection/1

# segmentation 候选，必须 mask-to-bbox
roboflow download -f yolov8 -l raw/roboflow/m7_dust_seg solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1
```

如果 workspace 名不对，让 Agent 不要卡死，而是用 Roboflow 搜索页结果人工记录候选：

```text
reports/m7_round31_need_user_action.md
```

---

## 1.2 `shadow` 数据

| 优先级 | 数据源                                                               | 类型                    | 可补类别                                      | Agent 动作                                                                                                 |
| --- | ----------------------------------------------------------------- | --------------------- | ----------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| A   | Roboflow `research-yolov/solar-panel-defects-gcmm8`               | Object Detection      | `shadow`                                  | 该源你之前已尝试过，仍建议保留；类别含 Snow/Shadow。                                                                         |
| A-  | Roboflow `Ks Workspace/solar-panel-defect-detection`              | Object Detection      | `shadow`, `panel_soiling`, `panel_damage` | 搜索页显示类别含 `broken`、`crack`、`dust`、`hotspot`、`normal_panel`、`shadow`，可补 M7 多类。([Roboflow][3])              |
| B   | Roboflow `udes/aaaaaa`                                            | Instance Segmentation | `shadow`, `panel_soiling`                 | 搜索页显示 400 images，类别含 `Browning`、`Crack`、`Dust`、`Shadow`；如果是 segmentation，必须 mask-to-bbox。([Roboflow][4]) |
| B   | Roboflow `graduation-project-gwg9f/solar-panels-shadow-detection` | Instance Segmentation | `shadow`                                  | 只允许 mask-to-bbox 后使用，不要直接 YOLO detect。                                                                   |

命令模板：

```bash
roboflow download -f yolov8 -l raw/roboflow/m7_shadow research-yolov/solar-panel-defects-gcmm8/1

# 需要先查真实 workspace/project/version
roboflow download -f yolov8 -l raw/roboflow/m7_shadow_ks ks-workspace/solar-panel-defect-detection/1

# segmentation 候选
roboflow download -f yolov8 -l raw/roboflow/m7_shadow_seg graduation-project-gwg9f/solar-panels-shadow-detection/1
```

M7 Round3.1 启动条件建议：

```text
shadow >= 300 boxes
true panel_soiling >= 300 boxes
且二者都有 val boxes
```

---

# 二、M1：先处理 `vehicle=0`，再决定补数据还是改类别体系

M1 当前已经补了工程车、挖掘机、渣土车、摊贩、船，但 inventory 里仍显示 `vehicle=0`。这里可能不是“缺数据”，而是**泛类 vehicle 与 car/truck/bus/dump_truck/engineering_vehicle 的层级冲突**。

## 2.1 如果决定保留 M1 的 `vehicle` 泛类

可以补这些：

| 优先级 | 数据源                                                              | 类型               | 可补类别      | Agent 动作                                                                                        |
| --- | ---------------------------------------------------------------- | ---------------- | --------- | ----------------------------------------------------------------------------------------------- |
| A   | Kaggle `hammadjavaid/vehicle-object-detection-dataset-5-classes` | YOLO detection   | `vehicle` | 页面说明是 37k vehicle images in YOLO format，适合统一映射 car/bus/truck/motorcycle → vehicle。([Kaggle][7]) |
| A   | Roboflow `yolo-iuil0/traffic-4zbse/9`                            | Object Detection | `vehicle` | v9 页面显示 1,526 cars-buses-trucks images，适合补车辆泛类。([Roboflow][8])                                  |
| A-  | Kaggle `alkanerturan/vehicledetection`                           | YOLOv8 detection | `vehicle` | 页面说明数据是 YOLOv8 格式，有 train/validation/test labels。([Kaggle][9])                                  |
| A-  | Kaggle `nadinpethiyagoda/vehicle-dataset-for-yolo`               | YOLO detection   | `vehicle` | 页面说明 3000 images，每类 500。([Kaggle][10])                                                          |
| B   | Roboflow `vehicle-yolov5/vehicle-lhvta`                          | Object Detection | `vehicle` | 单类 vehicle，适合小规模补充。([Roboflow][11])                                                             |

下载命令：

```bash
kaggle datasets files hammadjavaid/vehicle-object-detection-dataset-5-classes
kaggle datasets download -d hammadjavaid/vehicle-object-detection-dataset-5-classes -p raw/kaggle/m1_vehicle_5cls --unzip

kaggle datasets files alkanerturan/vehicledetection
kaggle datasets download -d alkanerturan/vehicledetection -p raw/kaggle/m1_vehicle_yolov8 --unzip

kaggle datasets files nadinpethiyagoda/vehicle-dataset-for-yolo
kaggle datasets download -d nadinpethiyagoda/vehicle-dataset-for-yolo -p raw/kaggle/m1_vehicle_yolo --unzip

roboflow download -f yolov8 -l raw/roboflow/m1_traffic_vehicle yolo-iuil0/traffic-4zbse/9
roboflow download -f yolov8 -l raw/roboflow/m1_vehicle_single vehicle-yolov5/vehicle-lhvta/1
```

映射建议：

```text
car / bus / truck / van / motorcycle / ambulance / vehicle → vehicle
```

但是注意：如果 M1 里已经有 `dump_truck`、`engineering_vehicle`，不要把这些再同时映射到 `vehicle`，否则泛类和子类会冲突。

---

## 2.2 如果决定删除 M1 的 `vehicle` 泛类

那下一步不是补数据，而是让 Agent 改类别体系：

```text
M1 保留：person, car, truck, bus, boat, engineering_vehicle, excavator, dump_truck, vendor_cart ...
删除或停用：vehicle
```

我建议先让 Agent 输出：

```text
reports/m1_vehicle_taxonomy_diagnosis.md
```

再决定是否训练 M1 round3.1。

---

# 三、M1 工程车 / 挖掘机 / 渣土车备用数据

虽然 Round3 已经补了这些类，但如果你想进一步增强无人机/航拍视角，可以补下面这些。

| 优先级 | 数据源                                                                                                          | 类型                 | 可补类别                                                     | 说明                                                                                                                                                         |
| --- | ------------------------------------------------------------------------------------------------------------ | ------------------ | -------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A   | xView 官方 / Ultralytics xView                                                                                 | Overhead detection | `engineering_vehicle`, `excavator`, `dump_truck`, `boat` | xView 是 overhead imagery object detection 数据集，官方说明有复杂场景和 bbox；Dataset Ninja 列出 dump truck、excavator、engineering vehicle、motorboat 等类。([xView Dataset][12]) |
| A   | Roboflow `research-s0une/apoce-aerial-photographs-for-object-detection-of-construction-equipment`            | Object Detection   | `excavator`, `dump_truck`, `engineering_vehicle`         | APOCE 是航拍施工设备检测，931 images，类含 excavator、bulldozer、concrete-mixer、dump-truck、roller、tower-crane 等。([Roboflow][13])                                          |
| A-  | Roboflow `rf100-vl/apoce-aerial-photographs-for-object-detection-of-construction-equipment-6raie-ur6qc-absn` | Object Detection   | 同上                                                       | 同类源，介绍中明确是 aerial photographs，含 bulldozer、dump-truck、excavator。([Roboflow][14])                                                                            |
| A-  | Roboflow `aliewanazira/contruction-heavy-equipment`                                                          | Object Detection   | `excavator`, `dump_truck`, `engineering_vehicle`         | 类别含 Truck、Excavator、Bulldozer、Dump truck 等。([Roboflow][15])                                                                                                |
| B   | Kaggle `mohamad91hallak/earthmoving-equipment-tracking`                                                      | YOLOv8 pipeline    | `excavator`, `engineering_vehicle`                       | 页面说明包含 excavator detection / truck detection pipeline。([Kaggle][16])                                                                                       |
| B   | Kaggle `cubeai/construction-vehicle-detection-for-yolov8`                                                    | 需 Agent 检查         | `engineering_vehicle`, `dump_truck`                      | Kaggle 页面存在，但 Agent 必须先 `kaggle datasets files` 检查标签结构。([Kaggle][17])                                                                                      |

下载命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m1_apoce research-s0une/apoce-aerial-photographs-for-object-detection-of-construction-equipment/1
roboflow download -f yolov8 -l raw/roboflow/m1_apoce_rf100 rf100-vl/apoce-aerial-photographs-for-object-detection-of-construction-equipment-6raie-ur6qc-absn/1
roboflow download -f yolov8 -l raw/roboflow/m1_heavy_equipment aliewanazira/contruction-heavy-equipment/1

kaggle datasets files mohamad91hallak/earthmoving-equipment-tracking
kaggle datasets download -d mohamad91hallak/earthmoving-equipment-tracking -p raw/kaggle/m1_earthmoving --unzip

kaggle datasets files cubeai/construction-vehicle-detection-for-yolov8
kaggle datasets download -d cubeai/construction-vehicle-detection-for-yolov8 -p raw/kaggle/m1_construction_vehicle_yolov8 --unzip
```

---

# 四、M1 vendor_cart / 摊贩车补充数据

Round3 已经补了 `vendor_cart`，但这个类别语义比较脆弱，建议继续补强。尤其要区分：

```text
street vendor / market stall / kiosk / food cart / shop on wheels
```

| 优先级 | 数据源                                               | 类型               | 可补类别          | 说明                                                                   |
| --- | ------------------------------------------------- | ---------------- | ------------- | -------------------------------------------------------------------- |
| A   | Roboflow `project-nkh5c/street-vendors-6xixf`     | Object Detection | `vendor_cart` | 2,996 market-stalls images，适合作为摊贩/摊位冷启动。([Roboflow][18])             |
| A   | Roboflow `1-2b31n/foodcart-qj59z`                 | Object Detection | `vendor_cart` | 类别含 Food cart、Kiosk、Shop on wheels。([Roboflow][19])                  |
| A-  | Roboflow `project-nkh5c/kiosk-c7val`              | Object Detection | `vendor_cart` | 类别含 FoodCart、Shop on wheels。([Roboflow][20])                         |
| B   | Roboflow `public-2mrlb/street-vendors`            | Object Detection | `vendor_cart` | 495 street-vendor images。([Roboflow][21])                            |
| B   | Roboflow `geoai-projects/street-vendor-detection` | Object Detection | `vendor_cart` | 217 Street-vendors images，之前映射失败，需重新确认 source class。([Roboflow][22]) |

命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m1_street_vendors_big project-nkh5c/street-vendors-6xixf/1
roboflow download -f yolov8 -l raw/roboflow/m1_foodcart 1-2b31n/foodcart-qj59z/1
roboflow download -f yolov8 -l raw/roboflow/m1_kiosk project-nkh5c/kiosk-c7val/1
roboflow download -f yolov8 -l raw/roboflow/m1_street_vendors_public public-2mrlb/street-vendors/1
roboflow download -f yolov8 -l raw/roboflow/m1_vendor_geoai geoai-projects/street-vendor-detection/1
```

映射：

```text
street-vendor / market-stall / foodcart / FoodCart / kiosk / Shop on wheels / shop-on-wheels → vendor_cart
```

---

# 五、M1 boat / 船只补充数据

Round3 已补 M1 boat，但如果想加强水面/无人机视角，可继续补。

| 优先级 | 数据源                                                | 类型               | 可补类别   | 说明                                                 |
| --- | -------------------------------------------------- | ---------------- | ------ | -------------------------------------------------- |
| A   | Kaggle `samuelayman/boat-dataset`                  | YOLO bbox        | `boat` | 页面说明 1000 JPEG + 1000 YOLO bbox txt。([Kaggle][23]) |
| A-  | Kaggle `yamqwe/boats-boats-boats-object-detection` | VOC bbox         | `boat` | 页面说明 1000 images with PASCAL VOC bbox。             |
| A-  | Kaggle `louisaberdeen/masati-v2`                   | bbox             | `boat` | 船只检测，但偏卫星/海岸域。                                     |
| B   | Roboflow `wsod/water-surface-object-detection`     | Object Detection | `boat` | 水面 boat 数据，适合补水面视角。                                |

你可以让 Agent 先跑：

```bash
kaggle datasets files samuelayman/boat-dataset
kaggle datasets download -d samuelayman/boat-dataset -p raw/kaggle/m1_boat_yolo --unzip

kaggle datasets files yamqwe/boats-boats-boats-object-detection
kaggle datasets download -d yamqwe/boats-boats-boats-object-detection -p raw/kaggle/m1_boats_voc --unzip

roboflow download -f yolov8 -l raw/roboflow/m1_wsod_boat wsod/water-surface-object-detection/1
```

---

# 六、M2 thermal_boat / thermal_hotspot 备用数据

M2 Round3 已经补了 thermal_boat，但报告里仍有几个来源失败。它们现在是“可选增强”，不是必须。

## 6.1 thermal_boat

| 优先级 | 数据源                                                          | 类型               | 可补类别           | 说明                                                                            |
| --- | ------------------------------------------------------------ | ---------------- | -------------- | ----------------------------------------------------------------------------- |
| A   | Roboflow `marine-detector-yolo/thermal-objects-marine-etdae` | Object Detection | `thermal_boat` | 28,366 images，类含 Boat、Buoy、Car、Person，是 thermal marine 大源。([Roboflow][24])    |
| A   | Roboflow `k4s/maritime-detection-ir`                         | Object Detection | `thermal_boat` | 581 images，类含 Boat、Person、Buoy。([Roboflow][25])                               |
| A-  | Roboflow `ali-pxypy/thermal-ships-moctp`                     | Object Detection | `thermal_boat` | 类含 Boat、bulk-ship、container-ship、tanker、Vessel、Warship。([Roboflow][26])       |
| A-  | Roboflow `ships-exh8d/thermal-ships-rl2lb`                   | Object Detection | `thermal_boat` | 类含 Boat、Vessel、Warship。([Roboflow][27])                                       |
| B   | Roboflow `njust-oxpbo/infrared-boat`                         | Object Detection | `thermal_boat` | 131 infrared-boat images，之前下载失败，可手动导出 YOLO zip。([Roboflow][28])               |
| B   | Roboflow `thermal-u9s2n/ir-boat`                             | Object Detection | `thermal_boat` | 131 ships images。([Roboflow][29])                                             |
| B   | Roboflow `wwwow/IR boats`                                    | Object Detection | `thermal_boat` | 搜索页显示 8.4k images，类含 boat/sailboat/ship/fishing_boat/yacht 等。([Roboflow][30]) |

命令：

```bash
roboflow download -f yolov8 -l raw/roboflow/m2_thermal_objects_marine marine-detector-yolo/thermal-objects-marine-etdae/1
roboflow download -f yolov8 -l raw/roboflow/m2_maritime_ir k4s/maritime-detection-ir/1
roboflow download -f yolov8 -l raw/roboflow/m2_thermal_ships ali-pxypy/thermal-ships-moctp/1
roboflow download -f yolov8 -l raw/roboflow/m2_thermal_ships2 ships-exh8d/thermal-ships-rl2lb/1
roboflow download -f yolov8 -l raw/roboflow/m2_ir_boat njust-oxpbo/infrared-boat/1
roboflow download -f yolov8 -l raw/roboflow/m2_ir_boat2 thermal-u9s2n/ir-boat/1
```

---

## 6.2 thermal_hotspot

| 优先级 | 数据源                                                           | 类型               | 可补类别                              | 说明                                                      |
| --- | ------------------------------------------------------------- | ---------------- | --------------------------------- | ------------------------------------------------------- |
| A   | Roboflow `Muhammed/Wildfire Detection(IR)`                    | Object Detection | `thermal_hotspot`, `thermal_fire` | 搜索结果显示类含 fire/hotspot/nofire，可作为红外热点补充。([Roboflow][31]) |
| B   | Roboflow `thermal-images-of-solar-panels/solar-hotspot-gu8ap` | Object Detection | `thermal_hotspot`                 | 适合光伏热斑，不一定适合通用热源。                                       |
| C   | Kaggle `pkdarabi/solarpanel`                                  | 需检查              | `thermal_hotspot`                 | 可能偏异常检测，先查是否有 bbox。                                     |

---

# 七、M5 / M6 的失败源补救

M5/M6 已经 Round3 成功，mAP 也明显提升。所以这些不是最高优先级，只是可选增强。

## 7.1 M5 可选增强

| 类别                | 数据源                                             | 说明                                                                                        |
| ----------------- | ----------------------------------------------- | ----------------------------------------------------------------------------------------- |
| `traffic_marking` | Roboflow `rmdd/road-marking-damage-detection/1` | 1000 damaged road marking images，之前 remap failed；重新查 source classes 后再映射。([Roboflow][32]) |
| `traffic_marking` | Roboflow `markdamages/road-marking-zvq3d`       | 3360 road-marking images，适合标线补强。([Roboflow][33])                                          |
| `road_debris`     | Roboflow `hind-althabi/road-debris-iya6s`       | Road debris detection，之前 remap failed，重新确认 class names。([Roboflow][34])                   |
| `road_debris`     | Roboflow `ruis-workspace-ndeeo/road-litter`     | 100 Road litter images，较小，仅补充。([Roboflow][35])                                            |
| `vehicle`         | Roboflow `yolo-i9xsa/car-traffic-utuxv`         | 1314 car-stop-truck images，可补车辆。([Roboflow][36])                                          |
| `vehicle`         | Kaggle `mingshen0118/bard-vehicle-detection`    | 约 12GB，YOLO-based vehicle detection，适合大量增强，但要注意磁盘。([Kaggle][37])                          |

## 7.2 M6 可选增强

| 类别                           | 数据源                                                               | 说明                                                               |
| ---------------------------- | ----------------------------------------------------------------- | ---------------------------------------------------------------- |
| `person` / `floating_debris` | Kaggle `jangsienicajzkowy/afo-aerial-dataset-of-floating-objects` | 航拍水面数据，含 40,000 个手工标注的水中人员和漂浮物，非常适合 M6。([Kaggle][23])            |
| `person`                     | Roboflow `drowning-detection/person-detection-in-water`           | 4,474 images，类别 human。([Roboflow][38])                           |
| `person`                     | Roboflow `owerpad/people-detection-in-water-9pmvi`                | 721 person images，可补水中人。([Roboflow][39])                         |
| `garbage_bag`                | Roboflow `garbage-bag/trashbag-finder/4`                          | v4 340 images；v2 页面显示可下载多格式标注。([Roboflow][40])                   |
| `garbage_bag`                | Roboflow `trash-bag-qrezw/trash_bag-jxnnp`                        | 单类 Garbage bag。([Roboflow][41])                                  |
| `construction_waste`         | Roboflow `josiahs-project/construction-waste-fx7td`               | 550 construction waste images。([Roboflow][42])                   |
| `construction_waste`         | Roboflow `cd-waste-errv5/concrete-waste`                          | 652 concrete images，可映射到 construction_waste 的子类。([Roboflow][43]) |

---

# 八、直接给 Agent 的执行 Prompt

你可以把下面这段发给本地 Agent：

```text
继续执行 /root/autodl-fs/xingmu_model 项目。根据 round3_need_user_action.md 补救缺失或失败的数据源，但不要盲目全量重训。

目标优先级：
P0: M7 shadow + true panel_soiling
P1: M1 vehicle 类别体系诊断；如果确定保留 vehicle，则补 vehicle 数据
P2: M1 工程车/摊贩/船备用增强
P3: M2 thermal_boat / thermal_hotspot 备用增强
P4: M5/M6 可选增强

一、先生成 reports/round31_data_source_plan.md
列出每个候选数据源：
- model
- target_class
- source
- platform
- slug 或 workspace/project/version
- source classes
- annotation format
- 是否直接 bbox detection
- 是否需要 mask-to-bbox
- 是否 rejected
- 是否 selected

二、M7 优先处理
尝试以下数据源：
- well-done/solar-panel-dust-detection/1
- detection-dust-on-solar-panel/dust-object-detection-v1/1
- dronesolares/polvosolar/1
- marufhitesh/dust_detection/1
- solarpaneldustdetection/solar-panel-dust-detection-5qnt0/1
- research-yolov/solar-panel-defects-gcmm8/1
- graduation-project-gwg9f/solar-panels-shadow-detection/1

规则：
- dust / dusty / dirty / soiled / bird_drop / bird-dropping / stain -> panel_soiling
- shadow / panel_shadow -> shadow
- segmentation 数据必须 mask-to-bbox 后才能进入 YOLO detect
- classification-only 不进入 detect
- shadow >= 300 boxes 且 panel_soiling >= 300 boxes 后，才启动 round31_m7_solar 训练

三、M1 vehicle 诊断
先检查 vehicle=0 是因为：
- 源类别没有 vehicle
- 映射漏了
- vehicle 与 car/truck/bus/dump_truck/engineering_vehicle 层级冲突

输出 reports/m1_vehicle_taxonomy_diagnosis.md。
如果决定保留 vehicle，再下载：
- hammadjavaid/vehicle-object-detection-dataset-5-classes
- alkanerturan/vehicledetection
- nadinpethiyagoda/vehicle-dataset-for-yolo
- yolo-iuil0/traffic-4zbse/9
- vehicle-yolov5/vehicle-lhvta/1

映射：
car / bus / truck / van / motorcycle / ambulance / vehicle -> vehicle

四、M1 备用增强
尝试：
- research-s0une/apoce-aerial-photographs-for-object-detection-of-construction-equipment/1
- rf100-vl/apoce-aerial-photographs-for-object-detection-of-construction-equipment-6raie-ur6qc-absn/1
- aliewanazira/contruction-heavy-equipment/1
- project-nkh5c/street-vendors-6xixf/1
- 1-2b31n/foodcart-qj59z/1
- project-nkh5c/kiosk-c7val/1
- public-2mrlb/street-vendors/1
- geoai-projects/street-vendor-detection/1
- wsod/water-surface-object-detection/1

五、M2 可选增强
尝试：
- marine-detector-yolo/thermal-objects-marine-etdae/1
- k4s/maritime-detection-ir/1
- ali-pxypy/thermal-ships-moctp/1
- ships-exh8d/thermal-ships-rl2lb/1
- njust-oxpbo/infrared-boat/1
- thermal-u9s2n/ir-boat/1

六、M5/M6 可选增强
M5:
- rmdd/road-marking-damage-detection/1
- markdamages/road-marking-zvq3d/1
- hind-althabi/road-debris-iya6s/1
- ruis-workspace-ndeeo/road-litter/1
- yolo-i9xsa/car-traffic-utuxv/4
- mingshen0118/bard-vehicle-detection

M6:
- jangsienicajzkowy/afo-aerial-dataset-of-floating-objects
- drowning-detection/person-detection-in-water/1
- owerpad/people-detection-in-water-9pmvi/1
- garbage-bag/trashbag-finder/4
- trash-bag-qrezw/trash_bag-jxnnp/1
- josiahs-project/construction-waste-fx7td/1
- cd-waste-errv5/concrete-waste/1

七、训练启动条件
1. 先下载、探测、统计、映射。
2. classification-only 不训练 detect。
3. segmentation-only 必须 mask-to-bbox。
4. 每个目标类新增 boxes >= 200 才允许进入训练。
5. 不覆盖 v0.3，run name 使用 round31_<model>。
6. 训练完成后导出 PT/ONNX，生成 final_model_inventory_v031.md。
```
我的kaggle信息为：[REDACTED_KAGGLE_API_TOKEN],To use this token, set the KAGGLE_API_TOKEN environment variable: export KAGGLE_API_TOKEN=[REDACTED] After setting KAGGLE_API_TOKEN, you can use the client as follows: kaggle competitions list，我的用户名是[REDACTED_KAGGLE_USERNAME]。

检查 Roboflow API Key 是否存在： - echo $ROBOFLOW_API_KEY 如果不存在的话使用我这个key:[REDACTED_ROBOFLOW_API_KEY]，我的roboflow用户名是[REDACTED_ROBOFLOW_USERNAME] [REDACTED_ROBOFLOW_EMAIL]


[1]: https://docs.roboflow.com/developer/command-line-interface/download-a-dataset?utm_source=chatgpt.com "Download a Dataset | Developer Reference"
[2]: https://github.com/Kaggle/kaggle-cli?utm_source=chatgpt.com "Official Kaggle CLI"
[3]: https://universe.roboflow.com/search?q=class%3Asolar+panel "Top Solar Datasets and Models | Roboflow Universe"
[4]: https://universe.roboflow.com/search?q=like%3Amoe-cyz2x%2Fsolar-dust-detection-dpqjq "like:moe-cyz2x/solar-dust-detection-dpqjq | Roboflow Universe Search"
[5]: https://universe.roboflow.com/solarpaneldustdetection/solar-panel-dust-detection-5qnt0?utm_source=chatgpt.com "Solar Panel Dust Detection Computer Vision Model"
[6]: https://universe.roboflow.com/elma7e/solar-panel-dust-detection-5qnt0-csxoa?utm_source=chatgpt.com "Solar Panel Dust Detection Computer Vision Dataset"
[7]: https://www.kaggle.com/datasets/hammadjavaid/vehicle-object-detection-dataset-5-classes?utm_source=chatgpt.com "Vehicle Object Detection Dataset (5 Classes)"
[8]: https://universe.roboflow.com/yolo-iuil0/traffic-4zbse/dataset/9?utm_source=chatgpt.com "Traffic Object Detection Model (v9, 2023-03-29 8:42pm) by ..."
[9]: https://www.kaggle.com/datasets/alkanerturan/vehicledetection?utm_source=chatgpt.com "VehicleDetection-YOLOv8"
[10]: https://www.kaggle.com/datasets/nadinpethiyagoda/vehicle-dataset-for-yolo?utm_source=chatgpt.com "Vehicle Dataset for YOLO"
[11]: https://universe.roboflow.com/vehicle-yolov5/vehicle-lhvta?utm_source=chatgpt.com "Vehicle Object Detection Dataset by Vehicle yolov5"
[12]: https://xviewdataset.org/?utm_source=chatgpt.com "xView dataset"
[13]: https://universe.roboflow.com/research-s0une/apoce-aerial-photographs-for-object-detection-of-construction-equipment?utm_source=chatgpt.com "APOCE (Aerial Photographs for Object Detection of ..."
[14]: https://universe.roboflow.com/rf100-vl/apoce-aerial-photographs-for-object-detection-of-construction-equipment-6raie-ur6qc-absn?utm_source=chatgpt.com "apoce-aerial-photographs-for-object-detection-of ..."
[15]: https://universe.roboflow.com/aliewanazira/contruction-heavy-equipment?utm_source=chatgpt.com "contruction heavy equipment Computer Vision Model"
[16]: https://www.kaggle.com/datasets/mohamad91hallak/earthmoving-equipment-tracking?utm_source=chatgpt.com "earthmoving equipment tracking"
[17]: https://www.kaggle.com/datasets/cubeai/construction-vehicle-detection-for-yolov8?utm_source=chatgpt.com "Construction vehicle detection for YOLOv8"
[18]: https://universe.roboflow.com/project-nkh5c/street-vendors-6xixf?utm_source=chatgpt.com "street vendors Object Detection Model by project-nkh5c"
[19]: https://universe.roboflow.com/1-2b31n/foodcart-qj59z?utm_source=chatgpt.com "foodcart Object Detection Dataset by 1"
[20]: https://universe.roboflow.com/project-nkh5c/kiosk-c7val?utm_source=chatgpt.com "Kiosk Object Detection Dataset by project-nkh5c"
[21]: https://universe.roboflow.com/public-2mrlb/street-vendors?utm_source=chatgpt.com "street vendors Object Detection Dataset by Public"
[22]: https://universe.roboflow.com/geoai-projects/street-vendor-detection?utm_source=chatgpt.com "Street vendor detection Computer Vision Model"
[23]: https://www.kaggle.com/datasets/jangsienicajzkowy/afo-aerial-dataset-of-floating-objects?utm_source=chatgpt.com "AFO - Aerial dataset of floating objects"
[24]: https://universe.roboflow.com/marine-detector-yolo/thermal-objects-marine-etdae?utm_source=chatgpt.com "Thermal Objects Marine Computer Vision Model"
[25]: https://universe.roboflow.com/k4s/maritime-detection-ir?utm_source=chatgpt.com "Maritime detection IR Object Detection Dataset by K4S"
[26]: https://universe.roboflow.com/ali-pxypy/thermal-ships-moctp?utm_source=chatgpt.com "Thermal ships Object Detection Dataset by ali"
[27]: https://universe.roboflow.com/ships-exh8d/thermal-ships-rl2lb?utm_source=chatgpt.com "Thermal ships Object Detection Dataset by ships"
[28]: https://universe.roboflow.com/njust-oxpbo/infrared-boat?utm_source=chatgpt.com "infrared-boat Object Detection Dataset by NJUST"
[29]: https://universe.roboflow.com/thermal-u9s2n/ir-boat?utm_source=chatgpt.com "Ir boat Object Detection Dataset by thermal"
[30]: https://universe.roboflow.com/search?q=like%3Amarine-detector-yolo%2Fthermal-objects-marine-etdae&utm_source=chatgpt.com "like:marine-detector-yolo/thermal-objects-marine-etdae"
[31]: https://universe.roboflow.com/search?p=4&q=like3apreception-and-ai2flab2-ir-nrmaf20instance20segmentation20trained20model&utm_source=chatgpt.com "Search Results for like3apreception-and-ai2flab2-ir- ..."
[32]: https://universe.roboflow.com/rmdd/road-marking-damage-detection?utm_source=chatgpt.com "Road Marking Damage Detection Computer Vision Model"
[33]: https://universe.roboflow.com/markdamages/road-marking-zvq3d?utm_source=chatgpt.com "Road-marking Object Detection Model by MarkDamages"
[34]: https://universe.roboflow.com/hind-althabi/road-debris-iya6s?utm_source=chatgpt.com "Road Debris Object Detection Model by Hind Althabi"
[35]: https://universe.roboflow.com/ruis-workspace-ndeeo/road-litter?utm_source=chatgpt.com "Road litter Object Detection Dataset by ruis Workspace"
[36]: https://universe.roboflow.com/yolo-i9xsa/car-traffic-utuxv?utm_source=chatgpt.com "car traffic Object Detection Model by yolo"
[37]: https://www.kaggle.com/datasets/mingshen0118/bard-vehicle-detection?utm_source=chatgpt.com "BARD Vehicle Detection"
[38]: https://universe.roboflow.com/drowning-detection/person-detection-in-water?utm_source=chatgpt.com "Person Detection in Water Computer Vision Model"
[39]: https://universe.roboflow.com/owerpad/people-detection-in-water-9pmvi?utm_source=chatgpt.com "people detection in water Computer Vision Dataset"
[40]: https://universe.roboflow.com/garbage-bag/trashbag-finder/dataset/2?utm_source=chatgpt.com "Version"
[41]: https://universe.roboflow.com/trash-bag-qrezw/trash_bag-jxnnp?utm_source=chatgpt.com "Trash_Bag Object Detection Dataset by Trash Bag"
[42]: https://universe.roboflow.com/josiahs-project/construction-waste-fx7td?utm_source=chatgpt.com "construction waste Object Detection Dataset by josiahs project"
[43]: https://universe.roboflow.com/cd-waste-errv5/concrete-waste?utm_source=chatgpt.com "concrete waste Object Detection Dataset by CD Waste"
