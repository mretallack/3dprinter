# Christmas Tree (stacking tree)

A 10-piece stacking Christmas tree: a base star, seven shrinking star layers,
a trunk stick, and a top cone. Prints flat, one piece per layer, no supports.
Total PLA ~22 g.

## Layout

| Folder | Contents |
| --- | --- |
| `originals/` | The 10 source STL files, as supplied |
| `combined/` | Two plates that print more than one piece at once (`plate_a`, `plate_b`), with sliced G-code |
| `slices/` | One G-code file per piece |
| `hoop/` | A version of the Top with a hanging hoop, plus renders |
| `renders/` | Assembly and plate previews |
| `scripts/` | Analysis, packing, slicing and render scripts |

## Sizes and print time (Weedo Tina2, 0.2 mm, PLA)

| Piece | Size (mm) | PLA | Time |
| --- | --- | --- | --- |
| Bottom | 43×41×5 | 5.0 g | 37 min |
| Layer 1 | 39×38×5 | 4.0 g | 32 min |
| Layer 2 | 36×34×5 | 3.3 g | 27 min |
| Layer 3 | 32×30×5 | 2.6 g | 22 min |
| Layer 4 | 28×27×5 | 1.9 g | 18 min |
| Layer 5 | 24×23×5 | 1.4 g | 15 min |
| Layer 6 | 20×20×5 | 0.9 g | 11 min |
| Layer 7 | 17×16×5 | 0.5 g | 9 min |
| Stick | 38×26×7 | 1.5 g | 15 min |
| Top | 13×12×8 | 0.5 g | 8 min |

One at a time: ~3 h 14 m. Two plates (`plate_a` + `plate_b`): ~3 h 10 m, ~22 g.

All 10 do not fit on the 100×100 mm bed at once; they need two plates.
With a 4 mm raft, 7 fit on one plate.

## Hoop (for tying to a tree)

`hoop/Christmas Tree Top with hoop.stl` is the Top piece with a small hanging
loop added on the apex. The loop sits in a vertical plane, so it prints standing
up with no supports (overhang <= 45°). Thread string or a hook through the hole.

| Hoop | Value |
| --- | --- |
| Outer width | 6 mm |
| Hole | 3 mm |
| Thickness | 1.6 mm |
| Top size with hoop | 13×12×13 mm |
| Mass | ~0.5 g |
| Print time | ~9 min |

Rebuild: `python3 hoop/build_hoop.py`

## Rebuild

```bash
# slice every piece and both plates
bash scripts/slice_all.sh

# render the tree stacked
python3 scripts/render_stack.py
```

## Source

The 10 STL files were supplied by the owner; licence unknown. Confirm before
redistributing.
