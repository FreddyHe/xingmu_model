# Class Level Diagnosis

Generated: 2026-04-28

This report diagnoses the frozen v0.1 baseline by class, not only by total mAP. Metrics are from the formal validation logs under `logs/val_formal_*.log` plus the existing M1 validation log. Sample counts are validation images/instances reported by Ultralytics.

Acceptance rule used here:

- `accept`: validation instances >= 100, recall >= 0.50, and AP50 >= 0.50.
- `limited_accept`: useful demo behavior, but one of validation count, recall, AP50, or AP50-95 is still weak.
- `reject_round2_required`: missing/too few validation instances or near-zero recall/AP; needs Round2 data before product acceptance.

## M1 Visible-Light UAV General

Run: `runs/train/m1_uav_rgb_general`

Artifacts checked: `results.csv`, `confusion_matrix.png`, `BoxPR_curve.png`, `BoxF1_curve.png`, `val_batch*_labels.jpg`, `val_batch*_pred.jpg`.

| class | val_images | val_instances | precision | recall | AP50 | AP50-95 | acceptance | diagnosis |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| person | 897 | 12874 | 0.693 | 0.477 | 0.536 | 0.247 | limited_accept | AP50 is usable, recall and AP50-95 are weak for small UAV targets. |
| vehicle | 0 | 0 |  |  |  |  | reject_round2_required | Configured class has no validation samples. |
| car | 739 | 16079 | 0.813 | 0.748 | 0.791 | 0.533 | accept | Best-covered M1 class. |
| truck | 619 | 4265 | 0.653 | 0.514 | 0.574 | 0.402 | accept | Usable, but AP50-95 still moderate. |
| bus | 221 | 593 | 0.710 | 0.614 | 0.642 | 0.489 | accept | Usable demo class. |
| boat | 11 | 63 | 0.386 | 0.016 | 0.080 | 0.035 | reject_round2_required | Validation count and recall are too low. |
| engineering_vehicle | 0 | 0 |  |  |  |  | reject_round2_required | Configured class has no validation samples. |
| excavator | 0 | 0 |  |  |  |  | reject_round2_required | Configured class has no validation samples. |
| dump_truck | 0 | 0 |  |  |  |  | reject_round2_required | Configured class has no validation samples. |
| vendor_cart | 0 | 0 |  |  |  |  | reject_round2_required | Configured class has no validation samples. |

## M2 Thermal

Run: `runs/train/formal_m2_thermal`

Artifacts checked: `results.csv`, `confusion_matrix.png`, `BoxPR_curve.png`, `BoxF1_curve.png`, `val_batch*_labels.jpg`, `val_batch*_pred.jpg`.

| class | val_images | val_instances | precision | recall | AP50 | AP50-95 | acceptance | diagnosis |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| thermal_person | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |
| thermal_vehicle | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |
| thermal_boat | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |
| thermal_hotspot | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |
| thermal_fire | 502 | 1567 | 0.931 | 0.941 | 0.960 | 0.793 | accept | Strong thermal-fire model; must not be described as full thermal person/vehicle/boat coverage. |

## M3 Smoke/Fire

Run: `runs/train/formal_m3_smoke_fire`

Artifacts checked: `results.csv`, `confusion_matrix.png`, `BoxPR_curve.png`, `BoxF1_curve.png`, `val_batch*_labels.jpg`, `val_batch*_pred.jpg`.

| class | val_images | val_instances | precision | recall | AP50 | AP50-95 | acceptance | diagnosis |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| smoke | 2164 | 2418 | 0.822 | 0.748 | 0.817 | 0.491 | accept | Good demo candidate; AP50-95 suggests localization can still improve. |
| fire | 1185 | 3025 | 0.734 | 0.632 | 0.715 | 0.386 | accept | Usable demo class; add hard negatives for field false-positive control. |

## M4 PPE

Run: `runs/train/formal_m4_ppe`

Artifacts checked: `results.csv`, `confusion_matrix.png`, `BoxPR_curve.png`, `BoxF1_curve.png`, `val_batch*_labels.jpg`, `val_batch*_pred.jpg`.

| class | val_images | val_instances | precision | recall | AP50 | AP50-95 | acceptance | diagnosis |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| person | 32 | 101 | 0.066 | 0.059 | 0.020 | 0.010 | reject_round2_required | Person boxes are not usable; do not use person as an acceptance target for M4. |
| head | 256 | 1339 | 0.879 | 0.959 | 0.963 | 0.659 | accept | Strong head detector. |
| helmet | 1297 | 3913 | 0.923 | 0.972 | 0.985 | 0.675 | accept | Strong helmet detector. |

