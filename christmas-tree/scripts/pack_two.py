import trimesh, numpy as np, glob

files = [f for f in glob.glob("*.stl") if f.startswith("Christmas")]
parts = []
for f in files:
    m = trimesh.load(f)
    if isinstance(m, trimesh.Scene):
        m = trimesh.util.concatenate(tuple(m.geometry.values()))
    parts.append((f, m))
parts.sort(key=lambda p: -max(p[1].bounds[1][0]-p[1].bounds[0][0],
                              p[1].bounds[1][1]-p[1].bounds[0][1]))

USABLE = 82.0
GAP = 2.0

def pack(subset):
    shelves = []
    for f, m in subset:
        lo, hi = m.bounds
        w, d = hi[0]-lo[0], hi[1]-lo[1]
        placed = False
        for s in shelves:
            if s[2] + w <= USABLE:
                s[3].append((f, m, w, d)); s[2] += w + GAP; placed = True; break
        if not placed:
            shelves.append([w + GAP, d, w + GAP, [(f, m, w, d)]])
    plate = []
    y = 0.0
    for s in shelves:
        x = 0.0
        for f, m, w, d in s[3]:
            lo, hi = m.bounds
            m2 = m.copy()
            m2.apply_translation(np.array([x - lo[0], y - lo[1], -lo[2]]))
            plate.append((f, m2))
            x += w + GAP
        y += s[1] + GAP
    return plate, y

# greedy: keep adding parts to plate A until depth would exceed USABLE
plateA, rest = [], []
depth = 0.0
cur = []
for p in parts:
    trial = cur + [p]
    _, d = pack(trial)
    if d <= USABLE:
        cur = trial
    else:
        rest.append(p)
plateA = cur
plateB = rest
for name, subset in (("plate_a", plateA), ("plate_b", plateB)):
    items, d = pack(subset)
    merged = trimesh.util.concatenate([m for _, m in items])
    merged.export(f"{name}.stl")
    b = merged.bounds
    print(f"{name}: {len(items)} parts  X={b[1][0]-b[0][0]:.1f} Y={b[1][1]-b[0][1]:.1f} mm  vol={merged.volume/1000:.2f} cm3  {merged.volume/1000*1.24:.1f} g")
    for f, _ in items:
        print("    -", f)
