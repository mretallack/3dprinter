"""v3: hooped top with a ROUND COLLAR under the loop.

The v2 loop was centred, but its feet rested on the five-pointed star's
sloping dome at different heights, so it looked tilted / off-centre.
A small round collar gives the loop a flat, symmetric seat.
"""
from pathlib import Path
import numpy as np
import trimesh
from shapely.geometry import Polygon
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TOP = ROOT / "originals" / "Christmas Tree Top.stl"

# --- loop (mm) ------------------------------------------------------------
WO = 5.6      # outer width
WI = 2.8      # hole width
HV = 2.6      # outer straight side height
HVI = 2.3     # inner straight side height
TH = 2.0      # thickness front-to-back
# --- collar ---------------------------------------------------------------
COLLAR_R = 2.8      # collar radius
COLLAR_H = 1.5      # collar height above the dome
EMBED = 1.0        # loop sinks this far into the collar


def loop_polygon():
    a, b = WO / 2, WI / 2
    outer = [(-a, 0), (-a, HV), (0.0, HV + a), (a, HV), (a, 0)]
    inner = [(-b, 0), (-b, HVI), (0.0, HVI + b), (b, HVI), (b, 0)]
    return Polygon(outer, [inner])


def build_loop():
    mesh = trimesh.creation.extrude_polygon(loop_polygon(), height=TH)
    mesh.apply_transform(trimesh.transformations.rotation_matrix(np.radians(90), [1, 0, 0]))
    mesh.apply_translation([0, -TH / 2, 0])
    return mesh


def load_top():
    m = trimesh.load(TOP)
    if isinstance(m, trimesh.Scene):
        m = trimesh.util.concatenate(tuple(m.geometry.values()))
    v = m.vertices
    apex_xy = v[v[:, 2] > v[:, 2].max() - 1.0][:, :2].mean(axis=0)
    lo, hi = m.bounds
    m.apply_translation([-apex_xy[0], -apex_xy[1], -lo[2]])
    return m, (hi[2] - lo[2])


def main():
    top, apex_z = load_top()

    collar = trimesh.creation.cylinder(radius=COLLAR_R, height=COLLAR_H, sections=64)
    collar.apply_translation([0, 0, apex_z - 0.6 + COLLAR_H / 2])

    loop = build_loop()
    loop.apply_translation([0, 0, apex_z - 0.6 + COLLAR_H - EMBED])

    combined = trimesh.boolean.union([top, collar, loop], engine="manifold")
    combined.merge_vertices()
    trimesh.repair.fix_normals(combined)
    if not combined.is_watertight:
        import pymeshfix
        mf = pymeshfix.MeshFix(combined.vertices, combined.faces)
        mf.repair()
        combined = trimesh.Trimesh(mf.points, mf.faces, process=True)
        combined.merge_vertices()
        trimesh.repair.fix_normals(combined)

    out = ROOT / "hoop" / "Christmas Tree Top with hoop v3.stl"
    combined.export(out)

    vol = combined.volume / 1000
    b = combined.bounds
    n = combined.face_normals
    cz = combined.triangles[:, :, 2].mean(axis=1)
    mask = (n[:, 2] < -np.cos(np.radians(45))) & (cz > 0.5)
    print(f"v3: watertight={combined.is_watertight} vol={vol:.2f} cm3 PLA~{vol*1.24:.1f} g")
    print(f"  size X={b[1][0]-b[0][0]:.1f} Y={b[1][1]-b[0][1]:.1f} Z={b[1][2]-b[0][2]:.1f} mm")
    print(f"  overhang>45: {int(mask.sum())} faces {combined.area_faces[mask].sum():.1f} mm2")

    views(combined, ROOT / "hoop" / "v3_4views.png")


def views(m, path):
    fig = plt.figure(figsize=(12, 12))
    tris = m.vertices[m.faces]
    for i, (t, e, a) in enumerate([("front", 0, -90), ("side", 0, 0),
                                   ("45 deg", 0, -45), ("iso", 25, -60)]):
        ax = fig.add_subplot(2, 2, i + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(tris, facecolor="#d4a017",
                                             edgecolor="#7a5b00", linewidths=0.1))
        lo, hi = m.bounds
        c = (lo + hi) / 2
        s = (hi - lo) / 2 * 1.1
        ax.set_xlim(c[0] - s[0], c[0] + s[0])
        ax.set_ylim(c[1] - s[1], c[1] + s[1])
        ax.set_zlim(0, c[2] + s[2])
        ax.set_box_aspect((s[0], s[1], s[2]))
        ax.view_init(elev=e, azim=a)
        ax.set_title(t)
        ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(path, dpi=100)
    print("saved", path.name)


if __name__ == "__main__":
    main()
