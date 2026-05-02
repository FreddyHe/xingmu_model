# 无人机场景目标检测开源数据下载、整理、拆分训练执行说明

> 适用对象：自动化代码/数据 Agent  
> 运行环境：基于 Docker 的 Linux 服务器，无图形界面，优先使用命令行下载、整理、转换和训练。  
> 目标：基于 `训练算法场景定义v1.0.xlsx` 中的 40 个算法类别，自动从开源社区下载可用数据，整理为统一训练格式，按合理的模型组拆分训练，输出可部署模型权重与训练报告。

---

## 0. 总体结论

### 0.1 不要一个类别训练一个模型

Excel 中有 40 个算法类别，但不能按“一个类别一个模型”训练。原因：

1. 训练、部署、维护成本极高。
2. 很多类别共享底层视觉目标，例如人、车、船、烟、火、垃圾、道路目标。
3. 很多“算法名称”并不是一个可直接检测的物体，而是事件判断或业务规则，例如：
   - 人群聚集
   - 交通拥堵
   - 非机动车道占用
   - 违停区域占用
   - 高速应急车道占用
   - 涉水识别
   - 安全帽未佩戴
   - 林场违建识别

这些更适合做成“检测模型 + 跟踪/计数/区域/时序规则”的组合。

### 0.2 也不要把 40 类全部塞进一个大模型

这些类别跨越了多种视觉域和任务形态：

- 可见光无人机目标检测
- 红外/热成像检测
- 烟火检测
- 工地 PPE 检测
- 道路/市政检测
- 水面环保检测
- 光伏巡检
- OCR/车牌识别
- 变化检测
- 事件规则判断

因此第一阶段推荐训练 **6～8 个视觉模型 + 1 个规则后处理层**。后续有真实业务数据后，再按场景微调或蒸馏。

---

## 1. 原始类别清单与处理方式

| 序号 | 业务场景 | 算法名称 | 建议处理方式 | 推荐模型组 |
|---:|---|---|---|---|
| 1 | 通用场景 | 人形 | 目标检测 | M1 可见光无人机通用检测 |
| 2 | 通用场景 | 红外人形 | 目标检测 | M2 红外/热成像检测 |
| 3 | 通用场景 | 车辆 | 目标检测 | M1 可见光无人机通用检测 |
| 4 | 通用场景 | 红外车辆 | 目标检测 | M2 红外/热成像检测 |
| 5 | 通用场景 | 人群聚集 | 检测 + 跟踪 + 密度/计数规则 | M9 事件规则层 |
| 6 | 通用场景 | 船只 | 目标检测 | M1 可见光无人机通用检测 / M6 水面模型 |
| 7 | 通用场景 | 红外船只 | 目标检测 | M2 红外/热成像检测 |
| 8 | 通用场景 | 通用文字OCR识别 | OCR，不纳入普通检测模型 | M8 OCR/车牌识别 |
| 9 | 消防场景 | 烟火 | 目标检测，可见光烟/火 | M3 烟火/焚烧检测 |
| 10 | 消防场景 | 红外烟火 | 红外热源/火点检测 | M2 或 M3，建议单独验证 |
| 11 | 工地场景 | 安全帽 | 目标检测 | M4 工地 PPE 检测 |
| 12 | 工地场景 | 安全帽未佩戴 | 头部/安全帽检测 + 规则判断 | M4 + M9 |
| 13 | 工地场景 | 工程车辆 | 目标检测 | M1 可见光无人机通用检测 |
| 14 | 工地场景 | 挖掘机 | 目标检测 | M1 可见光无人机通用检测 |
| 15 | 城管场景 | 渣土车 | 目标检测 | M1 可见光无人机通用检测 |
| 16 | 城管场景 | 垃圾包 | 目标检测 | M6 水面/环保/垃圾模型 |
| 17 | 城管场景 | 小吃车 | 目标检测，数据较稀缺 | M1 或 M5，低优先级 |
| 18 | 城管场景 | 违规摆摊 | 不是单一物体，需摊位/人/车/区域规则 | M9 事件规则层 |
| 19 | 城管场景 | 建筑垃圾乱堆 | 检测或分割 | M6 环保/垃圾模型 |
| 20 | 市政场景 | 井盖 | 目标检测 | M5 道路/市政模型 |
| 21 | 能源场景 | 太阳能板 | 检测/缺陷分割/红外热斑 | M7 光伏巡检模型 |
| 22 | 水利场景 | 非法垂钓 | 人/钓竿/岸线区域 + 行为规则 | M9 事件规则层 |
| 23 | 水利场景 | 水面漂浮物 | 目标检测 | M6 水面/环保模型 |
| 24 | 水利场景 | 水面油污 | 更适合分割/异常检测 | M6 水面/环保模型 |
| 25 | 水利场景 | 水面垃圾 | 目标检测 | M6 水面/环保模型 |
| 26 | 水利场景 | 水面植物 | 分割优先，检测次之 | M6 水面/环保模型 |
| 27 | 水利场景 | 涉水识别 | 人/车检测 + 水域区域判断 | M9 事件规则层 |
| 28 | 环保场景 | 东西焚烧 | 烟/火检测 + 区域规则 | M3 + M9 |
| 29 | 交通场景 | 交通拥堵 | 车辆检测 + 跟踪 + 密度/速度规则 | M9 事件规则层 |
| 30 | 交通场景 | 路面标线 | 分割/检测 | M5 道路/市政模型 |
| 31 | 交通场景 | 路面破损 | 目标检测/分割 | M5 道路/市政模型 |
| 32 | 交通场景 | 路面杂物 | 目标检测 | M5 道路/市政模型 |
| 33 | 交通场景 | 路面积水 | 分割/检测 | M5 道路/市政模型 |
| 34 | 交通场景 | 非机动车道占用 | 车辆检测 + 车道区域规则 | M9 事件规则层 |
| 35 | 交通场景 | 违停区域占用 | 车辆检测 + 禁停区域规则 + 时序 | M9 事件规则层 |
| 36 | 交通场景 | 近景车牌号码识别 | 车牌检测 + OCR | M8 OCR/车牌识别 |
| 37 | 交通场景 | 高速应急车道占用 | 车辆检测 + 车道区域 + 持续时间规则 | M9 事件规则层 |
| 38 | 交通场景 | 行人闯入高速公路 | 人形检测 + 高速道路区域规则 | M1 + M9 |
| 39 | 林业场景 | 林场违建识别 | 变化检测，不是普通单帧检测 | M10 遥感/变化检测 |
| 40 | 林业场景 | 非法偷盗识别 | 红外人形/车辆 + 夜间入侵规则 | M2 + M9 |

---

## 2. 推荐模型拆分

### M1：可见光无人机通用目标检测模型

**目标类别：**

- person / human
- vehicle
- car
- truck
- bus
- engineering_vehicle
- excavator
- dump_truck
- boat
- small_cart / vendor_cart，可低优先级处理

**对应 Excel 类别：**

- 人形
- 车辆
- 船只
- 工程车辆
- 挖掘机
- 渣土车
- 小吃车
- 行人闯入高速公路的底层人形检测

**推荐数据源：**

- VisDrone
- DOTA
- COCO
- Open Images
- Aerial Maritime Drone Dataset，作为补充，不作为主数据

---

### M2：红外/热成像目标检测模型

