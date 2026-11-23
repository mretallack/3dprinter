#!/usr/bin/env python3
"""Option 7 -- open-bottom cone. No base plate at all.

The printed base plate was a solid disc on the bed -- that is the part that
warped. This version deletes the plate: the cone is a plain hollow tube whose
bottom face is a 5.6 mm wide ring. The ring sits flat on the bed, so the
footprint is the same 70 mm, but there is no solid disc to pull itself flat.

The cable needs no notch now: it falls down the hollow and leaves under the
bottom rim. Prints with zero overhangs and zero supports.
"""
import math
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

DEV_W = 46.0
DEV_D = 22.5
DEV_H = 46.0

R_FOOT = 39.0      # 78 mm foot flange -> wide flat ring on the bed
R_BASE_OUT = 35.0  # 70 mm base
R_TOP_OUT = 25.0   # 50 mm top
R_TOP_IN = 22.0    # 44 mm opening -> device rests on the 3 mm rim
R_BASE_IN = 33.4   # 1.6 mm wall
FOOT = 1.0         # foot flange thickness
H = 55.0           # 55 mm lift

LIGHT = np.array([0.35, -0.5, 0.8])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def profile():
    """Closed (r, z) polygon. No plate: the bottom is a ring."""
    pts = [
        (R_BASE_IN, 0.0),
        (R_FOOT, 0.0),
        (R_FOOT, FOOT),
        (R_BASE_OUT, FOOT),
        (R_TOP_OUT, H),
        (R_TOP_IN, H),
        (R_BASE_IN, 0.0),   # close the loop
    ]
    return pts


def build():
    m = trimesh.creation.revolve(np.array(profile(), dtype=float), sections=200)
    m.merge_vertices()
    return m


def device_ghost(z):
    m = trimesh.creation.box(extents=(DEV_W, DEV_D, DEV_H))
    m.apply_translation((0, 0, z + DEV_H / 2.0))
    return m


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
    v = m.volume / 1000.0
    print(f"open cone: volume {v:.1f} cm3  watertight {m.is_watertight}")
    print(f"           bounds {np.round(m.bounds, 1).tolist()}")
    print(f"           PLA ~{v*1.24:.0f} g   print ~{v*1.24/22:.1f} h solid")
    bad, area = overhang_check(m)
    print(f"           overhang faces >45deg: {int(bad.sum())}  area {area[bad].sum():.1f} mm2")
    m.export("alarmclock-stand/c7_cone_open.stl")
    render(m, dev, "alarmclock-stand/c7_cone_open.png",
           "7 - open-bottom cone, no base plate (55 mm tall, 78 mm ring)", elev=18, azim=-55)
    render(m, dev, "alarmclock-stand/c7_cone_open_low.png",
           "7 - open-bottom cone, low angle", elev=6, azim=-40)
    render(m, dev, "alarmclock-stand/c7_cone_open_bottom.png",
           "7 - bottom: 5.6 mm ring, no plate", elev=-70, azim=-90)
    render(m, dev, "alarmclock-stand/c7_cone_open_front.png",
           "7 - open-bottom cone, front view", elev=2, azim=0)
