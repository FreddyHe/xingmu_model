# develop0501 Remaining Work And Monitor

Generated: 2026-05-02 UTC

## Execution Status

| area | status | evidence |
| --- | --- | --- |
| v0.3 release freeze | complete | `releases/v0.3_round3_20260501` |
| v0.3 class coverage | complete | `reports/v03_class_coverage_final.md` |
| M1 vehicle taxonomy diagnosis | complete | `reports/m1_vehicle_taxonomy_diagnosis.md` |
| M7 Round3.1 data acquisition/remap | complete | `reports/m7_round31_data_report.md` |
| M7 Round3.1 training/export | complete | `weights/m7_solar/round31/best.pt`, `weights/m7_solar/round31/best.onnx` |
| v0.3 deploy config | complete | `deploy/v0.3_round3` |
| M7 v0.3.1 deploy addendum | complete | `deploy/v0.3_round31` |
| final acceptance | complete | `reports/develop0501_final_acceptance.md` |

## Current Model Position

| model | current artifact | status | remaining boundary |
| --- | --- | --- | --- |
| M1 UAV RGB general | `weights/m1_uav_rgb_general/round3` | trained/exported | Generic `vehicle` remains unsupported until taxonomy is chosen. |
| M2 thermal | `weights/m2_thermal/round3` | trained/exported | No develop0501 blocker. Optional future data enhancement only. |
| M3 smoke/fire | `weights/m3_smoke_fire/formal` | retained/exported | No develop0501 blocker. |
| M4 PPE | `weights/m4_ppe/formal` | retained/exported | No develop0501 blocker. |
| M5 road/municipal | `weights/m5_road_municipal/round3` | trained/exported | No develop0501 blocker. Optional future data enhancement only. |
| M6 water/environment | `weights/m6_water_env/round3` | trained/exported | No develop0501 blocker. Optional future data enhancement only. |
| M7 solar | `weights/m7_solar/round31` | trained/exported | Demo-only until field validation; Round3.1 public-source data improved shadow/soiling. |

## M7 Round3.1 Result

| metric | value |
| --- | --- |
| epochs | 100 |
| best epoch | 62 |
| best mAP50 | 0.61696 |
| best mAP50-95 | 0.35883 |
| last epoch mAP50 | 0.60289 |
| last epoch mAP50-95 | 0.35673 |

Class coverage after Round3.1:

| class | total boxes | val boxes | status |
| --- | --- | --- | --- |
| solar_panel | 11529 | 1239 | supported |
| panel_damage | 6724 | 607 | supported |
| panel_soiling | 14723 | 1324 | supported |
| hotspot | 14718 | 1425 | supported |
| shadow | 1134 | 99 | supported |

## Items Not Safe To Continue Automatically

| item | reason | required user support |
| --- | --- | --- |
| M1 taxonomy implementation | `vehicle` conflicts with fine-grained `car/truck/bus/engineering_vehicle/dump_truck`; the current document required diagnosis first, not immediate retraining. | Choose coarse M1 mapping or fine M1 without generic vehicle. |
| M1 round31 retraining | Depends on the taxonomy choice above. | Approve Plan A or Plan B from `reports/m1_vehicle_taxonomy_diagnosis.md`. |
| Failed M7 Roboflow candidates | Some workspace/project/version IDs were inaccessible or unavailable through API. | Provide valid Roboflow Universe URL/version, project access, or YOLO bbox/segmentation export archives. |
| TensorRT engine export | develop0501 explicitly kept PT/ONNX and did not require TensorRT. | Confirm TensorRT environment and deployment requirement if engine export is needed later. |

## Monitor Snapshot

At the end of this pass there were no active Xingmu training or export processes. The project single-GPU policy remains:

```text
CUDA_VISIBLE_DEVICES=0
YOLO_DEVICE=0
XINGMU_ALLOWED_HOST_GPU=0
XINGMU_GPU_POLICY=single-host-gpu-0-only
```

The credential scan in `reports/develop0501_final_acceptance.md` passes: no exact Kaggle/Roboflow secret values were found outside `configs/local_credentials.env`.
