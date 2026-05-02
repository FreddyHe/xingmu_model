from __future__ import annotations

import argparse
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from project_utils import ensure_project_dirs, markdown_table, project_root, write_report


@dataclass(frozen=True)
class Command:
    argv: list[str]
    cwd: str
    large: bool = False


@dataclass(frozen=True)
class Source:
    name: str
    model_groups: list[str]
    license_note: str
    commands: list[Command]
    manual_note: str = ""


def sources(root: Path) -> dict[str, Source]:
    raw = root / "raw"
    return {
        "coco2017": Source(
            "coco2017",
            ["m1_uav_rgb_general"],
            "COCO license and image terms apply.",
            [
                Command(["wget", "-c", "http://images.cocodataset.org/zips/train2017.zip"], str(raw / "coco"), large=True),
                Command(["wget", "-c", "http://images.cocodataset.org/zips/val2017.zip"], str(raw / "coco"), large=True),
                Command(
                    ["wget", "-c", "http://images.cocodataset.org/annotations/annotations_trainval2017.zip"],
                    str(raw / "coco"),
                    large=True,
                ),
                Command(["unzip", "-n", "train2017.zip"], str(raw / "coco"), large=True),
                Command(["unzip", "-n", "val2017.zip"], str(raw / "coco"), large=True),
                Command(["unzip", "-n", "annotations_trainval2017.zip"], str(raw / "coco"), large=True),
            ],
        ),
        "visdrone": Source(
            "visdrone",
            ["m1_uav_rgb_general"],
            "Verify VisDrone dataset license before commercial use.",
            [Command(["git", "clone", "https://github.com/VisDrone/VisDrone-Dataset.git", "official"], str(raw / "visdrone"))],
            "Read raw/visdrone/official README for current DET download links. Some links may need Google Drive or Baidu access.",
        ),
        "dota_page": Source(
            "dota_page",
            ["m1_uav_rgb_general"],
            "Verify DOTA license and task agreement.",
            [Command(["curl", "-L", "https://captain-whu.github.io/DOTA/dataset.html", "-o", "dota_dataset_page.html"], str(raw / "dota"))],
            "DOTA files often require current official links or agreement confirmation.",
        ),
        "llvip": Source(
            "llvip",
            ["m2_thermal"],
            "Verify LLVIP license before use.",
            [
                Command(["git", "clone", "https://github.com/bupt-ai-cz/LLVIP.git", "official"], str(raw / "llvip")),
                Command(["curl", "-L", "https://bupt-ai-cz.github.io/LLVIP/", "-o", "llvip_page.html"], str(raw / "llvip")),
            ],
            "Confirm whether current links expose IR images and pedestrian bbox annotations.",
        ),
        "dfire": Source(
            "dfire",
            ["m3_smoke_fire"],
            "Verify D-Fire license and citation requirements.",
            [Command(["git", "clone", "https://github.com/gaia-solutions-on-demand/DFireDataset.git", "official"], str(raw / "dfire"))],
            "If the repository only contains metadata, use its README to confirm the current download method.",
        ),
        "hardhat": Source(
            "hardhat",
            ["m4_ppe"],
            "Verify Hard Hat Workers dataset terms before use.",
            [
                Command(
                    [
                        "wget",
                        "-c",
                        "-O",
                        "hardhatworkerspascalvoc.zip",
                        "https://arcraftimages.s3-accelerate.amazonaws.com/Datasets/HardHatWorkers/HardHatWorkersPascalVOC.zip?region=us-east-2",
                    ],
                    str(raw / "hardhat"),
                ),
                Command(["unzip", "-n", "hardhatworkerspascalvoc.zip"], str(raw / "hardhat")),
            ],
        ),
        "rdd2022": Source(
            "rdd2022",
            ["m5_road_municipal"],
            "RDD2022 / BigDataCup terms apply.",
            [
                Command(["wget", "-c", "https://bigdatacup.s3.ap-northeast-1.amazonaws.com/RDD2022.zip"], str(raw / "rdd"), large=True),
                Command(["unzip", "-n", "RDD2022.zip"], str(raw / "rdd"), large=True),
            ],
        ),
        "iwhr": Source(
            "iwhr",
            ["m6_water_env"],
            "Verify Figshare article license before training or redistribution.",
            [
                Command(
                    ["wget", "-c", "-O", "IWHR_AI_Lable_Floater_V1.zip", "https://figshare.com/ndownloader/articles/27376851/versions/1"],
                    str(raw / "iwhr"),
                    large=True,
                ),
                Command(["unzip", "-n", "IWHR_AI_Lable_Floater_V1.zip"], str(raw / "iwhr"), large=True),
            ],
        ),
        "taco_zenodo": Source(
            "taco_zenodo",
            ["m6_water_env"],
            "TACO license applies; inspect annotations and categories before merging.",
            [
                Command(["wget", "-c", "https://zenodo.org/records/3354286/files/TACO.zip?download=1", "-O", "TACO.zip"], str(raw / "taco"), large=True),
                Command(["unzip", "-n", "TACO.zip", "-d", "zenodo"], str(raw / "taco"), large=True),
            ],
        ),
        "ccpd": Source(
            "ccpd",
            ["m8_ocr_plate"],
            "Verify CCPD license before use.",
            [Command(["git", "clone", "https://github.com/detectRecog/CCPD.git", "official"], str(raw / "ccpd"))],
            "Dataset archives are commonly distributed through cloud links; parse README and download manually if needed.",
        ),
        "mados_page": Source(
            "mados_page",
            ["m6_water_env"],
            "MADOS is segmentation/remote-sensing oriented; do not force into YOLO bbox without valid masks/bboxes.",
            [Command(["curl", "-L", "https://zenodo.org/records/10664073", "-o", "mados_zenodo_page.html"], str(raw / "mados"))],
            "Inspect Zenodo files and license before downloading large archives.",
        ),
        "manual_accounts": Source(
            "manual_accounts",
            ["m5_road_municipal", "m6_water_env", "m7_solar"],
            "Credential-gated datasets require explicit license review.",
            [],
            "BDD100K, Mapillary, Roboflow, Kaggle, and some solar/PV datasets require credentials or verified dataset slugs.",
        ),
    }


