# v0.3.1 Full Release Acceptance

Generated: 2026-05-02 12:31:21 UTC

## Summary

v0.3.1 is a public-data cold-start complete coverage baseline. It is ready for demos, model routing tests, one-click inference, pre-labeling, and real-data collection. It is not approved as an unrestricted production model set.

## Final Artifacts

| model | artifact_set | best.pt | best.onnx | class_count | all_classes_supported | mAP50 | mAP50-95 | demo_status | field_validation_required |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| m1_uav_rgb_general | round31 | True | True | 7 | True | 0.90992 | 0.71061 | demo-ready | yes |
| m2_thermal | round3 | True | True | 5 | True | 0.81894 | 0.6163 | demo-ready | yes |
| m3_smoke_fire | formal | True | True | 2 | True | 0.766 | 0.439 | demo-ready | yes |
| m4_ppe | formal | True | True | 3 | True | 0.656 | 0.448 | demo-ready | yes |
| m5_road_municipal | round3 | True | True | 8 | True | 0.67123 | 0.4205 | demo-ready | yes |
| m6_water_env | round3 | True | True | 8 | True | 0.75577 | 0.49869 | demo-ready | yes |
| m7_solar | round31 | True | True | 5 | True | 0.61696 | 0.35883 | demo-ready | yes |

## TensorRT

- TensorRT runtime not available: no trtexec and no importable tensorrt module
- PT and ONNX are the released deployable artifacts.

## Inference Runtime

- ONNX Runtime providers: TensorrtExecutionProvider, CUDAExecutionProvider, CPUExecutionProvider; cuDNN9 missing, ONNX benchmark/runtime forces CPU to avoid silent CUDA fallback
- Unified CLI: `scripts/predict_scenario.py`.
- Benchmark report: `reports/inference_benchmark_v031.md` and `reports/inference_benchmark_v031.csv`.
- Demo example report: `reports/model_zoo_demo_examples_v031.md`.
- Model Zoo platform: `platform/inference_service/app.py` + `platform/frontend/`.
- Local server command: `uvicorn app:app --app-dir platform/inference_service --host 0.0.0.0 --port 18080`.

## Secret Scan

| status | hits |
| --- | --- |
| pass | no exact secret hits outside configs/local_credentials.env |

## Next Stage

- Collect real business images/videos for each scenario.
- Run field validation per model and per class.
- Add hard negative images from false positives.
- Use model outputs for pre-labeling, then apply small manual corrections.
- Fine-tune only after the corrected field validation set is stable.