**目标类别：**

- thermal_person
- thermal_vehicle
- thermal_boat
- thermal_hotspot / thermal_fire
- thermal_intruder

**对应 Excel 类别：**

- 红外人形
- 红外车辆
- 红外船只
- 红外烟火
- 非法偷盗识别

**推荐数据源：**

- LLVIP
- KAIST Multispectral Pedestrian
- FLIR ADAS Thermal
- DroneVehicle RGB-Infrared

> 注意：红外数据和可见光数据域差异非常大，不建议直接和 M1 混合训练。

---

### M3：烟火/焚烧检测模型

**目标类别：**

- smoke
- fire
- burning_region，可选
- flame，可选

**对应 Excel 类别：**

- 烟火
- 红外烟火
- 东西焚烧

**推荐数据源：**

- D-Fire
- FLAME，若可用
- Wildfire Smoke Dataset，补充

---

### M4：工地 PPE 检测模型

**目标类别：**

- person
- head
- helmet
- no_helmet，可选，不建议作为核心目标
- vest，可选

**对应 Excel 类别：**

- 安全帽
- 安全帽未佩戴

**推荐数据源：**

- Hard Hat Workers
- Roboflow Universe 上的 PPE/helmet 数据集，需 API Key 或公开导出链接

**关键规则：**

“安全帽未佩戴”不应完全依赖一个 `no_helmet` 类别。更稳定的方式是：

```text
检测 person/head/helmet
→ 对每个人头区域匹配 helmet
→ head 区域没有 helmet 且置信度足够
→ 判定未佩戴安全帽
```

---

### M5：道路/交通/市政模型

**目标类别：**

- pothole
- crack
- road_damage
- road_object
- traffic_marking
- manhole
- waterlogging
- lane_line，可选

**对应 Excel 类别：**

- 井盖
- 路面标线
- 路面破损
- 路面杂物
- 路面积水
- 非机动车道占用、违停、应急车道占用的底层车辆/车道目标

**推荐数据源：**

- RDD2022
- BDD100K
- Mapillary Vistas
- COCO/Open Images 中的 traffic sign、vehicle、road object 补充
- Roboflow 上的 manhole cover / pothole 公开数据，质量需抽检

---

### M6：水面/环保/垃圾模型

**目标类别：**

- floating_debris
- floating_trash
- garbage_bag
- construction_waste
- oil_spill，建议分割或异常检测
- aquatic_plant，建议分割
- person_near_water，可由 M1 复用

**对应 Excel 类别：**

- 水面漂浮物
- 水面垃圾
- 水面油污
- 水面植物
- 垃圾包
- 建筑垃圾乱堆
- 非法垂钓的底层人/钓具/区域目标
- 涉水识别的底层人/车/水域区域目标

**推荐数据源：**

- IWHR_AI_Lable_Floater_V1
- TACO
- MADOS / MARIDA，偏遥感与分割
- Roboflow / Kaggle 上的 floating waste 数据集，需质量抽检

---

### M7：光伏巡检模型

**目标类别：**

- solar_panel
- panel_crack
- panel_soiling
- hotspot
- bird_drop / dirt / shadow，可选

**对应 Excel 类别：**

- 太阳能板

**推荐数据源：**

- 公开光伏缺陷数据集通常以分类/分割/红外热斑为主，目标检测数据相对分散。
- Agent 应优先检索 Kaggle、Roboflow Universe、Zenodo、GitHub 上的 solar panel defect / photovoltaic defect / PV hotspot 数据集。
- 如果只找到分类数据，不要强行转成检测数据，必须在报告中标记为 `classification_only`。

---

### M8：OCR/车牌识别模型

**目标：**

- 通用文字检测
- 通用文字识别
- 车牌检测
- 车牌号码识别

**对应 Excel 类别：**

- 通用文字OCR识别
- 近景车牌号码识别

**建议方案：**

不要把 OCR 类别塞进普通 YOLO 检测模型。推荐使用：

```text
PaddleOCR / PP-OCR
车牌检测器
车牌字符识别器
```

**推荐数据源：**

- CCPD，中国车牌
- PaddleOCR 官方公开数据与模型
- Open Images / COCO Text 类别补充，视需求而定

---

### M9：事件规则层

这不是一个单独检测模型，而是后处理/业务规则服务。

**事件包括：**

- 人群聚集
- 交通拥堵
- 违规摆摊
- 非机动车道占用
- 违停区域占用
- 高速应急车道占用
- 非法垂钓
- 涉水识别
- 安全帽未佩戴
- 东西焚烧
- 非法偷盗识别

**推荐实现：**

```text
目标检测
→ 多目标跟踪 ByteTrack / BoT-SORT
→ 区域 ROI 判断
→ 计数、密度、停留时长、速度估计
→ 事件规则输出
```

---

### M10：遥感/变化检测模型

**对应 Excel 类别：**

- 林场违建识别

**推荐方案：**

这不是普通单帧 YOLO 检测任务。更合理的是：

```text
周期性无人机/遥感影像
→ 正射/配准
→ 建筑物分割或检测
→ 前后时相变化检测
→ 新增建筑区域输出
```

第一阶段可先不训练，等有真实巡检影像后做变化检测数据构建。

---

## 3. 建议工程目录结构

Agent 应在服务器上创建统一目录：

```bash
export PROJECT_ROOT=/data/uav_detection_project
mkdir -p $PROJECT_ROOT/{raw,external,work,yolo,configs,scripts,runs,reports,logs,weights}
mkdir -p $PROJECT_ROOT/raw/{coco,openimages,visdrone,dota,llvip,dfire,hardhat,rdd,iwhr,taco,ccpd,roboflow}
mkdir -p $PROJECT_ROOT/yolo/{m1_uav_rgb_general,m2_thermal,m3_smoke_fire,m4_ppe,m5_road_municipal,m6_water_env,m7_solar}
```

每个 YOLO 数据集使用如下结构：

```text
yolo/<model_name>/
  images/
    train/
    val/
    test/
  labels/
    train/
    val/
    test/
  data.yaml
```

---

## 4. 基础依赖安装

Agent 先执行：

```bash
apt-get update
apt-get install -y git git-lfs wget curl unzip p7zip-full rsync jq tree \
    python3 python3-pip python3-venv libgl1 libglib2.0-0

python3 -m pip install -U pip setuptools wheel
python3 -m pip install -U \
    ultralytics \
    fiftyone \
    gdown \
    kaggle \
    roboflow \
    pycocotools \
    lxml \
    tqdm \
    opencv-python-headless \
    pillow \
    scikit-learn \
    sahi \
    pyyaml \
    pandas

git lfs install
```

如果服务器没有 GPU 驱动或 PyTorch CUDA 环境，Agent 必须先执行：

```bash
python3 - <<'PY'
import torch
print("torch:", torch.__version__)
print("cuda available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("gpu:", torch.cuda.get_device_name(0))
PY
```

如果 `cuda available: False`，不要直接开始训练，要在 `reports/env_check.md` 中报告。

---

## 5. 开源数据源与下载策略

### 5.1 COCO 2017

**用途：**

- 人
- 车
- 卡车
- 公交车
- 船
- 摩托车
- 自行车
- 通用物体预训练/补充

**下载命令：**