def run_command(command: Command) -> tuple[str, str]:
    cwd = Path(command.cwd)
    cwd.mkdir(parents=True, exist_ok=True)
    if len(command.argv) >= 4 and command.argv[0] == "git" and command.argv[1] == "clone":
        target = cwd / command.argv[-1]
        if target.exists():
            return "ok", f"skip existing clone target: {target}"
    proc = subprocess.run(command.argv, cwd=cwd, text=True, capture_output=True, check=False)
    output = (proc.stdout + "\n" + proc.stderr).strip()
    return ("ok" if proc.returncode == 0 else f"failed:{proc.returncode}", output[-2000:])


def main() -> None:
    parser = argparse.ArgumentParser(description="Download command-line-accessible datasets or write a dry-run report.")
    parser.add_argument("--sources", nargs="+", default=["hardhat", "dfire", "visdrone", "dota_page", "llvip", "manual_accounts"])
    parser.add_argument("--execute", action="store_true", help="Actually run download commands. Default only writes the plan.")
    parser.add_argument("--include-large", action="store_true", help="Allow large downloads such as COCO, RDD, IWHR, TACO.")
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    registry = sources(root)
    selected = [registry[name] for name in args.sources if name in registry]
    unknown = [name for name in args.sources if name not in registry]

    summary_rows = []
    failure_rows = []
    manual_lines = []
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    for source in selected:
        if source.manual_note:
            manual_lines.append(f"- `{source.name}`: {source.manual_note}")
        if not source.commands:
            summary_rows.append([source.name, ",".join(source.model_groups), "manual", source.license_note])
            continue
        for command in source.commands:
            command_text = " ".join(command.argv)
            if command.large and not args.include_large:
                summary_rows.append([source.name, ",".join(source.model_groups), "skipped_large", command_text])
                continue
            if not args.execute:
                summary_rows.append([source.name, ",".join(source.model_groups), "planned", command_text])
                continue
            status, output = run_command(command)
            summary_rows.append([source.name, ",".join(source.model_groups), status, command_text])
            if status != "ok":
                failure_rows.append([source.name, command_text, output.replace("\n", "<br>")])

    if unknown:
        failure_rows.append(["unknown", ",".join(unknown), "Unknown source names. Use --sources with a registered source."])

    write_report(
        root,
        "download_summary.md",
        "\n".join(
            [
                "# Download Summary",
                "",
                f"Generated: {now}",
                f"Execute mode: `{args.execute}`",
                f"Include large downloads: `{args.include_large}`",
                "",
                markdown_table(["source", "model_groups", "status", "detail"], summary_rows),
            ]
        ),
    )
    write_report(
        root,
        "download_failures.md",
        "\n".join(
            [
                "# Download Failures",
                "",
                f"Generated: {now}",
                "",
                markdown_table(["source", "command", "last_output"], failure_rows) if failure_rows else "No failures recorded.",
            ]
        ),
    )
    write_report(
        root,
        "download_manual_required.md",
        "\n".join(
            [
                "# Manual Download Required",
                "",
                f"Generated: {now}",
                "",
                "\n".join(manual_lines) if manual_lines else "No manual downloads recorded.",
            ]
        ),
    )
    print(root / "reports" / "download_summary.md")


if __name__ == "__main__":
    main()
