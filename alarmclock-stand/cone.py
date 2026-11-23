#!/usr/bin/env python3
"""Concept 6 -- hollow cone: open top, cable hole in the base.

Device rests on the top rim (no containment). Cable drops through the
hollow body and out the hole in the bottom. Wide base keeps it down.

Prints with zero overhangs: the cone flares outward from the bed and the
base plate is printed flat on the bed.
"""
import math
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# ---- geometry (mm)
R_BASE_OUT = 30.0     # 60 mm base
R_TOP_OUT = 25.0      # 50 mm top
R_TOP_IN = 20.0       # 40 mm opening -> 46 mm device rests on the 5 mm rim
R_BASE_IN = 27.0      # 3 mm wall at the base
H = 90.0              # 90 mm lift -- taller than wide
PLATE = 3.0           # base plate thickness
R_CABLE = 10.0        # 20 mm cable hole in the bottom


def frustum_profile():
    """Closed (r, z) polygon revolved around z."""
    # inner wall meets the plate top at z = PLATE
    r_in_plate = R_BASE_IN - (R_BASE_IN - R_TOP_IN) * (PLATE / H)
    pts = [
        (R_CABLE, 0.0),
        (R_BASE_OUT, 0.0),
        (R_TOP_OUT, H),
        (R_TOP_IN, H),
        (r_in_plate, PLATE),
        (R_CABLE, PLATE),
        (R_CABLE, 0.0),          # close the loop: revolve takes a line string
    ]
    return pts


def build():
    pts = frustum_profile()
    # revolve expects an xy polyline; put r on x, z on y
    poly = trimesh.creation.revolve(
        np.array(pts, dtype=float), sections=180, transform=None
    )
    poly.merge_vertices()
    return poly


def device_ghost(z):
    # Waveshare ESP32-S3-Touch-LCD-1.54: 46 x 46 face, 22.5 deep
    m = trimesh.creation.box(extents=(46.0, 22.5, 46.0))
    m.apply_translation((0, 0, z + 23.0))
    return m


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


def render(mesh, dev, path, title, elev=16, azim=-55):
    fig = plt.figure(figsize=(8, 8), dpi=110)
    ax = fig.add_subplot(111, projection="3d")
    tri, cols = shade(mesh, (0.20, 0.45, 0.78))
    ax.add_collection3d(Poly3DCollection(tri, facecolors=cols, edgecolors="none"))
    dt, dc = shade(dev, (0.55, 0.55, 0.58))
    ax.add_collection3d(Poly3DCollection(dt, facecolors=dc, alpha=0.35,
                                        edgecolors="none"))
    allb = np.vstack([mesh.bounds, dev.bounds])
    ctr = allb.mean(axis=0)
    span = (allb.max(axis=0) - allb.min(axis=0)).max()
    ax.set_xlim(ctr[0] - span / 2, ctr[0] + span / 2)
    ax.set_ylim(ctr[1] - span / 2, ctr[1] + span / 2)
    ax.set_zlim(0, span)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)


def overhang_check(m):
    """Faces that face downward and are above the bed."""
    tri = m.vertices[m.faces]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(n, axis=1)
    ln[ln == 0] = 1
    n = n / ln[:, None]
    area = ln / 2.0
    z = tri[:, :, 2].mean(axis=1)
    bad = (n[:, 2] < -math.cos(math.radians(45))) & (z > 0.5)
    return bad, area


if __name__ == "__main__":
    m = build()
    dev = device_ghost(H)
    print(f"cone: volume {m.volume/1000:.1f} cm3  watertight {m.is_watertight}")
    print(f"      bounds {np.round(m.bounds, 1).tolist()}")
    m.export("alarmclock-stand/c6_cone.stl")
    bad, area = overhang_check(m)
    print(f"      overhang faces >45deg: {int(bad.sum())}  area {area[bad].sum():.1f} mm2")
    render(m, dev, "alarmclock-stand/c6_cone.png", "6 - tall cone (90 mm, open top, cable hole)")
    render(m, dev, "alarmclock-stand/c6_cone_low.png", "6 - tall cone, low angle",
           elev=6, azim=-40)