```bash
export PROJECT_ROOT=/data/uav_detection_project
mkdir -p $PROJECT_ROOT/raw/coco
cd $PROJECT_ROOT/raw/coco

wget -c http://images.cocodataset.org/zips/train2017.zip
wget -c http://images.cocodataset.org/zips/val2017.zip
wget -c http://images.cocodataset.org/annotations/annotations_trainval2017.zip

unzip -n train2017.zip
unzip -n val2017.zip
unzip -n annotations_trainval2017.zip
```

---

### 5.2 Open Images V7 子集

**用途：**

补充稀缺类别，例如：

- Person
- Car
- Truck
- Bus
- Boat
- Traffic sign
- Helmet，如果可检索到
- Construction vehicle，如果可检索到
- Excavator，如果可检索到
- Manhole，如果可检索到
- Garbage，如果可检索到

**下载方式：使用 FiftyOne 按类别下载，避免全量下载。**

Agent 创建脚本：

```bash
cat > $PROJECT_ROOT/scripts/download_openimages_subset.py <<'PY'
import fiftyone.zoo as foz

dataset_dir = "/data/uav_detection_project/raw/openimages"

classes = [
    "Person",
    "Car",
    "Truck",
    "Bus",
    "Boat",
    "Motorcycle",
    "Bicycle",
    "Traffic sign",
]

for split in ["train", "validation"]:
    print(f"Downloading Open Images V7 split={split}")
    foz.load_zoo_dataset(
        "open-images-v7",
        split=split,
        label_types=["detections"],
        classes=classes,
        max_samples=8000 if split == "train" else 1500,
        only_matching=True,
        dataset_dir=dataset_dir,
        overwrite=False,
    )
PY

python3 $PROJECT_ROOT/scripts/download_openimages_subset.py
```

> 注意：Open Images 类别名必须严格匹配英文官方类别。Agent 如需扩展类别，必须先用 FiftyOne 或官方类别列表确认类别是否存在。

---

### 5.3 VisDrone

**用途：**

这是 M1 可见光无人机通用检测模型的核心数据源之一，适合无人机视角下的人、车、公交、卡车、三轮车等小目标。

**推荐下载方式：**

VisDrone 官方仓库提供下载入口。部分链接可能是 Google Drive / 百度网盘 / 竞赛站点，命令行环境下推荐 `gdown` 或 `wget`。

Agent 执行策略：

```bash
export PROJECT_ROOT=/data/uav_detection_project
mkdir -p $PROJECT_ROOT/raw/visdrone
cd $PROJECT_ROOT/raw/visdrone

# 1. 克隆官方说明仓库
git clone https://github.com/VisDrone/VisDrone-Dataset.git official || true

# 2. 读取 README，寻找 DET 任务下载链接
grep -RniE "VisDrone2019-DET|DET|download|Google|Baidu|train|val" official | head -100
```

如果 Agent 能解析到 Google Drive 文件链接，使用：

```bash
pip install -U gdown
gdown --fuzzy "<GOOGLE_DRIVE_FILE_OR_FOLDER_URL>" -O $PROJECT_ROOT/raw/visdrone
```

如果只能得到浏览器下载链接，则 Agent 在 `reports/download_manual_required.md` 中记录：

```text
VisDrone 需要人工确认下载链接或提供网盘凭证。
请提供 VisDrone2019-DET-train.zip / val.zip / test-dev.zip 文件。
```

---

### 5.4 DOTA

**用途：**

航拍大图目标检测，适合补充：

- vehicle
- large_vehicle
- ship
- small_vehicle
- plane，可忽略
- harbor，可用于上下文但不作为目标

**注意：**

DOTA 是 oriented bounding box，即旋转框。如果训练普通 YOLO 检测，需要将旋转框转为水平 bbox，或者直接训练 YOLO OBB 模型。

第一阶段建议：

```text
DOTA OBB → 转水平 bbox → 合并到 M1
```

Agent 执行：

```bash
export PROJECT_ROOT=/data/uav_detection_project
mkdir -p $PROJECT_ROOT/raw/dota
cd $PROJECT_ROOT/raw/dota

# 先抓取官方页面，检查当前下载入口
curl -L https://captain-whu.github.io/DOTA/dataset.html -o dota_dataset_page.html
grep -niE "download|Google|Baidu|train|val|DOTA-v2|DOTA-v1" dota_dataset_page.html | head -100
```

如果发现直接下载链接，执行 `wget -c` 或 `gdown`。  
如果需要人工同意协议或网盘凭证，写入 `reports/download_manual_required.md`。

---

### 5.5 LLVIP

**用途：**

红外/可见光配对低光数据，适合 M2 红外人形检测。

Agent 执行：

```bash
export PROJECT_ROOT=/data/uav_detection_project
mkdir -p $PROJECT_ROOT/raw/llvip
cd $PROJECT_ROOT/raw/llvip

git clone https://github.com/bupt-ai-cz/LLVIP.git official || true
curl -L https://bupt-ai-cz.github.io/LLVIP/ -o llvip_page.html
grep -niE "download|Google|Baidu|dataset|zip" llvip_page.html official/README.md | head -100
```

下载完成后，Agent 需要确认：

```text
是否包含红外图像？
是否包含可见光图像？
是否包含 pedestrian bbox 标注？
标注格式是 XML、TXT、JSON 还是其他？
```

然后转换为 M2 YOLO 格式。

---

### 5.6 D-Fire

**用途：**

M3 烟火/焚烧检测核心数据源。类别通常为：

- fire
- smoke

Agent 执行：

```bash
export PROJECT_ROOT=/data/uav_detection_project
mkdir -p $PROJECT_ROOT/raw/dfire
cd $PROJECT_ROOT/raw/dfire

git clone https://github.com/gaia-solutions-on-demand/DFireDataset.git official || true

# 检查仓库是否包含实际数据，或只包含下载说明
find official -maxdepth 3 -type f | head -50
grep -RniE "download|dataset|images|labels|yolo|zip|kaggle|drive" official | head -120
```

如果仓库内已有 images/labels，可直接整理。  
如果只有下载说明，按 README 的命令或链接下载。  
如果需要 Kaggle：

```bash
# 前提：~/.kaggle/kaggle.json 已配置
chmod 600 ~/.kaggle/kaggle.json || true
kaggle datasets list -s "D-Fire fire smoke detection"
```

> Agent 不要编造 Kaggle slug。必须先搜索或从官方 README 中确认数据集 slug。

---

### 5.7 Hard Hat Workers

**用途：**

M4 工地 PPE 检测。类别通常包括：

- helmet
- person
- head

下载命令：

```bash
export PROJECT_ROOT=/data/uav_detection_project
mkdir -p $PROJECT_ROOT/raw/hardhat
cd $PROJECT_ROOT/raw/hardhat

wget -c -O hardhatworkerspascalvoc.zip \
'https://arcraftimages.s3-accelerate.amazonaws.com/Datasets/HardHatWorkers/HardHatWorkersPascalVOC.zip?region=us-east-2'

unzip -n hardhatworkerspascalvoc.zip
```

如果该 S3 链接失效，使用官方页面或 Roboflow CLI/API 重新下载：

```bash
# 需要 ROBOFLOW_API_KEY 时：
python3 - <<'PY'
import os
print("ROBOFLOW_API_KEY exists:", bool(os.environ.get("ROBOFLOW_API_KEY")))
PY
```

