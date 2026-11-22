#!/usr/bin/env python3
"""Reprint of the stand that was printed yesterday (esp32_stand.stl).

Same outside shape, same seat, same cable slot. The solid base block is cut
hollow from the underside and braced with a rib grid, so the base is a shell
instead of a slab.

The cavity follows the taper of the base, so the outer wall keeps its full
thickness all the way up. A straight prism would break through the wall.
"""
import math
from pathlib import Path

import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from shapely.geometry import box as sbox
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
SRC = HERE / "esp32_stand_solid.stl"
WALL = 2.6        # side wall of the hollow base
ROOF = 37.0       # cavity depth: base block ends near z=37
RIB_T = 1.2       # rib thickness
RIB_SP = 26.0     # rib spacing -> bridgeable bays
LIGHT = np.array([0.35, -0.5, 0.8])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def big(poly):
    """Erosion can split a shape; keep the largest piece."""
    if poly.is_empty:
        return None
    if poly.geom_type == "MultiPolygon":
        return max(poly.geoms, key=lambda g: g.area)
    return poly


def ring(poly, n=160):
    """Sample a closed polygon boundary into n points, ordered by arc length."""
    b = poly.exterior
    pts = []
    L = b.length
    for i in range(n):
        p = b.interpolate(i * L / n)
        pts.append((p.x, p.y))
    return np.array(pts)


def loft(poly_lo, poly_hi, z_lo, z_hi, n=160):
    """Closed solid between two polygons at two heights."""
    a = ring(poly_lo, n)
    b = ring(poly_hi, n)
    # align start points so the quads do not twist
    k = int(np.argmin(((b - a[0]) ** 2).sum(axis=1)))
    b = np.roll(b, -k, axis=0)
    verts = np.vstack([np.column_stack([a, np.full(n, z_lo)]),
                       np.column_stack([b, np.full(n, z_hi)])])
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j])
        faces.append([i, n + j, n + i])
    # caps
    cl = len(verts)
    verts = np.vstack([verts, [[a[:, 0].mean(), a[:, 1].mean(), z_lo]]])
    ch = len(verts)
    verts = np.vstack([verts, [[b[:, 0].mean(), b[:, 1].mean(), z_hi]]])
    for i in range(n):
        j = (i + 1) % n
        faces.append([cl, j, i])
        faces.append([ch, n + i, n + j])
    m = trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=True)
    m.fix_normals()
    return m


def slice_poly(m, z):
    """Section polygon in the model's own x/y frame (to_planar shifts it)."""
    path, T = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]).to_planar()
    poly = path.polygons_full[0]
    from shapely.affinity import affine_transform
    return affine_transform(poly, [T[0, 0], T[0, 1], T[1, 0], T[1, 1], T[0, 3], T[1, 3]])


def loft_multi(rings, n=160):
    """One closed solid through several (z, polygon) rings."""
    base = ring(rings[0][1], n)
    pts = [base]
    for z, poly in rings[1:]:
        r = ring(poly, n)
        k = int(np.argmin(((r - pts[-1][0]) ** 2).sum(axis=1)))
        pts.append(np.roll(r, -k, axis=0))
    verts = []
    for (z, _), r in zip(rings, pts):
        verts.append(np.column_stack([r, np.full(n, z)]))
    verts = np.vstack(verts)
    faces = []
    for L in range(len(rings) - 1):
        a, b = L * n, (L + 1) * n
        for i in range(n):
            j = (i + 1) % n
            faces.append([a + i, a + j, b + j])
            faces.append([a + i, b + j, b + i])
    cl = len(verts)
    verts = np.vstack([verts, [[pts[0][:, 0].mean(), pts[0][:, 1].mean(), rings[0][0]]]])
    ch = len(verts)
    verts = np.vstack([verts, [[pts[-1][:, 0].mean(), pts[-1][:, 1].mean(), rings[-1][0]]]])
    for i in range(n):
        j = (i + 1) % n
        faces.append([cl, j, i])
        faces.append([ch, (len(rings) - 1) * n + i, (len(rings) - 1) * n + j])
    m = trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=True)
    m.fix_normals()
    return m