## M5 Road/Municipal

Run: `runs/train/formal_m5_road_municipal`

Artifacts checked: `results.csv`, `confusion_matrix.png`, `BoxPR_curve.png`, `BoxF1_curve.png`, `val_batch*_labels.jpg`, `val_batch*_pred.jpg`.

| class | val_images | val_instances | precision | recall | AP50 | AP50-95 | acceptance | diagnosis |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| pothole | 368 | 772 | 0.729 | 0.641 | 0.674 | 0.342 | accept | Usable cold-start class. |
| crack | 496 | 833 | 0.649 | 0.533 | 0.557 | 0.269 | accept | Usable cold-start class; localization quality remains moderate. |
| road_damage | 2 | 2 | 0.132 | 0.500 | 0.495 | 0.126 | reject_round2_required | Too few validation samples; metric is not reliable. |
| road_debris | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |
| manhole | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |
| traffic_marking | 9 | 9 | 0.638 | 0.203 | 0.152 | 0.050 | reject_round2_required | Too few samples and weak recall/AP. |
| waterlogging | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |
| vehicle | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |

## M6 Water/Environment

Run: `runs/train/formal_m6_water_env`

Artifacts checked: `results.csv`, `confusion_matrix.png`, `BoxPR_curve.png`, `BoxF1_curve.png`, `val_batch*_labels.jpg`, `val_batch*_pred.jpg`.

| class | val_images | val_instances | precision | recall | AP50 | AP50-95 | acceptance | diagnosis |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| floating_debris | 5 | 14 | 1.000 | 0.000 | 0.000 | 0.000 | reject_round2_required | Too few samples; detector is not finding the class. |
| floating_trash | 499 | 649 | 0.882 | 0.797 | 0.844 | 0.697 | accept | Strongest M6 class; current model is mainly a floating-trash detector. |
| garbage_bag | 1 | 1 | 1.000 | 0.000 | 0.000 | 0.000 | reject_round2_required | Too few samples; no recall. |
| construction_waste | 0 | 0 |  |  |  |  | reject_round2_required | No usable validation samples. |
| oil_spill | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |
| aquatic_plant | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |
| boat | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |
| person | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |

## M7 Solar

Run: `runs/train/formal_m7_solar`

Artifacts checked: `results.csv`, `confusion_matrix.png`, `BoxPR_curve.png`, `BoxF1_curve.png`, `val_batch*_labels.jpg`, `val_batch*_pred.jpg`.

| class | val_images | val_instances | precision | recall | AP50 | AP50-95 | acceptance | diagnosis |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| solar_panel | 0 | 0 |  |  |  |  | reject_round2_required | Missing whole-panel bbox data. |
| panel_damage | 38 | 87 | 0.474 | 0.184 | 0.188 | 0.108 | reject_round2_required | Too few validation samples and weak recall/AP. |
| panel_soiling | 26 | 199 | 0.451 | 0.157 | 0.147 | 0.057 | reject_round2_required | Validation instances exist but image coverage and recall are weak. |
| hotspot | 217 | 1116 | 0.798 | 0.831 | 0.829 | 0.469 | accept | Usable hotspot class; small-target localization can still improve. |
| shadow | 0 | 0 |  |  |  |  | reject_round2_required | Missing from current dataset. |

## Round2 Priority From Diagnosis

| model | highest-priority classes |
| --- | --- |
| M2 | `thermal_person`, `thermal_vehicle`, `thermal_boat`, `thermal_hotspot` |
| M5 | `manhole`, `waterlogging`, `road_debris`, `vehicle`, then more `road_damage` and `traffic_marking` |
| M6 | `oil_spill`, `aquatic_plant`, `boat`, `person`, then more `floating_debris`, `garbage_bag`, `construction_waste` |
| M7 | `solar_panel`, `shadow`, then balanced `panel_damage` and `panel_soiling` |

## Visual QA Pointers

For every model, inspect the following in its run folder before accepting a class in a demo:

- `confusion_matrix.png` and `confusion_matrix_normalized.png`
- `BoxPR_curve.png`
- `BoxF1_curve.png`
- `val_batch0_labels.jpg`, `val_batch0_pred.jpg`
- `val_batch1_labels.jpg`, `val_batch1_pred.jpg`
- `val_batch2_labels.jpg`, `val_batch2_pred.jpg`
