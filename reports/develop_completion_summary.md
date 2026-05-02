# Develop Completion Summary

Generated: 2026-04-28 23:45:02 UTC

## Completed Work

- Frozen v0.1 baseline release artifacts under `releases/v0.1_baseline_20260428`.
- Wrote class-level v0.1 diagnosis in `reports/class_level_diagnosis.md`.
- Downloaded, inspected, selected, remapped, split, and counted Round2 datasets for M2/M5/M6/M7.
- Preserved 3-epoch smoke-test results separately from formal training.
- Ran formal Round2 training with `batch=16` for M2/M5/M6/M7 without overwriting v0.1 formal artifacts.
- Validated/exported deployable PT and ONNX artifacts where trained weights are present.

## Training Outcome

| model | run_name | epochs_completed | best_epoch | best_mAP50 | best_mAP50-95 | best.pt | last.pt | onnx |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| m1_uav_rgb_general | m1_uav_rgb_general | 3 | 3 | 0.524 | 0.340 | True | True | True |
| m2_thermal | round2_m2_thermal | 100 | 98 | 0.789 | 0.552 | True | True | True |
| m3_smoke_fire | formal_m3_smoke_fire | 80 | 75 | 0.766 | 0.439 | True | True | True |
| m4_ppe | formal_m4_ppe | 80 | 26 | 0.656 | 0.448 | True | True | True |
| m5_road_municipal | round2_m5_road_municipal | 100 | 36 | 0.506 | 0.248 | True | True | True |
| m6_water_env | round2_m6_water_env | 100 | 78 | 0.558 | 0.393 | True | True | True |
| m7_solar | round2_m7_solar | 100 | 80 | 0.634 | 0.383 | True | True | True |

## Remaining Data Gaps And Quality Notes

| model | sample_gap | quality_note |
| --- | --- | --- |
| m1_uav_rgb_general | zero: vehicle, engineering_vehicle, excavator, dump_truck, vendor_cart; low: boat=424 | Previous retained model; no Round2 retraining was requested for M1, and several configured classes still have no direct class coverage. |
| m2_thermal | zero: thermal_boat; low: thermal_hotspot=547 | Thermal boat remains absent; person/vehicle coverage is strong but mixed across HIT-UAV and FLIR domains. |
| m3_smoke_fire | no class under 600 boxes | Demo-ready for smoke/fire; add field hard negatives if false positives appear in deployment scenes. |
| m4_ppe | no class under 600 boxes | Head/helmet are strong; person class is not an acceptance target in the frozen v0.1 diagnosis. |
| m5_road_municipal | zero: vehicle; very_low: traffic_marking=30; low: road_debris=530 | Round2 is broader than v0.1, but vehicle is still absent and traffic_marking remains too small; validation peaked early, so watch overfit/source noise. |
| m6_water_env | zero: person; very_low: floating_debris=88, garbage_bag=8, construction_waste=2 | Oil spill, aquatic plant and boat are now represented; person is absent and debris subtypes are still weak. |
| m7_solar | low: shadow=110 | Whole-panel and defect coverage improved; shadow remains low and snow-to-soiling mapping is a known semantic compromise. |

## Follow-up Inputs Needed

- See `reports/need_user_action.md` and `reports/round2_need_user_action.md` for the remaining data support required from the user.
- Highest priority remains thermal boat data for M2, road/UAV vehicle data for M5, water-scene person data for M6, and additional solar shadow/true soiling bbox data for M7.
