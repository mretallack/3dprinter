import trimesh, glob, os, numpy as np

for f in sorted(glob.glob("*.stl")):
    try:
        m = trimesh.load(f)
    except Exception as e:
        print(f"{f}: LOAD FAIL {e}")
        continue
    if isinstance(m, trimesh.Scene):
        m = trimesh.util.concatenate(tuple(m.geometry.values()))
    b = m.bounds
    size = b[1] - b[0]
    vol = m.volume
    area = m.area
    wt = m.is_watertight
    # overhang faces: downward normals below -cos45 above z=0.5
    n = m.face_normals
    cz = m.triangles[:,:,2].mean(axis=1)
    mask = (n[:,2] < -np.cos(np.radians(45))) & (cz > 0.5)
    ov_f = int(mask.sum()); ov_a = float(m.area_faces[mask].sum()) if mask.any() else 0.0
    print(f"{f}")
    print(f"   size X={size[0]:.1f} Y={size[1]:.1f} Z={size[2]:.1f} mm  min_z={b[0][2]:.2f}")
    print(f"   vol={vol:.2f} cm3  PLA~{vol*1.24:.1f} g  watertight={wt}  faces={len(m.faces)}")
    print(f"   overhang faces={ov_f} area={ov_a:.1f} mm2")
