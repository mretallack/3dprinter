# Alarm clock stand

A 3D-printable stand for a 46 x 46 x 18 mm alarm clock. The chosen design is a
hollow cone: no top, a cable hole in the bottom, and the device rests on the top
rim. The wide base is weighted by the device, so it stays put.

## Device

Device page: http://localhost:5476?token=eyJzdWIiOiJsb2NhbC1hcHAiLCJleHAiOjE3OTUyNjU2MTIuMjI5ODYzNiwic2Vzc2lvbl9leHAiOjE3OTUzMzczMTIuMjI5ODYzNiwiaWF0IjoxNzk1MjY1MzEyLjIyOTg2MzYsIm5vbmNlIjoiZTMwOTA4YTE3ZDE3OTUwNyIsImdlbiI6MCwib3duZXJfbWludCI6IjEifQ.VaGB772Bng4QUjInEZvFP93B4wNswPyEjL5kD9WP5rw

Model: [Waveshare ESP32-S3-Touch-LCD-1.54 charging dock](https://makerworld.com/en/models/3415388-waveshare-esp32-s3-touch-lcd-1-54-charging-dock#profileId-3890938)

Sizes come from the Waveshare drawing, as used in the MakerWorld model:

| Size | Value |
| --- | --- |
| Width | 46 mm |
| Height | 46 mm |
| Depth | 22.5 mm |
| Corner radius | 5.8 mm |
| USB-C port | bottom edge, 8.6 mm from the screen face |
| Buttons | top edge |
| micro-SD | left side (seen from the screen) |

## Concepts and verdicts

| # | Concept | Verdict |
| --- | --- | --- |
| 1 | Feet | Light (15.6 cm3) but does not angle the screen |
| 2 | Wedge | Fine, but the device ghost does not match the ramp |
| 3 | Arch | Best of the set, but cannot be printed |
| 4 | Cradle | Too heavy (88 cm3, ~109 g) |
| 5 | Fold | Light (17.6 cm3) |
| 6 | **Cone** | **Chosen** |

## Final design: cone

| Feature | Value |
| --- | --- |
| Height | 90 mm (taller than wide) |
| Base diameter | 60 mm |
| Top diameter | 50 mm |
| Top opening | 40 mm |
| Rim the device rests on | 5 mm |
| Cable hole | 20 mm |
| Wall thickness | 3 mm |
| Base plate | 3 mm |
| Volume | 63 cm3 |
| PLA mass | ~78 g |
| Print time | ~3.5 h solid |

The device overhangs the 40 mm opening by 3 mm on each side. The cable drops
through the hollow body and out the bottom hole. The cone flares outward from
the bed, so there are no overhangs to support.

Notes:
- At 2 mm walls the print drops to ~2.2 h.
- A 90 mm tall stand on a 60 mm base is tip-prone. A 70 mm base would be safer.
- The radial lines in the renders are flat-shading artifacts, not model defects.

## Files

| File | What it is |
| --- | --- |
| `cone.py` | Builds and renders the cone (concept 6) |
| `concepts.py` | Builds and renders concepts 1-5 |
| `c6_cone.stl` | Cone mesh |
| `c6_cone.png` | Isometric render |
| `c6_cone_low.png` | Low-angle render |
| `c1_feet.stl` ... `c5_fold.stl` | Concept meshes |
| `esp32_lcd154_stand.scad` | MakerWorld dock model (source for the device sizes) |
| `stand.scad`, `stand_v2.scad`, `stand_v3.scad` | OpenSCAD versions |
| `stand.stl`, `stand_v2.stl`, `stand_v3.stl` | OpenSCAD meshes |
| `stand_v2.gcode` | Sliced print file |
| `render_v3.py`, `build_v3.py` | Earlier v3 stand scripts |

## Running

```bash
python3 cone.py        # writes c6_cone.stl, c6_cone.png, c6_cone_low.png
python3 concepts.py    # writes c1-c5 meshes and renders
```

Requires `trimesh`, `numpy` and `matplotlib`.

## Printing

Print flat on the base, no supports. The cone flares outward from the bed, so
every layer sits on the one below it. Slice at 0.2 mm layers with 3 walls.
