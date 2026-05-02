我看完这个打包文档了。结论是：**训练阶段可以先收口了，不建议继续引入公开数据训练。** 你现在已经完成了“文档类别的公开数据冷启动覆盖版”，接下来应该转向 **v0.3.1 最终发布包、统一部署配置、推理脚本、模型路由和验收说明**。

关键依据：

* M1 Round3.1 已解决 `vehicle=0` 的问题，采用 Plan A 粗粒度无人机通用检测，7 个类别全部 supported，M1 mAP50=0.90992，mAP50-95=0.71061。
* M1 的类别覆盖已经包含 person、vehicle、boat、engineering_vehicle、excavator、dump_truck、vendor_cart，且每类都有 train/val/test box。
* M1 逐类指标也比较完整，其中 vehicle mAP50=0.918，boat=0.963，engineering_vehicle=0.954，excavator=0.959，vendor_cart=0.974。
* M7 Round3.1 也已经把 solar_panel、panel_damage、panel_soiling、hotspot、shadow 全部补到 supported。
* 当前部署 addendum 只更新了 M1 和 M7，并继承 `deploy/v0.3_round3`，所以还需要做一个**全量统一版 v0.3.1 部署注册表**，而不是只保留 addendum。

---

## 下一步优先做什么

### 1. 冻结最终版本：`v0.3.1_full`

现在你有：

```text
M1: round31
M2: round3
M3: formal
M4: formal
M5: round3
M6: round3
M7: round31
```

下一步应该让 Agent 生成一个完整发布目录：

```text
releases/v0.3.1_full_20260502/
```

里面放：

```text
weights/
configs/
deploy/
reports/
SHA256SUMS.txt
README.md
MODEL_CARD_*.md
```

---

### 2. 合并部署配置，而不是只做 addendum

当前 `deploy/v0.3_round31/model_registry.yaml` 只列了 M1 和 M7，并声明继承 `deploy/v0.3_round3`。这对开发者可以，但对部署系统不够直接。建议生成：

```text
deploy/v0.3.1_full/
  model_registry.yaml
  class_map.json
  threshold_config.yaml
  scenario_router.yaml
  README.md
```

其中 `model_registry.yaml` 应该完整列出：

```text
m1_uav_rgb_general_round31
m2_thermal_round3
m3_smoke_fire_formal
m4_ppe_formal
m5_road_municipal_round3
m6_water_env_round3
m7_solar_round31
```

---

### 3. 做“一键推理脚本”

你现在不应该再继续训练，而应该做：

```text
scripts/predict_scenario.py
```

支持：

```bash
python3 scripts/predict_scenario.py \
  --scenario m1_uav_rgb_general \
  --source /path/to/images_or_video \
  --output runs/demo/m1_test \
  --backend pt
```

或者：

```bash
python3 scripts/predict_scenario.py \
  --scenario m7_solar \
  --source /path/to/images \
  --backend onnx
```

输出：

```text
annotated images/video
labels txt
json results
summary.csv
```

---

### 4. 做推理性能基准

你现在已经有 PT 和 ONNX，但还没有 benchmark。下一步要生成：

```text
reports/inference_benchmark_v031.md
```

至少测试：

```text
PT GPU 推理速度
ONNX 推理速度
不同 imgsz 下 FPS
显存占用
单图平均 preprocess / inference / postprocess 时间
```

注意你的环境是 RTX 4090、CUDA 12.1、Ultralytics 8.4.41，工具链完整。

---

### 5. 生成最终“可演示 / 不可生产”边界说明

虽然所有类别都 supported，但你的数据主要是公开数据和混合域数据。文档也明确说 M7 仍需要 field validation，M1 也是 `trained_field_validation_required`。

所以最终说明应该写成：

```text
当前版本：公开数据冷启动完整覆盖版
用途：演示、算法联调、预标注、真实数据采集前的 baseline
不建议：直接作为生产模型上线
下一阶段：真实业务图像 field validation + hard negative + 小规模人工修正
```

---

## 给 Agent 的下一条 Prompt

你可以直接复制：

