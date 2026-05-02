# GPU Runtime Policy

Generated: 2026-04-30 03:42:12 UTC

The server has 3 NVIDIA GeForce RTX 4090 GPUs available. For this project, training and export commands must use only one host GPU:

| setting | value |
| --- | --- |
| allowed host GPU | `0` |
| CUDA visibility | `CUDA_VISIBLE_DEVICES=0` |
| YOLO logical device | `device=0` |
| policy file | `configs/runtime_gpu.env` |

With `CUDA_VISIBLE_DEVICES=0`, the process can only see host GPU 0, so YOLO `device=0` refers to that single visible card. Do not use `device=0,1`, `device=0,1,2`, or unset `CUDA_VISIBLE_DEVICES` for this project unless the policy is intentionally changed later.

All resumed Round3 training, validation, export, and runner commands should source or equivalent this policy before execution:

```bash
cd /root/autodl-fs/xingmu_model
set -a
source configs/runtime_gpu.env
set +a
```
