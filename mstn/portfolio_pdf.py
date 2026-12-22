"""Standalone PDF for applications: a two-page project summary (letter, landscape) followed by the nine
printed sheets. Every number on the summary comes from the design module, the estimate and the quantity
check, so it matches the sheets. Also renders the README images taken from the printed set
(docs/img/sheets_overview.png, signal_plan_detail.png, phasing_detail.png).

usage: portfolio_pdf.py   (writes pdf/NY990_CR47_Portfolio.pdf; run after merge_pdfs.py and
calcs/plot_photometry.py)"""
import csv, pathlib, re, sys
import pymupdf as fitz

root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / "calcs"))
import design as D  # noqa: E402

W, H = 11 * 72, 8.5 * 72
M = 0.55 * 72
CSS = """
* { font-family: sans-serif; color: #1f2937; }
h1 { font-size: 19pt; margin: 0 0 2pt 0; color: #0f172a; }
h2 { font-size: 11pt; margin: 8pt 0 3pt 0; color: #0f3d6e; }
p, li { font-size: 8.6pt; line-height: 1.32; margin: 0 0 3pt 0; }
ul { margin: 0 0 0 12pt; padding: 0; }
.sub { font-size: 9.5pt; color: #475569; margin-bottom: 6pt; }
.cap { font-size: 7.5pt; color: #64748b; }
b { color: #0f172a; }
"""

total = next(int(r["amount"]) for r in csv.DictReader(open(root / "calcs/out/estimate_totals.csv")) if r["line"] == "Total")
qty = list(csv.DictReader(open(root / "calcs/out/quantities.csv")))
check = (root / "calcs/out/item_type_check.md").read_text()
m = re.search(r"(\d+) of (\d+) pay items carried on the models match; (\d+) differ", check)
match, n_model, differ = (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else (0, 0, -1)
if not m or differ or match != n_model:
    sys.exit("calcs/out/item_type_check.md does not show every model item matching: run compare_items.py first")
ill = D.illuminance()
chk, first = ill["check"], ill["cases"]["first layout"]
worst_fill = max(r[6] if r[6] is not None else r[5] for r in D.conduit_fill())
tagged = sum(1 for f in (root / "mstn/out").glob("items_*.csv") for _ in csv.DictReader(open(f)))
img = root / "docs" / "img"
vd = re.search(r"Worst branch drop \*\*([\d.]+)%\*\*.*?overall ([\d.]+)%", (root / "calcs/out/calculations.md").read_text())
cab_vd = f"{sum(D.cabinet_vd(D.service()[4])):.2f}"


def place(pg, x0, y0, w, h, name):
    """Insert an image at (x0, y0), as wide as w or as tall as h, whichever comes first; returns its rect."""
    pix = fitz.Pixmap(str(img / name))
    k = min(w / pix.width, h / pix.height)
    r = fitz.Rect(x0, y0, x0 + pix.width * k, y0 + pix.height * k)
    pg.insert_image(r, filename=str(img / name))
    return r


def crop(pg, x0, y0, x1, y1, dpi, name):
    """Render part of a printed sheet (inches from the top left) to docs/img/<name>."""
    pg.get_pixmap(dpi=dpi, clip=fitz.Rect(x0 * 72, y0 * 72, x1 * 72, y1 * 72)).save(img / name)


def montage(plan, name, dpi=24, gap=12):
    """The nine sheets, three by three, to docs/img/<name>."""
    pix = [p.get_pixmap(dpi=dpi) for p in plan]
    w, h = pix[0].width, pix[0].height
    out = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 3 * w + 4 * gap, 3 * h + 4 * gap), False)
    out.set_rect(out.irect, (236, 238, 241))
    for i, px in enumerate(pix):
        r, c = divmod(i, 3)
        px.set_origin(gap + c * (w + gap), gap + r * (h + gap))
        out.copy(px, px.irect)
    out.save(img / name)


def page(doc):
    return doc.new_page(width=W, height=H)


def html(pg, rect, body):
    """Write HTML into rect; returns the y where the text ends."""
    spare, _ = pg.insert_htmlbox(rect, body, css=CSS)
    if spare < 0:
        raise SystemExit(f"text does not fit in {rect}")
    return rect.y1 - spare


def footer(pg, n):
    pg.insert_text((M, H - 0.3 * 72), "NY 990 at CR 47 · portfolio design exercise on a fictional site · not for construction",
                   fontsize=7, color=(0.45, 0.5, 0.56))
    pg.insert_text((W - M - 30, H - 0.3 * 72), f"{n} / 11", fontsize=7, color=(0.45, 0.5, 0.56))