没有 API Key 时，不要阻塞整体流程；记录到报告并跳过 Roboflow 私有下载。

---

### 5.8 RDD2022

**用途：**

M5 道路破损检测。适合：

- pothole
- longitudinal crack
- transverse crack
- alligator crack
- road damage

下载命令：

```bash
export PROJECT_ROOT=/data/uav_detection_project
mkdir -p $PROJECT_ROOT/raw/rdd
cd $PROJECT_ROOT/raw/rdd

wget -c https://bigdatacup.s3.ap-northeast-1.amazonaws.com/RDD2022.zip
unzip -n RDD2022.zip
```

注意：

- RDD2022 多为车载/近地视角，不是无人机视角。
- 可用于道路病害冷启动，但后续必须用无人机真实图像微调。

---

### 5.9 BDD100K / Mapillary Vistas

**用途：**

M5 道路交通、市政、车道、交通标线、车辆、道路区域补充。

这些数据集常需要账号、协议或官方下载流程，Agent 应：

```bash
mkdir -p $PROJECT_ROOT/raw/bdd100k $PROJECT_ROOT/raw/mapillary
```

然后写入 `reports/download_manual_required.md`：

```text
BDD100K / Mapillary Vistas 需要官方账号、协议或 API Token。
请提供下载后的数据压缩包，或配置访问凭证。
```

不要因为这些数据没下载就中断第一批训练。

---

### 5.10 IWHR_AI_Lable_Floater_V1

**用途：**

M6 水面漂浮物检测核心数据源。

下载命令：

```bash
export PROJECT_ROOT=/data/uav_detection_project
mkdir -p $PROJECT_ROOT/raw/iwhr
cd $PROJECT_ROOT/raw/iwhr

wget -c -O IWHR_AI_Lable_Floater_V1.zip \
'https://figshare.com/ndownloader/articles/27376851/versions/1'

unzip -n IWHR_AI_Lable_Floater_V1.zip
```

下载后 Agent 应检查标注格式：

```bash
find $PROJECT_ROOT/raw/iwhr -maxdepth 4 -type f | sed 's#^#FILE #g' | head -200
find $PROJECT_ROOT/raw/iwhr -type f | grep -Ei "\.(xml|json|txt)$" | head -100
```

---

### 5.11 TACO

**用途：**

M6 垃圾包、生活垃圾、建筑/环境垃圾冷启动数据。

下载方式 1：GitHub 脚本

```bash
export PROJECT_ROOT=/data/uav_detection_project
mkdir -p $PROJECT_ROOT/raw/taco
cd $PROJECT_ROOT/raw/taco

git clone https://github.com/pedropro/TACO.git official || true
cd official
python3 -m pip install -r requirements.txt || true
python3 download.py || true
```

下载方式 2：Zenodo 直链

```bash
cd $PROJECT_ROOT/raw/taco
wget -c "https://zenodo.org/records/3354286/files/TACO.zip?download=1" -O TACO.zip
unzip -n TACO.zip -d zenodo
```

---

### 5.12 MADOS / MARIDA

**用途：**

水面油污、海洋垃圾、遥感/多光谱分割参考数据。

注意：

- 这是分割/遥感数据，不一定能直接转 YOLO bbox。
- 如果没有 bbox，不能强行做目标检测训练。
- 可作为 M6 的第二阶段分割模型数据，或者作为水面油污异常识别参考。

Agent 执行：

```bash
export PROJECT_ROOT=/data/uav_detection_project
mkdir -p $PROJECT_ROOT/raw/mados
cd $PROJECT_ROOT/raw/mados

curl -L https://zenodo.org/records/10664073 -o mados_zenodo_page.html
grep -niE "files|zip|download|tar" mados_zenodo_page.html | head -100
```

如果可解析下载链接，再用 `wget -c` 下载。否则记录到报告。

---

### 5.13 CCPD

**用途：**

M8 中文车牌检测与识别。

Agent 执行：

```bash
export PROJECT_ROOT=/data/uav_detection_project
mkdir -p $PROJECT_ROOT/raw/ccpd
cd $PROJECT_ROOT/raw/ccpd

git clone https://github.com/detectRecog/CCPD.git official || true
grep -RniE "download|Baidu|Google|CCPD|zip|tar" official | head -100
```

如果 GitHub 访问慢，可尝试 Gitee 镜像，但 Agent 必须验证文件结构和许可证：

```bash
git clone https://gitee.com/ParkyTin/detect-recog-ccpd.git gitee_mirror || true
```

> CCPD 文件名通常包含车牌 bbox、四点坐标和字符信息。训练车牌检测时可解析 bbox；训练字符识别时需要单独生成 OCR 标注。

---

### 5.14 Roboflow / Kaggle 扩展数据

这些数据适合补充稀缺类别：

- manhole cover
- pothole
- solar panel defect
- floating waste
- helmet/no-helmet
- road debris

Agent 执行原则：

```text
1. 优先使用官方数据集。
2. Roboflow / Kaggle 数据必须检查许可证。
3. 不能把质量差、类别混乱、重复严重的数据直接合并。
4. 下载失败不阻塞主流程，记录到 reports/download_failures.md。
```

Roboflow API 示例：

```bash
# 仅在已配置 ROBOFLOW_API_KEY 时使用
export ROBOFLOW_API_KEY="PUT_YOUR_KEY_HERE"

python3 - <<'PY'
import os
from roboflow import Roboflow

api_key = os.environ.get("ROBOFLOW_API_KEY")
if not api_key:
    raise SystemExit("ROBOFLOW_API_KEY not set")

rf = Roboflow(api_key=api_key)
print("Roboflow initialized. Agent must fill workspace/project/version after verifying dataset page.")
PY
```

Kaggle API 示例：

```bash
# 需要 ~/.kaggle/kaggle.json
chmod 600 ~/.kaggle/kaggle.json || true
kaggle datasets list -s "solar panel defect detection"
kaggle datasets list -s "manhole cover detection"
kaggle datasets list -s "floating waste detection"
```

---

## 6. 统一类别映射

Agent 必须建立统一类别映射文件，避免不同数据集同义类混乱。

创建：

```bash
cat > $PROJECT_ROOT/configs/class_mapping.yaml <<'YAML'
m1_uav_rgb_general:
  names:
    0: person
    1: vehicle
    2: car
    3: truck
    4: bus
    5: boat
    6: engineering_vehicle
    7: excavator
    8: dump_truck
    9: vendor_cart

m2_thermal:
  names:
    0: thermal_person
    1: thermal_vehicle
    2: thermal_boat
    3: thermal_hotspot
    4: thermal_fire

m3_smoke_fire:
  names:
    0: smoke
    1: fire

m4_ppe:
  names:
    0: person
    1: head
    2: helmet

m5_road_municipal:
  names:
    0: pothole
    1: crack
    2: road_damage
    3: road_debris
    4: manhole
    5: traffic_marking
    6: waterlogging
    7: vehicle

m6_water_env:
  names:
    0: floating_debris
    1: floating_trash
    2: garbage_bag
    3: construction_waste
    4: oil_spill
    5: aquatic_plant
    6: boat
    7: person

m7_solar:
  names:
    0: solar_panel
    1: panel_damage
    2: panel_soiling
    3: hotspot
    4: shadow
YAML
```

注意：

