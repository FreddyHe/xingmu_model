# Round2 Rejected Or Deferred Datasets

Generated: 2026-04-28 05:39:58 UTC

| source | dataset | decision | reason |
| --- | --- | --- | --- |
| Roboflow | `njust-oxpbo/infrared-boat/1`, `/2` | user action | project metadata is visible but CLI version downloads return 404; no local files created |
| Kaggle | `abhranta/narmada-river-plastic-pollution-detection` | deferred | file list did not confirm immediately usable bbox labels for the target classes; avoid large blind download |
| Kaggle/Roboflow candidates not in selected list | multiple | deferred | not needed for first Round2 merge, inaccessible, duplicate domain, or lacking confirmed detection bbox labels |
| Local `raw/kaggle/m5_road_damage_manhole/data/labels` | rejected for remap | polygon-style rows have class plus 8 coordinates; `data/labels-YOLO` is the valid bbox source |
