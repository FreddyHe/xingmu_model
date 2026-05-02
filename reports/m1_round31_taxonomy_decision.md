# M1 Round3.1 Taxonomy Decision

Generated: 2026-05-01 22:59:07 UTC

Decision: M1 adopts Plan A, a coarse UAV RGB general detector.

The old M1 class table mixed a generic parent class `vehicle` with child classes `car`, `truck`, and `bus`. This left `vehicle=0` and made downstream semantics ambiguous: the same object family could be represented by both parent and child labels. In Round3.1, ordinary road vehicles are folded into a single coarse `vehicle` class, while domain-specific objects that need separate operational handling remain separate.

## Target Classes

| class_id | class |
| --- | --- |
| 0 | person |
| 1 | vehicle |
| 2 | boat |
| 3 | engineering_vehicle |
| 4 | excavator |
| 5 | dump_truck |
| 6 | vendor_cart |

## Files

| file | purpose |
| --- | --- |
| configs/m1_uav_rgb_general_round31.yaml | Round3.1 data YAML for YOLO training |
| configs/class_maps/m1_round31_class_map.yaml | Explicit class alias and old-id remap rules |

## Non-Goals

- v0.3 artifacts are not overwritten.
- The old `configs/m1_uav_rgb_general.yaml` remains unchanged.
- Fine-grained road semantics are handled by M5, not by M1.
