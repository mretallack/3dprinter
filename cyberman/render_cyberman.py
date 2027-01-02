"""Render the printable CyberMan for a quick visual check."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = Path(__file__).resolve().parent
SRC = HERE / "cybermanV1_solid_90mm.stl"


def render(mesh, out, title, elev, azim):
    tri = mesh.vertices[mesh.faces]
    n = mesh.face_normals
    light = np.array([0.4, -0.6, 0.7])
    light = light / np.linalg.norm(light)
    shade = np.clip(n @ light, 0.0, 1.0)
    base = np.array([0.25, 0.45, 0.75])
    colors = np.clip(base[None, :] * (0.35 + 0.75 * shade[:, None]), 0, 1)

    fig = plt.figure(figsize=(7, 8))
    ax = fig.add_subplot(111, projection="3d")
    ax.add_collection3d(
        Poly3DCollection(tri, facecolors=colors, edgecolors="none", linewidths=0)
    )
    lo, hi = mesh.bounds
    mid = (lo + hi) / 2.0
    ext = (hi - lo) * 0.55
    ax.set_xlim(mid[0] - ext[0], mid[0] + ext[0])
    ax.set_ylim(mid[1] - ext[1], mid[1] + ext[1])
    ax.set_zlim(mid[2] - ext[2], mid[2] + ext[2])
    ax.set_box_aspect(tuple(ext))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(out, dpi=140, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", out)


def main():
    mesh = trimesh.load(SRC)
    mesh.merge_vertices()
    render(mesh, HERE / "cyberman_iso.png", "CyberMan - solid 90 mm", 12, -35)
    render(mesh, HERE / "cyberman_front.png", "CyberMan - front", 2, 0)
    render(mesh, HERE / "cyberman_side.png", "CyberMan - side", 2, 90)


if __name__ == "__main__":
    main()
