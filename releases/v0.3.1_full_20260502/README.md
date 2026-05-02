# Xingmu Model v0.3.1 Full Release

Generated: 2026-05-02 12:31:22 UTC

This release is the public-data cold-start full coverage baseline. It packages final M1-M7 artifacts, deploy metadata, model cards, and acceptance reports.

## Release Boundary

- Suitable for demos, algorithm integration, pre-labeling, and real-data collection bootstrap.
- Not recommended for direct production deployment.
- Real-scene field validation, hard negatives, and small manually corrected datasets are required before production claims.

## Final Models

| model | artifact_set | classes | status | mAP50 | mAP50-95 | pt | onnx |
| --- | --- | --- | --- | --- | --- | --- | --- |
| m1_uav_rgb_general | round31 | 7 | demo_ready_field_validation_required | 0.90992 | 0.71061 | weights/m1_uav_rgb_general/best.pt | weights/m1_uav_rgb_general/best.onnx |
| m2_thermal | round3 | 5 | demo_ready_field_validation_required | 0.81894 | 0.6163 | weights/m2_thermal/best.pt | weights/m2_thermal/best.onnx |
| m3_smoke_fire | formal | 2 | demo_ready_field_validation_required | 0.766 | 0.439 | weights/m3_smoke_fire/best.pt | weights/m3_smoke_fire/best.onnx |
| m4_ppe | formal | 3 | demo_ready_field_validation_required | 0.656 | 0.448 | weights/m4_ppe/best.pt | weights/m4_ppe/best.onnx |
| m5_road_municipal | round3 | 8 | demo_ready_field_validation_required | 0.67123 | 0.4205 | weights/m5_road_municipal/best.pt | weights/m5_road_municipal/best.onnx |
| m6_water_env | round3 | 8 | demo_ready_field_validation_required | 0.75577 | 0.49869 | weights/m6_water_env/best.pt | weights/m6_water_env/best.onnx |
| m7_solar | round31 | 5 | demo_ready_field_validation_required | 0.61696 | 0.35883 | weights/m7_solar/best.pt | weights/m7_solar/best.onnx |

## Integrity

Use `SHA256SUMS.txt` to verify model and metadata artifacts.
