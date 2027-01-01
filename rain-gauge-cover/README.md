# Rain gauge cover

A slip-on cover for the Misol WH-SP-RG rain gauge, split in two halves so each
half fits a Weedo Tina2 bed (100 x 100 x 100 mm). Like the original, the top
is a funnel: the rim forms a lip around a recess about 18 mm deep, the floor
slopes down to a small drain hole in the centre, and water drops through it
into the tipping bucket.

## Gauge drawing and spec

| Part | Size |
| --- | --- |
| Overall | 150 x 60 x 94 mm |
| Cover bottom (outer) | 120 x 60 mm |
| Cover top (outer) | 115 x 55 mm |
| Cover height | 83 mm |
| Base plate | 150 x 60 x 11 mm |
| Mounting holes | 2 x Ø5, 136 mm apart |

Sources: the Misol drawing, the manuals.plus spec (150 x 60 x 94 mm) and the
Misol product photos showing the open sleeve.

## Cover design

| Feature | Value |
| --- | --- |
| Bottom outer | 120 x 60 mm |
| Top outer | 115 x 55 mm |
| Height | 83 mm |
| Wall | 2.4 mm |
| Top | funnel floor about 18 mm below the rim |
| Recess | 110 x 50 mm, sloping to the centre |
| Drain hole | 12 x 8 mm, centre of the funnel |
| Bottom | open |
| Split | down the middle at x = 0 |
| Joint | 10 mm spigot ring on the left half, 1.2 mm thick, 0.2 mm glue gap inside the right half's cavity |

## Print fit

| Part | Footprint | With 7 mm raft | Height | Fits 100 mm bed | Print time |
| --- | --- | --- | --- | --- | --- |
| Left half | 84.8 x 60 | 98.8 x 74 | 60 (tongue to 70) | yes, tight | ~5.1 h, ~55 g |
| Right half | 84.8 x 60 | 98.8 x 74 | 60 | yes, tight | ~5.0 h, ~53 g |

Times from CuraEngine, 0.2 mm layers, 20% infill, 7 mm raft.

Each half stands on its own outer end wall: the left half on its left
(x = -60) wall, the right half on its right (x = +60) wall. The funnel floor
then stands up as a wall, so no supports are needed. The ends taper 1.7 deg,
so the print orientation tilts the part by that much about Y to lay the wall
flat on the bed. The 84.8 mm length is close to the bed limit: use a 7 mm raft
margin so it fits in 100 mm.

## Glue and seal

Slide the left half's spigot ring into the right half's cavity until the seam
faces meet. The spigot sits 0.2 mm inside the right cavity all round, so the
two outer shells line up. Superglue the spigot to the right half's inside
wall, then run a thin bead of silicone along the inside seam.

## Files

- `rain_gauge_cover.scad` - parametric model
- `rain_gauge_cover_left.stl` - left half, print orientation (ready to slice)
- `rain_gauge_cover_right.stl` - right half, print orientation (ready to slice)
- `cover_assembly.png` - render
- `cover_left_print.png` - left half, print orientation
- `cover_right_print.png` - right half, print orientation

## Build

```bash
docker run --rm -v "$(pwd):/data" openscad/openscad:latest \
  openscad -D 'part="left_print"' -o /data/rain_gauge_cover_left.stl /data/rain_gauge_cover.scad
docker run --rm -v "$(pwd):/data" openscad/openscad:latest \
  openscad -D 'part="right_print"' -o /data/rain_gauge_cover_right.stl /data/rain_gauge_cover.scad
```