def build():
    m = trimesh.load(SRC)
    m.merge_vertices()

    lo = slice_poly(m, 0.4)
    # stepped cavity: each band is a straight prism inside its own slice, so it
    # can never poke through the sloping outer wall
    zs = list(np.arange(0.4, ROOF - 0.5, 2.0))
    lo_in = big(lo.buffer(-WALL))
    ib = lo_in.bounds
    ribs = []
    nx = max(1, int((ib[2] - ib[0]) // RIB_SP))
    ny = max(1, int((ib[3] - ib[1]) // RIB_SP))
    for i in range(nx + 1):
        x = ib[0] + (i + 0.5) * (ib[2] - ib[0]) / (nx + 1)
        ribs.append(sbox(x - RIB_T / 2, ib[1] - 3, x + RIB_T / 2, ib[3] + 3))
    for j in range(ny + 1):
        y = ib[1] + (j + 0.5) * (ib[3] - ib[1]) / (ny + 1)
        ribs.append(sbox(ib[0] - 3, y - RIB_T / 2, ib[2] + 3, y + RIB_T / 2))
    rib_poly = unary_union(ribs).intersection(lo_in.buffer(0.8))
    rib_mesh = trimesh.creation.extrude_polygon(rib_poly, height=ROOF + 4.0)
    rib_mesh.apply_translation((0, 0, -1.0))

    out = m
    for i, z in enumerate(zs):
        p = big(slice_poly(m, z).buffer(-WALL))
        if p is None or p.is_empty:
            continue
        z1 = zs[i + 1] if i + 1 < len(zs) else ROOF - 0.5
        band = trimesh.creation.extrude_polygon(p, height=(z1 - z) + 1.0)
        band.apply_translation((0, 0, z - 0.5))
        band = trimesh.boolean.difference([band, rib_mesh], engine="manifold")
        out = trimesh.boolean.difference([out, band], engine="manifold")
    out.merge_vertices()
    return out

    ib = lo.buffer(-WALL).bounds
    ribs = []
    nx = max(1, int((ib[2] - ib[0]) // RIB_SP))
    ny = max(1, int((ib[3] - ib[1]) // RIB_SP))
    for i in range(nx + 1):
        x = ib[0] + (i + 0.5) * (ib[2] - ib[0]) / (nx + 1)
        ribs.append(sbox(x - RIB_T / 2, ib[1] - 2, x + RIB_T / 2, ib[3] + 2))
    for j in range(ny + 1):
        y = ib[1] + (j + 0.5) * (ib[3] - ib[1]) / (ny + 1)
        ribs.append(sbox(ib[0] - 2, y - RIB_T / 2, ib[2] + 2, y + RIB_T / 2))
    rib_poly = unary_union(ribs).intersection(lo.buffer(-WALL + 0.6))
    rib_mesh = loft(rib_poly, rib_poly, -1.0, ROOF + 3.0)

    cav = trimesh.boolean.difference([cav, rib_mesh], engine="manifold")
    out = trimesh.boolean.difference([m, cav], engine="manifold")
    out.merge_vertices()
    return out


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
    m = build()
    v = m.volume / 1000.0
    print(f"light base: volume {v:.1f} cm3  watertight {m.is_watertight}")
    print(f"            bounds {np.round(m.bounds, 1).tolist()}")
    print(f"            PLA ~{v*1.24:.0f} g solid")
    m.export(HERE / "esp32_stand_light.stl")
    render(m, HERE / "light_iso.png", "reprint - hollow base with ribs", elev=18, azim=-55)
    render(m, HERE / "light_low.png", "reprint - low angle", elev=6, azim=-40)
    render(m, HERE / "light_bottom.png", "reprint - underside: ribs", elev=-65, azim=-90)
    render(m, HERE / "light_front.png", "reprint - front", elev=2, azim=0)
