"""Render the whole tree assembled, with the hooped Top, for review."""
from pathlib import Path
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ORIG = ROOT / "originals"

def load(p):
    m = trimesh.load(p)
    if isinstance(m, trimesh.Scene):
        m = trimesh.util.concatenate(tuple(m.geometry.values()))
    return m

def place(m, z):
    lo, hi = m.bounds
    m = m.copy()
    m.apply_translation([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, z - lo[2]])
    return m

order = [ORIG / "Christmas Tree Bottom.stl"] + \
        [ORIG / f"Christmas Tree Layer {i}.stl" for i in range(1, 8)]
meshes = []
z = 0.0
for f in order:
    m = place(load(f), z)
    meshes.append(m)
    z += m.bounds[1][2] - m.bounds[0][2]
for f in [ORIG / "Christmas Tree Stick.stl", HERE / "Christmas Tree Top with hoop.stl"]:
    m = place(load(f), z)
    meshes.append(m)
    z += m.bounds[1][2] - m.bounds[0][2]

fig = plt.figure(figsize=(7, 9))
ax = fig.add_subplot(111, projection="3d")
for m in meshes:
    ax.add_collection3d(Poly3DCollection(m.vertices[m.faces], facecolor="#2e8b57",
                                         edgecolor="#1b4d31", linewidths=0.1))
lo = np.min([m.bounds[0] for m in meshes], axis=0)
hi = np.max([m.bounds[1] for m in meshes], axis=0)
c = (lo + hi) / 2
e = (hi - lo) / 2 * 1.06
ax.set_xlim(c[0] - e[0], c[0] + e[0])
ax.set_ylim(c[1] - e[1], c[1] + e[1])
ax.set_zlim(0, c[2] + e[2])
ax.set_box_aspect((e[0], e[1], e[2]))
ax.view_init(elev=16, azim=-58)
ax.set_axis_off()
ax.set_title(f"Tree assembled with hooped top  ({z:.0f} mm tall)")
plt.tight_layout()
plt.savefig(HERE / "tree_with_hoop.png", dpi=110)
print("saved tree_with_hoop.png  height", round(z, 1), "mm")
