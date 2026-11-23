#!/usr/bin/env python3
"""Option 6 -- hollow cone sized to the Waveshare ESP32-S3-Touch-LCD-1.54.

Device: 46 x 46 mm face, 22.5 mm deep (from esp32_lcd154_stand.scad).
The device rests on the top rim -- no containment. The opening is smaller
than the device, so the square face sits flat on a 13 mm ring. The cable
drops through the hollow body and out the 20 mm hole in the base plate.

Why this beats the previous stand: one wide flat base on the bed, no raft,
no tall thin walls, no snap hook. Prints with zero overhangs.
"""
import math
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# ---- device (mm)
DEV_W = 46.0          # square face width
DEV_D = 22.5          # depth behind the screen
DEV_H = 46.0          # face height

# ---- geometry (mm)
R_BASE_OUT = 35.0     # 70 mm base -- wide, fights warp
R_TOP_OUT = 25.0      # 50 mm top
R_TOP_IN = 22.0       # 44 mm opening -> 46 mm device rests on the 3 mm rim
R_BASE_IN = 33.4      # 1.6 mm wall at the base
H = 55.0              # 55 mm lift -- short and stable
PLATE = 1.6           # base plate thickness
R_CABLE = 10.0        # 20 mm cable hole in the bottom
NOTCH_W = 12.0        # cable notch in the base edge


def frustum_profile():
    """Closed (r, z) polygon revolved around z."""
    r_in_plate = R_BASE_IN - (R_BASE_IN - R_TOP_IN) * (PLATE / H)
    pts = [
        (R_CABLE, 0.0),
        (R_BASE_OUT, 0.0),
        (R_TOP_OUT, H),
        (R_TOP_IN, H),
        (r_in_plate, PLATE),
        (R_CABLE, PLATE),
        (R_CABLE, 0.0),          # close the loop
    ]
    return pts


def build():
    poly = trimesh.creation.revolve(
        np.array(frustum_profile(), dtype=float), sections=180, transform=None
    )
    poly.merge_vertices()
    # cable notch: a 12 mm channel from the centre hole out through the edge,
    # so the cable leaves flat instead of being pinched under the base.
    notch = trimesh.creation.box(extents=(NOTCH_W, R_BASE_OUT + 2.0, PLATE + 2.0))
    notch.apply_translation((0.0, R_BASE_OUT / 2.0, PLATE / 2.0 - 1.0))
    poly = trimesh.boolean.difference([poly, notch])
    poly.merge_vertices()
    return poly


def device_ghost(z):
    m = trimesh.creation.box(extents=(DEV_W, DEV_D, DEV_H))
    m.apply_translation((0, 0, z + DEV_H / 2.0))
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
    print(f"cone6: volume {v:.1f} cm3  watertight {m.is_watertight}")
    print(f"       bounds {np.round(m.bounds, 1).tolist()}")
    print(f"       PLA ~{v*1.24:.0f} g   print ~{v*1.24/22:.1f} h solid")
    m.export("alarmclock-stand/c6_cone_device.stl")
    bad, area = overhang_check(m)
    print(f"       overhang faces >45deg: {int(bad.sum())}  area {area[bad].sum():.1f} mm2")
    render(m, dev, "alarmclock-stand/c6_cone_device.png",
           "6 - cone for 46 mm device (55 mm tall, open top, cable notch)")
    render(m, dev, "alarmclock-stand/c6_cone_device_low.png",
           "6 - cone for 46 mm device, low angle", elev=6, azim=-40)
    render(m, dev, "alarmclock-stand/c6_cone_bottom.png",
           "6 - bottom: cable hole + edge notch", elev=-72, azim=-90)
    render(m, dev, "alarmclock-stand/c6_cone_front.png",
           "6 - cone, front view", elev=4, azim=0)
    render(m, dev, "alarmclock-stand/c6_cone_top.png",
           "6 - cone, top view", elev=58, azim=-35)