```text
继续执行 /root/autodl-fs/xingmu_model 项目。

当前训练阶段收口，不要继续引入公开数据训练。现在进入 v0.3.1 full release、部署配置合并、推理脚本和性能基准阶段。

当前最终模型选择：
- M1: weights/m1_uav_rgb_general/round31
- M2: weights/m2_thermal/round3
- M3: weights/m3_smoke_fire/formal
- M4: weights/m4_ppe/formal
- M5: weights/m5_road_municipal/round3
- M6: weights/m6_water_env/round3
- M7: weights/m7_solar/round31

任务一：冻结 v0.3.1 full release
1. 创建 releases/v0.3.1_full_20260502。
2. 复制上述最终模型权重、configs、deploy、reports 中最终验收文档。
3. 对所有 best.pt、best.onnx、classes.txt、data.yaml、args.yaml 生成 SHA256SUMS.txt。
4. 生成 releases/v0.3.1_full_20260502/README.md。
5. README 必须说明：这是公开数据冷启动完整覆盖版，仍需要真实场景 field validation。

任务二：生成完整部署配置
1. 创建 deploy/v0.3.1_full。
2. 合并 deploy/v0.3_round3 和 deploy/v0.3_round31。
3. 输出完整：
   - model_registry.yaml
   - class_map.json
   - threshold_config.yaml
   - scenario_router.yaml
   - README.md
4. model_registry.yaml 必须完整列出 M1-M7 的最终 artifact。
5. 不要只写 inherits/addendum，要生成一份独立可部署的完整配置。

任务三：生成模型卡
为每个模型生成：
- deploy/v0.3.1_full/model_cards/m1_uav_rgb_general.md
- deploy/v0.3.1_full/model_cards/m2_thermal.md
- deploy/v0.3.1_full/model_cards/m3_smoke_fire.md
- deploy/v0.3.1_full/model_cards/m4_ppe.md
- deploy/v0.3.1_full/model_cards/m5_road_municipal.md
- deploy/v0.3.1_full/model_cards/m6_water_env.md
- deploy/v0.3.1_full/model_cards/m7_solar.md

每张模型卡包含：
- artifact path
- class list
- mAP50 / mAP50-95
- class coverage
- recommended conf/iou
- known limitations
- field validation requirement

任务四：生成统一推理脚本
新增：
- scripts/predict_scenario.py

要求：
1. 根据 --scenario 自动选择模型。
2. 支持 pt/onnx backend。
3. 支持 image folder、single image、video。
4. 输出 annotated images、labels txt、json results、summary.csv。
5. 使用 deploy/v0.3.1_full/model_registry.yaml 和 threshold_config.yaml。
6. 不写死模型路径。

任务五：生成推理性能基准
新增：
- scripts/benchmark_inference.py

要求：
1. 对 M1-M7 分别测试 PT 和 ONNX。
2. 记录 imgsz、backend、平均 preprocess、inference、postprocess、FPS、显存。
3. 输出 reports/inference_benchmark_v031.md。
4. GPU 策略继续遵守 CUDA_VISIBLE_DEVICES=0。

任务六：生成最终验收报告
输出：
- reports/v031_release_acceptance.md

必须包含：
1. M1-M7 最终 artifact。
2. 类别是否全部覆盖。
3. 哪些模型是 demo-ready。
4. 哪些模型仍需要真实场景 field validation。
5. TensorRT 未导出的原因。
6. secret scan 结果。
7. 下一阶段建议：真实业务图采集、field validation、hard negative、少量人工修正。
```

---

## 我的判断

你当前已经不适合继续“找开源数据补训练”了。
下一阶段最有价值的是：

```text
1. 完整发布包
2. 完整部署配置
3. 一键推理脚本
4. 推理速度基准
5. 真实场景验收规范
```

等你后面有真实图片或视频之后，再做下一轮：

```text
真实数据采集 → 预标注 → 人工修正 → hard negative → field fine-tune
```

现在这个阶段可以定义为：

```text
v0.3.1：公开数据冷启动完整覆盖版
```
我希望下一步agent可以继续开发一个前后端平台，这个前后端平台能实现的功能是把训练的所有模型所有类别（假设我们有n个类别，就可以选n种），放在一个前端页面上，供大家做测试，测试的时候，对于每一个类别，都要在下面要放几张有这个类别的图片，选择图片的时候要先后台测试一下确实能识别出这个类别，才选择这张图片，用户就可以选择这些示例图片来测试模型。

