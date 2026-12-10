"""Lay out the 9 plan sheets (22 x 34 in., units inches) as JSON for build_sheets.py.

Plan sheets reference the design DGNs; tables, notes, schedules and the one-line diagram are drawn
from the same calculations (calcs/design.py, calcs/out/*.csv) that produced the quantities.
"""
import csv, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "calcs"))
import design as D  # noqa: E402

W, H = 34.0, 22.0
DGN = r"C:\Users\a\Documents\NYS-Signal\dgn"
LEVELS = {
    "SHT-BORDER": (0, 4, 0, "Sheet border"),
    "SHT-TITLE": (0, 2, 0, "Title block text"),
    "SHT-TEXT": (0, 0, 0, "Sheet notes and table text"),
    "SHT-TABLE": (0, 1, 0, "Table rules"),
    "SHT-DETAIL": (1, 2, 0, "Detail linework"),
    "SHT-DETAIL-LTG": (6, 2, 0, "Lighting detail linework"),
    "SHT-SYMBOL": (1, 1, 0, "Legend symbols"),
    "SHT-CONDUIT-SIG": (1, 2, 2, "Legend: signal conduit"),
    "SHT-CONDUIT-LTG": (6, 2, 2, "Legend: lighting conduit"),
}
TITLES = [
    "TITLE SHEET", "GENERAL NOTES AND LEGEND", "ESTIMATE OF QUANTITIES", "REMOVALS PLAN",
    "SIGNAL PLAN", "SIGNAL DETAILS AND SCHEDULES", "LIGHTING PLAN", "LIGHTING CIRCUITS AND CALCULATIONS",
    "STANDARD SHEETS AND SPECIAL NOTES",
]


class Sheet:
    def __init__(self, n):
        self.n, self.el, self.refs = n, [], []

    def line(self, a, b, lv="SHT-TABLE"):
        self.el.append({"t": "line", "lv": lv, "p": [list(a), list(b)]})

    def rect(self, x0, y0, x1, y1, lv="SHT-TABLE"):
        self.el.append({"t": "shape", "lv": lv, "p": [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]})

    def circle(self, c, r, lv="SHT-DETAIL"):
        self.el.append({"t": "circle", "lv": lv, "c": list(c), "r": r})

    def text(self, s, x, y, h=0.12, j="MIDDLE_LEFT", lv="SHT-TEXT", rot=0):
        if not str(s).strip():
            return
        self.el.append({"t": "text", "lv": lv, "p": [x, y], "h": h, "s": str(s), "j": j, "rot": rot})

    def cell(self, name, x, y, scale, lv="SHT-SYMBOL", rot=0):
        self.el.append({"t": "cell", "lv": lv, "name": name, "p": [x, y], "rot": rot, "scale": scale})

    def table(self, x, y, widths, rows, h=0.11, rh=0.26, head=True):
        """Rows of strings; first row is the header. Returns the bottom y."""
        tw = sum(widths)
        y0 = y
        self.line((x, y), (x + tw, y))
        for i, r in enumerate(rows):
            cx = x
            for w, c in zip(widths, r):
                num = isinstance(c, (int, float)) or (isinstance(c, str) and c.replace(",", "").replace(".", "").replace("$", "").strip().isdigit())
                if num and (i > 0 or not head):
                    self.text(c, cx + w - 0.08, y - rh / 2, h, "MIDDLE_RIGHT")
                else:
                    self.text(c, cx + 0.08, y - rh / 2, h * (1.1 if i == 0 and head else 1))
                cx += w
            y -= rh
            self.line((x, y), (x + tw, y), "SHT-TABLE" if not (i == 0 and head) else "SHT-BORDER")
        cx = x
        for w in [0] + widths:
            cx += w
            self.line((cx, y0), (cx, y))
        return y

    def ref(self, file, model, scale, sheet_c, ref_c, clip_wh):
        self.refs.append({"file": f"{DGN}\\{file}", "model": model, "scale": scale, "at": list(sheet_c),
                          "ref": list(ref_c), "clip": list(clip_wh)})

    def frame(self, scale_txt):
        self.rect(0, 0, W, H, "SHT-TABLE")
        self.rect(1.5, 0.5, W - 0.5, H - 0.5, "SHT-BORDER")
        # title block, bottom right
        x0, x1, y0, y1 = 21.0, W - 0.5, 0.5, 3.1
        self.rect(x0, y0, x1, y1, "SHT-BORDER")
        self.line((x0, 2.35), (x1, 2.35), "SHT-TABLE")
        self.line((x0, 1.25), (x1, 1.25), "SHT-TABLE")
        self.line((30.4, y0), (30.4, 2.35), "SHT-TABLE")
        self.text("NY ROUTE 990 AT COUNTY ROAD 47 - SIGNAL REPLACEMENT AND INTERSECTION LIGHTING", x0 + 0.15, 2.85, 0.13, lv="SHT-TITLE")
        self.text("TOWN OF EXAMPLE, EXAMPLE COUNTY, NEW YORK (FICTIONAL SITE)  |  PORTFOLIO PROJECT - NOT FOR CONSTRUCTION", x0 + 0.15, 2.55, 0.10)
        self.text(TITLES[self.n - 1], x0 + 0.15, 1.85, 0.22, lv="SHT-TITLE")
        self.text("SCALE: " + scale_txt, x0 + 0.15, 1.45, 0.11)
        self.text("DESIGN: MUTCD 11TH ED. + NYS SUPPLEMENT, NYSDOT STD. SPEC. 680/670, IES RP-8-22, NEC 2023", x0 + 0.15, 1.0, 0.09)
        self.text("PREPARED BY: K. FAHRIER (EIT CANDIDATE)    DRAWN IN MICROSTATION 2026    DATE: 12/2026", x0 + 0.15, 0.75, 0.09)
        self.text("SHEET", 31.95, 2.1, 0.10, "MIDDLE_CENTER")
        self.text(f"{self.n:02d}", 31.95, 1.55, 0.36, "MIDDLE_CENTER", lv="SHT-TITLE")
        self.text("OF 09", 31.95, 0.95, 0.12, "MIDDLE_CENTER")
        self.text(f"SN-{self.n:02d}", 31.95, 0.7, 0.09, "MIDDLE_CENTER")

    def north(self, x, y):
        self.el.append({"t": "shape", "lv": "SHT-DETAIL", "p": [[x, y + 0.5], [x + 0.2, y - 0.3], [x, y - 0.15], [x - 0.2, y - 0.3]]})
        self.text("N", x, y + 0.75, 0.2, "MIDDLE_CENTER", lv="SHT-TITLE")


