"""v5: v3's loop on a collar, but PROPERLY CENTRED.

Bug in v1-v3: build_loop() rotated the flat ring into the XZ plane, which
moved it to y = -TH..0, and then translated it by -TH/2, so the ring sat at
y = -3.0..-1.0 -- a 2 mm sideways offset. That is why the hoop looked off to
one side in every version.

v5 centres the loop on the top's true centre (the star base's bounding-box
centre) and fixes the ring offset.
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
ROOT = HERE.parent
TOP = ROOT / "originals" / "Christmas Tree Top.stl"

# --- loop (mm) ------------------------------------------------------------
WO = 5.6      # outer width
WI = 2.8      # hole width
HV = 2.6      # outer straight side height
HVI = 2.3     # inner straight side height
TH = 2.0      # thickness front-to-back
# --- collar ---------------------------------------------------------------
COLLAR_R = 2.8
COLLAR_H = 1.5
EMBED = 1.0


def loop_polygon():
    a, b = WO / 2, WI / 2
    outer = [(-a, 0), (-a, HV), (0.0, HV + a), (a, HV), (a, 0)]
    inner = [(-b, 0), (-b, HVI), (0.0, HVI + b), (b, HVI), (b, 0)]
    return Polygon(outer, [inner])


def build_loop():
    """Flat ring standing in the XZ plane, centred on x=0 and y=0."""
    mesh = trimesh.creation.extrude_polygon(loop_polygon(), height=TH)
    mesh.apply_transform(trimesh.transformations.rotation_matrix(np.radians(90), [1, 0, 0]))
    lo, hi = mesh.bounds
    # centre the ring on the axis -- this is the line that was wrong before
    mesh.apply_translation([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0])
    return mesh


def load_top():
    m = trimesh.load(TOP)
    if isinstance(m, trimesh.Scene):
        m = trimesh.util.concatenate(tuple(m.geometry.values()))
    v = m.vertices
    lo, hi = m.bounds
    base = v[v[:, 2] < lo[2] + 0.3][:, :2]
    cx, cy = (base.min(0) + base.max(0)) / 2      # star base centre
    m.apply_translation([-cx, -cy, -lo[2]])
    return m, (hi[2] - lo[2])


def main():
    top, apex_z = load_top()

    collar = trimesh.creation.cylinder(radius=COLLAR_R, height=COLLAR_H, sections=96)
    collar.apply_translation([0, 0, apex_z - 0.6 + COLLAR_H / 2])

    loop = build_loop()
    loop.apply_translation([0, 0, apex_z - 0.6 + COLLAR_H - EMBED])

    combined = trimesh.boolean.union([top, collar, loop], engine="manifold")
    trimesh.repair.fix_normals(combined)
    if not combined.is_watertight:
        import pymeshfix
        mf = pymeshfix.MeshFix(combined.vertices, combined.faces)
        mf.repair()
        combined = trimesh.Trimesh(mf.points, mf.faces, process=True)
        trimesh.repair.fix_normals(combined)

    out = HERE / "Christmas Tree Top with hoop v5.stl"
    combined.export(out)

    b = combined.bounds
    print(f"v5: watertight={combined.is_watertight} vol={combined.volume/1000:.2f} cm3")
    print(f"  size X={b[1][0]-b[0][0]:.1f} Y={b[1][1]-b[0][1]:.1f} Z={b[1][2]-b[0][2]:.1f} mm")
    print(f"  loop footprint: X {(loop.bounds[0][0]+loop.bounds[1][0])/2:.2f}  "
          f"Y {(loop.bounds[0][1]+loop.bounds[1][1])/2:.2f}  (should be 0.00 / 0.00)")
    print(f"  collar centre: 0.00 / 0.00")

    topdown(combined, HERE / "v5_topdown.png")
    views(combined, HERE / "v5_4views.png")


def topdown(m, path):
    """Plain top-down orthographic view -- the same look as the slicer."""
    fig, ax = plt.subplots(figsize=(7, 7))
    tris = m.vertices[m.faces]
    from matplotlib.collections import PolyCollection
    polys = tris[:, :, :2]
    pc = PolyCollection(polys, facecolors="#d4a017", edgecolors="#7a5b00", linewidths=0.05)
    ax.add_collection(pc)
    lo, hi = m.bounds
    ax.set_xlim(lo[0] - 1, hi[0] + 1)
    ax.set_ylim(lo[1] - 1, hi[1] + 1)
    ax.set_aspect("equal")
    ax.grid(True, linewidth=0.3)
    ax.set_title("v5 top-down")
    plt.tight_layout()
    plt.savefig(path, dpi=110)
    print("saved", path.name)


def views(m, path):
    fig = plt.figure(figsize=(12, 12))
    tris = m.vertices[m.faces]
    lo, hi = m.bounds
    c = (lo + hi) / 2
    s = (hi - lo) / 2 * 1.15
    for i, (t, e, a) in enumerate([("front", 0, -90), ("side", 0, 0),
                                   ("45 deg", 0, -45), ("iso", 25, -60)]):
        ax = fig.add_subplot(2, 2, i + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(tris, facecolor="#d4a017",
                                             edgecolor="#7a5b00", linewidths=0.1))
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
