# v0.3 Round3.1 Deploy Addendum

Generated: 2026-05-02 09:15:15 UTC

This addendum updates M1 Plan A and M7 Round3.1 artifacts. The base v0.3 deployment configuration remains inherited from `deploy/v0.3_round3`.

## Included Artifact Sets

| model | artifact_set | pt | onnx | status |
| --- | --- | --- | --- | --- |
| m1_uav_rgb_general | round31 | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/best.pt | /root/autodl-fs/xingmu_model/weights/m1_uav_rgb_general/round31/best.onnx | trained_field_validation_required |
| m7_solar | round31 | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/best.pt | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/best.onnx | demo_only_field_validation_required |

## Runtime Policy

Use one visible GPU only: source `configs/runtime_gpu.env` before validation, export, or service tests.

TensorRT engine is not part of this addendum unless a TensorRT runtime is explicitly available and separately validated.
