# M1 Round3 Activation Repair

Generated: 2026-04-29 07:06:10 UTC

`round3_data_pipeline.py` merged M1 data into `/data/xingmu_model_yolo_round3/m1_uav_rgb_general`, but did not activate it because `yolo/m1_uav_rgb_general` was a real directory rather than a symlink.

Fix applied:

| item | result |
| --- | --- |
| Preserve old data | Moved the original directory to `yolo/m1_uav_rgb_general.pre_round3_20260429_0641`. |
| Activate Round3 | Created `yolo/m1_uav_rgb_general -> /data/xingmu_model_yolo_round3/m1_uav_rgb_general`. |
| New coverage | `engineering_vehicle=1080`, `excavator=1702`, `dump_truck=272`, `vendor_cart=1595`, `boat=904`. |
| Remaining gap | `vehicle=0`; Kaggle vehicle/road datasets are still deferred or need an alternate source. |
| Training gate | M1 meets the Round3 training condition because several previously unsupported classes now have at least 200 boxes. |