可以。根据你现在的文档状态，下一步应该让 Agent 开发一个 **“模型类别测试平台 / Model Zoo Demo Platform”**。这个平台的核心不是训练，而是：

```text
读取已经训练好的 M1-M7 模型
→ 自动整理所有模型类别
→ 为每个类别自动挑选可识别的示例图
→ 前端展示模型、类别、示例图
→ 用户点击示例图或上传图片
→ 后端调用对应模型推理
→ 前端展示检测框、置信度、类别结果
```

你现在的模型已经具备这个平台的基础：M1 Round3.1 和 M7 Round3.1 有明确的 `best.pt`、`best.onnx`、类别覆盖和部署 addendum；M2/M3/M4/M5/M6 则继承 v0.3 的已有模型清单。M1 已经从旧类别体系改成粗粒度 person / vehicle / boat / engineering_vehicle / excavator / dump_truck / vendor_cart，并且所有类别都 supported；M7 的 solar_panel、panel_damage、panel_soiling、hotspot、shadow 也全部 supported。

---

# 一、平台应该实现什么

## 1. 模型列表页面

展示：

```text
M1 可见光无人机通用检测
M2 红外检测
M3 烟火检测
M4 PPE / 安全帽检测
M5 道路市政检测
M6 水面环保检测
M7 光伏巡检检测
```

每个模型卡片展示：

```text
模型版本
artifact 路径
支持类别数
mAP50 / mAP50-95
PT / ONNX 是否存在
状态：demo_only / field_validation_required / production_candidate
```

---

## 2. 类别测试页面

用户选择模型后，页面展示该模型所有类别。

例如 M1：

```text
person
vehicle
boat
engineering_vehicle
excavator
dump_truck
vendor_cart
```

M7：

```text
solar_panel
panel_damage
panel_soiling
hotspot
shadow
```

每个类别下面展示几张示例图：

```text
类别：excavator
[示例图1] [示例图2] [示例图3] [示例图4]
```

注意：这些示例图不能随便选。必须由后端自动筛选：

```text
候选图片
→ 调用对应模型推理
→ 确认能识别出目标类别
→ 置信度达标
→ 保存为该类别示例图
```

---

## 3. 图片测试功能

用户可以：

```text
1. 点击示例图片测试
2. 上传自己的图片测试
3. 选择一个模型测试
4. 可选：只关注某些类别
```

前端展示：

```text
原图
检测框图
类别名称
置信度
bbox 坐标
推理耗时
使用模型
使用阈值
```

---

## 4. 示例图自动生成任务

这个任务很关键。平台启动前，Agent 要写一个后台脚本：

```text
scripts/build_demo_examples.py
```

作用：

```text
读取 deploy/model_registry.yaml
读取 class_map.json
遍历每个模型每个类别
从 val/test/train 图片中找候选图
调用模型推理
只保留能被模型识别出来的图片
每个类别保存 topK 张示例图
生成 demo_examples/index.json
```

示例目录结构：

```text
platform_data/demo_examples/
  m1_uav_rgb_general/
    person/
      001.jpg
      001_pred.jpg
      001.json
    vehicle/
    boat/
    excavator/
  m7_solar/
    solar_panel/
    panel_damage/
    panel_soiling/
    hotspot/
    shadow/
```

---

# 二、平台技术架构建议

结合你之前的项目习惯，我建议继续用：

```text
后端：Spring Boot
前端：Vue 3 + Element Plus
推理服务：Python FastAPI / 或 Spring Boot 调 Python CLI
模型推理：Ultralytics YOLO PT / ONNX
```

最稳的架构是三层：

```text
Vue 前端
  ↓
Spring Boot 业务后端
  ↓
Python 推理服务 / 推理脚本
  ↓
YOLO 模型
```

不要把 YOLO 推理强行写进 Java。
Java 负责业务、文件上传、模型注册、结果记录。Python 负责模型加载和推理。

---

# 三、推荐目录结构

如果放在现有项目里，可以这样：

```text
/root/autodl-fs/xingmu_model/
  platform/
    backend/
      springboot/
    frontend/
      vue/
    inference_service/
      app.py
      model_loader.py
      predictor.py
      example_builder.py
    platform_data/
      uploads/
      demo_examples/
      inference_results/
      sqlite/
```

