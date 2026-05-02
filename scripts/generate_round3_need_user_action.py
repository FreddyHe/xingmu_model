from __future__ import annotations

from datetime import datetime, timezone

from project_utils import markdown_table, project_root, write_report


def parse_rejected_table(text: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for line in text.splitlines():
        if not line.startswith("| "):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 4 or cells[0] in {"model", "---"}:
            continue
        rows.append({"model": cells[0], "key": cells[1], "decision": cells[2], "reason": cells[3]})
    return rows


def infer_platform(key: str) -> str:
    if key in {
        "m5_vehicle_5cls",
        "m5_bdd100k_vehicle",
        "m6_afo_floating_person",
        "m6_waste_drone",
        "m6_garbage_yolo",
        "m6_garbage_detection",
        "m1_earthmoving",
        "m1_construction_vehicle",
        "m1_boat_yolo",
        "m1_boat_angles",
        "m1_boats_voc",
    }:
        return "kaggle"
    return "roboflow"


def needed_support(platform: str, decision: str, reason: str) -> str:
    lower_reason = reason.lower()
    if decision == "deferred_skip_platform":
        if platform == "kaggle":
            return "Kaggle source was intentionally deferred for this run; retry the slug separately when Kaggle downloads are stable, or provide an alternate bbox dataset slug/archive."
        return "Retry the source separately, or provide an accessible dataset URL/version."
    if decision == "download_or_probe_failed":
        if platform == "roboflow":
            return "Provide a valid Roboflow Universe URL/version, confirm API access/public visibility, or share a YOLO bbox export."
        if platform == "kaggle":
            return "Provide a valid Kaggle slug, confirm account access/license acceptance, or share a direct downloadable bbox archive."
        return "Provide a reachable dataset URL plus access instructions."
    if decision in {"not_yolo_detection", "rejected_no_yolo_yaml"}:
        return "Provide detection bbox annotations in YOLO/COCO/VOC/OpenImages/VisDrone/DOTA/xView format, or conversion instructions."
    if decision in {"rejected_remap_failed", "rejected_no_mapped_boxes"}:
        return "Confirm source class names and target class mapping, or provide a dataset whose labels directly contain the needed category."
    if "classification" in lower_reason:
        return "Classification-only data cannot enter YOLO detect; provide bbox annotations or a separate classification branch plan."
    if "segmentation" in lower_reason:
        return "Provide bbox annotations, or approve a mask-to-bbox conversion rule before using this source."
    return "Provide replacement dataset link, access credentials if needed, and bbox label format details."


def main() -> None:
    root = project_root()
    rejected_path = root / "reports" / "round3_rejected_datasets.md"
    if not rejected_path.exists():
        raise SystemExit(f"Missing {rejected_path}")
    rows = []
    for row in parse_rejected_table(rejected_path.read_text(encoding="utf-8", errors="ignore")):
        platform = infer_platform(row["key"])
        rows.append(
            [
                row["model"],
                row["key"],
                platform,
                row["decision"],
                needed_support(platform, row["decision"], row["reason"]),
            ]
        )
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    write_report(
        root,
        "round3_need_user_action.md",
        "\n".join(
            [
                "# Round3 Need User Action",
                "",
                f"Generated: {now}",
                "",
                "This report is derived from `round3_rejected_datasets.md`. It lists sources that were deferred, inaccessible, not detection datasets, or could not be safely remapped. Secrets are not written here.",
                "",
                markdown_table(["model", "key", "platform", "decision", "needed_user_support"], rows)
                if rows
                else "No user action is currently required.",
            ]
        ),
    )
    print(root / "reports" / "round3_need_user_action.md")


if __name__ == "__main__":
    main()
