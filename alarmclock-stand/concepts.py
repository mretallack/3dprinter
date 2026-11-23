#!/usr/bin/env python3
"""Build + render 5 stand concepts for the alarm clock."""
import math
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

CW, CH, CD, CR = 46.0, 46.0, 18.0, 5.8
TILT = 15.0
CLR = 0.4


def rbox(w, d, h, r=4.0):
    """Rounded-corner box, centred on xy, sitting on z=0."""
    m = trimesh.creation.box(extents=(w, d, h))
    m.apply_translation((0, 0, h / 2))
    return m


def box(w, d, h, cx=0, cy=0, z=0):
    m = trimesh.creation.box(extents=(w, d, h))
    m.apply_translation((cx, cy, z + h / 2))
    return m


def device_ghost(z=0.0, tilt=0.0):
    m = trimesh.creation.box(extents=(CW, CD, CH))
    # box is x,y,z; we want face 46x46 in x-z and depth 18 in y
    m = trimesh.creation.box(extents=(CW, CD, CH))
    if tilt:
        R = trimesh.transformations.rotation_matrix(math.radians(tilt), (1, 0, 0))
        m.apply_transform(R)
    m.apply_translation((0, 0, z + CH / 2))
    return m


def tri_prism(width, depth, rise):
    """Right-triangle prism: flat on z=0, sloping up to `rise` at the back."""
    pts = [(-depth / 2, 0), (depth / 2, 0), (depth / 2, rise)]
    poly = trimesh.path.polygons.Polygon(pts)
    m = trimesh.creation.extrude_polygon(poly, width)
    # polygon is in x,y; extrude along z -> rotate to stand in x,z
    m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(90), (1, 0, 0)))
    m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(90), (0, 0, 1)))
    return m


# ---------------------------------------------------------------- concepts
def c1_feet():
    parts = [box(8, 46, 20, cx=-19), box(8, 46, 20, cx=19),
             box(46, 3, 8, cy=-22.5)]
    return trimesh.boolean.union(parts), device_ghost(20.0)


def c2_wedge():
    ramp = tri_prism(56, 56, 15.0)
    slot = box(14, 22, 40, cy=18, z=-2)
    m = trimesh.boolean.difference([ramp, slot])
    return m, device_ghost(0.0, TILT)


def c3_arch():
    legs = [box(5, 50, 45, cx=-25.5), box(5, 50, 45, cx=25.5)]
    top = box(56, 50, 5, z=45)
    notch = box(14, 20, 12, cy=20, z=42)
    m = trimesh.boolean.difference([trimesh.boolean.union(legs + [top]), notch])
    return m, device_ghost(50.0)


def c4_cradle():
    """C-cradle: solid base, open front, back wall + two side arms.
    Cable slot runs under the device and out the back edge."""
    base = box(60, 60, 20)
    back = box(56, 4, 40, cy=26, z=20)
    sides = [box(4, 56, 40, cx=-26, z=20), box(4, 56, 40, cx=26, z=20)]
    body = trimesh.boolean.union([base, back] + sides)
    slot = box(14, 34, 22, cy=13, z=-1)          # under device -> back edge
    m = trimesh.boolean.difference([body, slot])
    return m, device_ghost(20.0)


def c5_fold():
    base = box(80, 44, 3)
    flap = box(44, 4, 40, cy=-22, z=3)
    flap.apply_transform(trimesh.transformations.rotation_matrix(
        math.radians(15), (1, 0, 0), point=(0, -22, 3)))
    return trimesh.boolean.union([base, flap]), device_ghost(3.0, TILT)


CONCEPTS = [
    ("c1_feet", "1 - two feet", c1_feet),
    ("c2_wedge", "2 - wedge", c2_wedge),
    ("c3_arch", "3 - arch", c3_arch),
    ("c4_cradle", "4 - cradle", c4_cradle),
    ("c5_fold", "5 - fold-flat", c5_fold),
]

LIGHT = np.array([0.35, -0.5, 0.8])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def shade(mesh, base_rgb):
    tri = mesh.vertices[mesh.faces]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(n, axis=1)
    ln[ln == 0] = 1
    n = n / ln[:, None]
    d = np.clip(n @ LIGHT, 0, 1)
    cols = np.array(base_rgb)[None, :] * (0.35 + 0.65 * d[:, None])
    return tri, np.clip(cols, 0, 1)


def render(mesh, dev, path, title, elev=18, azim=-55):
    fig = plt.figure(figsize=(8, 8), dpi=110)
    ax = fig.add_subplot(111, projection="3d")
    tri, cols = shade(mesh, (0.20, 0.45, 0.78))
    ax.add_collection3d(Poly3DCollection(tri, facecolors=cols, edgecolors="none"))
    dt, dc = shade(dev, (0.55, 0.55, 0.58))
    ax.add_collection3d(Poly3DCollection(dt, facecolors=dc, alpha=0.35,
                                        edgecolors="none"))
    allb = np.vstack([mesh.bounds, dev.bounds])
    ctr = allb.mean(axis=0)
    rad = np.linalg.norm(allb[1] - allb[0]) / 2
    ax.set_xlim(ctr[0] - rad, ctr[0] + rad)
    ax.set_ylim(ctr[1] - rad, ctr[1] + rad)
    ax.set_zlim(0, ctr[2] + rad)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title, fontsize=13)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


for slug, title, fn in CONCEPTS:
    try:
        m, dev = fn()
        m.export(f"alarmclock-stand/{slug}.stl")
        render(m, dev, f"alarmclock-stand/{slug}.png", title)
        print(f"{slug}: volume {m.volume/1000:.1f} cm3  watertight {m.is_watertight}")
    except Exception as e:
        print(f"{slug}: FAILED {type(e).__name__}: {e}")
