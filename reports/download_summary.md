# Download Summary

Generated: 2026-04-27
Execute mode: `True`

| source | model_groups | status | verified_size_or_count | detail |
| --- | --- | --- | --- | --- |
| COCO val2017 | m1_uav_rgb_general | ok | `val2017.zip` 815,585,330 bytes; 5000 images | direct COCO URL downloaded and extracted under `raw/coco/val2017` |
| COCO annotations | m1_uav_rgb_general | ok | `annotations_trainval2017.zip` 252,907,541 bytes; `instances_val2017.json` 19,987,840 bytes | direct COCO URL downloaded and extracted under `raw/coco/annotations` |
| COCO train2017 | m1_uav_rgb_general | skipped_space | train zip is about 18GB before extraction | current `/root/autodl-fs` free space is limited; use `/data` or free disk before downloading |
| VisDrone2019-DET train | m1_uav_rgb_general | ok | 6471 images; 6471 annotation txt files | downloaded via Google Drive/gdown and extracted under `raw/visdrone/VisDrone2019-DET-train` |
| VisDrone2019-DET val | m1_uav_rgb_general | ok | 548 images; 548 annotation txt files | downloaded via Google Drive/gdown and extracted under `raw/visdrone/VisDrone2019-DET-val` |
| TACO Zenodo | m6_water_env | downloaded_needs_mapping | `TACO.zip` 1,110,286,487 bytes; 715 images; 2152 annotations; 60 categories | zip integrity test passed and extracted under `raw/taco/zenodo`; not used for M6 training until category and scene mapping is approved |
| D-Fire repo | m3_smoke_fire | metadata_only | README/license/utils only, no dataset images | image and label archives are external; needs direct link, OneDrive-resolved archive, or Kaggle token plus approved slug |
| DOTA page | m1_uav_rgb_general | page_only | official page downloaded | actual data archives require Google Drive/Baidu/OneDrive links and agreement handling |
| LLVIP | m2_thermal | incomplete | clone did not provide usable image/annotation archive locally | proxy retry reached LLVIP page, but archive is still not locally available; needs full LLVIP archive/direct mirror |
| HardHat Workers | m4_ppe | failed_404 | no valid archive | proxy retry still returned 404; needs updated archive URL or Roboflow export |
| RDD2022 | m5_road_municipal | failed_403 | no valid archive | proxy retry still returned 403; needs approved account link or local archive |
| IWHR floating waste | m6_water_env | blocked_waf | no valid archive | proxy retry still returned WAF challenge; needs browser-resolved direct archive or local zip |
| Kaggle datasets | m2-m7 | blocked_credentials | `kaggle` installed but no token | provide `kaggle.json` and exact approved slugs |
| Roboflow datasets | m4-m7 | blocked_credentials | `roboflow` installed but no API key/project selection | provide `ROBOFLOW_API_KEY`, workspace/project/version, and license confirmation |
