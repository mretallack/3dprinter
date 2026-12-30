# Rain gauge cover

A slip-on cover for the Misol rain gauge, split in two halves so each half fits
a Weedo Tina2 bed (100 x 100 x 100 mm).

## Gauge drawing

| Part | Size |
| --- | --- |
| Body footprint | ~110 x 55 mm |
| Body height | 83 mm |
| Base plate | 150 x 60 mm, 11 mm thick |
| Total height | 94 mm |
| Mounting holes | 2 x Ø5, 136 mm apart |
| Depth | 60 mm |

## Cover design

| Feature | Value |
| --- | --- |
| Outer bottom | 115.8 x 60.8 mm |
| Outer top | 109.8 x 56.8 mm |
| Height | 84 mm |
| Wall | 2.4 mm |
| Clearance over body | 0.5 mm per side |
| Top opening | 90 x 36 mm, flared 4 mm per side at the roof |
| Split | down the middle at x = 0 |
| Joint | 10 mm tongue on the left half, 1.2 mm thick, 0.2 mm glue gap |

## Print fit

| Part | Footprint | With 8 mm raft | Height | Fits 100 mm bed |
| --- | --- | --- | --- | --- |
| Left half | 67.9 x 60.8 | 83.9 x 76.8 | 84 | yes |
| Right half | 57.9 x 60.8 | 73.9 x 76.8 | 84 | yes |

Print both halves **upside down** (roof on the bed) - the `*_print` parts are
already flipped. No supports needed.

## Glue and seal

Superglue the tongue to the right half's inside wall, then run a thin bead of
silicone along the inside seam.

## Files

- `rain_gauge_cover.scad` - parametric model
- `cover_assembly.png` - render
- `cover_left_print.png` - left half, print orientation

## Build

```bash
docker run --rm -v "$(pwd):/data" openscad/openscad:latest \
  openscad -D 'part="left_print"' -o /data/left.stl /data/rain_gauge_cover.scad
docker run --rm -v "$(pwd):/data" openscad/openscad:latest \
  openscad -D 'part="right_print"' -o /data/right.stl /data/rain_gauge_cover.scad
```