- `安全帽未佩戴` 不作为核心检测类别，优先由 `head + helmet` 规则判断。
- `交通拥堵` 不作为检测类别，由车辆检测 + 跟踪 + 密度/速度判断。
- `违停区域占用` 不作为检测类别，由车辆检测 + ROI + 时序判断。
- `林场违建识别` 不进入 YOLO bbox 训练，后续做变化检测。

---

## 7. 标注格式转换脚本

Agent 应在 `$PROJECT_ROOT/scripts` 下创建以下通用转换脚本。

### 7.1 Pascal VOC XML 转 YOLO

```bash
cat > $PROJECT_ROOT/scripts/voc_to_yolo.py <<'PY'
import argparse
import os
import xml.etree.ElementTree as ET
from pathlib import Path
from tqdm import tqdm

def convert_box(size, box):
    w, h = size
    xmin, ymin, xmax, ymax = box
    x = ((xmin + xmax) / 2.0) / w
    y = ((ymin + ymax) / 2.0) / h
    bw = (xmax - xmin) / w
    bh = (ymax - ymin) / h
    return x, y, bw, bh

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xml_dir", required=True)
    ap.add_argument("--out_label_dir", required=True)
    ap.add_argument("--class_map", required=True, help="逗号分隔，例如 person:0,head:1,helmet:2")
    args = ap.parse_args()

    class_map = {}
    for item in args.class_map.split(","):
        k, v = item.split(":")
        class_map[k.strip().lower()] = int(v)

    xml_dir = Path(args.xml_dir)
    out_dir = Path(args.out_label_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for xml_path in tqdm(list(xml_dir.rglob("*.xml"))):
        tree = ET.parse(xml_path)
        root = tree.getroot()
        size = root.find("size")
        if size is None:
            continue
        w = int(float(size.findtext("width", "0")))
        h = int(float(size.findtext("height", "0")))
        if w <= 0 or h <= 0:
            continue

        lines = []
        for obj in root.findall("object"):
            name = obj.findtext("name", "").strip().lower()
            if name not in class_map:
                continue
            bnd = obj.find("bndbox")
            if bnd is None:
                continue
            xmin = max(0, float(bnd.findtext("xmin", "0")))
            ymin = max(0, float(bnd.findtext("ymin", "0")))
            xmax = min(w, float(bnd.findtext("xmax", "0")))
            ymax = min(h, float(bnd.findtext("ymax", "0")))
            if xmax <= xmin or ymax <= ymin:
                continue
            x, y, bw, bh = convert_box((w, h), (xmin, ymin, xmax, ymax))
            lines.append(f"{class_map[name]} {x:.6f} {y:.6f} {bw:.6f} {bh:.6f}")

        out_file = out_dir / (xml_path.stem + ".txt")
        out_file.write_text("\n".join(lines), encoding="utf-8")

if __name__ == "__main__":
    main()
PY
```

---

### 7.2 VisDrone 转 YOLO

VisDrone DET 标注格式通常为：

```text
bbox_left, bbox_top, bbox_width, bbox_height, score, object_category, truncation, occlusion
```

Agent 创建：

```bash
cat > $PROJECT_ROOT/scripts/visdrone_to_yolo.py <<'PY'
import argparse
from pathlib import Path
from PIL import Image
from tqdm import tqdm

VISDRONE_TO_M1 = {
    1: 0,  # pedestrian -> person
    2: 0,  # people -> person
    4: 2,  # car
    5: 3,  # van -> truck-ish
    6: 3,  # truck
    9: 4,  # bus
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image_dir", required=True)
    ap.add_argument("--anno_dir", required=True)
    ap.add_argument("--out_label_dir", required=True)
    args = ap.parse_args()

    img_dir = Path(args.image_dir)
    anno_dir = Path(args.anno_dir)
    out_dir = Path(args.out_label_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for img_path in tqdm(list(img_dir.glob("*.*"))):
        if img_path.suffix.lower() not in [".jpg", ".jpeg", ".png", ".bmp"]:
            continue
        anno_path = anno_dir / (img_path.stem + ".txt")
        if not anno_path.exists():
            continue

        with Image.open(img_path) as im:
            w, h = im.size

        lines = []
        for line in anno_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            parts = line.strip().split(",")
            if len(parts) < 6:
                continue
            x, y, bw, bh = map(float, parts[:4])
            cat = int(parts[5])
            if cat not in VISDRONE_TO_M1:
                continue
            cls = VISDRONE_TO_M1[cat]
            xc = (x + bw / 2) / w
            yc = (y + bh / 2) / h
            nw = bw / w
            nh = bh / h
            if nw <= 0 or nh <= 0:
                continue
            lines.append(f"{cls} {xc:.6f} {yc:.6f} {nw:.6f} {nh:.6f}")

        (out_dir / f"{img_path.stem}.txt").write_text("\n".join(lines), encoding="utf-8")

if __name__ == "__main__":
    main()
PY
```

---

### 7.3 DOTA OBB 转水平框 YOLO

```bash
cat > $PROJECT_ROOT/scripts/dota_obb_to_yolo_aabb.py <<'PY'
import argparse
from pathlib import Path
from PIL import Image
from tqdm import tqdm

DOTA_TO_M1 = {
    "small-vehicle": 1,
    "large-vehicle": 1,
    "ship": 5,
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image_dir", required=True)
    ap.add_argument("--label_dir", required=True)
    ap.add_argument("--out_label_dir", required=True)
    args = ap.parse_args()

    image_dir = Path(args.image_dir)
    label_dir = Path(args.label_dir)
    out_dir = Path(args.out_label_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for label_path in tqdm(list(label_dir.glob("*.txt"))):
        img_path = None
        for ext in [".png", ".jpg", ".jpeg"]:
            p = image_dir / f"{label_path.stem}{ext}"
            if p.exists():
                img_path = p
                break
        if img_path is None:
            continue

        with Image.open(img_path) as im:
            w, h = im.size

        lines = []
        for line in label_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            parts = line.strip().split()
            if len(parts) < 9:
                continue
            try:
                coords = list(map(float, parts[:8]))
            except Exception:
                continue
            name = parts[8].lower()
            if name not in DOTA_TO_M1:
                continue
            xs = coords[0::2]
            ys = coords[1::2]
            xmin, xmax = max(0, min(xs)), min(w, max(xs))
            ymin, ymax = max(0, min(ys)), min(h, max(ys))
            if xmax <= xmin or ymax <= ymin:
                continue
            xc = ((xmin + xmax) / 2) / w
            yc = ((ymin + ymax) / 2) / h
            bw = (xmax - xmin) / w
            bh = (ymax - ymin) / h
            lines.append(f"{DOTA_TO_M1[name]} {xc:.6f} {yc:.6f} {bw:.6f} {bh:.6f}")

        (out_dir / f"{label_path.stem}.txt").write_text("\n".join(lines), encoding="utf-8")

if __name__ == "__main__":
    main()
PY
```

---

### 7.4 COCO 过滤并转 YOLO

