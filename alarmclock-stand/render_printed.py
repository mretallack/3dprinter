#!/usr/bin/env python3
"""Render the stand that was actually printed yesterday (esp32_stand.stl).

Read-only: this script only draws the existing mesh, it does not change it.
"""
import math
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

SRC = "alarmclock-stand/esp32_stand.stl"
LIGHT = np.array([0.35, -0.5, 0.8])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def shade(mesh, rgb):
    tri = mesh.vertices[mesh.faces]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(n, axis=1)
    ln[ln == 0] = 1
    n = n / ln[:, None]
    d = np.clip(n @ LIGHT, 0, 1)
    cols = np.array(rgb)[None, :] * (0.35 + 0.65 * d[:, None])
    return tri, np.clip(cols, 0, 1)


def render(mesh, path, title, elev=18, azim=-55):
    fig = plt.figure(figsize=(8, 8), dpi=110)
    ax = fig.add_subplot(111, projection="3d")
    tri, cols = shade(mesh, (0.20, 0.45, 0.78))
    ax.add_collection3d(Poly3DCollection(tri, facecolors=cols, edgecolors="none"))
    b = mesh.bounds
    ctr = b.mean(axis=0)
    span = (b.max(axis=0) - b.min(axis=0)).max()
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


if __name__ == "__main__":
    m = trimesh.load(SRC)
    m.merge_vertices()
    v = m.volume / 1000.0
    print(f"printed stand: volume {v:.1f} cm3  PLA ~{v*1.24:.0f} g solid")
    print(f"               bounds {np.round(m.bounds, 1).tolist()}")
    render(m, "alarmclock-stand/printed_iso.png",
           "printed stand - isometric", elev=18, azim=-55)
    render(m, "alarmclock-stand/printed_low.png",
           "printed stand - low angle", elev=6, azim=-40)
    render(m, "alarmclock-stand/printed_front.png",
           "printed stand - front", elev=2, azim=0)
    render(m, "alarmclock-stand/printed_side.png",
           "printed stand - side", elev=2, azim=90)
    render(m, "alarmclock-stand/printed_back.png",
           "printed stand - back", elev=8, azim=180)
