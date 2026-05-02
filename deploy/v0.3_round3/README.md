# v0.3 Round3 Deploy Config

Generated: 2026-05-01 14:16:25 UTC

This directory contains deployment-prep metadata only. It does not start services and does not export TensorRT engines.

## Files

- `model_registry.yaml`: artifact paths, image sizes, metrics, and model-level deployment status.
- `threshold_config.yaml`: default and per-class confidence recommendations.
- `class_map.json`: class-level support status from `reports/v03_class_coverage_final.md`.

## Status Notes

- `production_candidate` means the model can proceed to controlled field validation, not unrestricted production.
- `demo_only` means useful for demos or internal evaluation with manual review.
- `cold_start` means core gaps remain; M7 is cold-start because `shadow` is very weak.
- `not_supported` classes use high confidence placeholders and must not be claimed as supported.

TensorRT is intentionally not generated for v0.3; PT and ONNX are the deployable artifacts for this checkpoint.