```bash
cat > $PROJECT_ROOT/scripts/coco_filter_to_yolo.py <<'PY'
import argparse
import json
import shutil
from pathlib import Path
from collections import defaultdict
from PIL import Image
from tqdm import tqdm

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coco_json", required=True)
    ap.add_argument("--image_dir", required=True)
    ap.add_argument("--out_image_dir", required=True)
    ap.add_argument("--out_label_dir", required=True)
    ap.add_argument("--category_map", required=True, help="COCO类名:目标id,例如 person:0,car:2,truck:3,bus:4,boat:5")
    ap.add_argument("--max_images", type=int, default=0)
    args = ap.parse_args()

    category_map = {}
    for item in args.category_map.split(","):
        k, v = item.split(":")
        category_map[k.strip().lower()] = int(v)

    data = json.loads(Path(args.coco_json).read_text(encoding="utf-8"))
    cat_id_to_name = {c["id"]: c["name"].lower() for c in data["categories"]}
    wanted_cat_ids = {cid for cid, name in cat_id_to_name.items() if name in category_map}

    anns_by_img = defaultdict(list)
    for ann in data["annotations"]:
        if ann.get("iscrowd", 0):
            continue
        if ann["category_id"] not in wanted_cat_ids:
            continue
        anns_by_img[ann["image_id"]].append(ann)

    img_by_id = {img["id"]: img for img in data["images"]}

    out_img = Path(args.out_image_dir)
    out_lbl = Path(args.out_label_dir)
    out_img.mkdir(parents=True, exist_ok=True)
    out_lbl.mkdir(parents=True, exist_ok=True)

    selected = list(anns_by_img.keys())
    if args.max_images and len(selected) > args.max_images:
        selected = selected[:args.max_images]

    for img_id in tqdm(selected):
        img = img_by_id[img_id]
        src = Path(args.image_dir) / img["file_name"]
        if not src.exists():
            continue

        w, h = img["width"], img["height"]
        lines = []
        for ann in anns_by_img[img_id]:
            name = cat_id_to_name[ann["category_id"]]
            cls = category_map[name]
            x, y, bw, bh = ann["bbox"]
            xc = (x + bw / 2) / w
            yc = (y + bh / 2) / h
            lines.append(f"{cls} {xc:.6f} {yc:.6f} {bw/w:.6f} {bh/h:.6f}")

        if not lines:
            continue

        shutil.copy2(src, out_img / src.name)
        (out_lbl / f"{Path(src.name).stem}.txt").write_text("\n".join(lines), encoding="utf-8")

if __name__ == "__main__":
    main()
PY
```

---

## 8. 数据合并与切分

Agent 创建通用合并脚本：

```bash
cat > $PROJECT_ROOT/scripts/split_yolo_dataset.py <<'PY'
import argparse
import random
import shutil
from pathlib import Path
from tqdm import tqdm

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src_image_dirs", nargs="+", required=True)
    ap.add_argument("--src_label_dirs", nargs="+", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--train_ratio", type=float, default=0.8)
    ap.add_argument("--val_ratio", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    assert len(args.src_image_dirs) == len(args.src_label_dirs)

    pairs = []
    for img_dir, lbl_dir in zip(args.src_image_dirs, args.src_label_dirs):
        img_dir = Path(img_dir)
        lbl_dir = Path(lbl_dir)
        for img_path in img_dir.rglob("*"):
            if img_path.suffix.lower() not in [".jpg", ".jpeg", ".png", ".bmp"]:
                continue
            lbl_path = lbl_dir / f"{img_path.stem}.txt"
            if lbl_path.exists() and lbl_path.read_text(encoding="utf-8", errors="ignore").strip():
                pairs.append((img_path, lbl_path))

    random.seed(args.seed)
    random.shuffle(pairs)

    n = len(pairs)
    n_train = int(n * args.train_ratio)
    n_val = int(n * args.val_ratio)

    split_pairs = {
        "train": pairs[:n_train],
        "val": pairs[n_train:n_train+n_val],
        "test": pairs[n_train+n_val:],
    }

    out = Path(args.out_dir)
    for split in ["train", "val", "test"]:
        (out / "images" / split).mkdir(parents=True, exist_ok=True)
        (out / "labels" / split).mkdir(parents=True, exist_ok=True)

    for split, items in split_pairs.items():
        for i, (img_path, lbl_path) in enumerate(tqdm(items, desc=split)):
            new_stem = f"{img_path.parent.name}_{img_path.stem}_{i:06d}"
            shutil.copy2(img_path, out / "images" / split / f"{new_stem}{img_path.suffix.lower()}")
            shutil.copy2(lbl_path, out / "labels" / split / f"{new_stem}.txt")

    print("total:", n)
    for split, items in split_pairs.items():
        print(split, len(items))

if __name__ == "__main__":
    main()
PY
```

---

## 9. 生成 YOLO data.yaml

Agent 创建：

```bash
cat > $PROJECT_ROOT/configs/m1_uav_rgb_general.yaml <<'YAML'
path: /data/uav_detection_project/yolo/m1_uav_rgb_general
train: images/train
val: images/val
test: images/test
names:
  0: person
  1: vehicle
  2: car
  3: truck
  4: bus
  5: boat
  6: engineering_vehicle
  7: excavator
  8: dump_truck
  9: vendor_cart
YAML

cat > $PROJECT_ROOT/configs/m2_thermal.yaml <<'YAML'
path: /data/uav_detection_project/yolo/m2_thermal
train: images/train
val: images/val
test: images/test
names:
  0: thermal_person
  1: thermal_vehicle
  2: thermal_boat
  3: thermal_hotspot
  4: thermal_fire
YAML

cat > $PROJECT_ROOT/configs/m3_smoke_fire.yaml <<'YAML'
path: /data/uav_detection_project/yolo/m3_smoke_fire
train: images/train
val: images/val
test: images/test
names:
  0: smoke
  1: fire
YAML

cat > $PROJECT_ROOT/configs/m4_ppe.yaml <<'YAML'
path: /data/uav_detection_project/yolo/m4_ppe
train: images/train
val: images/val
test: images/test
names:
  0: person
  1: head
  2: helmet
YAML

cat > $PROJECT_ROOT/configs/m5_road_municipal.yaml <<'YAML'
path: /data/uav_detection_project/yolo/m5_road_municipal
train: images/train
val: images/val
test: images/test
names:
  0: pothole
  1: crack
  2: road_damage
  3: road_debris
  4: manhole
  5: traffic_marking
  6: waterlogging
  7: vehicle
YAML

cat > $PROJECT_ROOT/configs/m6_water_env.yaml <<'YAML'
path: /data/uav_detection_project/yolo/m6_water_env
train: images/train
val: images/val
test: images/test
names:
  0: floating_debris
  1: floating_trash
  2: garbage_bag
  3: construction_waste
  4: oil_spill
  5: aquatic_plant
  6: boat
  7: person
YAML

cat > $PROJECT_ROOT/configs/m7_solar.yaml <<'YAML'
path: /data/uav_detection_project/yolo/m7_solar
train: images/train
val: images/val
test: images/test
names:
  0: solar_panel
  1: panel_damage
  2: panel_soiling
  3: hotspot
  4: shadow
YAML
```

---

## 10. 训练命令

### 10.1 通用训练前检查

```bash
export PROJECT_ROOT=/data/uav_detection_project

for d in $PROJECT_ROOT/yolo/*; do
  echo "==== $d ===="
  find "$d/images/train" -type f 2>/dev/null | wc -l
  find "$d/labels/train" -type f 2>/dev/null | wc -l
  find "$d/images/val" -type f 2>/dev/null | wc -l
  find "$d/labels/val" -type f 2>/dev/null | wc -l
done
```

