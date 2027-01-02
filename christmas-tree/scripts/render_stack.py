import trimesh, numpy as np, glob
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

def load(f):
    m = trimesh.load(f)
    if isinstance(m, trimesh.Scene):
        m = trimesh.util.concatenate(tuple(m.geometry.values()))
    return m

order = ["Christmas Tree Bottom.stl"] + [f"Christmas Tree Layer {i}.stl" for i in range(1,8)]
meshes = []
z = 0.0
for f in order:
    m = load(f)
    lo, hi = m.bounds
    h = hi[2]-lo[2]
    m.apply_translation([-(lo[0]+hi[0])/2, -(lo[1]+hi[1])/2, z-lo[2]])
    meshes.append(m)
    z += h
for f in ["Christmas Tree Stick.stl", "Christmas Tree Top.stl"]:
    m = load(f)
    lo, hi = m.bounds
    m.apply_translation([-(lo[0]+hi[0])/2, -(lo[1]+hi[1])/2, z-lo[2]])
    meshes.append(m)
    z += hi[2]-lo[2]

fig = plt.figure(figsize=(7,9))
ax = fig.add_subplot(111, projection="3d")
for m in meshes:
    tris = m.vertices[m.faces]
    pc = Poly3DCollection(tris, facecolor="#3f8f4f", edgecolor="#1f3f25", linewidths=0.15, alpha=1.0)
    ax.add_collection3d(pc)
lo = np.min([m.bounds[0] for m in meshes], axis=0)
hi = np.max([m.bounds[1] for m in meshes], axis=0)
c = (lo+hi)/2; e = (hi-lo)/2*1.05
ax.set_xlim(c[0]-e[0], c[0]+e[0]); ax.set_ylim(c[1]-e[1], c[1]+e[1]); ax.set_zlim(0, c[2]+e[2])
ax.set_box_aspect((e[0], e[1], e[2]))
ax.view_init(elev=18, azim=-55)
ax.set_axis_off()
ax.set_title(f"Tree stacked (bottom -> top)  height {z:.0f} mm")
plt.tight_layout()
plt.savefig("assembled.png", dpi=110)
print("Saved assembled.png  total height", round(z,1), "mm")
