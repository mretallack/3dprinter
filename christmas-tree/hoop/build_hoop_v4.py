"""v4: solid knob with a VERTICAL hole.

Why v1-v3 failed: the loop's hole ran sideways (horizontal axis). The slicer
had to bridge over the hole, so the printer closed it up into a solid fin.

A vertical hole needs no bridge. The knob prints as a plain tube:
concentric walls, no overhang, no supports. String goes down through the hole.

Design:
  - round knob sitting on the star apex, sunk 2 mm into the dome so it welds
  - vertical hole through the knob, all the way down into the top's cavity
  - small chamfer on the hole mouth so the string does not chafe
"""
from pathlib import Path
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TOP = ROOT / "originals" / "Christmas Tree Top.stl"

# --- knob (mm) ------------------------------------------------------------
KNOB_R = 3.4        # outer radius -> 6.8 mm wide
KNOB_H = 5.0        # height above the dome
HOLE_R = 1.5        # hole radius -> 3.0 mm bore
EMBED = 2.0         # knob sinks this far into the dome
SEGMENTS = 96


def load_top():
    m = trimesh.load(TOP)
    if isinstance(m, trimesh.Scene):
        m = trimesh.util.concatenate(tuple(m.geometry.values()))
    v = m.vertices
    apex_xy = v[v[:, 2] > v[:, 2].max() - 1.0][:, :2].mean(axis=0)
    lo, hi = m.bounds
    m.apply_translation([-apex_xy[0], -apex_xy[1], -lo[2]])
    return m, (hi[2] - lo[2])


def build_knob():
    """Outer cylinder minus a vertical bore, as one watertight solid."""
    outer = trimesh.creation.cylinder(radius=KNOB_R, height=KNOB_H, sections=SEGMENTS)
    outer.apply_translation([0, 0, KNOB_H / 2])
    # bore is taller than the knob so the difference cuts cleanly top and bottom
    bore = trimesh.creation.cylinder(radius=HOLE_R, height=KNOB_H + 4.0, sections=SEGMENTS)
    bore.apply_translation([0, 0, KNOB_H / 2])
    knob = trimesh.boolean.difference([outer, bore], engine="manifold")
    return knob


def main():
    top, apex_z = load_top()

    knob = build_knob()
    base_z = apex_z - EMBED
    knob.apply_translation([0, 0, base_z])

    combined = trimesh.boolean.union([top, knob], engine="manifold")

    # drill the bore right through the whole part so a string can pass through
    lo, hi = combined.bounds
    bore = trimesh.creation.cylinder(radius=HOLE_R, height=(hi[2] - lo[2]) + 6.0,
                                     sections=SEGMENTS)
    bore.apply_translation([0, 0, (lo[2] + hi[2]) / 2])
    combined = trimesh.boolean.difference([combined, bore], engine="manifold")
    trimesh.repair.fix_normals(combined)

    if not combined.is_watertight:
        import pymeshfix
        mf = pymeshfix.MeshFix(combined.vertices, combined.faces)
        mf.repair()
        combined = trimesh.Trimesh(mf.points, mf.faces, process=True)
        trimesh.repair.fix_normals(combined)

    out = HERE / "Christmas Tree Top with hoop v4.stl"
    combined.export(out)

    vol = combined.volume / 1000.0
    b = combined.bounds
    n = combined.face_normals
    cz = combined.triangles[:, :, 2].mean(axis=1)
    mask = (n[:, 2] < -np.cos(np.radians(45))) & (cz > 0.5)
    print(f"v4: watertight={combined.is_watertight} vol={vol:.2f} cm3 PLA~{vol*1.24:.1f} g")
    print(f"  size X={b[1][0]-b[0][0]:.1f} Y={b[1][1]-b[0][1]:.1f} Z={b[1][2]-b[0][2]:.1f} mm")
    print(f"  overhang>45: {int(mask.sum())} faces {combined.area_faces[mask].sum():.1f} mm2")
    print(f"  knob top z={base_z+KNOB_H:.2f} bore={HOLE_R*2:.1f} mm")

    # prove the bore is open: slice a horizontal section through the knob
    section = combined.section(plane_origin=[0, 0, base_z + KNOB_H / 2],
                               plane_normal=[0, 0, 1])
    if section is not None:
        p2, _ = section.to_2D()
        print(f"  section at knob mid-height: {len(p2.polygons_full)} ring(s)")
        for poly in p2.polygons_full:
            print(f"    ring area {poly.area:.2f} mm2, interior holes {len(poly.interiors)}")

    views(combined, HERE / "v4_4views.png")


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