如果某个模型组训练图片少于 500 张，Agent 不要盲目训练大模型，应：

```text
1. 尝试扩展数据源；
2. 降低模型规模，如 yolo11n.pt / yolo11s.pt；
3. 在报告中标记该模型为 low_data_warning。
```

---

### 10.2 M1 可见光无人机通用检测

```bash
yolo detect train \
  model=yolo11m.pt \
  data=$PROJECT_ROOT/configs/m1_uav_rgb_general.yaml \
  imgsz=1024 \
  epochs=100 \
  batch=-1 \
  device=0 \
  workers=8 \
  project=$PROJECT_ROOT/runs/train \
  name=m1_uav_rgb_general \
  close_mosaic=10
```

---

### 10.3 M2 红外/热成像检测

```bash
yolo detect train \
  model=yolo11s.pt \
  data=$PROJECT_ROOT/configs/m2_thermal.yaml \
  imgsz=640 \
  epochs=80 \
  batch=-1 \
  device=0 \
  workers=8 \
  project=$PROJECT_ROOT/runs/train \
  name=m2_thermal \
  close_mosaic=10
```

---

### 10.4 M3 烟火/焚烧检测

```bash
yolo detect train \
  model=yolo11s.pt \
  data=$PROJECT_ROOT/configs/m3_smoke_fire.yaml \
  imgsz=960 \
  epochs=100 \
  batch=-1 \
  device=0 \
  workers=8 \
  project=$PROJECT_ROOT/runs/train \
  name=m3_smoke_fire \
  close_mosaic=10
```

---

### 10.5 M4 工地 PPE 检测

```bash
yolo detect train \
  model=yolo11s.pt \
  data=$PROJECT_ROOT/configs/m4_ppe.yaml \
  imgsz=960 \
  epochs=100 \
  batch=-1 \
  device=0 \
  workers=8 \
  project=$PROJECT_ROOT/runs/train \
  name=m4_ppe \
  close_mosaic=10
```

---

### 10.6 M5 道路/市政模型

```bash
yolo detect train \
  model=yolo11m.pt \
  data=$PROJECT_ROOT/configs/m5_road_municipal.yaml \
  imgsz=1024 \
  epochs=100 \
  batch=-1 \
  device=0 \
  workers=8 \
  project=$PROJECT_ROOT/runs/train \
  name=m5_road_municipal \
  close_mosaic=10
```

---

### 10.7 M6 水面/环保模型

```bash
yolo detect train \
  model=yolo11m.pt \
  data=$PROJECT_ROOT/configs/m6_water_env.yaml \
  imgsz=1024 \
  epochs=100 \
  batch=-1 \
  device=0 \
  workers=8 \
  project=$PROJECT_ROOT/runs/train \
  name=m6_water_env \
  close_mosaic=10
```

---

### 10.8 M7 光伏模型

只有在找到 bbox 或可转换的分割标注后再训练：

```bash
yolo detect train \
  model=yolo11s.pt \
  data=$PROJECT_ROOT/configs/m7_solar.yaml \
  imgsz=1024 \
  epochs=80 \
  batch=-1 \
  device=0 \
  workers=8 \
  project=$PROJECT_ROOT/runs/train \
  name=m7_solar \
  close_mosaic=10
```

如果只有分类/分割数据：

```text
不要训练 detect。
改为记录到 reports/m7_solar_data_status.md。
```

---

## 11. 小目标推理建议：SAHI 切片

无人机图像通常分辨率高、目标小。训练后推理建议使用 SAHI 切片。

安装：

```bash
pip install -U sahi
```

示例：

```bash
sahi predict \
  --model_type ultralytics \
  --model_path $PROJECT_ROOT/runs/train/m1_uav_rgb_general/weights/best.pt \
  --source /data/test_images \
  --slice_height 640 \
  --slice_width 640 \
  --overlap_height_ratio 0.2 \
  --overlap_width_ratio 0.2
```

注意：

```text
SAHI 主要用于推理阶段，不是训练阶段。
训练阶段仍使用 YOLO 常规训练。
```

---

## 12. 验证、导出与报告

### 12.1 验证命令

```bash
yolo detect val \
  model=$PROJECT_ROOT/runs/train/m1_uav_rgb_general/weights/best.pt \
  data=$PROJECT_ROOT/configs/m1_uav_rgb_general.yaml \
  imgsz=1024 \
  device=0 \
  project=$PROJECT_ROOT/runs/val \
  name=m1_uav_rgb_general_val
```

每个模型都需要执行对应验证。

---

### 12.2 导出 ONNX

```bash
yolo export \
  model=$PROJECT_ROOT/runs/train/m1_uav_rgb_general/weights/best.pt \
  format=onnx \
  imgsz=1024 \
  dynamic=True \
  simplify=True
```

导出后将权重复制到统一目录：

```bash
mkdir -p $PROJECT_ROOT/weights/m1_uav_rgb_general
cp $PROJECT_ROOT/runs/train/m1_uav_rgb_general/weights/best.pt $PROJECT_ROOT/weights/m1_uav_rgb_general/
cp $PROJECT_ROOT/runs/train/m1_uav_rgb_general/weights/best.onnx $PROJECT_ROOT/weights/m1_uav_rgb_general/ || true
```

---

### 12.3 Agent 必须生成报告

Agent 最终必须输出以下报告文件：

```text
reports/
  env_check.md
  download_summary.md
  download_failures.md
  download_manual_required.md
  dataset_statistics.md
  class_distribution.md
  conversion_summary.md
  training_summary.md
  validation_summary.md
  final_model_inventory.md
```

报告至少包含：

1. 每个数据源是否下载成功。
2. 下载路径。
3. 数据量：图片数、标注数、类别分布。
4. 转换后每个模型组的数据量。
5. 每个训练任务的训练命令。
6. 每个模型的 best.pt 路径。
7. mAP50、mAP50-95、precision、recall。
8. 明确列出哪些类别目前没有足够开源数据。
9. 明确列出哪些类别不是目标检测问题，而是 OCR、分割、规则或变化检测问题。

---

## 13. 第一阶段推荐执行顺序

优先级从高到低：

### 第一批：最容易落地

1. M1 可见光无人机通用检测
   - COCO
   - Open Images
   - VisDrone
   - DOTA

2. M3 烟火/焚烧检测
   - D-Fire
   - Wildfire Smoke

3. M4 工地 PPE
   - Hard Hat Workers
   - Roboflow PPE 扩展数据

4. M5 道路/市政
   - RDD2022
   - COCO/Open Images 车辆补充
   - Roboflow manhole/pothole 补充

### 第二批：需要更多确认

5. M2 红外/热成像
   - LLVIP
   - KAIST
   - FLIR
   - DroneVehicle

6. M6 水面/环保
   - IWHR
   - TACO
   - MADOS/MARIDA

7. M8 OCR/车牌
   - CCPD
   - PaddleOCR

### 第三批：需要真实业务数据

8. M7 光伏巡检
9. M10 林场违建变化检测
10. 小吃车、违规摆摊、非法垂钓等强业务语义场景

---

## 14. 事件规则层设计

Agent 在训练模型之外，需要为 M9 输出规则说明，不要求立刻完整实现，但必须形成可落地设计。