doc = fitz.open()
plan = fitz.open(root / "pdf" / "NY990_CR47_Plan_Set.pdf")
plan_toc = plan.get_toc()
# README and summary images from the printed set; crop edges checked to cut no text
crop(plan[4], 13.3, 4.65, 26.6, 14.25, 110, "signal_plan_detail.png")
crop(plan[5], 14.25, 7.3, 24.7, 9.5, 110, "phasing_detail.png")
montage(plan, "sheets_overview.png")
# ---------------------------------------------------------------- page 1: the project
p1 = page(doc)
col = 4.35 * 72
html(p1, fitz.Rect(M, M, M + col, H - 0.5 * 72), f"""
<h1>NY Route 990 at County Road 47</h1>
<div class="sub">Traffic signal replacement (span wire to mast arm) and intersection lighting.
A nine-sheet MicroStation plan set prepared to NYSDOT practice for a fictional intersection.
K. Fahrier, December 2026.</div>
<h2>Scope</h2>
<p>Replace a span-wire signal at a five-lane state route (72 ft, 45 mph) and a three-lane county road
(44 ft, 35 mph) with four mast-arm poles, ten 12 in. LED heads with flashing yellow arrows for the
NY 990 left turns, eight push-button pedestals with countdown heads and accessible pedestrian signals,
radar detection by lane group with dilemma-zone advance sensors, a new 120/240 V service and eight
LED luminaires.</p>
<h2>Deliverables</h2>
<ul>
<li>Title sheet, general notes and legend, estimate, removals plan, signal plan, signal details and
schedules, lighting plan, lighting circuits and calculations, standard sheets and special notes.</li>
<li>MicroStation design models (levels, cells, custom line styles, Item Types), sheet models with sheet
definitions, and a Print Organizer set that prints the PDF.</li>
<li>Calculations: mast arms, vehicle and pedestrian timing, detection zones, point-by-point
illuminance, service load, voltage drop, conduit fill and quantities.</li>
</ul>
<h2>Standards</h2>
<p>NYSDOT Standard Specifications (2025) sections 619, 670 and 680 with their pay items and standard
sheets; MUTCD 11th Edition with the New York State Supplement (2010); ANSI/IES RP-8-22; NEC 2023.</p>
<h2>Checks</h2>
<ul>
<li><b>Quantities on the model:</b> {n_model} pay items are carried as Item Types on {tagged}
MicroStation elements, and all {match} match the calculated quantities. The check fails on any
missing, misplaced or extra tag.</li>
<li><b>Estimate:</b> all {len(qty)} items checked against the NYSDOT Pay Item Catalog and priced from
NYSDOT bid history (low bids, 12/2023 to 12/2026): <b>${total:,}</b> with 4% mobilization and 10%
contingency.</li>
<li><b>Lighting:</b> point by point from the manufacturer's photometric files: {ill['avg']:.2f} fc
average and avg/min {ill['avg_min']:.2f} on a 5 ft grid ({chk['avg_min']:.2f} on a 1 ft grid), against the
RP-8-22 intersection criteria of {D.RP8_TARGET_FC:.2f} fc and 3.0.</li>
<li><b>Electrical:</b> voltage drop {vd.group(1)}% on the worst lighting branch, {vd.group(2)}% with the feeder
(limits 3% and 5%), {cab_vd}% at the signal cabinet; the fullest signal conduit at {worst_fill:.1f}% fill (NEC
Chapter 9 limit 40%); #6 bare ground wire in every signal conduit, closed into a loop around the
intersection (NYSDOT 680-3.12).</li>
</ul>
""")
x1 = M + col + 0.3 * 72
r = place(p1, x1, M + 0.62 * 72, W - M - x1, 4.2 * 72, "signal_plan_detail.png")
y = html(p1, fitz.Rect(x1, r.y1 + 4, W - M, r.y1 + 0.6 * 72),
         '<p class="cap">Signal plan (sheet 05): mast-arm poles P1 to P4, heads 1 to 10, pedestals PS1 to PS8 '
         'with countdown heads and APS, radar zones, pullboxes, conduit and the four road crossings, '
         'controller cabinet and service.</p>')
