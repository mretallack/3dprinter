import trimesh, numpy as np, glob, os

# shelf-pack parts into a 96x96 usable area with a 2 mm gap
files = [f for f in glob.glob("*.stl")]
parts = []
for f in files:
    m = trimesh.load(f)
    if isinstance(m, trimesh.Scene):
        m = trimesh.util.concatenate(tuple(m.geometry.values()))
    parts.append((f, m))

# order: biggest footprint first
parts.sort(key=lambda p: -max(p[1].bounds[1][0]-p[1].bounds[0][0],
                              p[1].bounds[1][1]-p[1].bounds[0][1]))

USABLE = 96.0
GAP = 2.0
shelves = []   # list of [y0, height, x_cursor, items]
for f, m in parts:
    lo, hi = m.bounds
    w = hi[0]-lo[0]; d = hi[1]-lo[1]
    placed = False
    for s in shelves:
        if s[2] + w <= USABLE:
            s[3].append((f, m, w, d)); s[2] += w + GAP; placed = True
            break
    if not placed:
        shelves.append([0.0, d, w + GAP, [(f, m, w, d)]])

# assign y positions
out = trimesh.Scene()
y = 0.0
plate = []
for s in shelves:
    h = s[1]
    x = 0.0
    for f, m, w, d in s[3]:
        lo, hi = m.bounds
        # move so min corner at (x,y), centred in Y of shelf
        trans = np.array([x - lo[0], y - lo[1], -lo[2]])
        m2 = m.copy(); m2.apply_translation(trans)
        plate.append(m2)
        x += w + GAP
    y += h + GAP

merged = trimesh.util.concatenate(plate)
merged.export("plate_all.stl")
b = merged.bounds
print(f"plate_all: {len(plate)} parts  X={b[1][0]-b[0][0]:.1f} Y={b[1][1]-b[0][1]:.1f} Z={b[1][2]-b[0][2]:.1f} mm")
print(f"   vol={merged.volume/1000:.2f} cm3  PLA~{merged.volume/1000*1.24:.1f} g")
print("parts on plate:", [p[0] for p in parts])
