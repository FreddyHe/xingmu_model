# v0.3.1 Full Deploy Configuration

Generated: 2026-05-02 12:31:14 UTC

This directory is a standalone deployment configuration for the public-data cold-start full coverage baseline. It does not inherit another deploy directory.

## Files

- `model_registry.yaml`: final M1-M7 artifact paths, metrics, statuses, and runtime defaults.
- `class_map.json`: all released model classes with coverage status.
- `threshold_config.yaml`: model and class-level confidence/IoU recommendations.
- `scenario_router.yaml`: business scenario to model/class routing.
- `model_cards/*.md`: model-specific metrics, classes, limitations, and validation notes.

## Boundary

This is not an unrestricted production release. Use it for demos, algorithm integration, pre-labeling, and real-data collection bootstrapping. Production rollout requires field validation on real business images/videos, hard negatives, and manually corrected validation data.
