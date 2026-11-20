#!/usr/bin/env python3
"""Render stand_v3.stl to PNG from two angles."""
import numpy as np, trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

m = trimesh.load("alarmclock-stand/stand_v3.stl")
tri = m.vertices[m.faces]
n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
ln = np.linalg.norm(n, axis=1); ln[ln == 0] = 1
n = n / ln[:, None]
light = np.array([0.35, -0.55, 0.75]); light /= np.linalg.norm(light)
shade = np.clip((n @ light) * 0.5 + 0.5, 0.15, 1.0)
base = np.array([0.16, 0.42, 0.72])
cols = np.clip(base[None, :] * shade[:, None], 0, 1)
cols = np.hstack([cols, np.ones((len(cols), 1))])


def render(elev, azim, path, title):
    fig = plt.figure(figsize=(9, 9), dpi=110)
    ax = fig.add_subplot(111, projection="3d")
    pc = Poly3DCollection(tri, facecolors=cols, edgecolors="none")
    ax.add_collection3d(pc)
    lo, hi = m.bounds
    ctr = (lo + hi) / 2
    r = (hi - lo).max() / 2
    ax.set_xlim(ctr[0] - r, ctr[0] + r)
    ax.set_ylim(ctr[1] - r, ctr[1] + r)
    ax.set_zlim(ctr[2] - r, ctr[2] + r)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    print("wrote", path)


render(18, -60, "alarmclock-stand/v3_iso.png", "stand v3 - iso")
render(8, 118, "alarmclock-stand/v3_back.png", "stand v3 - open back")