r = place(p1, x1, y + 0.15 * 72, W - M - x1, 1.4 * 72, "phasing_detail.png")
html(p1, fitz.Rect(x1, r.y1 + 4, W - M, r.y1 + 0.5 * 72),
     '<p class="cap">NEMA dual-ring phasing (sheet 06): lead-lead protected-permissive lefts on NY 990 '
     'with flashing yellow arrows, concurrent pedestrian phases.</p>')
footer(p1, 1)

# ---------------------------------------------------------------- page 2: lighting and the set
p2 = page(doc)
half = (W - 2 * M - 0.3 * 72) / 2
y = html(p2, fitz.Rect(M, M, M + half, 3.0 * 72), f"""
<h2>Lighting: the check that changed the design</h2>
<p>The first layout, sized by the lumen method, put 170 W luminaires on the four corners with the
arms aimed at the intersection center. Checked point by point with the photometric file of a real
luminaire in that class, it lit the intersection to {first['avg']:.1f} fc, twice the target, and on a
1 ft grid its average-to-minimum ratio was {first['avg_min_check']:.2f}, over the 3.0 limit:
{D.dark_crosswalks(first['at_min_check'])} fell behind the corner lights.</p>
<p>The final design uses a 100 W luminaire with the arms radial to the curb returns. Result on the
5 ft design grid ({ill['points']} points on the pavement out to the outer crosswalk lines): <b>{ill['avg']:.2f} fc
average, {ill['min']:.2f} fc minimum, avg/min {ill['avg_min']:.2f}</b>; on the 1 ft check grid
{chk['avg_min']:.2f}. Both pass, with less energy, and the luminaire moved to a pay item with real
NYSDOT bid history.</p>
""")
r = place(p2, M, y + 0.1 * 72, half, H - 1.05 * 72 - y, "illuminance_grid.png")
html(p2, fitz.Rect(M, r.y1 + 4, M + half, r.y1 + 0.5 * 72),
     '<p class="cap">Each square is one point of the 5 ft design grid. L1 to L4 are the corner luminaires '
     'on their radial arms; the Type II luminaires L5 to L8 stand on NY 990, 200 and 420 ft from the '
     'center, beyond the plot, and their light is included.</p>')
x2 = M + half + 0.3 * 72
html(p2, fitz.Rect(x2, M, W - M, 1.6 * 72), """
<h2>The plan set</h2>
<p>Nine 34 x 22 in. sheets follow this summary, printed from MicroStation 2026 (Bentley Education
license, hence the "Academic use only" stamp). The drawings, schedules and quantities are all generated
from one design module, so they cannot disagree.</p>
""")
ov = place(p2, x2, 1.6 * 72, W - M - x2, 4 * 72, "sheets_overview.png")
names = [t for _, t, _ in plan_toc]
what = ["location sketch, sheet index, design summary", "14 general notes, legend, 63 abbreviations",
        f"{len(qty)} pay items priced from NYSDOT bid history", "span-wire signal to remove, 1\" = 20'",
        "poles, heads, pedestals, radar, conduit, 1\" = 20'", "pole, head, timing, detector, conduit and cable schedules, phasing",
        "light standards, circuits, conduit, 1\" = 40'", "one-line diagram, luminaire schedule, illuminance, service load",
        "NYSDOT standard sheets, APS and radar special notes"]
rows = "".join(f"<tr><td><b>{n.split()[0]}</b></td><td>{' '.join(n.split()[1:])}</td><td>{w}</td></tr>" for n, w in zip(names, what))
html(p2, fitz.Rect(x2, ov.y1 + 6, W - M, H - 0.5 * 72),
     "<style>td{font-size:7.8pt;padding:1.2pt 4pt 1.2pt 0;vertical-align:top;} table{border-collapse:collapse;}</style>"
     f"<table>{rows}</table>")
footer(p2, 2)

doc.insert_pdf(plan)
toc = [[1, "Project summary", 1], [1, "Lighting and the plan set", 2]] + [[1, t, p + 2] for _, t, p in plan.get_toc()]
doc.set_toc(toc)
doc.set_metadata({"title": "NY 990 at CR 47 - Signal Replacement and Intersection Lighting (portfolio)",
                  "author": "K. Fahrier", "subject": "Portfolio project - not for construction",
                  "creator": "mstn/portfolio_pdf.py; sheets printed by MicroStation 2026 Print Organizer"})
out = root / "pdf" / "NY990_CR47_Portfolio.pdf"
doc.save(out, garbage=3, deflate=True)
print(out, doc.page_count, "pages", out.stat().st_size, "bytes")