def notes(s, x, y, title, lines, h=0.12, step=0.24, wrap=95):
    s.text(title, x, y, 0.16, lv="SHT-TITLE")
    y -= 0.4
    for i, ln in enumerate(lines, 1):
        words, cur, first = ln.split(), "", True
        rows = []
        for w in words:
            if len(cur) + len(w) + 1 > wrap:
                rows.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        rows.append(cur)
        for k, r in enumerate(rows):
            s.text((f"{i}." if k == 0 else ""), x, y, h)
            s.text(r, x + 0.35, y, h)
            y -= step
        y -= 0.06
    return y


def money(v):
    return f"{v:,.0f}"


def build():
    est = list(csv.DictReader(open(ROOT / "calcs/out/estimate.csv")))
    est_md = (ROOT / "calcs/out/estimate.md").read_text()
    sheets = [Sheet(i) for i in range(1, 10)]

    # 1 title -------------------------------------------------------------
    s = sheets[0]; s.frame("NONE")
    s.text("STATE OF NEW YORK - PORTFOLIO DESIGN EXERCISE", 17.75, 19.6, 0.22, "MIDDLE_CENTER", "SHT-TITLE")
    s.text("NY ROUTE 990 AT COUNTY ROAD 47", 17.75, 18.4, 0.55, "MIDDLE_CENTER", "SHT-TITLE")
    s.text("TRAFFIC SIGNAL REPLACEMENT (SPAN WIRE TO MAST ARM) AND INTERSECTION LIGHTING", 17.75, 17.5, 0.26, "MIDDLE_CENTER", "SHT-TITLE")
    s.text("FICTIONAL SITE  |  NOT FOR CONSTRUCTION  |  PREPARED TO NYSDOT PRACTICE FOR AN ENGINEER TRAINEE PORTFOLIO", 17.75, 16.9, 0.13, "MIDDLE_CENTER")
    # location sketch
    cx, cy = 8.5, 10.5
    for d in (-0.25, 0.25):
        s.line((cx - 5, cy + d), (cx + 5, cy + d), "SHT-DETAIL")
        s.line((cx + d, cy - 4.5), (cx + d, cy + 4.5), "SHT-DETAIL")
    s.circle((cx, cy), 0.8, "SHT-DETAIL-LTG")
    s.text("PROJECT LOCATION", cx + 1.0, cy + 1.0, 0.14, lv="SHT-TITLE")
    s.text("NY 990", cx - 4.8, cy - 0.55, 0.14); s.text("CR 47", cx + 0.45, cy + 4.0, 0.14)
    s.text("LOCATION SKETCH (NOT TO SCALE)", cx, cy - 5.2, 0.14, "MIDDLE_CENTER", "SHT-TITLE")
    s.north(cx + 4.3, cy + 3.6)
    rows = [["SHEET", "TITLE", "SCALE"]] + [[f"{i:02d}", t, sc] for i, (t, sc) in enumerate(zip(TITLES, [
        "NONE", "NONE", "NONE", '1" = 20\'', '1" = 20\'', "NONE", '1" = 40\'', "NONE", "NONE"]), 1)]
    s.text("INDEX OF SHEETS", 16.0, 15.6, 0.18, lv="SHT-TITLE")
    s.table(16.0, 15.3, [1.0, 6.2, 1.6], rows, 0.12, 0.34)
    crit = [["DESIGN ELEMENT", "VALUE"],
            ["NY 990 (STATE ROUTE)", "72 FT CURB TO CURB, 5 LANES, 45 MPH"],
            ["CR 47 (COUNTY ROAD)", "44 FT CURB TO CURB, 3 LANES, 35 MPH"],
            ["SIGNAL SUPPORT", "4 MAST-ARM POLES: 2 x 45 FT ARM, 2 x 35 FT ARM"],
            ["VEHICLE HEADS", "10 (FYA 4-SECTION ON NY 990 LEFTS)"],
            ["PEDESTRIAN", "8 COUNTDOWN HEADS, 8 APS, 3.5 FT/S WALK SPEED"],
            ["DETECTION", "RADAR: STOP BAR + 2 ADVANCE (DILEMMA ZONE)"],
            ["LIGHTING", "4 x 170 W TYPE III + 4 x 75 W TYPE II LED"],
            ["ILLUMINANCE (RP-8-22)", "2.1 FC AVG. (TARGET 2.0 FC)"],
            ["SERVICE", "120/240 V, 1-PHASE, 60 A"],
            ["ENGINEER'S ESTIMATE", "$" + [l for l in est_md.splitlines() if "**Total**" in l][0].split("**")[3] + " (SEE SHEET 03)"]]
    s.text("DESIGN SUMMARY", 16.0, 11.4, 0.18, lv="SHT-TITLE")
    s.table(16.0, 11.1, [4.0, 6.4], crit, 0.12, 0.34)

    # 2 notes and legend --------------------------------------------------
    s = sheets[1]; s.frame("NONE")
    gen = [
        "All work shall conform to the NYSDOT Standard Specifications (US Customary), Sections 670 and 680, the MUTCD 11th Edition with the New York State Supplement, and NEC 2023.",
        "The base map is a fictional existing-conditions survey prepared for this exercise. The Contractor shall verify all dimensions and existing utilities in the field (Dig Safely New York, 811) before excavation.",
        "Maintain the existing span-wire signal in operation until the new mast-arm signal is tested and accepted. Use flashing operation only as approved by the Engineer.",
        "Mast-arm poles, foundations, pedestal poles, pullboxes and conduit shall be furnished and installed per the NYSDOT 680-series standard sheets listed on sheet 09.",
        "Signal heads shall be 12 in. LED with retroreflective-border backplates. NY 990 left turns use 4-section flashing yellow arrow heads.",
        "Pedestrian signals shall be 16 x 18 in. countdown modules. Every crossing has accessible pedestrian signals (APS) with locator tone, audible and vibrotactile walk indication.",
        "Detection is by radar: one stop-bar system (four approach sensors) and two advance sensors on NY 990 for dilemma-zone protection, 300 to 400 ft upstream.",
        "Conduit shall be rigid PVC, Schedule 80 under pavement, minimum 24 in. cover. Provide a pull rope in each spare conduit.",
        "Lighting circuits are 240 V, 2#8 + #6 ground in 2 in. conduit, controlled by a photocell and contactor in the service pedestal. Maximum voltage drop is 0.33% (limit 3%).",
        "Pay item quantities on sheet 03 are taken off the design model Item Types; see the Item Type report in the project files.",
        "Removal of existing signal equipment includes wood poles, span wire, heads, cabinet and loop lead-ins; loops cut in place shall be abandoned and sealed.",
    ]
    notes(s, 2.0, 20.8, "GENERAL NOTES", gen, 0.12, 0.24, 100)
    lg = [("SIG_POLE", "MAST-ARM SIGNAL POLE (680.6218)"), ("SIG_HEAD_3", "3-SECTION VEHICLE SIGNAL HEAD"),
          ("SIG_HEAD_FYA", "4-SECTION FLASHING YELLOW ARROW HEAD"), ("PED_HEAD", "PEDESTRIAN COUNTDOWN SIGNAL"),
          ("APS", "ACCESSIBLE PEDESTRIAN SIGNAL PUSH BUTTON"), ("PED_POST", "PEDESTAL POLE, POST-TOP MOUNT"),
          ("RADAR", "RADAR DETECTION SENSOR"), ("PULLBOX", "PULLBOX (SIGNAL 680.510601 / LIGHTING 670.3006)"),
          ("CABINET", "CONTROLLER CABINET ON CONCRETE BASE"), ("SERVICE", "ELECTRIC SERVICE / METER PEDESTAL"),
          ("LTG_POLE", "LIGHT STANDARD ON TRANSFORMER BASE"), ("LUMINAIRE", "LED LUMINAIRE ON DAVIT ARM"),
          ("WOOD_POLE", "EXISTING WOOD POLE (REMOVE)")]
    x, y = 22.0, 20.8
    s.text("LEGEND", x, y, 0.16, lv="SHT-TITLE"); y -= 0.6
    for name, desc in lg:
        s.cell(name, x + 0.5, y, 0.22, "SHT-SYMBOL")
        s.text(desc, x + 1.4, y, 0.11)
        y -= 0.55
    for lv_name, desc, style in (("conduit", "SIGNAL CONDUIT (RIGID PVC)", "SHT-CONDUIT-SIG"), ("ltg", "LIGHTING CONDUIT (RIGID PVC)", "SHT-CONDUIT-LTG")):
        s.line((x, y), (x + 1.0, y), style); s.text(desc, x + 1.4, y, 0.11); y -= 0.55

    # 3 quantities ---------------------------------------------------------
    s = sheets[2]; s.frame("NONE")
    rows = [["ITEM NO.", "DESCRIPTION", "UNIT", "QUANTITY", "UNIT PRICE ($)", "AMOUNT ($)"]]
    for r in est:
        d = r["description"]
        rows.append([r["item"], d[:78] + ("..." if len(d) > 78 else ""), r["unit"], r["quantity"], r["unit_price"], r["amount"]])
    sub = sum(float(r["amount"].replace(",", "")) for r in est)
    s.text("ESTIMATE OF QUANTITIES AND ENGINEER'S ESTIMATE", 2.0, 21.1, 0.18, lv="SHT-TITLE")
    yb = s.table(2.0, 20.8, [1.6, 9.0, 0.8, 1.2, 1.5, 1.4], rows, 0.10, 0.36)
    def mdval(key):
        return [l for l in est_md.splitlines() if key in l][0].split("|")[-3].replace("*", "").strip()
    tot = [["", "SUBTOTAL, ITEMS", mdval("Subtotal, items")], ["", "MOBILIZATION (4%)", mdval("obilization")],
           ["", "CONTINGENCY (10%)", mdval("ontingency")], ["", "TOTAL ESTIMATE", mdval("**Total**")]]
    s.table(2.0 + 1.6 + 9.0 + 0.8 + 1.2 - 3.0 + 3.0 - 3.0, yb - 0.2, [0.01, 4.49, 1.4], tot, 0.11, 0.3, head=False)
    notes(s, 18.5, 20.8, "ESTIMATE NOTES", [
        "Unit prices are statewide quantity-weighted low-bid averages from the NYSDOT Pay Item Catalog bid history, 12/2023 to 12/2026.",
        "Controller and cabinet (680.80149305) and the 170 W luminaire (670.01111302) have too few recent bids; prices are engineer's judgment from related items.",
        "Quantities were taken off the MicroStation design models (Item Types) and checked against the calculation workbook.",
    ], 0.11, 0.22, 60)

    # 4 removals, 5 signal, 7 lighting plans --------------------------------
    plan_c = (17.5, 12.3)
    for idx, f, model, sc, sct in ((3, "removals.dgn", "Removals", 240, '1" = 20\''), (4, "signal.dgn", "Signal Plan", 240, '1" = 20\''),
                                   (6, "lighting.dgn", "Lighting Plan", 480, '1" = 40\'')):
        s = sheets[idx]; s.frame(sct)
        s.ref(f, model, sc, plan_c, (0, 0), (31.4, 17.6))
        s.north(32.6, 19.8)
        bar = sc / 12.0  # ft per inch
        for i in range(4):
            s.rect(2.2 + i, 3.6, 3.2 + i, 3.75, "SHT-DETAIL" if i % 2 == 0 else "SHT-TABLE")
            s.text(f"{int(bar * i)}", 2.2 + i, 3.95, 0.09, "MIDDLE_CENTER")
        s.text(f"{int(bar * 4)} FT", 6.2, 3.95, 0.09, "MIDDLE_CENTER")
    s = sheets[3]
    notes(s, 2.2, 7.6, "REMOVAL NOTES", [
        "Remove the existing span-wire signal: 4 wood poles, span and tether wires, 4 heads, cabinet and loop detectors (680.79000001).",
        "Keep the existing signal operating until the new signal is accepted; removals follow the switch-over.",
        "Backfill pole holes and restore sidewalk and turf to match adjacent surfaces.",
    ], 0.11, 0.22, 70)
    s = sheets[4]
    notes(s, 2.2, 7.6, "SIGNAL PLAN NOTES", [
        "Advance radar zones on NY 990 are 300 to 400 ft upstream of the stop bars, sensors on the P1 and P2 mast arms.",
        "Conduit: 2-3 in. RPC trunk between pullboxes, 2 in. RPC to pedestals. See sheet 06 for schedules.",
        "Pole positions are 6 ft behind the curb; arms are sized so the left-turn head sits over the left-turn lane.",
    ], 0.11, 0.22, 70)

    # 6 signal details -----------------------------------------------------
    s = sheets[5]; s.frame("NONE")
    rows = [["POLE", "LOCATION (X, Y FT)", "ARM", "PAY ITEM", "SERVES"]]
    for p in D.POLES:
        rows.append([p.name, f"{p.x:+.0f}, {p.y:+.0f}", f"{p.arm_ft} FT", p.arm_item, p.serves])
    s.text("MAST-ARM POLE SCHEDULE", 2.0, 20.9, 0.16, lv="SHT-TITLE")
    y = s.table(2.0, 20.6, [1.4, 2.2, 0.9, 1.5, 2.6], rows, 0.11, 0.32)
    rows = [["HEAD", "APPROACH", "TYPE", "SECTIONS", "PHASE", "POSITION"]] + [[h[0], h[1], h[2].replace("(R arrow, Y arrow, FY arrow, G arrow)", "(R/Y/FY/G arrows)"), h[3], h[4], h[5]] for h in D.HEADS]
    s.text("VEHICLE SIGNAL HEAD SCHEDULE", 2.0, y - 0.5, 0.16, lv="SHT-TITLE")
    y = s.table(2.0, y - 0.8, [0.7, 1.0, 4.4, 1.0, 1.4, 2.6], rows, 0.10, 0.30)
    rows = [["CROSSING", "LENGTH (FT)", "PHASE", "WALK (S)", "FDW (S)", "TOTAL (S)"]] + [[r[0], f"{r[1]:.0f}", r[2], r[3], r[4], r[5]] for r in D.ped_timing()]
    s.text("PEDESTRIAN TIMING (MUTCD 4I.06, 3.5 FT/S)", 2.0, y - 0.5, 0.16, lv="SHT-TITLE")
    y = s.table(2.0, y - 0.8, [3.6, 1.2, 1.4, 1.0, 1.0, 1.0], rows, 0.10, 0.30)
    # head faces
    x0, y0 = 15.5, 20.6
    s.text("SIGNAL FACE DETAILS (12 IN. LED, WITH BACKPLATE)", x0, y0 + 0.3, 0.16, lv="SHT-TITLE")
    faces = [("3-SECTION", ["R", "Y", "G"]), ("FYA 4-SECTION", ["R<", "Y<", "FY<", "G<"]), ("PED COUNTDOWN", ["HAND/MAN", "00"])]
    for k, (nm, lamps) in enumerate(faces):
        bx = x0 + 0.6 + k * 2.4
        hgt = 0.9 * len(lamps)
        s.rect(bx - 0.6, y0 - 0.4 - hgt, bx + 0.6, y0 - 0.2, "SHT-DETAIL")
        s.rect(bx - 0.45, y0 - 0.3 - hgt, bx + 0.45, y0 - 0.3, "SHT-DETAIL")
        for i, l in enumerate(lamps):
            cy_ = y0 - 0.75 - i * 0.9
            s.circle((bx, cy_), 0.33, "SHT-DETAIL")
            s.text(l, bx, cy_, 0.09, "MIDDLE_CENTER")
        s.text(nm, bx, y0 - 0.75 - hgt, 0.10, "MIDDLE_CENTER")
    # ring diagram
    rx, ry = 15.5, 14.6
    s.text("PHASING (NEMA DUAL RING, PROTECTED/PERMISSIVE FYA ON NY 990)", rx, ry + 0.3, 0.16, lv="SHT-TITLE")
    ph = [("R1", ["ø1 WB LT", "ø2 EB", "ø4 SB"]), ("R2", ["ø5 EB LT", "ø6 WB", "ø8 NB"])]
    widths = [2.0, 4.0, 4.0]
    for k, (rn, cells_) in enumerate(ph):
        yy = ry - 0.3 - k * 0.9
        s.text(rn, rx, yy - 0.35, 0.12)
        cx_ = rx + 0.6
        for w, c in zip(widths, cells_):
            s.rect(cx_, yy - 0.7, cx_ + w, yy, "SHT-DETAIL")
            s.text(c, cx_ + w / 2, yy - 0.35, 0.12, "MIDDLE_CENTER")
            cx_ += w
    s.line((rx + 0.6 + 6.0, ry - 0.1), (rx + 0.6 + 6.0, ry - 2.2), "SHT-BORDER")
    s.text("BARRIER", rx + 0.6 + 6.0, ry - 2.4, 0.09, "MIDDLE_CENTER")
    cl = D.cable_lengths()
    rows = [["CABLE", "LENGTH (LF)"]] + [[k, v] for k, v in cl.items()]
    s.text("SIGNAL CABLE SCHEDULE", rx, 10.6, 0.16, lv="SHT-TITLE")
    s.table(rx, 10.3, [4.4, 1.6], rows, 0.10, 0.30)
    s.text("FOUNDATIONS: %.1f CY CONCRETE (680.5001), PER STANDARD SHEET POLE FOUNDATION TABLE" % D.foundations_cy(), rx, 8.3, 0.11)

    # 8 lighting circuits ---------------------------------------------------
    s = sheets[7]; s.frame("NONE")
    vd, *_ = D.lighting_vd() if isinstance(D.lighting_vd(), tuple) else (D.lighting_vd(),)
    # one-line diagram
    ox, oy = 2.5, 19.5
    s.text("LIGHTING ONE-LINE DIAGRAM", ox, oy + 0.9, 0.16, lv="SHT-TITLE")
    s.rect(ox, oy - 1.2, ox + 2.2, oy + 0.4, "SHT-DETAIL-LTG")
    s.text("UTILITY 120/240 V", ox + 1.1, oy + 0.1, 0.10, "MIDDLE_CENTER")
    s.text("METER + 60 A MAIN", ox + 1.1, oy - 0.25, 0.10, "MIDDLE_CENTER")
    s.text("SERVICE PEDESTAL", ox + 1.1, oy - 0.6, 0.10, "MIDDLE_CENTER")
    s.text("(680.94000008)", ox + 1.1, oy - 0.9, 0.09, "MIDDLE_CENTER")
    s.line((ox + 2.2, oy - 0.2), (ox + 3.2, oy - 0.2), "SHT-DETAIL-LTG")
    s.rect(ox + 3.2, oy - 0.8, ox + 5.4, oy + 0.4, "SHT-DETAIL-LTG")
    s.text("PHOTOCELL (670.60)", ox + 4.3, oy + 0.1, 0.10, "MIDDLE_CENTER")
    s.text("+ 2P CONTACTOR", ox + 4.3, oy - 0.25, 0.10, "MIDDLE_CENTER")
    s.text("SIGNAL CABINET 20 A 1P", ox + 1.1, oy - 1.6, 0.09, "MIDDLE_CENTER")
    s.line((ox + 1.1, oy - 1.2), (ox + 1.1, oy - 1.45), "SHT-DETAIL")
    yA = oy - 0.0
    for k, ckt in enumerate(sorted(vd)):
        yy = oy + 0.1 - k * 2.2
        s.line((ox + 5.4, oy - 0.2), (ox + 6.2, yy), "SHT-DETAIL-LTG")
        s.text(f"CKT {ckt}: 2P 20 A, 240 V, 2#8 + #6 G, 2 IN. RPC", ox + 6.3, yy + 0.25, 0.10)
        s.line((ox + 6.2, yy), (ox + 18.0, yy), "SHT-DETAIL-LTG")
        for i, (lum, pct) in enumerate(vd[ckt][2]):
            lx = ox + 7.4 + i * 2.6
            s.circle((lx, yy), 0.18, "SHT-DETAIL-LTG")
            s.text(lum.name.split()[0], lx, yy - 0.4, 0.10, "MIDDLE_CENTER")
            s.text(f"{lum.watts} W", lx, yy - 0.62, 0.09, "MIDDLE_CENTER")
            s.text(f"VD {pct:.2f} V ({100 * pct / D.V_LIGHT:.2f}%)", lx, yy - 0.84, 0.09, "MIDDLE_CENTER")
    rows = [["LUMINAIRE", "CIRCUIT", "WATTS", "LUMENS", "MOUNT (FT)", "DISTRIBUTION", "VD AT LUMINAIRE (V / %)"]]
    for ckt in sorted(vd):
        for lum, pct in vd[ckt][2]:
            rows.append([lum.name, ckt, lum.watts, f"{lum.lumens:,}", lum.mount_ft, lum.dist, f"{pct:.2f} V / {100 * pct / D.V_LIGHT:.2f}%"])
    s.text("LUMINAIRE SCHEDULE AND VOLTAGE DROP (#8 CU, 0.778 OHM/KFT, PF 0.90)", 2.0, 13.6, 0.16, lv="SHT-TITLE")
    y = s.table(2.0, 13.3, [3.0, 1.0, 1.0, 1.2, 1.2, 1.6, 2.4], rows, 0.10, 0.30)
    ws, wl, lum_tot, fc = D.illuminance()
    s.text("ILLUMINANCE CHECK (LUMEN METHOD, IES RP-8-22 INTERSECTION)", 2.0, y - 0.5, 0.16, lv="SHT-TITLE")
    rows = [["QUANTITY", "VALUE"], ["INTERSECTION BOX (FT)", f"{ws:.0f} x {wl:.0f}"], ["AREA", f"{lum_tot:,.0f} SF"],
            ["LUMINAIRES OVER BOX", "4 x 24,000 LM"], ["CU / LLF", f"{D.CU} / {D.LLF}"], ["AVERAGE ILLUMINANCE", f"{fc:.2f} FC (TARGET 2.0 FC)"]]
    s.table(2.0, y - 0.8, [3.6, 3.4], rows, 0.10, 0.30)
    va, la, tot, amps_va, amps = D.service()
    rows = [["LOAD", "VA"]] + [[k, v] for k, v in D.CABINET_LOAD.items()] + [["SIGNAL CABINET TOTAL", va], ["LIGHTING (8 LUMINAIRES / PF)", f"{la:,.0f}"],
                                                                         ["TOTAL CONNECTED", f"{tot:,.0f}"], ["DESIGN (125% CONTINUOUS)", f"{amps_va:,.0f}"], ["DESIGN CURRENT AT 240 V", f"{amps:.1f} A -> 60 A SERVICE"]]
    s.text("SERVICE LOAD CALCULATION (NEC 2023 ART. 220/230)", 18.0, 13.6, 0.16, lv="SHT-TITLE")
    s.table(18.0, 13.3, [8.6, 2.6], rows, 0.10, 0.30)

    # 9 standard sheets ------------------------------------------------------
    s = sheets[8]; s.frame("NONE")
    rows = [["STANDARD SHEET SUBJECT (NYSDOT 680 / 670 SERIES)", "USED FOR"],
            ["Traffic signal mast-arm poles, arms and anchor bolts", "P1 to P4 (680.6218xx)"],
            ["Traffic signal pole foundations", "Drilled shaft foundations (680.5001)"],
            ["Pedestal (post-top) poles and bases", "PS1 to PS4 (680.671002)"],
            ["Signal head mounting and backplates", "Mast-arm mounted heads (680.81xx)"],
            ["Pedestrian signal and APS mounting", "Ped heads and push buttons (680.8141/8142/8151)"],
            ["Pullboxes and conduit installation", "Pullboxes PB-1 to PB-7 (680.510601), conduit (680.5207xx)"],
            ["Controller cabinet concrete base", "Cabinet base (680.5002)"],
            ["Electric service and meter pedestal", "Service entrance (680.94000008)"],
            ["Light standards, davit arms, transformer bases", "L5 to L8 (670.1540/1712/19)"],
            ["Light standard foundations", "L5 to L8 (670.0108)"],
            ["Lighting pullboxes", "LB-5 to LB-8 (670.3006)"]]
    s.text("NYSDOT STANDARD SHEETS REFERENCED", 2.0, 20.9, 0.16, lv="SHT-TITLE")
    y = s.table(2.0, 20.6, [8.0, 6.4], rows, 0.11, 0.34)
    s.text("Use the standard sheets in effect on the letting date; sheet numbers are listed on the NYSDOT Engineering Standard Sheets page.", 2.0, y - 0.4, 0.11)
    notes(s, 18.0, 20.9, "SPECIAL NOTES - ACCESSIBLE PEDESTRIAN SIGNALS (680.8151)", [
        "Furnish APS units with push-button locator tone, audible walk message or rapid tick, vibrotactile arrow and speech push-button information message.",
        "Mount push buttons 3.5 to 4 ft above the walking surface, within 5 ft of the crosswalk extension and 10 ft of the curb, with a level landing (MUTCD 4K, PROWAG).",
        "Locate APS units on separate poles at least 10 ft apart where possible; pedestals PS1 to PS4 provide the second button location at each corner.",
        "Set the audible volume to 2 dB over ambient, maximum 100 dBA, with automatic volume adjustment.",
    ], 0.11, 0.22, 62)
    notes(s, 18.0, 13.2, "SPECIAL NOTES - RADAR DETECTION (680.05050004 / 680.05060004)", [
        "Furnish one stop-bar radar system with four approach sensors and two advance radar sensors on NY 990, with cabinet interface cards and surge protection.",
        "Configure stop-bar zones 0 to 80 ft behind each stop bar and advance zones 300 to 400 ft upstream on NY 990 (45 mph dilemma zone).",
        "The Contractor shall demonstrate detection accuracy of 95% per zone over a 24-hour period, including night and rain, before acceptance.",
        "Provide the configuration files and a zone layout record drawing to the Engineer.",
    ], 0.11, 0.22, 62)

    cells = {}
    for f in ("signal", "lighting", "removals"):
        cells.update(json.load(open(ROOT / "mstn/json" / f"{f}.json"))["cells"])
    out = {"levels": LEVELS, "cells": cells, "sheets": [
        {"n": s.n, "name": f"{s.n:02d} {TITLES[s.n - 1].title()}", "elements": s.el, "refs": s.refs} for s in sheets]}
    (ROOT / "mstn/json/sheets.json").write_text(json.dumps(out))
    print({s.n: len(s.el) for s in sheets})


if __name__ == "__main__":
    build()
