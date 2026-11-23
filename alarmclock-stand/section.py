import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

R_BASE_OUT, R_TOP_OUT, R_TOP_IN, R_BASE_IN = 40.0, 25.0, 22.0, 37.6
H, PLATE, R_CABLE = 88.0, 2.4, 10.0
r_in_plate = R_BASE_IN - (R_BASE_IN - R_TOP_IN) * (PLATE / H)

fig, ax = plt.subplots(figsize=(7, 8), dpi=110)
wall = "#2f6bb0"
# right half of the section
ax.add_patch(Polygon([(R_CABLE,0),(R_BASE_OUT,0),(R_TOP_OUT,H),(R_TOP_IN,H),
                      (r_in_plate,PLATE),(R_CABLE,PLATE)], closed=True,
                     facecolor=wall, edgecolor="#12325c", lw=1.2))
# mirror
ax.add_patch(Polygon([(-R_CABLE,0),(-R_BASE_OUT,0),(-R_TOP_OUT,H),(-R_TOP_IN,H),
                      (-r_in_plate,PLATE),(-R_CABLE,PLATE)], closed=True,
                     facecolor=wall, edgecolor="#12325c", lw=1.2))
# device ghost
ax.add_patch(Rectangle((-23,H),46,22.5, facecolor="#b9b9bd", alpha=.55,
                       edgecolor="#8a8a90", lw=1))
# cable path: port at back-bottom of device, down the hollow, out the base hole
cable = [(-16,H+3),(-16,H-2),(-9,PLATE+1),(0,PLATE-1),(0,-8)]
ax.plot([p[0] for p in cable],[p[1] for p in cable], color="#111", lw=3,
        solid_capstyle="round", zorder=5)
ax.annotate("USB-C port", (-16,H+3), xytext=(-16,H+18), fontsize=9,
            ha="center", arrowprops=dict(arrowstyle="-", lw=.8))
ax.annotate("cable inside the hollow", (-12,50), xytext=(-36,62), fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=.8))
ax.annotate("out the Ø20 hole", (0,-4), xytext=(14,-14), fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=.8))
ax.annotate("device rests on rim", (0,H), xytext=(0,H+34), fontsize=9, ha="center",
            arrowprops=dict(arrowstyle="->", lw=.8))
ax.axhline(0, color="#555", lw=1)
ax.text(44, -2.5, "table", fontsize=8, color="#555")
ax.set_xlim(-52,52); ax.set_ylim(-20,132)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("cone, cut in half: cable path", fontsize=11)
fig.tight_layout(); fig.savefig("c6_cone_section.png", bbox_inches="tight")
