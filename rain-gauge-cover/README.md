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
| Drain collar | 1.2 mm thick boss under the roof around the hole, so the funnel floor stays 1.2 mm thick right up to the hole rim |
| Bottom | open |
| Split | down the middle at x = 0 |
| Joint | 10 mm spigot ring on the left half, 1.2 mm thick, 0.2 mm glue gap inside the right half's cavity; neck ramps into the wall (no overhang) |

The funnel cone alone meets the cavity ceiling at the hole rim in a knife
edge (0 mm thick), which the slicer drops: the printed hole came out roughly
14 x 10 mm and off centre. The collar moves the roof underside down by
1.2 mm around the hole (the funnel top surface is unchanged), keeping a
printable 1.2 mm floor everywhere. See `cover_hole_sections.png`.

## Print fit

| Part | Footprint | GCode extents (7 mm raft) | Height | Fits 100 mm bed | Print time |
| --- | --- | --- | --- | --- | --- |
| Left half | 84.8 x 60 | X 2.7-99.0, Y 6-90 | 60 (tongue to 70) | yes, tight | ~5.75 h, ~48 g |
| Right half | 84.8 x 60 | X 1.0-97.3, Y 6-90 | 60 | yes, tight | ~5.4 h, ~46 g |

Times and extents from CuraEngine, 0.2 mm layers, 20% infill, 7 mm raft. The
slices leave only about 1 mm of X clearance on the bed.

Each half stands on its own outer end wall: the left half on its left
(x = -60) wall, the right half on its right (x = +60) wall. The funnel floor
then stands up as a wall, so no supports are needed. The ends taper 1.7 deg,
so the print orientation tilts the part by that much about Y to lay the wall
flat on the bed. The 84.8 mm length is close to the bed limit: use a 7 mm raft
margin so it fits in 100 mm.

Printability checks (0.2 mm layers, Weedo Tina2, no supports): thinnest
feature is 1.2 mm (funnel floor, spigot ring, neck); no down-facing ledges
(the neck ramps at ~20 deg from vertical into the wall). The only thin
in-layer slivers are where the 1.7 deg print tilt makes a layer graze a
horizontal edge (seam plane and the hole rim), hidden inside the joint or
costing at most 0.2 mm.

## Glue and seal

Slide the left half's spigot ring into the right half's cavity until the seam
faces meet. The spigot sits 0.2 mm inside the right cavity all round, so the
two outer shells line up. Superglue the spigot to the right half's inside
wall, then run a thin bead of silicone along the inside seam.

## Files

- `rain_gauge_cover.scad` - parametric model
- `rain_gauge_cover_left.stl` - left half, print orientation (ready to slice)
- `rain_gauge_cover_right.stl` - right half, print orientation (ready to slice)
- `cover_left_print.png` - left half, print orientation
- `cover_right_print.png` - right half, print orientation
- `cover_hole_assembly.png` - funnel and drain hole from above and below
- `cover_hole_sections.png` - cross-sections through the hole and collar
- `cover_hole_right.png`, `cover_hole_left.png` - each half's hole notch

All images show the current model (with the drain collar and ramped neck).
Old renders from before those fixes have been removed.

## Build

```bash
docker run --rm -v "$(pwd):/data" openscad/openscad:latest \
  openscad -D 'part="left_print"' -o /data/rain_gauge_cover_left.stl /data/rain_gauge_cover.scad
docker run --rm -v "$(pwd):/data" openscad/openscad:latest \
  openscad -D 'part="right_print"' -o /data/rain_gauge_cover_right.stl /data/rain_gauge_cover.scad
```
