# develop_2.md Completion Summary

Generated: 2026-05-01 02:49:02 UTC

## Completed Engineering Work

- Frozen Round2 artifacts under `releases/v0.2_round2_20260428` with checksums.
- Generated class-level v0.2 acceptance and v0.3 pre-Round3 coverage reports.
- Added Round3 dataset pipeline for Roboflow/Kaggle probing, conversion, merge, activation, and reports.
- Added M5/M6, M2/M7, and M1 Round3 data batches without overwriting v0.2 artifacts.
- Kept M3/M4 out of Round3 retraining because `develop_2.md` did not identify missing classes for them.
- Export/inventory docs are regenerated after each completed Round3 validation/export pass.

## Current Training Status

| model | round3_status | artifact_set | mAP50 | mAP50-95 | decision |
| --- | --- | --- | --- | --- | --- |
| m1_uav_rgb_general | trained | round3 | 0.773 | 0.58 | eligible: added engineering_vehicle/excavator/dump_truck/vendor_cart/boat coverage >= 200 boxes |
| m2_thermal | trained | round3 | 0.818 | 0.616 | eligible: added thermal_boat coverage >= 200 boxes |
| m3_smoke_fire | not_run | formal |  |  | not retrained: no Round3 missing-class target in develop_2.md |
| m4_ppe | not_run | formal |  |  | not retrained: no Round3 missing-class target in develop_2.md |
| m5_road_municipal | trained | round3 | 0.671 | 0.421 | eligible: added vehicle/traffic_marking/road_debris coverage >= 200 boxes |
| m6_water_env | trained | round3 | 0.755 | 0.498 | eligible: added person/floating_debris/garbage_bag/construction_waste coverage >= 200 boxes |
| m7_solar | not_run | round2 |  |  | not trained: shadow remains below the 200-box Round3 training threshold and true soiling needs more bbox data |

## Current Round3 Decisions

| model | decision |
| --- | --- |
| m1_uav_rgb_general | eligible: added engineering_vehicle/excavator/dump_truck/vendor_cart/boat coverage >= 200 boxes |
| m2_thermal | eligible: added thermal_boat coverage >= 200 boxes |
| m3_smoke_fire | not retrained: no Round3 missing-class target in develop_2.md |
| m4_ppe | not retrained: no Round3 missing-class target in develop_2.md |
| m5_road_municipal | eligible: added vehicle/traffic_marking/road_debris coverage >= 200 boxes |
| m6_water_env | eligible: added person/floating_debris/garbage_bag/construction_waste coverage >= 200 boxes |
| m7_solar | not trained: shadow remains below the 200-box Round3 training threshold and true soiling needs more bbox data |

## Output Documents

- `reports/final_model_inventory_v03.md`
- `reports/v03_class_coverage_after_round3.md`
- `reports/round3_need_user_action.md`
- `reports/round3_training_summary*.md`
- `reports/round3_validation_summary*.md`

## Post-run Verification

- Final monitor status: `all_required_models_trained_and_exported=True`, `active_round3_processes=0`.
- GPU policy used during training: single host GPU 0 only, configured in `configs/runtime_gpu.env` and `configs/gpu_policy.md`.
- Exported Round3 artifacts exist for M1, M2, M5, and M6: `best.pt`, `last.pt`, `best.onnx`, `data.yaml`, `classes.txt`, and `results.csv`.
- Credential cleanup: real Kaggle/Roboflow values are retained only in `configs/local_credentials.env` with mode `600`; reports/logs were sanitized after the run.
