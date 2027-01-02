# Scout woggle

A neckerchief slide (woggle) — a plain tube. Prints upright on its end, so it
needs no supports.

| Item | Value |
| --- | --- |
| Height | 22 mm |
| Outside diameter | 24 mm |
| Inside diameter | 18 mm |
| Wall | 3 mm |
| Volume | 4.22 cm³ |
| PLA mass | ~5.2 g |
| Watertight | yes |
| Supports | none |

## Design

`woggle.scad` revolves a closed profile: outer Ø24, inner Ø18, 22 mm tall. All
four edges are chamfered 1 mm so the tube sits flat on the bed and the cloth
threads easily.

## Print

Print it standing on its end, exactly as modelled. Every layer is a full ring on
top of the one below, so there is no overhang and no support is needed. Use a
brim or raft if the bed is cold; the footprint is only 24 mm across.

## Files

| File | What it is |
| --- | --- |
| `woggle.scad` | OpenSCAD source |
| `woggle.stl` | Exported mesh |
| `woggle_iso.png` | Isometric render |
| `woggle_front.png` | Front render |
| `woggle_top.png` | Top render, shows the 18 mm hole |

## Rebuild

```sh
cd /home/mark/git/3dprinter/woggle
openscad -o woggle.stl woggle.scad
python3 ../.kiro/skills/render-openscad/render_stl.py woggle.stl woggle_iso.png --elev 22 --azim -50
```

Change `height`, `outer_d`, `wall` or `chamfer` at the top of `woggle.scad` to
resize.
