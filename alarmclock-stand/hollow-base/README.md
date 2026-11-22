# Hollow base — ESP32 alarm clock stand

A lightened reprint of the stand printed on 21 Nov 2026. The solid base block
warped on the cold bed. This version keeps the same outside shape and seat, but
the base block is hollowed from the underside and braced with a rib grid.

## Where it comes from

| Item | Source |
| --- | --- |
| Original stand | `../esp32_stand.stl`, built from `../stand_v3.scad` |
| Original script | `../build_v3.py` |
| Design notes | `../README.md` |
| Mod script | `build_hollow_base.py` (this folder) |

`esp32_stand_solid.stl` is a copy of the original solid model, kept here so the
mod can be rebuilt without the rest of the repo.

## Licence and attribution

The source design is a user-made model on MakerWorld, not an original design
here. That model is licensed under **Creative Commons
Attribution-NonCommercial** (CC BY-NC).

| Item | Detail |
| --- | --- |
| Source model | [Waveshare ESP32-S3-Touch-LCD-1.54 charging dock](https://makerworld.com/en/models/3415388-waveshare-esp32-s3-touch-lcd-1-54-charging-dock#profileId-3890938) |
| Author | MakerWorld user who published that model |
| Licence | CC BY-NC |
| Licence text | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |

This hollow-base version is a derivative of that model. It carries the same
licence: **CC BY-NC**. You may share and adapt it for non-commercial use only,
and you must credit the original author and this repo. Commercial use is not
allowed.

The device dimensions come from the Waveshare drawing, as cited in
`../README.md`.

## What changed from the solid version

| Feature | Solid | Hollow |
| --- | --- | --- |
| Volume | 74.2 cm³ | 40.8 cm³ |
| PLA mass | ~92 g | ~51 g |
| Base | solid slab | 2.6 mm shell + ribs |
| Cavity depth | none | 37 mm |
| Ribs | none | 1.2 mm thick, 26 mm apart |
| Outside size | 68.8 × 49.2 × 82.6 mm | same |
| Seat, cable slot | as designed | same |

The cavity follows the taper of the base. A straight prism would break through
the outer wall. The ribs leave bridgeable bays so the cavity roof prints without
supports.

## Why less plastic means less warp

Warp is the bottom layers pulling against themselves as they cool. The solid
base was a wide flat slab bonded to the bed, the worst shape for that pull. The
hollow base is a ring plus ribs, so each bottom layer is a narrow strip that can
flex. The ribs also break up the long flat spans.

Rib feet are the spots to watch. If a corner still lifts, add a brim rather than
more plastic.

## Print settings used

| Setting | Value |
| --- | --- |
| Slicer | CuraEngine 5.13 via Docker (`../tools/curaengine`) |
| Profile | `entina_tina2.def.json` |
| Layer height | 0.28 mm |
| Infill | 12 % |
| Print speed | 45 mm/s (walls 32 mm/s) |
| Raft | 6 mm margin, 0.30 mm air gap |
| Supports | none |
| Sliced time | 3 h 49 m |
| Filament | 37.3 cm³ |

The printer is a Weedo Tina2 Basic: 100 × 100 × 100 mm bed, no heat. The model
fits with the raft (69 × 49 mm footprint, 82.6 mm tall).

## Rebuild

```bash
cd /home/mark/git/3dprinter/alarmclock-stand/hollow-base
python3 build_hollow_base.py
```

Writes `esp32_stand_light.stl` and four preview PNGs into this folder.

## Files

| File | What it is |
| --- | --- |
| `build_hollow_base.py` | Builds the hollow base from the solid STL |
| `esp32_stand_light.stl` | Hollow model, ready to slice |
| `esp32_stand_solid.stl` | Original solid model, for reference |
| `light_iso.png` | Render, isometric |
| `light_low.png` | Render, low angle |
| `light_front.png` | Render, front |
| `light_bottom.png` | Render, underside showing ribs |

## Print history

| Date | What | Result |
| --- | --- | --- |
| 21 Nov 2026 | Solid base printed | Warped |
| 22 Nov 2026 | Hollow base sliced and sent to OctoPrint | Printing, 3 h 49 m |
