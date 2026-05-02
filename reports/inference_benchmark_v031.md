# v0.3.1 Inference Benchmark

This benchmark uses the v0.3.1 full deploy registry and respects `configs/runtime_gpu.env` (`CUDA_VISIBLE_DEVICES=0`).

## Run Settings

| setting | value |
| --- | --- |
| warmup | 1 |
| iterations | 2 |
| backends | pt,onnx |
| device | 0 |
| synthetic_input | /root/autodl-fs/xingmu_model/work/benchmark_inputs/synthetic_1280x960.jpg |

## Results

| model | backend | imgsz | device | status | inference_ms | total_model_ms | fps | gpu_mem_peak_mb | onnx_providers | runtime_note | error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| m1_uav_rgb_general | pt | 1024 | 0 | ok | 12.965 | 21.35 | 46.84 | 1000 |  |  |  |
| m1_uav_rgb_general | pt | 640 | 0 | ok | 13.914 | 17.456 | 57.29 | 1018 |  |  |  |
| m1_uav_rgb_general | onnx | 1024 | cpu | ok | 279.221 | 285.673 | 3.5 | 1018 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |
| m1_uav_rgb_general | onnx | 640 | cpu | ok | 116.422 | 119.586 | 8.36 | 1018 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |
| m2_thermal | pt | 640 | 0 | ok | 12.801 | 15.852 | 63.08 | 1036 |  |  |  |
| m2_thermal | onnx | 640 | cpu | ok | 74.76 | 77.655 | 12.88 | 1036 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |
| m3_smoke_fire | pt | 960 | 0 | ok | 8.552 | 13.221 | 75.64 | 1054 |  |  |  |
| m3_smoke_fire | pt | 640 | 0 | ok | 9.082 | 11.441 | 87.41 | 1068 |  |  |  |
| m3_smoke_fire | onnx | 960 | cpu | ok | 143.988 | 151.31 | 6.61 | 1068 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |
| m3_smoke_fire | onnx | 640 | cpu | ok | 57.942 | 60.324 | 16.58 | 1068 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |
| m4_ppe | pt | 960 | 0 | ok | 8.822 | 14.587 | 68.55 | 1070 |  |  |  |
| m4_ppe | pt | 640 | 0 | ok | 8.967 | 11.924 | 83.87 | 1070 |  |  |  |
| m4_ppe | onnx | 960 | cpu | ok | 141.603 | 147.361 | 6.79 | 1070 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |
| m4_ppe | onnx | 640 | cpu | ok | 68.233 | 70.992 | 14.09 | 1070 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |
| m5_road_municipal | pt | 1024 | 0 | ok | 11.915 | 17.113 | 58.43 | 1198 |  |  |  |
| m5_road_municipal | pt | 640 | 0 | ok | 11.058 | 13.359 | 74.85 | 1198 |  |  |  |
| m5_road_municipal | onnx | 1024 | cpu | ok | 268.673 | 276.659 | 3.61 | 1198 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |
| m5_road_municipal | onnx | 640 | cpu | ok | 129.341 | 134.7 | 7.42 | 1198 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |
| m6_water_env | pt | 1024 | 0 | ok | 10.931 | 16.403 | 60.97 | 1198 |  |  |  |
| m6_water_env | pt | 640 | 0 | ok | 11.548 | 14.245 | 70.2 | 1222 |  |  |  |
| m6_water_env | onnx | 1024 | cpu | ok | 272.629 | 278.599 | 3.59 | 1222 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |
| m6_water_env | onnx | 640 | cpu | ok | 121.297 | 123.672 | 8.09 | 1222 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |
| m7_solar | pt | 1024 | 0 | ok | 9.365 | 15.016 | 66.59 | 1234 |  |  |  |
| m7_solar | pt | 640 | 0 | ok | 9.53 | 12.072 | 82.84 | 1246 |  |  |  |
| m7_solar | onnx | 1024 | cpu | ok | 153.548 | 172.987 | 5.78 | 1246 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |
| m7_solar | onnx | 640 | cpu | ok | 63.64 | 66.571 | 15.02 | 1246 | TensorrtExecutionProvider;CUDAExecutionProvider;CPUExecutionProvider | libcudnn.so.9 missing; ONNX benchmark forced to CPU |  |

## Notes

- FPS is computed from Ultralytics preprocess + inference + postprocess timing where available.
- ONNX may run on CPU if only CPU onnxruntime is installed; the actual device column records that fallback.
- In this environment, ONNX is forced to CPU when `libcudnn.so.9` is not available, even if CUDA providers are listed.
- Synthetic input is used so benchmark can run without relying on private customer images.
