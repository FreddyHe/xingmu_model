# M2 Round3 Merge Repair

Generated: 2026-04-29 06:38:08 UTC

`round3_data_pipeline.py` selected three thermal boat sources for M2, but the first merge failed because `split_yolo_dataset.py` preserved very long Roboflow source filenames and hit `OSError: [Errno 36] File name too long`.

Fix applied:

| item | result |
| --- | --- |
| Script | `scripts/split_yolo_dataset.py` now shortens overlong output stems with a stable SHA1 path hash while preserving the source prefix. |
| Rebuild | Rebuilt `/data/xingmu_model_yolo_round3/m2_thermal` from Round2 M2 data plus remapped sources `m2_maritime_ir`, `m2_thermal_ships`, `m2_thermal_ships2`, and `m2_small_hotspot`. |
| Activation | `yolo/m2_thermal` now points to `/data/xingmu_model_yolo_round3/m2_thermal`. |
| New coverage | `thermal_boat=3784 boxes`, `thermal_hotspot=547 boxes`. |
| Training gate | M2 meets the Round3 training condition because a previously unsupported class now has at least 200 boxes. |
