"""Add a hanging hoop to the top of the Christmas tree (the Top piece).

The hoop is a flat ring in the vertical (XZ) plane, extruded in Y, so it has
NO overhang steeper than 45 deg -- it prints standing up without supports.
Thread string through the hole to hang the tree.
"""
from pathlib import Path
import numpy as np
import trimesh
from shapely.geometry import Polygon
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                      # christmas-tree/
TOP = ROOT / "originals" / "Christmas Tree Top.stl"

# --- hoop geometry (mm) ---------------------------------------------------
WO = 9.0      # outer width
WI = 4.5      # hole width
HV = 3.5      # outer straight side height
HVI = 3.2     # inner straight side height
TH = 2.4      # thickness (front-to-back, Y)
EMBED = 1.5   # how far the hoop sinks into the cone apex


def hoop_polygon():
    a = WO / 2
    b = WI / 2
    outer = [(-a, 0), (-a, HV), (0.0, HV + a), (a, HV), (a, 0)]
    inner = [(-b, 0), (-b, HVI), (0.0, HVI + b), (b, HVI), (b, 0)]
    return Polygon(outer, [inner])


def build_hoop():
    poly = hoop_polygon()
    mesh = trimesh.creation.extrude_polygon(poly, height=TH)
    # shape is in XY extruded along Z; rotate so shape-Y -> world-Z, extrude -> Y
    R = trimesh.transformations.rotation_matrix(np.radians(90), [1, 0, 0])
    mesh.apply_transform(R)
    mesh.apply_translation([0, -TH / 2, 0])   # centre the thickness
    return mesh


def main():
    top = trimesh.load(TOP)
    if isinstance(top, trimesh.Scene):
        top = trimesh.util.concatenate(tuple(top.geometry.values()))
    lo, hi = top.bounds
    # centre on the APEX (centroid of the top 1 mm), not the bounding box --
    # the star's points make the bbox centre sit off the cone axis.
    v = top.vertices
    apex_xy = v[v[:, 2] > v[:, 2].max() - 1.0][:, :2].mean(axis=0)
    top.apply_translation([-apex_xy[0], -apex_xy[1], -lo[2]])
    apex_z = (hi[2] - lo[2])

    hoop = build_hoop()
    hoop.apply_translation([0, 0, apex_z - EMBED])

    # manifold engine gives a clean, watertight result (the default engine
    # leaves non-manifold edges where the hoop walls graze the cone).
    combined = trimesh.boolean.union([top, hoop], engine="manifold")
    combined.merge_vertices()
    trimesh.repair.fix_normals(combined)
    if not combined.is_watertight:
        import pymeshfix
        mf = pymeshfix.MeshFix(combined.vertices, combined.faces)
        mf.repair()
        combined = trimesh.Trimesh(mf.points, mf.faces, process=True)
        combined.merge_vertices()
        trimesh.repair.fix_normals(combined)

    out = ROOT / "hoop" / "Christmas Tree Top with hoop v2.stl"
    out.parent.mkdir(exist_ok=True)
    combined.export(out)

    # ---- report -----------------------------------------------------------
    n = combined.face_normals
    cz = combined.triangles[:, :, 2].mean(axis=1)
    mask = (n[:, 2] < -np.cos(np.radians(45))) & (cz > 0.5)
    vol = combined.volume / 1000.0
    b = combined.bounds
    print(f"top+hoop: watertight={combined.is_watertight}  vol={vol:.2f} cm3  PLA~{vol*1.24:.1f} g")
    print(f"  size X={b[1][0]-b[0][0]:.1f} Y={b[1][1]-b[0][1]:.1f} Z={b[1][2]-b[0][2]:.1f} mm")
    print(f"  overhang >45deg: {int(mask.sum())} faces, {combined.area_faces[mask].sum():.1f} mm2")

    render(combined, ROOT / "hoop" / "top_hoop_v2_iso.png", "Top with hoop - iso", 22, -60)
    render(combined, ROOT / "hoop" / "top_hoop_v2_front.png", "Top with hoop - front", 4, -90)
    render_topdown(combined, ROOT / "hoop" / "top_hoop_v2_top.png")


def render_topdown(m, path):
    fig = plt.figure(figsize=(6, 6))
    ax = fig.add_subplot(111)
    tris = m.vertices[m.faces]
    from matplotlib.collections import PolyCollection
    pc = PolyCollection(tris[:, :, :2], facecolor="#d4a017", edgecolor="#7a5b00", linewidths=0.15)
    ax.add_collection(pc)
    ax.autoscale_view()
    ax.set_xlim(-7,7); ax.set_ylim(-7,7)
    ax.set_aspect("equal")
    ax.axvline(0, color="red", lw=0.5)
    ax.axhline(0, color="red", lw=0.5)
    ax.set_title("Top-down: hoop vs apex centre (red cross)")
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close(fig)
    print("saved", path.name)


def render(m, path, title, elev, azim):
    fig = plt.figure(figsize=(6, 7))
    ax = fig.add_subplot(111, projection="3d")
    tris = m.vertices[m.faces]
    ax.add_collection3d(Poly3DCollection(tris, facecolor="#d4a017",
                                         edgecolor="#7a5b00", linewidths=0.2))
    lo, hi = m.bounds
    c = (lo + hi) / 2
    e = (hi - lo) / 2 * 1.15
    ax.set_xlim(c[0] - e[0], c[0] + e[0])
    ax.set_ylim(c[1] - e[1], c[1] + e[1])
    ax.set_zlim(c[2] - e[2], c[2] + e[2])
    ax.set_box_aspect((e[0], e[1], e[2]))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title)
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close(fig)
    print("saved", path.name)


if __name__ == "__main__":
    main()
