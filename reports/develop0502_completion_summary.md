# develop0502 Completion Summary

Generated: 2026-05-02

## Scope Completed

- Froze the final v0.3.1 model set:
  - M1: `weights/m1_uav_rgb_general/round31`
  - M2: `weights/m2_thermal/round3`
  - M3: `weights/m3_smoke_fire/formal`
  - M4: `weights/m4_ppe/formal`
  - M5: `weights/m5_road_municipal/round3`
  - M6: `weights/m6_water_env/round3`
  - M7: `weights/m7_solar/round31`
- Generated standalone deploy configuration under `deploy/v0.3.1_full/`.
- Generated full release package under `releases/v0.3.1_full_20260502/`.
- Added unified scenario/model inference CLI: `scripts/predict_scenario.py`.
- Added inference benchmark CLI: `scripts/benchmark_inference.py`.
- Added verified model zoo example builder: `scripts/build_demo_examples.py`.
- Added FastAPI + static frontend demo platform:
  - `platform/inference_service/app.py`
  - `platform/frontend/index.html`
  - `platform/frontend/styles.css`
  - `platform/frontend/app.js`
  - `platform/README.md`

## Key Outputs

| item | path |
| --- | --- |
| full deploy registry | `deploy/v0.3.1_full/model_registry.yaml` |
| class map | `deploy/v0.3.1_full/class_map.json` |
| threshold config | `deploy/v0.3.1_full/threshold_config.yaml` |
| scenario router | `deploy/v0.3.1_full/scenario_router.yaml` |
| model cards | `deploy/v0.3.1_full/model_cards/` |
| release package | `releases/v0.3.1_full_20260502/` |
| release acceptance | `reports/v031_release_acceptance.md` |
| benchmark | `reports/inference_benchmark_v031.md` |
| benchmark CSV | `reports/inference_benchmark_v031.csv` |
| demo examples report | `reports/model_zoo_demo_examples_v031.md` |
| this summary | `reports/develop0502_completion_summary.md` |

## Verification

- `python3 -m py_compile` passed for the new runtime scripts and FastAPI app.
- `scripts/predict_scenario.py` was tested with an M1 vehicle example and produced annotated image, YOLO label, JSON, and `summary.csv`.
- `scripts/benchmark_inference.py --warmup 1 --iterations 2` ran PT and ONNX for M1-M7.
- `scripts/build_demo_examples.py --topk 2 --max-candidates 80 --backend pt` produced verified examples for every released class:
  - M1: 7/7 classes
  - M2: 5/5 classes
  - M3: 2/2 classes
  - M4: 3/3 classes
  - M5: 8/8 classes
  - M6: 8/8 classes
  - M7: 5/5 classes
- FastAPI demo platform passed:
  - `GET /healthz`
  - `GET /api/model-demo/models`
  - `POST /api/model-demo/predict`

## Runtime Notes

- GPU policy remains single-card only: `configs/runtime_gpu.env` sets `CUDA_VISIBLE_DEVICES=0`.
- PT inference runs on logical device `0`.
- ONNX Runtime has CUDA/TensorRT providers listed, but `libcudnn.so.9` is missing in this container. The project runtime now forces ONNX inference to CPU in this case to avoid ambiguous CUDA fallback.
- TensorRT engine export is not part of this release because `trtexec` and importable TensorRT runtime are not available.

## Local Demo Server

The demo server is running on:

```text
http://127.0.0.1:18080/
```

Manual start command:

```bash
set -a
source configs/runtime_gpu.env
set +a
uvicorn app:app --app-dir platform/inference_service --host 0.0.0.0 --port 18080
```

## Release Boundary

v0.3.1 is a public-data cold-start full coverage baseline. It is suitable for demos, integration testing, pre-labeling, and real-data collection bootstrap. Direct production deployment still requires real-scene field validation, hard negatives, and manually corrected validation samples.
