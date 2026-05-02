from __future__ import annotations

import argparse
import hashlib
import shutil
from datetime import datetime, timezone
from pathlib import Path

from project_utils import MODEL_ORDER, ensure_project_dirs, project_root


REPORTS = [
    "develop_completion_summary.md",
    "final_model_inventory.md",
    "round2_training_summary.md",
    "round2_validation_summary.md",
    "round2_need_user_action.md",
    "round2_dataset_stats.md",
    "round2_selected_datasets.md",
    "round2_rejected_datasets.md",
    "class_level_diagnosis.md",
]

MODEL_NOTES = {
    "m1_uav_rgb_general": "Retained current model. Several configured classes still require Round3 coverage.",
    "m2_thermal": "Round2 improves thermal person/vehicle and thermal fire; thermal boat remains unsupported and thermal hotspot is weak.",
    "m3_smoke_fire": "Formal v0.1 smoke/fire model retained; suitable for demo with field hard-negative follow-up.",
    "m4_ppe": "Formal v0.1 head/helmet model retained; suitable for head/helmet demo.",
    "m5_road_municipal": "Round2 broadens municipal classes; vehicle is unsupported and traffic_marking is weak.",
    "m6_water_env": "Round2 adds oil spill, aquatic plant and boat; person is unsupported and debris subtypes are weak.",
    "m7_solar": "Round2 adds whole-panel and defect coverage; shadow and true soiling still need data.",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy_tree(source: Path, target: Path) -> None:
    if not source.exists():
        return
    shutil.copytree(source, target, dirs_exist_ok=True)


def copy_reports(root: Path, release: Path) -> None:
    out_dir = release / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    for report in REPORTS:
        source = root / "reports" / report
        if source.exists():
            shutil.copy2(source, out_dir / report)


def write_checksums(release: Path) -> None:
    rows = []
    for path in sorted(release.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".pt", ".onnx"}:
            rows.append(f"{sha256(path)}  {path.relative_to(release)}")
    (release / "SHA256SUMS.txt").write_text("\n".join(rows) + ("\n" if rows else ""), encoding="utf-8")


def release_readme(root: Path, release: Path) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    inventory = root / "reports" / "final_model_inventory.md"
    lines = [
        "# v0.2 Round2 Release",
        "",
        f"Generated: {now}",
        "",
        "This release freezes the current Round2 project state before Round3 missing-class coverage work.",
        "It preserves v0.1 baseline assets and adds Round2 artifacts for M2/M5/M6/M7.",
        "",
        "## Contents",
        "",
        "- `weights/`: PT/ONNX artifacts plus model metadata files.",
        "- `configs/`: project model YAMLs and class mappings.",
        "- `reports/`: Round2 training, validation, inventory, and data-action reports.",
        "- `SHA256SUMS.txt`: checksums for every `.pt` and `.onnx` file in this release.",
        "",
        "## Model Boundaries",
        "",
    ]
    for model in MODEL_ORDER:
        lines.append(f"- `{model}`: {MODEL_NOTES[model]}")
    lines.extend(
        [
            "",
            "## Acceptance Position",
            "",
            "- Demo-ready classes are documented in `reports/final_model_inventory.md` and the class-level acceptance report generated after this freeze.",
            "- Unsupported or weak classes must not be described as supported in downstream demos or product material.",
            "- TensorRT engine artifacts are not included because TensorRT is not installed in the current environment.",
            "",
            "## Source Inventory",
            "",
            f"See `{inventory.relative_to(root)}` in the project root, copied to `reports/final_model_inventory.md` in this release.",
        ]
    )
    (release / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Freeze the current Round2 artifacts as a v0.2 release.")
    parser.add_argument("--release-name", default="v0.2_round2_20260428")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    root = ensure_project_dirs(project_root())
    release = root / "releases" / args.release_name
    if release.exists() and not args.overwrite:
        raise SystemExit(f"Release already exists: {release}. Use --overwrite only if you intentionally want to refresh it.")
    release.mkdir(parents=True, exist_ok=True)

    copy_tree(root / "weights", release / "weights")
    copy_tree(root / "configs", release / "configs")
    copy_reports(root, release)
    write_checksums(release)
    release_readme(root, release)
    print(release)


if __name__ == "__main__":
    main()
