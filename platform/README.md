# Xingmu Model Zoo Demo Platform

This platform is a local demo surface for the `v0.3.1_full` release. It reads:

- `deploy/v0.3.1_full/model_registry.yaml`
- `deploy/v0.3.1_full/threshold_config.yaml`
- `deploy/v0.3.1_full/scenario_router.yaml`
- `platform/platform_data/demo_examples/index.json`

Run it from the project root:

```bash
set -a
source configs/runtime_gpu.env
set +a
uvicorn app:app --app-dir platform/inference_service --host 0.0.0.0 --port 18080
```

Open:

```text
http://127.0.0.1:18080/
```

Generate verified class examples before demo use:

```bash
python3 scripts/build_demo_examples.py --topk 2 --max-candidates 80 --backend pt
```

The generated example images and ad hoc inference uploads live under `platform/platform_data/` and are not meant to be committed.
