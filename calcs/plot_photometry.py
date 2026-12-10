"""Plot the point-by-point design grid (calcs/out/photometry_grid.csv) over the intersection outline:
docs/img/illuminance_grid.png. Needs matplotlib."""
import csv, math, pathlib, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design as D  # noqa: E402

rows = [tuple(map(float, r[:3])) for r in list(csv.reader(open(HERE / "out/photometry_grid.csv")))[1:]]
fig, ax = plt.subplots(figsize=(7.2, 7.6), dpi=150)
lim_x, lim_y = D.XW_SR[1] + 25, D.XW_CR[1] + 25
# curbs: both roads and the corner returns
for sx in (1, -1):
    for sy in (1, -1):
        cx, cy = sx * (D.CR_HALF + D.CORNER_R), sy * (D.SR_HALF + D.CORNER_R)
        t = [math.radians(a) for a in range(0, 91, 3)]
        ax.plot([cx - sx * D.CORNER_R * math.cos(a) for a in t], [cy - sy * D.CORNER_R * math.sin(a) for a in t], color="0.4", lw=1)
        ax.plot([sx * D.CR_HALF, sx * D.CR_HALF], [cy, sy * lim_y], color="0.4", lw=1)
        ax.plot([cx, sx * lim_x], [sy * D.SR_HALF, sy * D.SR_HALF], color="0.4", lw=1)
for s in (1, -1):    # crosswalk bands
    ax.add_patch(Rectangle((s * D.XW_SR[0] if s > 0 else -D.XW_SR[1], -D.SR_HALF), D.XW_SR[1] - D.XW_SR[0], 2 * D.SR_HALF, fill=False, ls=":", color="0.55"))
    ax.add_patch(Rectangle((-D.CR_HALF, s * D.XW_CR[0] if s > 0 else -D.XW_CR[1]), 2 * D.CR_HALF, D.XW_CR[1] - D.XW_CR[0], fill=False, ls=":", color="0.55"))
sc = ax.scatter([r[0] for r in rows], [r[1] for r in rows], c=[r[2] for r in rows], s=14, marker="s", cmap="viridis", vmin=0, vmax=max(r[2] for r in rows))
for l in D.LUMINAIRES:
    if abs(l.x) < 100:
        ex, ey = D.arm_end(l)
        ax.plot([l.x, ex], [l.y, ey], color="#d97706", lw=2)
        ax.plot(l.x, l.y, "o", color="#d97706", ms=5)
        ax.annotate(l.name.split()[0], (l.x, l.y), xytext=(6 * (1 if l.x > 0 else -1), 6 * (1 if l.y > 0 else -1)), textcoords="offset points", ha="left" if l.x > 0 else "right", fontsize=8)
ill = D.illuminance()
ax.set_title(f"Point-by-point illuminance, {ill['grid_ft']:.0f} ft design grid, LLF {D.LLF}\n"
             f"average {ill['avg']:.2f} fc, minimum {ill['min']:.2f} fc, avg/min {ill['avg_min']:.2f} "
             f"({ill['check']['avg_min']:.2f} on a {ill['check_ft']:.0f} ft grid); RP-8-22: {D.RP8_TARGET_FC:.2f} fc, 3.0 max",
             fontsize=9)
ax.set_aspect("equal"); ax.set_xlim(-lim_x, lim_x); ax.set_ylim(-lim_y, lim_y)
ax.set_xlabel("ft east of the CR 47 centerline (NY 990 runs left to right)", fontsize=8)
ax.set_ylabel("ft north of the NY 990 centerline", fontsize=8)
ax.tick_params(labelsize=7)
cb = fig.colorbar(sc, ax=ax, shrink=0.8); cb.set_label("horizontal illuminance (fc)", fontsize=8); cb.ax.tick_params(labelsize=7)
out = HERE.parent / "docs/img/illuminance_grid.png"
fig.tight_layout(); fig.savefig(out, bbox_inches="tight", pad_inches=0.06); print(out)
