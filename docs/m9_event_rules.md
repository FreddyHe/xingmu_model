# M9 Event Rules

M9 is not a detection model. It consumes detection and tracking outputs from M1, M2, M3, M4, M5, or M6, then applies ROI, count, dwell-time, and matching rules.

Implemented in `scripts/event_rules.py`:

| Event | Inputs | Rule core |
| --- | --- | --- |
| crowd_gathering | person detections | person count in ROI reaches threshold for a duration |
| traffic_jam | tracked vehicles | vehicles dwell in a road ROI; speed can be added from tracker metadata |
| illegal_parking | tracked vehicles | vehicle stays inside no-parking ROI longer than threshold |
| emergency_lane_occupation | tracked vehicles | vehicle stays inside emergency-lane ROI longer than threshold |
| water_intrusion | person/vehicle detections | bottom center enters water polygon for a duration |
| illegal_fishing | person detections | person stays in forbidden shoreline ROI for a duration |
| no_helmet | head and helmet detections | head bbox has no helmet match for a duration |

Input detection JSON shape:

```json
[
  {
    "frame_id": 1,
    "timestamp": 0.0,
    "detections": [
      {"class": "person", "score": 0.91, "bbox": [10, 20, 80, 180], "track_id": 7}
    ]
  }
]
```

Example:

```bash
python3 scripts/event_rules.py \
  --detections-json work/sample_detections.json \
  --rules configs/event_rules.example.yaml \
  --out-json work/events.json
```