如果你已有 `Annotation-Platform` 项目，也可以把它作为一个新模块：

```text
Annotation-Platform/
  backend/
    src/main/java/.../modeldemo/
  frontend/
    src/views/ModelDemo/
```

---

# 四、后端 API 设计

## 1. 模型列表

```http
GET /api/model-demo/models
```

返回：

```json
[
  {
    "modelId": "m1_uav_rgb_general_round31",
    "modelGroup": "m1_uav_rgb_general",
    "name": "可见光无人机通用检测",
    "version": "v0.3_round31",
    "artifactPathPt": ".../best.pt",
    "artifactPathOnnx": ".../best.onnx",
    "classCount": 7,
    "mAP50": 0.90992,
    "mAP5095": 0.71061,
    "status": "trained_field_validation_required"
  }
]
```

---

## 2. 类别列表

```http
GET /api/model-demo/models/{modelId}/classes
```

返回：

```json
[
  {
    "classId": 0,
    "className": "person",
    "businessClassName": "person",
    "supported": true,
    "totalBoxes": 131104,
    "valBoxes": 12779,
    "recommendedConf": 0.25
  }
]
```

---

## 3. 示例图片列表

```http
GET /api/model-demo/models/{modelId}/classes/{className}/examples
```

返回：

```json
[
  {
    "exampleId": "m1_vehicle_001",
    "imageUrl": "/static/demo_examples/m1_uav_rgb_general/vehicle/001.jpg",
    "predImageUrl": "/static/demo_examples/m1_uav_rgb_general/vehicle/001_pred.jpg",
    "confidence": 0.91,
    "bbox": [120, 80, 350, 260],
    "source": "val"
  }
]
```

---

## 4. 对示例图推理

```http
POST /api/model-demo/infer/example
```

请求：

```json
{
  "modelId": "m1_uav_rgb_general_round31",
  "exampleId": "m1_vehicle_001"
}
```

---

## 5. 上传图片推理

```http
POST /api/model-demo/infer/upload
Content-Type: multipart/form-data
```

字段：

```text
modelId
file
conf
iou
selectedClasses
```

返回：

```json
{
  "resultId": "xxx",
  "modelId": "m1_uav_rgb_general_round31",
  "imageUrl": "/uploads/xxx.jpg",
  "predImageUrl": "/results/xxx_pred.jpg",
  "detections": [
    {
      "className": "vehicle",
      "confidence": 0.87,
      "bbox": [100, 200, 300, 400]
    }
  ],
  "latencyMs": 38
}
```

---

# 五、数据库表设计

可以先用 SQLite 或 MySQL。

## model_registry

```sql
CREATE TABLE model_registry (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  model_id VARCHAR(128) UNIQUE,
  model_group VARCHAR(128),
  display_name VARCHAR(128),
  version VARCHAR(64),
  artifact_pt TEXT,
  artifact_onnx TEXT,
  data_yaml TEXT,
  classes_txt TEXT,
  imgsz INTEGER,
  map50 DOUBLE,
  map5095 DOUBLE,
  status VARCHAR(64),
  created_at DATETIME
);
```

## model_class

```sql
CREATE TABLE model_class (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  model_id VARCHAR(128),
  class_id INTEGER,
  class_name VARCHAR(128),
  business_class_name VARCHAR(128),
  supported BOOLEAN,
  total_boxes INTEGER,
  val_boxes INTEGER,
  recommended_conf DOUBLE,
  higher_review_priority BOOLEAN
);
```

## demo_example

```sql
CREATE TABLE demo_example (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  model_id VARCHAR(128),
  class_name VARCHAR(128),
  image_path TEXT,
  pred_image_path TEXT,
  metadata_json TEXT,
  confidence DOUBLE,
  bbox_json TEXT,
  source_dataset VARCHAR(128),
  verified BOOLEAN,
  created_at DATETIME
);
```

## inference_record

```sql
CREATE TABLE inference_record (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  model_id VARCHAR(128),
  input_image_path TEXT,
  output_image_path TEXT,
  result_json TEXT,
  latency_ms INTEGER,
  created_at DATETIME
);
```