### 14.1 人群聚集

输入：

```text
M1 person 检测结果
```

规则：

```text
ROI 内 person 数量 >= N
或单位面积密度 >= threshold
并持续 T 秒
→ 输出 crowd_gathering
```

---

### 14.2 交通拥堵

输入：

```text
M1/M5 vehicle 检测结果 + 多目标跟踪
```

规则：

```text
路段 ROI 内车辆数高
平均速度低
持续时间超过 T 秒
→ 输出 traffic_jam
```

---

### 14.3 违停区域占用

输入：

```text
vehicle 检测
禁停区域 polygon
跟踪 ID
```

规则：

```text
车辆中心点进入禁停 polygon
持续时间 > T
→ 输出 illegal_parking
```

---

### 14.4 高速应急车道占用

输入：

```text
vehicle 检测
应急车道 polygon
车辆类别
持续时间
```

规则：

```text
非特种车辆在应急车道 polygon 内
持续时间 > 60 秒
→ 输出 emergency_lane_occupation
```

---

### 14.5 安全帽未佩戴

输入：

```text
person/head/helmet 检测
```

规则：

```text
head bbox 未与 helmet bbox 匹配
且 head 置信度高
且持续多帧
→ 输出 no_helmet
```

---

### 14.6 涉水识别

输入：

```text
person/vehicle 检测
water area polygon 或 water segmentation mask
```

规则：

```text
person/vehicle 底部点落入水域区域
且持续 T 帧
→ 输出 water_intrusion
```

---

### 14.7 非法垂钓

输入：

```text
person 检测
岸线区域 polygon
可选 fishing_rod 检测
```

规则：

```text
person 位于禁钓岸线 ROI
姿态/钓竿/停留时长满足条件
→ 输出 illegal_fishing
```

---

## 15. 质量控制要求

Agent 不允许“下载就合并、合并就训练”。必须进行质量控制。

### 15.1 数据去重

对每个模型组执行：

```text
1. 文件名去重
2. 图像 hash 去重
3. 近似重复图像抽样检查
```

可使用：

```bash
pip install imagehash
```

---

### 15.2 类别分布检查

每个模型组生成：

```text
每类 bbox 数量
每类图片数量
平均 bbox 面积
小目标比例
空标注数量
```

如果某个类别 bbox 数量 < 200，标记为 `low_data_class`。

---

### 15.3 抽样可视化

Agent 必须对每个模型组随机生成 100 张带框可视化图：

```text
reports/visual_check/<model_name>/*.jpg
```

如果数据类别映射错误，必须修正再训练。

---

## 16. 当前最可能缺数据的类别

这些类别开源数据通常不足，Agent 应在报告中重点标记：

| 类别 | 原因 | 处理建议 |
|---|---|---|
| 小吃车 | 目标定义偏中文城市场景，开源数据少 | 先用 vendor cart/food truck 冷启动，后续真实数据微调 |
| 违规摆摊 | 不是单一目标，业务语义强 | 规则层 + 自采数据 |
| 建筑垃圾乱堆 | 数据可能有，但域差异大 | TACO/垃圾堆数据冷启动，真实无人机数据微调 |
| 井盖 | 公开数据较分散，且多为近景 | Roboflow/Kaggle 冷启动，真实路面图微调 |
| 水面油污 | 更偏分割/光谱异常 | 不建议纯 YOLO bbox |
| 水面植物 | 更偏分割/遥感/植被指数 | 分割优先 |
| 太阳能板缺陷 | 公开数据常是分类或红外分割 | 需要明确目标检测标注 |
| 林场违建识别 | 本质是变化检测 | 需要前后时相数据 |
| 非法偷盗识别 | 不是物体类别 | 红外人/车检测 + 入侵规则 |
| 非法垂钓 | 行为识别/规则 | 人/钓具/岸线 ROI + 真实数据 |

---

## 17. Agent 最终交付物

Agent 完成后应交付：

```text
/data/uav_detection_project/
  configs/
    *.yaml
  scripts/
    *.py
    *.sh
  yolo/
    m1_uav_rgb_general/
    m2_thermal/
    m3_smoke_fire/
    m4_ppe/
    m5_road_municipal/
    m6_water_env/
    m7_solar/
  runs/
    train/
    val/
  weights/
    m1_uav_rgb_general/best.pt
    m1_uav_rgb_general/best.onnx
    ...
  reports/
    final_model_inventory.md
    training_summary.md
    validation_summary.md
```

`final_model_inventory.md` 必须包含：

```text
模型名
覆盖 Excel 中哪些算法类别
训练数据来源
训练图片数
验证图片数
类别数
best.pt 路径
ONNX 路径
mAP50
mAP50-95
当前风险
下一步需要补充的数据
```

---

## 18. 强制注意事项

1. 不要把 OCR、变化检测、事件规则硬塞进普通目标检测模型。
2. 不要一个类别训练一个模型。
3. 不要所有 40 类混成一个模型。
4. 不要把红外和可见光强行混训，除非明确做多模态融合。
5. 不要把分类数据强行当检测数据。
6. 不要忽略许可证，尤其是 Roboflow、Kaggle、Mapillary、BDD100K 等。
7. 不要只看训练 mAP，必须保留固定验证集。
8. 无人机小目标场景建议 `imgsz=1024` 起步，推理阶段使用 SAHI。
9. 开源数据只是冷启动，最终效果必须依赖真实无人机巡检数据微调。
10. 下载失败、需要账号、需要人工链接的部分必须写入报告，不要假装完成。

---

## 19. 给 Agent 的最终任务

请按照本文档执行：

```text
1. 创建工程目录；
2. 安装依赖并检查 GPU；
3. 下载可命令行下载的数据；
4. 对需要人工凭证的数据写入报告；
5. 将不同格式标注转换为 YOLO；
6. 按 M1～M7 整理训练集；
7. 生成 data.yaml；
8. 先训练 M1、M3、M4、M5；
9. 数据足够时再训练 M2、M6、M7；
10. 验证模型；
11. 导出 best.pt 和 ONNX；
12. 输出完整报告。
```

第一阶段不要追求所有 40 类一次完成，优先完成可落地、数据来源明确的模型组：

```text
M1 可见光无人机通用检测
M3 烟火/焚烧检测
M4 工地 PPE 检测
M5 道路/市政检测
```

然后再推进：

```text
M2 红外检测
M6 水面/环保检测
M8 OCR/车牌识别
M7 光伏巡检
M10 林场违建变化检测
```


GitHub项目关联：Owner avatar
xingmu_model
公开
Start coding with Codespaces
Add a README file and start coding in a secure, configurable, and dedicated development environment.

Add collaborators to this repository
Search for people using their GitHub username or email address.

Quick setup — if you’ve done this kind of thing before
or	
https://github.com/FreddyHe/xingmu_model.git
Get started by creating a new file or uploading an existing file. We recommend every repository include a README, LICENSE, and .gitignore.

…or create a new repository on the command line
echo "# xingmu_model" >> README.md
git init
git add README.md
git commit -m "first commit"
git branch -M main
git remote add origin https://github.com/FreddyHe/xingmu_model.git
git push -u origin main
…or push an existing repository from the command line
git remote add origin https://github.com/FreddyHe/xingmu_model.git
git branch -M main
git push -u origin main