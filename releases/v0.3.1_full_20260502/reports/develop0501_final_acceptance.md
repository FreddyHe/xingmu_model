# develop0501 Final Acceptance

Generated: 2026-05-01 22:46:41 UTC

## Completed Items

| item | status | evidence |
| --- | --- | --- |
| v0.3 release freeze | done | releases/v0.3_round3_20260501 |
| v0.3 final class coverage | done | reports/v03_class_coverage_final.md |
| M1 vehicle diagnosis | done | reports/m1_vehicle_taxonomy_diagnosis.md |
| M7 Round3.1 data report | done | reports/m7_round31_data_report.md |
| M7 Round3.1 training/export | done | weights/m7_solar/round31 |
| deploy v0.3 config | done | deploy/v0.3_round3 |
| deploy v0.3.1 M7 addendum | done | deploy/v0.3_round31 |
| secret scan | pass | no exact secret hits outside configs/local_credentials.env |

## M7 Round3.1 Metrics

| epochs_logged | best_epoch | best_mAP50 | best_mAP50-95 | last_epoch | last_mAP50 | last_mAP50-95 |
| --- | --- | --- | --- | --- | --- | --- |
| 100 | 62 | 0.61696 | 0.35883 | 100 | 0.60289 | 0.35673 |

## M7 Artifacts

| file | path | exists | bytes | sha256_for_model_artifacts |
| --- | --- | --- | --- | --- |
| best.pt | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/best.pt | True | 19242131 | a9b9f87779e6e8334a004983441a74e6708d8b455c82ad7798c5ad3acf215c42 |
| last.pt | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/last.pt | True | 19242131 | f329b2a847f45719d91ab90a7a4ef15e2c1bac275440736ba2d2906ab3ba2650 |
| best.onnx | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/best.onnx | True | 38205982 | c16c21d7f49d00a148aa627a674415aa2b5dc232986a8050bf80f2f81fdfbf72 |
| data.yaml | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/data.yaml | True | 187 |  |
| classes.txt | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/classes.txt | True | 64 |  |
| results.csv | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/results.csv | True | 16358 |  |
| args.yaml | /root/autodl-fs/xingmu_model/weights/m7_solar/round31/args.yaml | True | 1733 |  |

## Remaining Boundaries

- M1 `vehicle` remains unsupported in v0.3 until the taxonomy choice in `reports/m1_vehicle_taxonomy_diagnosis.md` is implemented.
- M7 Round3.1 improves shadow/soiling cold-start coverage, but remains `demo_only` until field validation because validation data is still public-source mixed-domain data.
- Roboflow sources that failed are listed in `reports/m7_round31_need_user_action.md`.