---

# 六、示例图筛选逻辑

示例图不能人工乱选，要自动验证。

伪逻辑：

```python
for model in model_registry:
    load_model(model.best_pt)

    for cls in model.classes:
        candidates = find_candidate_images_by_label(model, cls)

        for img in candidates:
            result = predict(img)

            if has_detection(result, cls, conf >= threshold[cls]):
                save_original(img)
                save_annotated(img, result)
                save_metadata(result)
                count += 1

            if count >= K:
                break
```

建议每类：

```text
最少 3 张
最好 5 张
最多 8 张
```

选择规则：

```text
1. 置信度高
2. bbox 不太小
3. 图片不要重复
4. 每张图最好目标清晰
5. 优先 val/test 图，不够再用 train 图
```

---

# 七、前端页面设计

## 页面 1：模型总览

路由：

```text
/model-demo
```

卡片：

```text
M1 可见光无人机通用检测
类别数：7
mAP50：0.90992
状态：field validation required
[进入测试]
```

---

## 页面 2：模型类别测试页

路由：

```text
/model-demo/:modelId
```

布局：

```text
左侧：模型信息 + 类别列表
右侧：类别示例图片 + 上传测试区域
```

每个类别卡片：

```text
类别：vehicle
支持状态：supported
推荐阈值：0.25
示例图：
[图1] [图2] [图3] [图4]
```

---

## 页面 3：推理结果弹窗

展示：

```text
原图 / 检测图切换
检测框列表
类别
置信度
推理耗时
下载结果按钮
```

---

# 八、给 Agent 的完整开发 Prompt

你可以直接复制下面这段给 Agent：

