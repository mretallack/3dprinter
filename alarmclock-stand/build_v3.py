#!/usr/bin/env python3
"""stand_v3 -- light, open-back hourglass stand. Built without OpenSCAD.

Design rules for printability:
  * solid body (the slicer's infill does the lightening)
  * base 84 -> 76 mm (lighter, and leaves raft clearance on the 100 mm bed)
  * open back: a vertical slot through the back wall, plus a groove in the
    seat so the cable runs from the USB-C port out the back
  * no bridges, no overhang steeper than 45 deg
"""
import math
import numpy as np
import trimesh
from trimesh.creation import extrude_polygon
from trimesh.path.polygons import Polygon

# ---------------- parameters ----------------
case_w, case_h, case_d, case_r = 46.0, 46.0, 18.0, 5.8
tilt = 15.0
clr = 0.4
base_w, base_r = 76.0, 16.0
waist_w, waist_r = 28.0, 8.0
waist_z = 42.0
collar_w, collar_r = 54.0, 12.0
collar_z0, collar_z1 = 66.0, 82.0
ch_w = 15.0
groove_d = 8.0
SEG = 16


def rsq(w, r, seg=SEG):
    a = w / 2.0 - r
    pts = []
    for cx, cy, t0, t1 in [(a, -a, -90, 0), (a, a, 0, 90),
                           (-a, a, 90, 180), (-a, -a, 180, 270)]:
        for i in range(seg + 1):
            t = math.radians(t0 + (t1 - t0) * i / seg)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return np.array(pts)


def loft(w0, r0, z0, w1, r1, z1, seg=SEG):
    p0, p1 = rsq(w0, r0, seg), rsq(w1, r1, seg)
    n = len(p0)
    v = np.vstack([np.column_stack([p0, np.full(n, z0)]),
                   np.column_stack([p1, np.full(n, z1)])])
    f = []
    for i in range(n):
        j = (i + 1) % n
        f.append([i, j, n + j])
        f.append([i, n + j, n + i])
    c0 = len(v); v = np.vstack([v, [0, 0, z0]])
    c1 = len(v); v = np.vstack([v, [0, 0, z1]])
    for i in range(n):
        j = (i + 1) % n
        f.append([c0, j, i])
        f.append([c1, n + i, n + j])
    return trimesh.Trimesh(vertices=v, faces=np.array(f), process=True)


def prism(w, r, z0, z1, seg=SEG):
    m = extrude_polygon(Polygon(rsq(w, r, seg)), height=z1 - z0)
    m.apply_translation([0, 0, z0])
    return m


def box(x0, x1, y0, y1, z0, z1):
    return trimesh.creation.box(extents=[x1 - x0, y1 - y0, z1 - z0]).apply_translation(
        [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])


# ---------------- body ----------------
base = loft(base_w, base_r, 0, waist_w, waist_r, waist_z)
upper = loft(waist_w, waist_r, waist_z, collar_w, collar_r, collar_z0)
collar = prism(collar_w, collar_r, collar_z0, collar_z1)
body = trimesh.boolean.union([base, upper, collar], engine="manifold")

# ---------------- device pocket (tilted seat) ----------------
pocket = extrude_polygon(Polygon(rsq(case_w + 2 * clr, case_r + clr)), height=case_d + 2)
pocket.apply_translation([0, 0, -(case_d + 2) / 2])
pocket.apply_transform(trimesh.transformations.rotation_matrix(math.radians(-90), [1, 0, 0]))
pocket.apply_transform(trimesh.transformations.rotation_matrix(math.radians(tilt), [1, 0, 0]))
h = case_h / 2 + clr
by = h * math.sin(math.radians(tilt))
bz = -h * math.cos(math.radians(tilt))
pocket.apply_translation([0, -by, collar_z0 - bz])

# ---------------- open back ----------------
# 1. vertical slot through the back wall, bed to collar top
# slanted notch: follows the tapered back, ~12 mm deep
_pb = np.vstack([
    [[-ch_w/2, -base_w/2, -1], [-ch_w/2, -base_w/2+12, -1],
     [ ch_w/2, -base_w/2, -1], [ ch_w/2, -base_w/2+12, -1]],
    [[-ch_w/2, -collar_w/2, collar_z1+1], [-ch_w/2, -collar_w/2+12, collar_z1+1],
     [ ch_w/2, -collar_w/2, collar_z1+1], [ ch_w/2, -collar_w/2+12, collar_z1+1]],
])
back_slot = trimesh.convex.convex_hull(_pb)
# 2. groove in the seat: port -> back slot. Open at the top, so no ceiling.
groove = box(-ch_w / 2, ch_w / 2, -40, 12, collar_z0 - 11, collar_z1 + 2)

stand = trimesh.boolean.difference([body, pocket, back_slot, groove], engine="manifold")
stand.apply_translation([0, 0, -stand.bounds[0][2]])
stand.export("alarmclock-stand/stand_v3.stl")

vol = stand.volume / 1000.0
print(f"volume {vol:.1f} cm3  -> PLA ~{vol*1.24:.0f} g solid")
print(f"bounds {stand.bounds.round(1).tolist()}")
print(f"watertight {stand.is_watertight}")

# ---------------- printability check ----------------
tri = stand.vertices[stand.faces]
n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
ln = np.linalg.norm(n, axis=1)
ln[ln == 0] = 1
n = n / ln[:, None]
area = 0.5 * ln
z = tri[:, :, 2].mean(axis=1)
down = n[:, 2] < -0.01
ang = np.degrees(np.arccos(np.clip(-n[:, 2], -1, 1)))
bad = down & (ang < 45) & (z > 1.0)   # ignore the bed face
print(f"overhang faces >45deg above bed: {int(bad.sum())}  area {area[bad].sum():.1f} mm2")
if bad.sum():
    print(f"  z-range {z[bad].min():.1f}..{z[bad].max():.1f} mm")
