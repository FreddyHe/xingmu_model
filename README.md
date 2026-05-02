# xingmu_model

基于 `kaifa.md` 的无人机场景目标检测工程骨架。当前项目把 40 个业务算法拆为 7 个 YOLO 检测模型组、1 个 OCR/车牌方向、1 个事件规则层和 1 个变化检测方向，避免“一类一个模型”或“40 类混训一个模型”。

## 目录

```text
configs/   类别映射、YOLO data.yaml、40 场景到模型组映射、事件规则示例
scripts/   环境检查、下载计划、格式转换、拆分、统计、可视化、训练、验证导出
yolo/      M1-M7 的 YOLO 数据集目录
raw/       原始数据下载目录
work/      中间转换目录
runs/      YOLO 训练和验证输出
weights/   统一权重归档目录
reports/   环境、下载、数据统计、训练、验证和最终模型清单报告
docs/      规则层等设计文档
```

## 快速检查

```bash
cd /root/autodl-fs/xingmu_model
python3 scripts/bootstrap_project.py
python3 scripts/env_check.py --print
python3 scripts/scene_coverage_report.py
```

当前机器已检测到 CUDA 和 RTX 4090；如果报告里有缺失依赖，执行：

```bash
python3 -m pip install -r requirements.txt
```

## v0.3.1 Full Release

当前已冻结公开数据冷启动完整覆盖版：

```text
deploy/v0.3.1_full/
releases/v0.3.1_full_20260502/
reports/v031_release_acceptance.md
reports/develop0502_completion_summary.md
```

统一推理：

```bash
python3 scripts/predict_scenario.py \
  --scenario m1_uav_rgb_general \
  --source /path/to/image_or_dir_or_video \
  --output runs/demo/m1_test \
  --backend pt
```

本地模型展示平台：

```bash
set -a
source configs/runtime_gpu.env
set +a
uvicorn app:app --app-dir platform/inference_service --host 0.0.0.0 --port 18080
```

访问 `http://127.0.0.1:18080/`。本版本适合演示、联调、预标注和真实数据采集前 baseline；生产上线前仍需要真实场景 field validation、hard negative 和少量人工修正数据。

## 下载数据

默认只生成下载计划和需要人工处理的凭证/链接清单：

```bash
python3 scripts/download_datasets.py
```

实际下载命令行可访问的数据：

```bash
python3 scripts/download_datasets.py --execute
```

COCO、RDD、IWHR、TACO 等大体量数据默认跳过，需要显式允许：

```bash
python3 scripts/download_datasets.py --sources coco2017 rdd2022 iwhr taco_zenodo --execute --include-large
```

Open Images 子集使用 FiftyOne：

```bash
python3 scripts/download_openimages_subset.py
```

## 标注转换

VOC XML：

```bash
python3 scripts/voc_to_yolo.py \
  --xml-dir raw/hardhat/annotations \
  --image-dir raw/hardhat/images \
  --out-label-dir work/hardhat/labels \
  --out-image-dir work/hardhat/images \
  --class-map person:0,head:1,helmet:2
```

VisDrone：

```bash
python3 scripts/visdrone_to_yolo.py \
  --image-dir raw/visdrone/VisDrone2019-DET-train/images \
  --anno-dir raw/visdrone/VisDrone2019-DET-train/annotations \
  --out-label-dir work/visdrone/labels \
  --out-image-dir work/visdrone/images
```

COCO 过滤：

```bash
python3 scripts/coco_filter_to_yolo.py \
  --coco-json raw/coco/annotations/instances_train2017.json \
  --image-dir raw/coco/train2017 \
  --out-image-dir work/coco_m1/images \
  --out-label-dir work/coco_m1/labels \
  --category-map person:0,car:2,truck:3,bus:4,boat:5
```

合并拆分到模型组：

```bash
python3 scripts/split_yolo_dataset.py \
  --src-image-dirs work/visdrone/images work/coco_m1/images \
  --src-label-dirs work/visdrone/labels work/coco_m1/labels \
  --out-dir yolo/m1_uav_rgb_general \
  --dedupe
```

## 质量检查

```bash
python3 scripts/dataset_stats.py
python3 scripts/visualize_yolo_samples.py --models m1_uav_rgb_general m3_smoke_fire m4_ppe m5_road_municipal --samples 100
```

报告输出到 `reports/dataset_statistics.md`、`reports/class_distribution.md` 和 `reports/visual_check/`。

## 训练、验证和导出

训练脚本默认是 dry-run，只写入计划并检查数据量：

```bash
python3 scripts/train_yolo.py
```

数据准备好后启动第一阶段训练：

```bash
python3 scripts/train_yolo.py --execute --models m1_uav_rgb_general m3_smoke_fire m4_ppe m5_road_municipal
```

验证并导出 ONNX：

```bash
python3 scripts/validate_export.py --execute --models m1_uav_rgb_general m3_smoke_fire m4_ppe m5_road_municipal
```

## 事件规则层

M9 规则层见 `docs/m9_event_rules.md`，示例配置在 `configs/event_rules.example.yaml`。