```text
继续执行项目开发。当前训练阶段已经完成，现在要开发一个前后端“模型类别测试平台”。

背景：
项目已有 M1-M7 目标检测模型，最终版本选择如下：
- M1: weights/m1_uav_rgb_general/round31
- M2: weights/m2_thermal/round3
- M3: weights/m3_smoke_fire/formal
- M4: weights/m4_ppe/formal
- M5: weights/m5_road_municipal/round3
- M6: weights/m6_water_env/round3
- M7: weights/m7_solar/round31

已有部署配置：
- deploy/v0.3_round3
- deploy/v0.3_round31

注意：
deploy/v0.3_round31 目前只是 addendum，主要更新 M1 和 M7。你需要先生成完整 deploy/v0.3.1_full 配置，合并 M1-M7 最终模型。

目标：
开发一个前后端平台，让用户可以在页面上查看所有模型、所有类别，并对每个类别选择示例图片进行模型测试。每个类别下面要展示几张示例图，示例图必须由后端预先跑模型确认“确实能识别出该类别”后才能入选。

一、先生成完整部署配置

创建：
deploy/v0.3.1_full/

内容：
1. model_registry.yaml
2. class_map.json
3. threshold_config.yaml
4. scenario_router.yaml
5. README.md

要求：
- model_registry.yaml 完整列出 M1-M7。
- M1 使用 round31。
- M2 使用 round3。
- M3 使用 formal。
- M4 使用 formal。
- M5 使用 round3。
- M6 使用 round3。
- M7 使用 round31。
- 不要只使用 inherits/addendum，要生成独立完整配置。

二、开发 Python 推理服务

目录：
platform/inference_service/

文件：
- app.py
- model_loader.py
- predictor.py
- example_builder.py
- schemas.py
- requirements.txt

技术：
- FastAPI
- Ultralytics YOLO
- OpenCV / PIL
- PyYAML
- pandas

功能：
1. 读取 deploy/v0.3.1_full/model_registry.yaml。
2. 支持按 modelId 加载 PT 模型。
3. 支持图片推理。
4. 支持返回 JSON 检测结果。
5. 支持保存带框图片。
6. 支持示例图自动筛选。

API：
GET /health
GET /models
GET /models/{modelId}/classes
POST /infer
POST /build-examples
GET /examples/{modelId}/{className}

三、示例图自动筛选

新增脚本：
scripts/build_demo_examples.py

功能：
1. 遍历所有模型所有类别。
2. 对每个类别从对应数据集的 val/test/train 中寻找候选图片。
3. 对候选图片运行对应模型推理。
4. 只有推理结果中包含目标类别，且 confidence >= 类别阈值，才保存为示例图。
5. 每个类别至少保存 3 张，最多保存 8 张。
6. 生成：
   platform/platform_data/demo_examples/index.json

目录结构：
platform/platform_data/demo_examples/
  <model_id>/
    <class_name>/
      001.jpg
      001_pred.jpg
      001.json

示例筛选标准：
- 优先 val/test 图片。
- 如果 val/test 不足，再使用 train。
- 目标 bbox 面积不能太小。
- 置信度优先选择高的。
- 不要选择重复图片。
- 保存原图、预测图、检测 JSON。

四、开发 Spring Boot 后端

目录：
platform/backend/

功能：
1. 读取 model_registry.yaml、class_map.json、threshold_config.yaml。
2. 提供前端 API。
3. 调用 Python FastAPI 推理服务。
4. 管理上传图片。
5. 管理推理记录。
6. 管理示例图片列表。

API：
GET /api/model-demo/models
GET /api/model-demo/models/{modelId}/classes
GET /api/model-demo/models/{modelId}/classes/{className}/examples
POST /api/model-demo/infer/example
POST /api/model-demo/infer/upload
GET /api/model-demo/infer/results/{resultId}

数据库：
可以先使用 SQLite 或 H2，后续再切 MySQL。

表：
- model_registry
- model_class
- demo_example
- inference_record

五、开发 Vue 3 + Element Plus 前端

目录：
platform/frontend/

页面：
1. ModelDemoHome.vue
   - 模型卡片总览
   - 展示 M1-M7
   - 展示 mAP、类别数、状态、进入测试按钮

2. ModelDemoDetail.vue
   - 左侧模型信息
   - 类别列表
   - 每个类别下展示示例图片
   - 点击示例图可以测试
   - 上传图片可以测试

3. InferenceResultViewer.vue
   - 原图 / 检测图切换
   - 检测框列表
   - 类别、置信度、bbox
   - 下载结果 JSON
   - 下载预测图

前端要求：
- 使用 Element Plus。
- 支持模型筛选。
- 支持类别搜索。
- 支持只显示 supported 类别。
- 示例图没有生成时显示“待生成示例图”。
- 推理中显示 loading。
- 推理失败显示错误信息。

六、验收标准

1. 能打开前端页面。
2. 能看到 M1-M7 模型列表。
3. 能看到每个模型的类别。
4. 每个类别至少有 3 张经过模型验证的示例图片；如果不足，要在报告里说明原因。
5. 点击示例图片可以调用模型推理并显示检测框。
6. 上传图片可以调用模型推理并显示检测框。
7. 后端保存推理记录。
8. 所有模型路径从 deploy/v0.3.1_full/model_registry.yaml 读取，不允许硬编码。
9. 所有阈值从 threshold_config.yaml 读取，不允许硬编码。
10. 生成 reports/model_demo_platform_acceptance.md。
11. 不要把 Kaggle/Roboflow/任何密钥写入前端、后端、日志或报告。
12. 不要重新训练模型。
13. 不要覆盖已有 weights。
```

---

# 九、额外提醒：示例图选择必须避免一个坑

你说“每个类别下面放几张有这个类别的图片”，这里不要只根据标签选图。一定要做：

```text
标签里有这个类别
+ 模型确实检测出来
+ 置信度超过阈值
```

否则前端展示一张图，用户一点测试，模型没识别出来，会很尴尬。

所以示例图必须是：

```text
label positive
model positive
confidence qualified
```

---

# 十、我建议平台第一版先做成这样

第一版不要做太复杂，先完成：

```text
模型列表
类别列表
示例图片
点击示例图推理
上传图片推理
检测框展示
推理记录
```

先不要做：

```text
在线训练
在线标注
用户权限
复杂项目管理
TensorRT 服务化
多 GPU 调度
```

等这个 demo 平台跑通后，再把它升级成完整的“算法测试与标注反馈平台”。

一句话总结：
**下一步 Agent 应该开发的是一个“模型类别可视化测试平台”，核心任务是把 M1-M7 的模型注册、类别表、示例图自动筛选、图片上传推理、检测结果展示全部打通。**
