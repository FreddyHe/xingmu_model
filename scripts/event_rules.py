from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from project_utils import load_yaml


def point_in_polygon(point: tuple[float, float], polygon: list[list[float]]) -> bool:
    x, y = point
    inside = False
    j = len(polygon) - 1
    for i, current in enumerate(polygon):
        xi, yi = current
        xj, yj = polygon[j]
        intersects = (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi
        if intersects:
            inside = not inside
        j = i
    return inside


def bbox_center(bbox: list[float]) -> tuple[float, float]:
    x1, y1, x2, y2 = bbox
    return (x1 + x2) / 2.0, (y1 + y2) / 2.0


def bbox_bottom_center(bbox: list[float]) -> tuple[float, float]:
    x1, _y1, x2, y2 = bbox
    return (x1 + x2) / 2.0, y2


def iou(a: list[float], b: list[float]) -> float:
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    inter_x1 = max(ax1, bx1)
    inter_y1 = max(ay1, by1)
    inter_x2 = min(ax2, bx2)
    inter_y2 = min(ay2, by2)
    inter_w = max(0.0, inter_x2 - inter_x1)
    inter_h = max(0.0, inter_y2 - inter_y1)
    inter = inter_w * inter_h
    area_a = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
    area_b = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


def detections_of(frame: dict[str, Any], class_names: set[str], min_score: float = 0.0) -> list[dict[str, Any]]:
    result = []
    for det in frame.get("detections", []):
        if det.get("class") in class_names and float(det.get("score", 1.0)) >= min_score:
            result.append(det)
    return result


def crowd_gathering(frames: list[dict[str, Any]], rule: dict[str, Any]) -> list[dict[str, Any]]:
    polygon = rule["polygon"]
    min_count = int(rule.get("min_count", 5))
    min_seconds = float(rule.get("min_seconds", 0))
    min_score = float(rule.get("min_score", 0.3))
    active_since = None
    events = []
    for frame in frames:
        ts = float(frame.get("timestamp", frame.get("frame_id", 0)))
        people = detections_of(frame, {"person", "thermal_person"}, min_score)
        count = sum(1 for det in people if point_in_polygon(bbox_center(det["bbox"]), polygon))
        if count >= min_count:
            active_since = ts if active_since is None else active_since
            if ts - active_since >= min_seconds:
                events.append({"event": "crowd_gathering", "frame_id": frame.get("frame_id"), "count": count})
        else:
            active_since = None
    return events


def dwell_in_roi(frames: list[dict[str, Any]], rule: dict[str, Any], event_name: str, classes: set[str], point_mode: str = "center") -> list[dict[str, Any]]:
    polygon = rule["polygon"]
    min_seconds = float(rule.get("min_seconds", 30))
    min_score = float(rule.get("min_score", 0.3))
    first_seen: dict[Any, float] = {}
    emitted: set[Any] = set()
    events = []
    point_fn = bbox_bottom_center if point_mode == "bottom_center" else bbox_center

    for frame in frames:
        ts = float(frame.get("timestamp", frame.get("frame_id", 0)))
        current_ids = set()
        for det in detections_of(frame, classes, min_score):
            track_id = det.get("track_id", f"{det.get('class')}:{det.get('bbox')}")
            current_ids.add(track_id)
            if point_in_polygon(point_fn(det["bbox"]), polygon):
                first_seen.setdefault(track_id, ts)
                if ts - first_seen[track_id] >= min_seconds and track_id not in emitted:
                    emitted.add(track_id)
                    events.append({"event": event_name, "frame_id": frame.get("frame_id"), "track_id": track_id, "duration": ts - first_seen[track_id]})
            else:
                first_seen.pop(track_id, None)
                emitted.discard(track_id)
        for track_id in list(first_seen):
            if track_id not in current_ids:
                first_seen.pop(track_id, None)
                emitted.discard(track_id)
    return events


def no_helmet(frames: list[dict[str, Any]], rule: dict[str, Any]) -> list[dict[str, Any]]:
    min_score = float(rule.get("min_score", 0.4))
    helmet_iou = float(rule.get("helmet_iou", 0.05))
    min_seconds = float(rule.get("min_seconds", 0))
    first_seen: dict[Any, float] = {}
    emitted: set[Any] = set()
    events = []

    for frame in frames:
        ts = float(frame.get("timestamp", frame.get("frame_id", 0)))
        heads = detections_of(frame, {"head"}, min_score)
        helmets = detections_of(frame, {"helmet"}, min_score)
        current_ids = set()
        for index, head in enumerate(heads):
            track_id = head.get("track_id", f"head:{index}:{head.get('bbox')}")
            current_ids.add(track_id)
            matched = any(iou(head["bbox"], helmet["bbox"]) >= helmet_iou for helmet in helmets)
            if matched:
                first_seen.pop(track_id, None)
                emitted.discard(track_id)
                continue
            first_seen.setdefault(track_id, ts)
            if ts - first_seen[track_id] >= min_seconds and track_id not in emitted:
                emitted.add(track_id)
                events.append({"event": "no_helmet", "frame_id": frame.get("frame_id"), "track_id": track_id})
        for track_id in list(first_seen):
            if track_id not in current_ids:
                first_seen.pop(track_id, None)
                emitted.discard(track_id)
    return events


def evaluate(frames: list[dict[str, Any]], rules: dict[str, Any]) -> list[dict[str, Any]]:
    frames = sorted(frames, key=lambda item: float(item.get("timestamp", item.get("frame_id", 0))))
    events: list[dict[str, Any]] = []
    if "crowd_gathering" in rules:
        events.extend(crowd_gathering(frames, rules["crowd_gathering"]))
    if "traffic_jam" in rules:
        events.extend(dwell_in_roi(frames, rules["traffic_jam"], "traffic_jam", {"vehicle", "car", "truck", "bus"}))
    if "illegal_parking" in rules:
        events.extend(dwell_in_roi(frames, rules["illegal_parking"], "illegal_parking", {"vehicle", "car", "truck", "bus"}))
    if "emergency_lane_occupation" in rules:
        events.extend(dwell_in_roi(frames, rules["emergency_lane_occupation"], "emergency_lane_occupation", {"vehicle", "car", "truck", "bus"}))
    if "water_intrusion" in rules:
        events.extend(dwell_in_roi(frames, rules["water_intrusion"], "water_intrusion", {"person", "vehicle", "car", "truck"}, point_mode="bottom_center"))
    if "illegal_fishing" in rules:
        events.extend(dwell_in_roi(frames, rules["illegal_fishing"], "illegal_fishing", {"person"}, point_mode="bottom_center"))
    if "no_helmet" in rules:
        events.extend(no_helmet(frames, rules["no_helmet"]))
    return sorted(events, key=lambda item: (float(item.get("frame_id") or 0), item.get("event", "")))


def read_rules(path: Path) -> dict[str, Any]:
    if path.suffix.lower() in {".yaml", ".yml"}:
        return load_yaml(path)
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate M9 event rules from detection/tracking JSON.")
    parser.add_argument("--detections-json", required=True, help="List of frame objects with detections.")
    parser.add_argument("--rules", required=True, help="YAML/JSON rule file with ROI polygons and thresholds.")
    parser.add_argument("--out-json", required=True)
    args = parser.parse_args()

    frames = json.loads(Path(args.detections_json).read_text(encoding="utf-8"))
    rules = read_rules(Path(args.rules))
    events = evaluate(frames, rules)
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(events, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"events={len(events)}")


if __name__ == "__main__":
    main()
