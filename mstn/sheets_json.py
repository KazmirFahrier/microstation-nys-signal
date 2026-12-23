"""Lay out the 9 plan sheets (22 x 34 in., units inches) as JSON for build_sheets.py.

Plan sheets reference the design DGNs; tables, notes, schedules and the one-line diagram are drawn
from the same calculations (calcs/design.py, calcs/out/*.csv) that produced the quantities.
"""
import csv, json, math, re, sys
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
    "SHT-CONDUIT-SIG": (1, 2, "NYS Signal Conduit", "Legend: signal conduit"),
    "SHT-CONDUIT-LTG": (6, 2, "NYS Lighting Conduit", "Legend: lighting conduit"),
    "SHT-DETECT": (2, 1, 3, "Legend: radar detection zone"),
    "SHT-SENSOR": (2, 1, 0, "Legend: radar sensor"),
    "SHT-BASELINE": (0, 0, 7, "Legend: NY 990 baseline"),
    "SHT-EXIST": (9, 0, 0, "Legend and details: existing features"),
    "SHT-REF": (8, 0, 0, "Legend: signal equipment shown for reference on the lighting plan"),
    "SHT-EXIST-DASH": (9, 1, 2, "Legend: existing loop, abandoned in place"),
    "SHT-ROW": (9, 0, 4, "Legend: existing right of way"),
    "SHT-REMOVE": (3, 2, 0, "Legend: equipment to be removed"),
}
def sheet_title(t):
    """Title case for sheet model names and bookmarks, with "and" and "of" in lower case."""
    return " ".join(w.lower() if w in ("AND", "OF") and i else w.capitalize() for i, w in enumerate(t.split()))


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

    def table(self, x, y, widths, rows, h=0.11, rh=0.26, head=True, left=(), right=()):
        """Rows of strings; first row is the header; columns in `left` are never right-aligned, columns in
        `right` always are. Returns the bottom y."""
        tw = sum(widths)
        y0 = y
        self.line((x, y), (x + tw, y))
        for i, r in enumerate(rows):
            cx = x
            for ci, (w, c) in enumerate(zip(widths, r)):
                num = ci in right or (ci not in left and (isinstance(c, (int, float)) or (isinstance(c, str) and c.replace(",", "").replace(".", "").replace("$", "").replace("/", "").replace(" ", "").strip().isdigit())))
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
        self.text("DESIGN: MUTCD 11TH ED. + 2010 NYS SUPPLEMENT, NYSDOT STD. SPEC. 680/670, IES RP-8-22, NEC 2023", x0 + 0.15, 1.0, 0.09)
        self.text("PREPARED BY: K. FAHRIER (EIT CANDIDATE)    DRAWN IN MICROSTATION 2026    DATE: 12/2026", x0 + 0.15, 0.75, 0.09)
        self.text("SHEET", 31.95, 2.1, 0.10, "MIDDLE_CENTER")
        self.text(f"{self.n:02d}", 31.95, 1.55, 0.36, "MIDDLE_CENTER", lv="SHT-TITLE")
        self.text("OF 09", 31.95, 0.95, 0.12, "MIDDLE_CENTER")
        self.text(f"SN-{self.n:02d}", 31.95, 0.7, 0.09, "MIDDLE_CENTER")

    def north(self, x, y):
        self.el.append({"t": "shape", "lv": "SHT-DETAIL", "p": [[x, y + 0.5], [x + 0.2, y - 0.3], [x, y - 0.15], [x - 0.2, y - 0.3]]})
        self.text("N", x, y + 0.75, 0.2, "MIDDLE_CENTER", lv="SHT-TITLE")


NB = "\u00a0"
GLUE = [(re.compile(r"\b(NY|CR|STA|ø|Sheet|sheet|SHEET|Sheets|sheets|SHEETS|No\.|NO\.|note|Note|NOTE) (\d)"), r"\1" + NB + r"\2"),
        (re.compile(r"\b(\d)P (\d)"), r"\1P" + NB + r"\2"),
        (re.compile(r"(\d[\d,.]*) (ft/s2|ft/s|ft|in\.|s|A|V|W|LF|mph|dBA|VA|ohm/kft|lm|CY|FC|fc|kV|EACH)(?=[\s,.;:)/]|$)"),
         r"\1" + NB + r"\2")]


def glue(t):
    for rx, sub in GLUE:
        t = rx.sub(sub, t)
    return t


def notes(s, x, y, title, lines, h=0.12, step=0.24, wrap=95):
    s.text(title, x, y, 0.16, lv="SHT-TITLE")
    y -= 0.4
    for i, ln in enumerate(lines, 1):
        words, cur, first = [w for w in glue(ln).split(" ") if w], "", True
        rows = []
        for w in words:
            if len(cur) + len(w) + 1 > wrap:
                rows.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        rows.append(cur)
        for k, r in enumerate(rows):
            s.text((f"{i}." if k == 0 else ""), x, y, h)
            s.text(r.replace(NB, " "), x + 0.35, y, h)
            y -= step
        y -= 0.06
    return y


def money(v):
    return f"{v:,.0f}"


def sta(x):
    """NY 990 baseline station: 10+00.00 at the CR 47 centerline, increasing eastward."""
    v = 1000.0 + x
    return f"{int(v // 100)}+{v % 100:05.2f}"


def off(y):
    """Offset from the NY 990 baseline: left (north) or right (south) of eastbound stationing."""
    return f"{abs(y):.1f}' {'LT' if y > 0 else 'RT'}"


def tagged_items():
    """Pay items carried as Item Types on design-model elements."""
    items = set()
    for f in ("removals", "signal", "lighting"):
        for e in json.load(open(ROOT / "mstn/json" / f"{f}.json"))["elements"]:
            if e.get("item"):
                items.add(e["item"]["PayItem"])
    return items


def build():
    est = list(csv.DictReader(open(ROOT / "calcs/out/estimate.csv")))
    totals = {r["line"]: int(r["amount"]) for r in csv.DictReader(open(ROOT / "calcs/out/estimate_totals.csv"))}
    tot_val = list(totals.values())
    est_notes = json.load(open(ROOT / "calcs/out/estimate_notes.json"))
    tagged = tagged_items()
    vd, _ = D.lighting_vd()
    vmax = max(v for ckt in vd for _, v in vd[ckt][2])
    cab_va, light_va, total_va, design_va, leg_a, leg_b = D.service()
    ill = D.illuminance()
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
    s.line((cx + 0.95, cy + 0.92), (cx + 0.6, cy + 0.55), "SHT-DETAIL-LTG")        # leader to the location circle
    s.text("NY 990", cx - 4.8, cy - 0.55, 0.14); s.text("CR 47", cx + 0.45, cy + 4.0, 0.14)
    s.text("LOCATION SKETCH (NOT TO SCALE)", cx, cy - 5.2, 0.14, "MIDDLE_CENTER", "SHT-TITLE")
    s.north(cx + 4.3, cy + 3.6)
    rows = [["SHEET", "TITLE", "SCALE"]] + [[f"{i:02d}", t, sc] for i, (t, sc) in enumerate(zip(TITLES, [
        "NONE", "NONE", "NONE", '1" = 20\'', '1" = 20\'', "AS NOTED", '1" = 40\'', "NONE", "NONE"]), 1)]
    s.text("INDEX OF SHEETS", 16.0, 15.6, 0.18, lv="SHT-TITLE")
    s.table(16.0, 15.3, [1.0, 6.2, 1.6], rows, 0.12, 0.34, left=(0,))
    crit = [["DESIGN ELEMENT", "VALUE"],
            ["NY 990 (STATE ROUTE)", "72 FT CURB TO CURB, 5 LANES, 45 MPH"],
            ["CR 47 (COUNTY ROAD)", "44 FT CURB TO CURB, 3 LANES, 35 MPH"],
            ["SIGNAL SUPPORT", "4 MAST-ARM POLES: 2 x 45 FT ARM, 2 x 35 FT ARM"],
            ["VEHICLE HEADS", "10 (FYA 4-SECTION ON NY 990 LEFTS)"],
            ["PEDESTRIAN", "8 PEDESTALS, EACH WITH A COUNTDOWN HEAD AND APS; 3.5 FT/S"],
            ["DETECTION", "RADAR: STOP BAR BY LANE GROUP (D1-D8) + 2 ADVANCE (D9, D10)"],
            ["LIGHTING", f"8 LED LUMINAIRES ON 40 FT STANDARDS: 4 x {D.LUMINAIRES[0].watts} W TYPE III, 4 x {D.LUMINAIRES[4].watts} W TYPE II"],
            ["ILLUMINANCE (RP-8-22)", f"{D.RP8_TARGET_FC:.2f} FC AVERAGE, AVG/MIN {D.RP8_MAX_AVG_MIN:.1f} MAX (MAJOR/COLLECTOR, MEDIUM PED. CONFLICT)"],
            ["ILLUMINANCE, POINT BY POINT", f"{ill['avg']:.2f} FC AVERAGE, AVG/MIN {ill['avg_min']:.2f} ON A 5 FT GRID, {ill['check']['avg_min']:.2f} ON A 1 FT GRID"],
            ["SERVICE", f"120/240 V, 1-PHASE, 3-WIRE, {D.MAIN_A} A"],
            ["ENGINEER'S ESTIMATE", f"${tot_val[-1]:,} (SEE SHEET 03)"]]
    s.text("DESIGN SUMMARY", 16.0, 11.4, 0.18, lv="SHT-TITLE")
    s.table(16.0, 11.1, [4.0, 7.4], crit, 0.12, 0.34)

    # 2 notes and legend --------------------------------------------------
    s = sheets[1]; s.frame("NONE")
    gen = [
        "All work shall conform to the NYSDOT Standard Specifications (US Customary), Sections 206, 619, 670, 680 and 699, the MUTCD 11th Edition with the 2010 New York State Supplement, and NEC 2023.",
        "The base map is a fictional existing-conditions survey prepared for this exercise. The Contractor shall verify all dimensions and existing utilities in the field (Dig Safely New York, 811) before excavation.",
        "Maintain the existing span-wire signal in operation until the new mast-arm signal is tested and accepted. Use flashing operation only as approved by the Engineer. Work zone traffic control per the 619 standard sheets (619.01).",
        "Mast-arm poles, foundations, pedestal poles, pullboxes and conduit shall be furnished and installed per the NYSDOT standard sheets listed on sheet 09.",
        "Signal heads shall be 12 in. LED with retroreflective-border backplates, on one-way mast-arm brackets (680.81210004). NY 990 left turns use 4-section flashing yellow arrow heads.",
        "Pedestrian signals shall be 16 x 18 in. countdown modules, post-top mounted on 8 ft pedestals (680.670802, 680.8142), one pedestal at each crosswalk end carrying the APS for that crossing. APS have a locator tone, a percussive rapid-tick walk indication and a vibrotactile arrow (MUTCD 4K.03, 4K.04).",
        "Detection is by radar: one stop-bar system with four approach sensors (zones by lane group) and two advance sensors on NY 990 for dilemma-zone protection, zones 165 to 365 ft from the stop bar. Sensor cables are included in the radar items. Zones and settings are in the detector schedule on sheet 06.",
        "Conduit shall be rigid plastic (RPC), minimum 24 in. cover, with a pull rope in each spare conduit. Open-cut trench is paid once per run as 206.03, whatever the number of conduits in it. Road crossings are by trenchless installation (680.5301), pullbox to pullbox, clear of the crosswalks and curb ramps; the lighting conduit shares the signal bores under NY 990 and the CR 47 north leg. Keep conduit fill within NEC Chapter 9, Table 1 (40% for three or more conductors, 31% for two): split the cables between the two conduits from the cabinet to PB-C.",
        f"Lighting: two 240 V circuits from 2-pole 20 A breakers in the service pedestal, switched by a lighting contactor and photocell, 2#8 + #6 ground in 2 in. conduit. Maximum voltage drop is {100 * vmax / D.V_LIGHT:.2f}% (limit 3%).",
        "Grounding: at the service, two 5/8 in. x 8 ft rods 6 ft apart (NEC 250.53(A)(2), (A)(3)) and a #6 Cu grounding electrode conductor (NEC 250.66), in 680.94000008. Signal: a 5/8 in. x 10 ft copper-clad rod at each mast-arm pole and pedestal pole (standard sheet 680-04), included in the pole items (Std. Spec. 680-5.11), and #6 bare stranded copper ground wire (680.9403) in every conduit between the cabinet, pullboxes, poles and pedestals (both conduits where a run has two; not the spare or the service feeder conduit), bonded to each rod, pole and the cabinet ground bus and closed into a loop through the four road crossings (Std. Spec. 680-3.12); it is the equipment grounding conductor for the signal cables in each conduit (NEC 250.119(A) Exc. 3, 300.3(B)). Light standards: a 5/8 in. x 10 ft rod at each foundation, bonded with #6 bare copper (Std. Spec. 670-3.05), in 670.0108.",
        f"Pay quantities come from the design calculations. {len(tagged)} of the {len(est)} items are also carried as Item Types on the design-model elements, and the Item Types report matches the calculations; the other items are in the schedules on sheets 06 and 08, the lighting plan notes on sheet 07 and the 619.01 allowance (sheet 03).",
        "Removal of the existing signal (680.79000001) includes the wood poles, span and tether wires, heads, cabinet, service equipment and loop lead-in cables. The existing loops and lead-in conduit are abandoned in place. The utility disconnects the existing signal service.",
        "Existing sidewalks and curb ramps are shown in gray. Keep a 4 ft minimum clear pedestrian access route past every pole and pedestal, during construction and after.",
        "Signal timing on sheet 06 gives initial values; the Engineer's timing study sets the final timing before turn-on.",
    ]
    y_notes = notes(s, 2.0, 20.8, "GENERAL NOTES", gen, 0.13, 0.26, 140)
    lg = [("SIG_POLE", "MAST-ARM SIGNAL POLE (680.621845 / 680.621835)"), ("SIG_HEAD_3", "3-SECTION VEHICLE SIGNAL HEAD"),
          ("SIG_HEAD_FYA", "4-SECTION FLASHING YELLOW ARROW HEAD"), ("PED_HEAD", "PEDESTRIAN COUNTDOWN SIGNAL"),
          ("APS", "ACCESSIBLE PEDESTRIAN SIGNAL PUSH BUTTON"), ("PED_POST", "PEDESTAL POLE, POST-TOP MOUNT"),
          ("RADAR", "RADAR SENSOR: S1 TO S4 STOP BAR, A1 AND A2 ADVANCE"),
          ("PULLBOX", "PULLBOX: SIGNAL 680.510601 (BLUE), LIGHTING 670.3006 (ORANGE)"),
          ("CABINET", "CONTROLLER CABINET ON CONCRETE BASE"), ("SERVICE", "ELECTRIC SERVICE / METER PEDESTAL"),
          ("LTG_POLE", "LIGHT STANDARD ON TRANSFORMER BASE"), ("LUMINAIRE", "LED LUMINAIRE ON DAVIT ARM"),
          ("UTIL_POLE", "EXISTING UTILITY POLE (SERVICE LATERAL BY THE UTILITY)")]
    x, y = 22.0, 20.8
    s.text("LEGEND", x, y, 0.16, lv="SHT-TITLE"); y -= 0.6
    lv_of = {"RADAR": "SHT-SENSOR", "LTG_POLE": "SHT-DETAIL-LTG", "LUMINAIRE": "SHT-DETAIL-LTG", "UTIL_POLE": "SHT-EXIST"}
    for name, desc in lg:
        if name == "PULLBOX":                              # signal (blue) and lighting (orange) pullboxes
            s.cell(name, x + 0.25, y, 0.2, "SHT-SYMBOL"); s.cell(name, x + 0.8, y, 0.2, "SHT-DETAIL-LTG")
            s.text(desc, x + 1.4, y, 0.11)
            y -= 0.62
            continue
        s.cell(name, x + 0.5 - (0.26 if name == "LUMINAIRE" else 0.0), y, 0.2, lv_of.get(name, "SHT-SYMBOL"))
        if name == "PED_HEAD":
            s.text("P", x + 0.5, y, 0.15, "MIDDLE_CENTER", lv="SHT-SYMBOL")
        if name == "SIG_HEAD_FYA":
            s.text("FYA", x + 0.5, y, 0.12, "MIDDLE_CENTER", lv="SHT-SYMBOL")
        s.text(desc, x + 1.4, y, 0.11)
        y -= 0.62 if name in ("SIG_POLE", "SIG_HEAD_3", "SIG_HEAD_FYA", "PED_HEAD", "RADAR", "PULLBOX", "CABINET") else 0.5
    s.cell("WOOD_POLE", x + 0.5, y, 0.2, "SHT-REMOVE"); s.line((x + 0.65, y), (x + 1.0, y), "SHT-REMOVE")
    s.text("EXISTING SIGNAL EQUIPMENT TO BE REMOVED (RED)", x + 1.4, y, 0.11); y -= 0.5
    s.rect(x, y - 0.12, x + 1.0, y + 0.12, "SHT-EXIST-DASH")
    s.text("EXISTING LOOP, ABANDONED IN PLACE (GRAY, DASHED)", x + 1.4, y, 0.11); y -= 0.5
    s.rect(x, y - 0.12, x + 1.0, y + 0.12, "SHT-DETECT")
    s.text("RADAR DETECTION ZONE D1 TO D10 (DETECTOR SCHEDULE, SHEET 06)", x + 1.4, y, 0.11); y -= 0.5
    for desc, style in (("SIGNAL CONDUIT (RPC)", "SHT-CONDUIT-SIG"), ("LIGHTING CONDUIT (RPC)", "SHT-CONDUIT-LTG"),
                        ("EXISTING RIGHT OF WAY", "SHT-ROW"), ("EXISTING CURB, SIDEWALK AND CURB RAMP", "SHT-EXIST")):
        s.line((x, y), (x + 1.0, y), style); s.text(desc, x + 1.4, y, 0.11); y -= 0.5
    s.rect(x, y - 0.05, x + 0.45, y + 0.05, "SHT-DETAIL"); s.line((x, y), (x + 0.45, y), "SHT-CONDUIT-SIG")
    s.rect(x + 0.55, y - 0.05, x + 1.0, y + 0.05, "SHT-DETAIL-LTG"); s.line((x + 0.55, y), (x + 1.0, y), "SHT-CONDUIT-LTG")
    s.text("TRENCHLESS CONDUIT CROSSING (680.5301): SIGNAL (BLUE), LIGHTING (ORANGE)", x + 1.4, y, 0.11); y -= 0.5
    s.circle((x + 0.3, y), 0.1, "SHT-REF"); s.rect(x + 0.55, y - 0.075, x + 0.85, y + 0.075, "SHT-REF")
    s.text("SIGNAL EQUIPMENT IN GRAY ON THE LIGHTING PLAN: REFERENCE ONLY", x + 1.4, y, 0.11)
    y -= 0.5
    s.line((x, y), (x + 1.0, y), "SHT-BASELINE"); s.line((x + 0.5, y - 0.08), (x + 0.5, y + 0.08), "SHT-BASELINE")
    s.text("NY 990 BASELINE, STATION TICKS (STA 10+00.00 AT THE CR 47 CENTERLINE)", x + 1.4, y, 0.11)
    x, y = 2.0, y_notes - 0.5          # abbreviations under the general notes, 4 columns
    s.text("ABBREVIATIONS", x, y, 0.14, lv="SHT-TITLE"); y -= 0.38
    abbrev = [("1P, 2P, 4P", "1-, 2-, 4-POLE (BREAKER, CONTACTOR)"), ("/C", "CONDUCTORS (19/C = 19-CONDUCTOR CABLE)"),
              ("4I.05 P04", "MUTCD SECTION 4I.05, PARAGRAPH 04"), ("APS", "ACCESSIBLE PEDESTRIAN SIGNAL"),
              ("ART.", "ARTICLE (NEC)"), ("AVG.", "AVERAGE"), ("AWG", "AMERICAN WIRE GAGE"), ("CKT", "CIRCUIT"),
              ("COEFF.", "COEFFICIENT"), ("COMM.", "COMMUNICATIONS"), ("CR", "COUNTY ROAD"), ("CU", "COPPER"),
              ("CY, LF", "CUBIC YARD, LINEAR FOOT"), ("DIA.", "DIAMETER"), ("EB, WB", "EASTBOUND, WESTBOUND"),
              ("ED.", "EDITION"), ("EI", "NYSDOT ENGINEERING INSTRUCTION"), ("EIT", "ENGINEER IN TRAINING"),
              ("EX.", "EXISTING"), ("EXC.", "EXCEPTION (NEC)"), ("FC", "FOOTCANDLE"),
              ("FDW", "FLASHING DON'T WALK"), ("FYA", "FLASHING YELLOW ARROW"), ("G", "EQUIPMENT GROUNDING CONDUCTOR"),
              ("GFCI", "GROUND-FAULT CIRCUIT INTERRUPTER"), ("IES", "ILLUMINATING ENGINEERING SOCIETY"),
              ("INCL.", "INCLUDED"), ("LB", "LIGHTING PULLBOX"), ("LED", "LIGHT-EMITTING DIODE"),
              ("LLF", "LIGHT LOSS FACTOR"), ("LM", "LUMENS"), ("LS, SF", "LUMP SUM, SQUARE FOOT"),
              ("LT/RT", "LEFT/RIGHT (TURN, OR OF BASELINE)"), ("MAX., MIN.", "MAXIMUM, MINIMUM"),
              ("MUTCD", "MANUAL ON UNIFORM TRAFFIC CONTROL DEVICES"), ("NB, SB", "NORTHBOUND, SOUTHBOUND"),
              ("NE, NW", "NORTHEAST, NORTHWEST (CORNER)"), ("NEC", "NATIONAL ELECTRICAL CODE (NFPA 70)"),
              ("NEMA", "NATIONAL ELECTRICAL MANUFACTURERS ASSOCIATION"), ("NO.", "NUMBER"),
              ("NY, NYS", "NEW YORK (STATE ROUTE), NEW YORK STATE"), ("NYSDOT", "NEW YORK STATE DEPARTMENT OF TRANSPORTATION"),
              ("PB", "SIGNAL PULLBOX"), ("PC", "PHOTOCELL"), ("PED", "PEDESTRIAN"), ("PF", "POWER FACTOR"),
              ("PS", "PUSH-BUTTON PEDESTAL"), ("R1, R2", "RING 1, RING 2 (NEMA)"), ("ROW", "RIGHT OF WAY"),
              ("RP", "RECOMMENDED PRACTICE (IES)"), ("RPC", "RIGID PLASTIC CONDUIT"),
              ("SE, SW", "SOUTHEAST, SOUTHWEST (CORNER)"), ("SN", "SHEET NUMBER"), ("SPD", "SURGE PROTECTIVE DEVICE"), ("STA", "STATION"),
              ("STD. SPEC.", "NYSDOT STANDARD SPECIFICATIONS"), ("THRU", "THROUGH"),
              ("THWN-2", "CONDUCTOR INSULATION TYPE (NEC 310)"), ("TS 2", "NEMA TRAFFIC CONTROLLER STANDARD"),
              ("TYP.", "TYPICAL"), ("US", "UNITED STATES (US CUSTOMARY UNITS)"), ("VA", "VOLT-AMPERES"), ("VD", "VOLTAGE DROP"), ("ø", "PHASE (NEMA)")]
    rows_ = -(-len(abbrev) // 4)
    for k, (ab, meaning) in enumerate(abbrev):          # 4 columns, read down each column
        cx, cy = x + 4.6 * (k // rows_), y - 0.24 * (k % rows_)
        s.text(ab, cx, cy, 0.10); s.text(meaning, cx + 0.8, cy, 0.10)

    # 3 quantities ---------------------------------------------------------
    s = sheets[2]; s.frame("NONE")
    rows = [["ITEM NO.", "DESCRIPTION", "UNIT", "QUANTITY", "UNIT PRICE ($)", "AMOUNT ($)"]]
    for r in sorted(est, key=lambda r: r["item"]):
        d = r["description"]
        q = float(r["quantity"])
        qs = f"{q:,.0f}" if q.is_integer() else f"{q:,.1f}"
        rows.append([r["item"], d[:110] + ("..." if len(d) > 110 else ""), r["unit"], qs, r["unit_price"], r["amount"]])
    s.text("ESTIMATE OF QUANTITIES AND ENGINEER'S ESTIMATE", 2.0, 21.1, 0.18, lv="SHT-TITLE")
    yb = s.table(2.0, 20.8, [1.6, 9.0, 0.8, 1.2, 1.5, 1.4], rows, 0.10, 0.33, left=(0,))
    tl = list(totals.items())
    tot = [["SUBTOTAL, ITEMS", f"{tl[0][1]:,}"],
           ["MOBILIZATION, 699.040001 (4% OF ITEMS)", f"{tl[1][1]:,}"],
           ["CONTINGENCY (10% OF ITEMS + MOBILIZATION)", f"{tl[2][1]:,}"],
           ["TOTAL ESTIMATE", f"{tl[3][1]:,}"]]
    s.table(2.0 + 15.5 - 6.0, yb - 0.2, [4.6, 1.4], tot, 0.11, 0.3, head=False)
    thin = [n.split(":")[0] for n in est_notes if "priced from" in n and "contract" in n and "only" in n]
    notes(s, 18.5, 20.8, "ESTIMATE NOTES", [
        "Unit prices are statewide quantity-weighted averages of the low bids in the NYSDOT Pay Item Catalog bid history, lettings 12/2023 to 12/2026, after dropping low bids outside 0.2 to 5 times the median unit price. Unit prices are rounded to cents and amounts to dollars.",
        "680.80149305 controller and cabinet: one low bid in the window (likely partial), so priced at the 2021 Region 5 low bid for a complete controller and cabinet, in 2021 dollars, not escalated; confirm with a current supplier quote.",
        f"206.03 trench ({D.trench_lf():,} LF) is measured once per open-cut run, horizontally from center to center of the boxes, bases and pedestals it joins; the sum of the runs is rounded up to the next 10 LF. The scheduled conduit lengths are longer: each run that rises into a pole, pedestal or light standard base adds 3 ft, and each run into the cabinet 4 to 5 ft; runs between pullboxes add none. The road crossings (680.5301) and the lighting conduit laid in the signal trenches are not counted again.",
        "Priced from one or two contracts only; confirm before letting: " + ", ".join(thin) + ".",
        "619.01 Basic work zone traffic control: lump sum allowance of 10% of the other items.",
        "Mobilization (699.040001) is 4% of the items. Contingency is 10% of the items plus mobilization.",
        f"Quantities come from the design calculations. {len(tagged)} of {len(est)} items are also carried as Item Types on the MicroStation design models, and the Item Types report matches them; the others are in the schedules on sheets 06 and 08, the lighting plan notes on sheet 07 and the 619.01 allowance (note 5).",
        "Not priced yet: the breakaway fuse holders at L1 to L8 (670.40010008) and the surge protective device at the service (sheet 08). Confirm how each is paid before letting.",
        "Every item number and unit was checked against the NYSDOT Pay Item Catalog.",
    ], 0.11, 0.22, 66)

    # 4 removals, 5 signal, 7 lighting plans --------------------------------
    plan_c = (17.5, 12.3)
    for idx, f, model, sc, sct in ((3, "removals.dgn", "Removals", 240, '1" = 20\''), (4, "signal.dgn", "Signal Plan", 240, '1" = 20\''),
                                   (6, "lighting.dgn", "Lighting Plan", 480, '1" = 40\'')):
        s = sheets[idx]; s.frame(sct)
        s.ref(f, model, sc, plan_c, (0, 0), (31.4, 17.6))
        s.north(32.6, 19.8)
        bar = sc / 12.0  # ft per inch
        for i in range(4):
            s.rect(2.2 + i, 3.6, 3.2 + i, 3.75, "SHT-TABLE")
            if i % 2 == 0:                                    # black segments, hatched solid
                for j in range(1, 5):
                    s.line((2.2 + i, 3.6 + 0.03 * j), (3.2 + i, 3.6 + 0.03 * j), "SHT-TABLE")
        for i in range(5):
            s.text(f"{int(bar * i)}", 2.2 + i, 3.95, 0.09, "MIDDLE_CENTER")
        s.text("FEET", 6.35, 3.675, 0.09)
    s = sheets[3]
    notes(s, 2.2, 7.6, "REMOVAL NOTES", [
        "Remove the existing span-wire signal: 4 wood poles, span and tether wires, 4 heads, cabinet, service equipment and loop lead-ins (680.79000001). Abandon the existing loops in place.",
        "Keep the existing signal operating until the new signal is accepted; removals follow the switch-over.",
        "Backfill pole holes and restore sidewalk and turf to match adjacent surfaces.",
        "Coordinate with the utility to disconnect the existing signal service after the switch-over; remove the existing service equipment at the cabinet (included in 680.79000001). The utility pole remains.",
    ], 0.11, 0.22, 70)
    s = sheets[4]
    notes(s, 2.2, 7.6, "SIGNAL PLAN NOTES", [
        f"Stop-bar zones by lane group: NY 990 left-turn lanes (D1, D3) 0 to {D.LT_ZONE_FT} ft with a 3 s delay; all other lanes, including the CR 47 left-turn lanes (D5, D7), 0 to {D.STOPBAR_ZONE_FT} ft. NY 990 advance zones D9 and D10 are {D.ADV_ZONE[0]} to {D.ADV_ZONE[1]} ft from the stop bar (2.5 to 5.5 s at 45 mph), sensors A1 and A2 on the P1 and P2 arms. D2 and D4 extend the green only until the initial queue clears. Detector schedule on sheet 06.",
        "Conduit: (2) 3 in. RPC between pullboxes and from the cabinet to PB-C, except (1) 3 in. RPC from PB-1 to PB-8 and under the CR 47 south leg (PB-4 to PB-8); (1) 3 in. RPC to each pole; (1) 2 in. RPC to each pedestal and from the service pedestal to the cabinet; (1) 2 in. spare RPC from the cabinet to the ROW line, capped with a pull rope. Trench 206.03; road crossings by trenchless installation (680.5301). #6 bare ground wire (680.9403) in every conduit between the cabinet, pullboxes, poles and pedestals (both conduits where a run has two; not the spare or the service feeder conduit); the PB-4 to PB-8 crossing carries only the ground wire and closes it into a loop around the intersection (Std. Spec. 680-3.12). Schedules on sheet 06.",
        "Mast-arm poles are 6 ft behind the curb. Pedestals PS1 to PS8 are 3 ft behind the curb and 2.5 ft beyond the outer crosswalk line, beside the curb ramps (MUTCD 4I.05); each carries the countdown head and APS for its crossing. Keep a 4 ft minimum clear route past them.",
        "Heads 7 and 8 (NB) and heads 9 and 10 (SB): each pair is over its approach's through lane, 8 ft apart (MUTCD 4D.07 P03), and not over the left-turn lane (4D.07 P12). The lighting conduit in the signal trenches and bores is shown on sheet 07.",
    ], 0.11, 0.22, 160)
    s.text("SIGNAL EQUIPMENT LOCATIONS (NY 990 BASELINE, STA 10+00.00 AT THE CR 47 CENTERLINE)", 2.2, 20.9, 0.14, lv="SHT-TITLE")
    rows = [["TAG", "STATION", "OFFSET", "FED FROM"]]
    for p_ in D.POLES:
        rows.append([p_.name.split()[0], sta(p_.x), off(p_.y), D.POLE_PB[p_.name.split()[0]]])
    for ps, (x_, y_) in D.PEDESTALS.items():
        rows.append([ps.split()[0], sta(x_), off(y_), D.PEDESTAL_PB[ps]])
    rows.append(["CABINET", sta(D.CABINET_XY[0]), off(D.CABINET_XY[1]), "SERVICE"])
    rows.append(["SERVICE", sta(D.SERVICE_XY[0]), off(D.SERVICE_XY[1]), "UTILITY"])
    s.table(2.2, 20.6, [0.9, 1.1, 1.0, 0.9], rows, 0.09, 0.22)
    par_s = D._sig_parents()
    rows = [["TAG", "STATION", "OFFSET", "FED FROM"]]
    for n, (x_, y_) in D.PULLBOXES.items():
        rows.append([n, sta(x_), off(y_), par_s.get(n, "CABINET")])
    s.table(6.6, 20.6, [0.9, 1.1, 1.0, 0.9], rows, 0.09, 0.22)
    s = sheets[6]
    rows = [["TAG", "STATION", "OFFSET", "LOCATION", "FED FROM", "CKT"]]
    par = {}
    for ckt, edges in D.LTG_EDGES.items():
        for a_, b_ in edges:
            par[b_] = a_
    for l in D.LUMINAIRES:
        tag = l.name.split()[0]
        where = (f"{l.name.split()[1]} CORNER RETURN, 6 FT BEHIND CURB" if abs(l.x) < 100 else
                 f"NY 990 {'NORTH' if l.y > 0 else 'SOUTH'} SIDE, 6 FT BEHIND CURB")
        rows.append([tag, sta(l.x), off(l.y), where, l.node, l.circuit])
    for n, (x_, y_) in D.LTG_PULLBOXES.items():
        ckt = next(c for c, edges in D.LTG_EDGES.items() if any(b_ == n for _, b_ in edges))
        rows.append([n, sta(x_), off(y_), f"NY 990 {'NORTH' if y_ > 0 else 'SOUTH'} SIDE, BEHIND SIDEWALK", par[n], ckt])
    s.text("LIGHT STANDARD AND LIGHTING PULLBOX LOCATIONS", 2.0, 20.9, 0.16, lv="SHT-TITLE")
    s.table(2.0, 20.6, [0.8, 1.2, 1.1, 3.6, 1.0, 0.6], rows, 0.10, 0.25)
    s.text("NY 990 BASELINE: STA 10+00.00 AT THE CR 47 CENTERLINE, STATIONING INCREASES EASTWARD", 2.0, 20.6 - 0.25 * len(rows) - 0.25, 0.10)
    notes(s, 2.2, 9.4, "LIGHTING PLAN NOTES", [
        "L1 to L4: 40 ft aluminum light standards (670.1540) on breakaway transformer bases (670.19) and 8 ft foundations (670.0108) on the corner returns, 6 ft behind the curb, 12 ft davit arms (670.1712) toward the intersection. L5 to L8: the same standards along NY 990, arms square to the road. Breakaway fused connectors in every base (sheet 08).",
        "Circuits A and B leave the service pedestal in one 2 in. RPC to PB-C, run in the signal trenches to the corner pullboxes, then in their own trench along NY 990 to the lighting pullboxes.",
        "NY 990 crossings at L6 and L8 by trenchless installation (680.5301). The lighting conduit also crosses NY 990 between PB-6 and PB-1 and between PB-2 and PB-7, and CR 47 between PB-3 and PB-5, in the signal bores (scheduled on sheet 06). Signal poles, pullboxes, bores, the cabinet and the service pedestal are shown in gray for reference.",
        "Lighting pullboxes LB-5, LB-6N, LB-6, LB-7, LB-8S and LB-8 (670.3006) are behind the sidewalk. Stations and offsets are from the NY 990 baseline shown on the plan.",
    ], 0.11, 0.22, 78)

    # 6 signal details -----------------------------------------------------
    s = sheets[5]; s.frame("AS NOTED")
    XA, XB, XC = 2.0, 14.4, 25.4
    rows = [["POLE", "STATION / OFFSET", "ARM", "PAY ITEM", "SERVES"]]
    for p in D.POLES:
        rows.append([p.name, f"{sta(p.x)}, {off(p.y)}", f"{p.arm_ft} FT", p.arm_item, p.serves])
    s.text("MAST-ARM POLE SCHEDULE", XA, 20.9, 0.16, lv="SHT-TITLE")
    y = s.table(XA, 20.6, [1.4, 2.4, 0.9, 1.5, 2.6], rows, 0.10, 0.27, left=(3,))
    rows = [["HEAD", "APPROACH", "TYPE", "SECTIONS", "PHASE", "POSITION"]] + [[h[0], h[1], h[2].replace("(R arrow, Y arrow, FY arrow, G arrow)", "(R/Y/FY/G arrows)"), h[3], h[4], h[5]] for h in D.HEADS]
    s.text("VEHICLE SIGNAL HEAD SCHEDULE (ONE-WAY MAST-ARM BRACKET, 680.81210004, EACH HEAD)", XA, y - 0.4, 0.16, lv="SHT-TITLE")
    y = s.table(XA, y - 0.7, [0.6, 1.0, 3.4, 0.9, 1.3, 4.4], rows, 0.10, 0.26)
    rows = [["PHASE", "MOVEMENT", "MIN GREEN", "PASSAGE", "MAX GREEN", "YELLOW", "RED CLEAR", "RECALL"]] + \
           [[r[0], r[1], r[2], f"{r[3]:.1f}", r[4], f"{r[5]:.1f}", f"{r[6]:.1f}", r[7]] for r in D.vehicle_timing()]
    s.text("VEHICLE TIMING, INITIAL VALUES (SECONDS)", XA, y - 0.4, 0.16, lv="SHT-TITLE")
    y = s.table(XA, y - 0.7, [0.7, 3.5, 1.1, 1.0, 1.1, 0.9, 1.1, 1.0], rows, 0.10, 0.26)
    rows = [["CROSSING", "LENGTH (FT)", "PED PHASE", "WALK", "FDW", "BUFFER (Y+R)", "WALK + FDW", "CHECK (3.0 FT/S)"]] + \
           [[r[0], f"{r[1]:.0f}", r[2], r[3], r[4], f"{r[5]:.1f}", r[6], r[7]] for r in D.ped_timing()]
    s.text("PEDESTRIAN TIMING (MUTCD 4I.06, 3.5 FT/S; SECONDS)", XA, y - 0.4, 0.16, lv="SHT-TITLE")
    y = s.table(XA, y - 0.7, [2.8, 1.1, 1.1, 0.7, 0.7, 1.3, 1.2, 1.6], rows, 0.10, 0.26)
    rows = [["ZONE", "LANES", "FT FROM STOP BAR", "CALLS", "EXTENDS", "DELAY (S)", "SENSOR"]] + [list(r) for r in D.DETECTORS]
    s.text("DETECTOR SCHEDULE: RADAR ZONES (STOP BAR 680.05050004, ADVANCE 680.05060004)", XA, y - 0.4, 0.16, lv="SHT-TITLE")
    y = s.table(XA, y - 0.7, [0.6, 2.8, 1.5, 0.8, 2.0, 1.0, 1.4], rows, 0.10, 0.26)
    notes(s, XA, y - 0.4, "TIMING AND DETECTION NOTES", [
        f"Yellow = t + 1.47v/(2a); red clearance = (W + L)/(1.47v). t = {D.PERCEPTION_S} s, a = {D.DECEL:.0f} ft/s/s (level grade), v = 45 mph on NY 990 and 35 mph on CR 47, L = {D.VEH_LEN:.0f} ft, W = stop bar to the far edge of the last conflicting lane ({D.W_SR:.0f} ft on NY 990, {D.W_CR:.0f} ft on CR 47). Protected lefts {D.LT_YELLOW} s yellow, {D.LT_RED} s red.",
        "Flashing DON'T WALK ends at the start of the concurrent vehicle yellow, so the buffer (steady DON'T WALK before conflicting traffic moves) is that phase's yellow plus red clearance, at least 2 s (4I.06 P04). Walk + FDW covers the push button to the far curb at 3.0 ft/s.",
        f"D2 and D4 are queue detectors: they extend ø2 and ø6 only until the initial queue clears, then stay off until a conflicting phase starts. D9 and D10 alone then extend the green, so a gap of more than {D.headway(D.ADV_ZONE[1] - D.ADV_ZONE[0]):.1f} s between vehicles at 45 mph ends it.",
        "FYA heads 1 and 4 show the flashing yellow arrow with the opposing through phase (head 1 with ø6, head 4 with ø2), so the permissive left never ends while the opposing through is still green (no yellow trap). D1 and D3 call the protected left after a 3 s delay.",
        "Each ped phase times with its parallel through phase. ø2P and ø6P each sit in the ring of the protected NY 990 left that turns across its crosswalk (4F.02 P05); ø4P and ø8P run with ø4 and ø8, and the CR 47 permissive lefts and the right turns yield to them (4F.02 P02, 4F.09 P02). All values are initial settings for the Engineer's timing study.",
    ], 0.10, 0.2, 185)
    # column B: faces, ring diagram, conduit, foundations
    x0, y0 = XB, 20.6
    s.text("SIGNAL FACE DETAILS (NOT TO SCALE)", x0, y0 + 0.3, 0.16, lv="SHT-TITLE")
    for k, (nm, lamps) in enumerate([("3-SECTION, 12 IN. LED", ["R", "Y", "G"]), ("FYA 4-SECTION, 12 IN. LED", ["R<", "Y<", "FY<", "G<"])]):
        bx = x0 + 0.7 + k * 2.2
        hgt = 0.9 * len(lamps)
        s.rect(bx - 0.6, y0 - 0.4 - hgt, bx + 0.6, y0 - 0.2, "SHT-DETAIL")
        s.rect(bx - 0.45, y0 - 0.3 - hgt, bx + 0.45, y0 - 0.3, "SHT-DETAIL")
        for i, l in enumerate(lamps):
            cy_ = y0 - 0.75 - i * 0.9
            s.circle((bx, cy_), 0.33, "SHT-DETAIL")
            s.text(l, bx, cy_, 0.09, "MIDDLE_CENTER")
        s.text(nm, bx, y0 - 0.75 - hgt, 0.10, "MIDDLE_CENTER")
    bx = x0 + 0.7 + 2 * 2.2 + 0.5
    s.rect(bx - 0.95, y0 - 2.2, bx + 0.95, y0 - 0.2, "SHT-DETAIL")
    s.rect(bx - 0.8, y0 - 2.05, bx + 0.8, y0 - 0.35, "SHT-DETAIL")
    s.line((bx, y0 - 2.05), (bx, y0 - 0.35), "SHT-TABLE")
    s.text("HAND", bx - 0.4, y0 - 0.95, 0.09, "MIDDLE_CENTER"); s.text("/", bx - 0.4, y0 - 1.2, 0.09, "MIDDLE_CENTER")
    s.text("MAN", bx - 0.4, y0 - 1.45, 0.09, "MIDDLE_CENTER")
    s.text("00", bx + 0.4, y0 - 1.2, 0.3, "MIDDLE_CENTER")
    s.text("PED COUNTDOWN 16 x 18 IN.", bx, y0 - 2.45, 0.10, "MIDDLE_CENTER")
    s.text("(POST-TOP, 680.8142)", bx, y0 - 2.65, 0.09, "MIDDLE_CENTER")
    s.text("LENSES: R RED, Y YELLOW, G GREEN, FY FLASHING YELLOW, < LEFT ARROW. VEHICLE FACES: OUTER OUTLINE = BACKPLATE", x0, 15.98, 0.085)
    s.text("WITH 2 IN. RETROREFLECTIVE BORDER (680.8199), INNER OUTLINE = SIGNAL HOUSING (680.810601 SECTIONS). PED HEAD:", x0, 15.81, 0.085)
    s.text("OUTER OUTLINE = PED SIGNAL SECTION (680.813109), INNER OUTLINE = COUNTDOWN MODULE (680.815002); NO BACKPLATE.", x0, 15.64, 0.085)
    # signal head and cabinet materials, counted from the head schedule (quantities on sheet 03)
    qty = {r["item"]: r for r in csv.DictReader(open(ROOT / "calcs/out/quantities.csv"))}
    mat = [("680.810601", "SIGNAL SECTION, 12 IN."), ("680.810101", "MODULE, RED BALL"), ("680.810103", "MODULE, YELLOW BALL"),
           ("680.810105", "MODULE, GREEN BALL"), ("680.810102", "MODULE, RED ARROW"), ("680.810104", "MODULE, YELLOW ARROW (INCL. FYA)"),
           ("680.810106", "MODULE, GREEN ARROW"), ("680.8199", "BACKPLATE, RETROREFLECTIVE BORDER"),
           ("680.81210004", "BRACKET, ONE WAY, MAST ARM"), ("680.813109", "PED SIGNAL SECTION, 16 x 18 IN."),
           ("680.815002", "PED MODULE, COUNTDOWN"), ("680.8142", "PED POST-TOP MOUNT"), ("680.5002", "CONTROLLER CABINET BASE")]
    rows = [["ITEM", "DESCRIPTION", "EACH"]] + [[it, d, qty[it]["quantity"]] for it, d in mat]
    MX = 21.2
    s.text("SIGNAL HEAD AND CABINET MATERIALS", MX, 20.9, 0.16, lv="SHT-TITLE")
    ym = s.table(MX, 20.6, [1.15, 2.3, 0.45], rows, 0.085, 0.215, left=(0,))
    s.text("SECTIONS: 8 HEADS x 3 + 2 FYA HEADS x 4 = 32; ONE MODULE PER", MX, ym - 0.18, 0.08)
    s.text("SECTION; ONE BACKPLATE AND BRACKET PER HEAD.", MX, ym - 0.34, 0.08)
    rx, ry = XB, 14.9
    s.text("PHASING (NEMA DUAL RING, LEAD-LEAD LEFTS, FYA ON NY 990), NOT TO SCALE", rx, ry + 0.3, 0.16, lv="SHT-TITLE")
    ph = [("R1", ["ø1 WB LT", "ø2 EB THRU/RT", "ø4 SB"], ["", "ø2P SOUTH CROSSWALK", "ø4P WEST CROSSWALK"]),
          ("R2", ["ø5 EB LT", "ø6 WB THRU/RT", "ø8 NB"], ["", "ø6P NORTH CROSSWALK", "ø8P EAST CROSSWALK"])]
    widths = [1.8, 3.8, 3.8]
    yy = ry - 0.1
    for rn, veh, ped in ph:
        s.text(rn, rx, yy - 0.45, 0.12)
        cx_ = rx + 0.5
        for w, v, p_ in zip(widths, veh, ped):
            s.rect(cx_, yy - 0.5, cx_ + w, yy, "SHT-DETAIL")
            s.text(v, cx_ + w / 2, yy - 0.25, 0.11, "MIDDLE_CENTER")
            if p_:
                s.rect(cx_, yy - 0.85, cx_ + w, yy - 0.5, "SHT-TABLE")
                s.text(p_, cx_ + w / 2, yy - 0.675, 0.09, "MIDDLE_CENTER")
            cx_ += w
        yy -= 1.05
    bxx = rx + 0.5 + widths[0] + widths[1]
    s.line((bxx, ry), (bxx, yy + 0.1), "SHT-BORDER")
    s.line((rx + 0.5 + sum(widths), ry), (rx + 0.5 + sum(widths), yy + 0.1), "SHT-BORDER")
    s.text("BARRIER", bxx, yy - 0.05, 0.09, "MIDDLE_CENTER")
    s.text("BARRIER", rx + 0.5 + sum(widths), yy - 0.05, 0.09, "MIDDLE_CENTER")
    rows = [["RUN", "CONDUITS", "SIZE", "LENGTH (FT)", "TOTAL (LF)", "INSTALLATION"]]
    sig_rows = [r for r in D.conduit_schedule() if r[0] == "signal"]
    for r in sig_rows:
        rows.append([r[1].replace("Spare communications conduit, cabinet to ROW line", "Cabinet to ROW line (spare, comm.)").upper(),
                     r[2], r[3], r[4], r[5], "TRENCH (206.03)" if r[6] == "TRENCH" else r[6]])
    t3 = sum(r[5] for r in sig_rows if r[3].startswith("3")); t2 = sum(r[5] for r in sig_rows if r[3].startswith("2"))
    bore_sig = sum(r[4] for r in sig_rows if r[6].startswith("TRENCHLESS"))
    rows.append(["TOTAL: 3 IN. (680.520708) / 2 IN. (680.520706)", "", "", "", f"{t3} / {t2}", f"TRENCHLESS {bore_sig} LF"])
    s.text("SIGNAL CONDUIT SCHEDULE (RIGID PLASTIC)", XB, 12.3, 0.16, lv="SHT-TITLE")
    y = s.table(XB, 12.0, [3.6, 0.9, 0.7, 1.1, 1.1, 2.4], rows, 0.09, 0.235)
    s.text(f"TRENCHLESS 680.5301 (BORE LENGTH, PULLBOX TO PULLBOX): {bore_sig} LF SIGNAL + {D.trenchless_lf() - bore_sig} LF LIGHTING (SHEET 08) = {D.trenchless_lf()} LF.", XB, y - 0.22, 0.085)
    s.text(f"OPEN-CUT TRENCH 206.03, SIGNAL AND LIGHTING: {D.trench_lf():,} LF, ONE TRENCH PER RUN, MEASURED CENTER TO CENTER (SEE SHEET 03).", XB, y - 0.4, 0.085)
    y -= 0.2
    rows = [["FOUNDATION", "NO.", "DIA. (FT)", "DEPTH (FT)", "CONCRETE (CY)", "FOR"]]
    groups = {}
    for n, dia, dep, why in D.FOUNDATIONS:
        groups.setdefault((dia, dep, why), []).append(n)
    for (dia, dep, why), ns in groups.items():
        label = ns[0] if len(ns) == 1 else f"{ns[0]} TO {ns[-1]}" if len(ns) > 2 else " / ".join(ns)
        rows.append([label, len(ns), f"{dia:.1f}", f"{dep:.1f}", f"{len(ns) * D.foundation_cy(dia, dep):.1f}", why])
    rows.append(["TOTAL 680.5001", "", "", "", f"{D.foundations_cy():.1f}", "depths assumed; confirm by borings"])
    s.text("FOUNDATION SCHEDULE (680.5001)", XB, y - 0.65, 0.16, lv="SHT-TITLE")
    s.table(XB, y - 0.95, [1.6, 0.5, 0.9, 1.0, 1.3, 2.6], rows, 0.09, 0.25)
    # column C: cable schedule, typical pedestal location
    import re
    by = {}
    for k, t, f_, paid in D.cable_runs():
        who = t.split(":")[0]
        v = by.setdefault(who, {"19": "", "7": "", "radar": []})
        if k == D.CABLE_19:
            v["19"] = round(f_)
        elif k == D.CABLE_7:
            v["7"] = round(f_)
        else:
            v["radar"].append(f"{re.search(r'([SA]\d)', t).group(1)}: {round(f_)}")
    rows = [["CABINET TO", "19/C #14 (FT)", "7/C #14 (FT)", "RADAR SENSOR CABLE (FT)"]]
    for who, v in by.items():
        rows.append([who, v["19"], v["7"], ", ".join(v["radar"])])
    tot = D.cable_lengths()
    rows.append(["TOTAL (ROUNDED UP TO 10 FT)", f"{tot[D.CABLE_19]:,}", f"{tot[D.CABLE_7]:,}", f"{tot[D.RADAR_CABLE]:,}"])
    rows.append(["PAY ITEM", "680.731914", "680.730714", "INCL. IN 680.05050004 / 680.05060004"])
    s.text("SIGNAL CABLE SCHEDULE", XC, 20.9, 0.16, lv="SHT-TITLE")
    s.text("5 FT SLACK PER CABLE AT EACH PULLBOX (STD. SPEC. 680-3.15), 10 FT AT THE CABINET; 19/C TO THE ARM HEADS, 7/C TO EACH PEDESTAL", XC, 20.62, 0.085)
    y = s.table(XC, 20.4, [2.0, 1.25, 1.25, 3.3], rows, 0.09, 0.235, right=(3,))
    s.text("RADAR SENSOR CABLES ARE INCLUDED IN THE RADAR ITEMS; LENGTHS ARE FOR THE SHOP DRAWINGS.", XC, y - 0.22, 0.085)
    s.text(f"#6 BARE STRANDED CU GROUND WIRE (680.9403, {D.signal_ground_wire():,} LF) IN EVERY CONDUIT BETWEEN THE CABINET, PULLBOXES, POLES AND", XC, y - 0.39, 0.085)
    s.text("PEDESTALS (BOTH CONDUITS OF A 2-CONDUIT RUN; NOT THE SPARE OR THE SERVICE FEEDER), BONDED TO EACH POLE, PEDESTAL, GROUND", XC, y - 0.56, 0.085)
    s.text("ROD AND THE CABINET GROUND BUS AND CLOSED INTO A LOOP THROUGH THE FOUR ROAD CROSSINGS (STD. SPEC. 680-3.12); IT IS THE", XC, y - 0.73, 0.085)
    s.text("EQUIPMENT GROUNDING CONDUCTOR FOR THE SIGNAL CABLES IN EACH CONDUIT (NEC 250.119(A) EXC. 3, 300.3(B)). INCL. 5 FT AT EACH END.", XC, y - 0.90, 0.085)
    y -= 0.66
    k_ = 0.2      # detail scale, in. per ft (1" = 5')
    ox, oy = XC + 0.9, y - 2.75
    s.text("TYPICAL PUSH-BUTTON PEDESTAL LOCATION, PLAN (1\" = 5')", XC, y - 0.7, 0.16, lv="SHT-TITLE")
    P = lambda a, b: (ox + k_ * a, oy + k_ * b)
    s.line(P(-4, 0), P(30, 0), "SHT-EXIST"); s.line(P(-4, 8), P(30, 8), "SHT-EXIST")
    s.line(P(0, 0), P(0, -8), "SHT-EXIST"); s.line(P(10, 0), P(10, -8), "SHT-EXIST")
    s.line(P(14, -1), P(14, -8), "SHT-EXIST")
    s.rect(*P(2, 0), *P(8, 6), "SHT-EXIST")
    s.line(P(0, 0), P(2, 6), "SHT-EXIST"); s.line(P(10, 0), P(8, 6), "SHT-EXIST")
    s.circle(P(12.5, 3), 0.6 * k_, "SHT-DETAIL")
    s.line(P(13.1, 3.4), P(18, 5.2), "SHT-TABLE")
    s.text("PEDESTAL WITH APS AND POST-TOP PED HEAD", *P(18.3, 5.2), 0.08)
    s.line(P(10, -1.2), P(12.5, -1.2), "SHT-TABLE"); s.line(P(12.5, -1.6), P(12.5, 2.4), "SHT-TABLE")
    s.text("2.5'", *P(11.25, -2.0), 0.08, "MIDDLE_CENTER")
    s.line(P(17, 0), P(17, 3), "SHT-TABLE"); s.line(P(13.2, 3), P(17.6, 3), "SHT-TABLE")
    s.text("3'", *P(17.6, 1.5), 0.08)
    for a_, b_ in ((10, -1.2), (12.5, -1.2), (17, 0), (17, 3)):      # 45-degree dimension ticks
        cx_, cy_ = P(a_, b_)
        s.line((cx_ - 0.04, cy_ - 0.04), (cx_ + 0.04, cy_ + 0.04), "SHT-TABLE")
    s.text("CROSSWALK", *P(5, -4), 0.08, "MIDDLE_CENTER")
    s.text("STOP LINE", *P(14.4, -6), 0.08)
    s.text("CURB RAMP", *P(5, 3), 0.08, "MIDDLE_CENTER")
    s.text("CURB FACE", *P(20, -0.8), 0.08)
    s.text("8 FT WALK", *P(-3.8, 6.4), 0.08)
    for i in range(2):                                    # graphic scale, 0 to 10 ft at 1" = 5'
        a0_, a1_ = P(21 + 5 * i, -7.4), P(26 + 5 * i, -6.65)
        s.rect(a0_[0], a0_[1], a1_[0], a1_[1], "SHT-TABLE")
        if i == 0:
            for j in range(1, 5):
                s.line((a0_[0], a0_[1] + 0.03 * j), (a1_[0], a0_[1] + 0.03 * j), "SHT-TABLE")
    for v in (0, 5, 10):
        s.text(f"{v}", *P(21 + v, -5.95), 0.08, "MIDDLE_CENTER")
    s.text("FEET", *P(31.6, -7.02), 0.08)
    notes(s, XC, oy - 1.9, "PEDESTAL LOCATION NOTES", [
        "Pedestal on the side of the curb ramp away from the intersection, outside the flare: 2.5 ft beyond the outer crosswalk line (5 ft max., not past the stop line) and 3 ft from the curb face (1.5 to 6 ft), MUTCD 4I.05 P04.",
        "Push button face parallel to its crosswalk, 3.5 ft above the walk (4 ft max.), with an R10-3e sign; level landing beside it and a 4 ft min. clear route behind the pedestal.",
        "The two push buttons on a corner are about 50 ft apart (10 ft min., 4I.05 P07), so the walk indication is the percussive rapid tick (4K.03). Audible output at most 5 dBA over ambient, with automatic volume.",
    ], 0.09, 0.19, 135)

    # 8 lighting circuits ---------------------------------------------------
    s = sheets[7]; s.frame("NONE")
    L = "SHT-DETAIL-LTG"
    s.text("LIGHTING ONE-LINE DIAGRAM", 2.0, 21.2, 0.16, lv="SHT-TITLE")
    # service pedestal
    s.rect(2.0, 15.2, 10.0, 20.4, L)
    s.text(f"SERVICE PEDESTAL (680.94000008): 120/240 V, 1-PHASE, 3-WIRE, {D.MAIN_A} A", 3.0, 20.2, 0.09)
    s.line((2.6, 20.95), (2.6, 19.95), L)
    s.text("FROM UTILITY, 120/240 V (POINT OF SERVICE BY THE UTILITY)", 2.75, 20.82, 0.08)
    s.circle((2.6, 19.75), 0.2, L); s.text("M", 2.6, 19.75, 0.09, "MIDDLE_CENTER"); s.text("METER", 2.9, 19.75, 0.08)
    s.line((2.6, 19.55), (2.6, 19.35), L)
    s.rect(2.45, 19.0, 2.75, 19.35, L); s.text(f"{D.MAIN_A} A 2P MAIN (NEC 230.79(D))", 2.9, 19.17, 0.08)
    s.line((2.6, 19.0), (2.6, 15.6), L)
    s.text("AVAILABLE FAULT CURRENT: FROM THE UTILITY (SERVICE NOTE 4)", 2.75, 20.62, 0.08)

    def brk(yb, label):
        s.line((2.6, yb), (3.2, yb), L); s.rect(3.2, yb - 0.12, 3.6, yb + 0.12, L)
        s.line((3.2, yb - 0.12), (3.6, yb + 0.12), L)
        s.text(label, 3.75, yb + 0.16, 0.08)

    brk(18.6, "1P 30 A, 120 V: SIGNAL CABINET")
    s.line((3.6, 18.6), (10.8, 18.6), L)
    s.text("FEEDER 2#8 + #8 G IN 2 IN. RPC (CONDUCTORS IN 680.94000008)", 10.8, 18.98, 0.08)
    s.rect(10.8, 18.35, 14.6, 18.85, "SHT-DETAIL"); s.text("SIGNAL CABINET (680.80149305)", 12.7, 18.6, 0.09, "MIDDLE_CENTER")
    brk(18.0, "2P 20 A, 240 V: CKT A")
    brk(17.4, "2P 20 A, 240 V: CKT B")
    s.rect(6.6, 17.1, 8.0, 18.3, L)
    s.text("LIGHTING CONTACTOR", 7.3, 18.17, 0.08, "MIDDLE_CENTER"); s.text("4P 30 A, 120 V COIL", 7.3, 17.23, 0.08, "MIDDLE_CENTER")
    for yb in (18.0, 17.4):
        s.line((3.6, yb), (7.05, yb), L); s.line((7.05, yb - 0.1), (7.05, yb + 0.1), L)
        s.line((7.25, yb - 0.1), (7.25, yb + 0.1), L); s.line((7.25, yb), (10.0, yb), L)
    brk(16.6, "1P 15 A, 120 V: CONTROL")
    s.line((3.6, 16.6), (5.22, 16.6), L); s.circle((5.4, 16.6), 0.18, L); s.text("PC", 5.4, 16.6, 0.08, "MIDDLE_CENTER")
    s.text("PHOTOCELL (670.60)", 5.4, 16.26, 0.08, "MIDDLE_CENTER")
    s.line((5.58, 16.6), (7.3, 16.6), L); s.line((7.3, 16.6), (7.3, 17.1), L); s.text("COIL", 7.4, 16.85, 0.08)
    s.line((2.6, 15.95), (3.2, 15.95), L); s.rect(3.2, 15.83, 3.6, 16.07, L)
    s.text("SPD", 3.4, 15.95, 0.08, "MIDDLE_CENTER"); s.text("TYPE 2 SURGE PROTECTIVE DEVICE", 3.75, 15.95, 0.08)
    for k, w in enumerate((0.3, 0.2, 0.1)):
        s.line((2.6 - w / 2, 15.55 - k * 0.07), (2.6 + w / 2, 15.55 - k * 0.07), L)
    s.line((2.6, 15.6), (2.6, 15.55), L)
    s.text("GROUND: 2 RODS 5/8 IN. x 8 FT, 6 FT APART; #6 CU ELECTRODE CONDUCTOR (NEC 250.53, 250.66)", 2.9, 15.42, 0.08)
    # PB-C: both circuits leave the pedestal in one 2 in. conduit to PB-C, then split
    s.rect(10.35, 17.22, 10.75, 18.18, L)
    s.text("PB-C", 10.55, 18.32, 0.08, "MIDDLE_CENTER")

    def lum(x_, y_, l, v):
        s.circle((x_, y_), 0.15, L)
        s.text(f"{l.name.split()[0]} ({l.node})", x_, y_ - 0.35, 0.08, "MIDDLE_CENTER")
        s.text(f"{l.watts} W, {l.dist.upper()}", x_, y_ - 0.55, 0.08, "MIDDLE_CENTER")
        s.text(f"VD {v:.2f} V ({100 * v / D.V_LIGHT:.2f}%)", x_, y_ - 0.75, 0.08, "MIDDLE_CENTER")

    lv = {l.name.split()[0]: (l, v) for ckt in vd for l, v in vd[ckt][2]}
    # circuit A: PB-2 branches to L3 / L5 / L6 and, through PB-7, to L4
    s.line((10.0, 18.0), (10.35, 18.0), L); s.line((10.75, 18.0), (19.6, 18.0), L)
    s.circle((12.0, 18.0), 0.05, L); s.text("PB-2", 12.0, 18.17, 0.08, "MIDDLE_CENTER")
    for x_, t in ((13.6, "L3"), (16.6, "L5"), (19.6, "L6")):
        lum(x_, 18.0, *lv[t])
    s.line((12.0, 18.0), (12.0, 16.4), L); s.line((12.0, 16.4), (13.6, 16.4), L)
    s.text("VIA PB-7", 12.1, 16.55, 0.08)
    lum(13.6, 16.4, *lv["L4"])
    a_va, a_amp = vd["A"][0], vd["A"][1]
    s.text(f"CKT A, 240 V, 4 LUMINAIRES, {a_va:,.0f} VA, {a_amp:.1f} A: 2#8 + #6 G IN 2 IN. RPC", 20.0, 18.08, 0.08)
    s.text("PEDESTAL TO PB-C: CKT A + B IN ONE 2 IN. RPC (4#8 + #6 G)", 20.0, 17.9, 0.08)
    # circuit B: a single run L1, L2, L7, L8
    s.line((10.0, 17.4), (10.35, 17.4), L); s.line((10.75, 17.4), (11.0, 17.4), L)
    s.line((11.0, 17.4), (11.0, 14.8), L); s.line((11.0, 14.8), (22.6, 14.8), L)
    for x_, t in ((13.6, "L1"), (16.6, "L2"), (19.6, "L7"), (22.6, "L8")):
        lum(x_, 14.8, *lv[t])
    b_va, b_amp = vd["B"][0], vd["B"][1]
    s.text(f"CKT B, 240 V, 4 LUMINAIRES, {b_va:,.0f} VA, {b_amp:.1f} A: 2#8 + #6 G IN 2 IN. RPC", 23.0, 14.88, 0.08)
    s.text("PEDESTAL TO PB-C: SHARED WITH CKT A", 23.0, 14.7, 0.08)

    # luminaire schedule
    rows = [["LUMINAIRE", "CKT", "FED FROM", "WATTS", "LUMENS", "MOUNT (FT)", "ARM (FT)", "IES TYPE", "PAY ITEM", "VD (V / %)"]]
    for ckt in sorted(vd):
        for l, v in vd[ckt][2]:
            item = D.LUM_ITEM[l.dist]
            tag = l.name.split()[0]
            where = f"{l.name.split()[1]} CORNER" if abs(l.x) < 100 else f"STA {sta(l.x)}"
            rows.append([f"{tag} {where}", ckt, l.node, l.watts, f"{l.lumens:,}", l.mount_ft, f"{D.ARM_FT:.0f}", l.dist.upper(), item,
                         f"{v:.2f} / {100 * v / D.V_LIGHT:.2f}%"])
    s.text(f"LUMINAIRE SCHEDULE AND VOLTAGE DROP (#8 CU, {D.R_CU[D.LIGHT_COND]} OHM/KFT, PF {D.PF:.2f})", 2.0, 13.6, 0.16, lv="SHT-TITLE")
    y = s.table(2.0, 13.3, [1.8, 0.5, 0.9, 0.7, 0.9, 1.0, 0.8, 0.9, 1.4, 1.4], rows, 0.09, 0.27, left=(8,))
    s.text("ILLUMINANCE CHECK, POINT BY POINT (IES RP-8-22 INTERSECTION)", 2.0, y - 0.45, 0.16, lv="SHT-TITLE")
    chk = ill["check"]
    rows = [["BASIS", "VALUE"],
            ["CALCULATION ZONE", f"PAVEMENT INSIDE THE OUTER CROSSWALK LINES, {ill['area']:,.0f} SF"],
            ["PHOTOMETRY (OR EQUAL), LLF", f"{D.LUM_CATALOG['Type III'].upper()} / {D.LUM_CATALOG['Type II'].split()[1]}, {D.LLF}"],
            ["CRITERIA (MAJOR/COLLECTOR, MEDIUM PED. CONFLICT)", f"{D.RP8_TARGET_LUX} LUX ({D.RP8_TARGET_FC:.2f} FC) AVG., AVG/MIN {D.RP8_MAX_AVG_MIN:.1f} MAX"]]
    y = s.table(2.0, y - 0.75, [4.0, 5.6], rows, 0.09, 0.27, left=(1,))

    def meets(r):
        return "MEETS RP-8-22" if r["avg"] >= D.RP8_TARGET_FC and r["avg_min"] <= D.RP8_MAX_AVG_MIN else "DOES NOT MEET RP-8-22"
    rows = [["RESULT", f"{ill['grid_ft']:.0f} FT DESIGN GRID", f"{ill['check_ft']:.0f} FT CHECK GRID"],
            ["CALCULATION POINTS", f"{ill['points']:,}", f"{chk['points']:,}"],
            ["AVERAGE ILLUMINANCE", *[f"{r['avg']:.2f} FC ({r['avg'] * 10.764:.0f} LUX)" for r in (ill, chk)]],
            ["MINIMUM / MAXIMUM", *[f"{r['min']:.2f} / {r['max']:.2f} FC" for r in (ill, chk)]],
            ["UNIFORMITY AVG/MIN (MAX/MIN)", *[f"{r['avg_min']:.2f} ({r['max_min']:.2f})" for r in (ill, chk)]],
            ["CHECK", meets(ill), meets(chk)]]
    y = s.table(2.0, y - 0.25, [4.0, 2.8, 2.8], rows, 0.09, 0.27, left=(1, 2))
    notes(s, 2.0, y - 0.45, "LIGHTING NOTES", [
        f"Voltage drop on each radial circuit: every run carries the current of all luminaires downstream; #8 Cu {D.R_CU[D.LIGHT_COND]} ohm/kft (NEC Ch. 9 Table 8); maximum {vmax:.2f} V ({100 * vmax / D.V_LIGHT:.2f}%), limit 3%.",
        "Illuminance computed point by point from the manufacturer's photometric files (calcs/photometry.py), direct light only, on a 5 ft design grid and a 1 ft check grid so the minimum is not missed. Corner arms are radial to the curb returns (45 deg).",
        "Bond each light standard to the #6 Cu equipment grounding conductor and, with #6 bare stranded copper, to a 5/8 in. x 10 ft copper-clad rod at its foundation (Std. Spec. 670-3.05); rod and bond wire are in 670.0108.",
        "In the base of each light standard, install a waterproof breakaway fuse holder in each of the two ungrounded conductors to the luminaire, fused to suit the luminaire, so that a pole that is knocked down disconnects and leaves no live conductor exposed.",
    ], 0.10, 0.2, 80)
    # lighting conduit and cable schedule
    rows = [["RUN", "CKT", "CONDUIT", "LENGTH (FT)", "NO. 8", "NO. 6 G", "INSTALLATION"]]
    lum_ckt = {l.name.split()[0]: l.circuit for l in D.LUMINAIRES}

    def run_ckts(run):
        ends = run.replace(" base", "").split(" to ")
        if ends[1] in lum_ckt:
            return lum_ckt[ends[1]]
        return " + ".join(c for c, edges in sorted(D.LTG_EDGES.items()) if tuple(ends) in edges)

    for r in [r for r in D.conduit_schedule() if r[0] == "lighting"]:
        _, run, n, size, ft, tot_, method, k = r
        rows.append([run.replace("SVC", "PEDESTAL").upper(), run_ckts(run), f"({n}) {size}", ft, 2 * k, 1, method])
    n8, g6 = D.lighting_cable()
    rows.append(["TOTAL 670.2602 2 IN. RPC (LF)", "", "", f"{sum(r[4] for r in D.conduit_schedule() if r[0] == 'lighting'):,}", "", "", ""])
    rows.append(["670.7005 NO. 8 / 670.7501 NO. 6 (LF)", "", "", "", f"{n8:,}", f"{g6:,}", "INCL. POLE, ARM AND SLACK"])
    s.text("LIGHTING CONDUIT AND CABLE SCHEDULE", 14.4, 13.6, 0.16, lv="SHT-TITLE")
    s.table(14.4, 13.3, [1.9, 0.6, 0.8, 0.9, 0.6, 0.7, 1.8], rows, 0.08, 0.235, left=(1,))
    # service load
    rows = [["LOAD", "VA / VALUE"]] + [[k, f"{v:,}"] for k, v in D.CABINET_LOAD.items()] + [
        ["SIGNAL CABINET TOTAL (120 V, LEG A)", f"{cab_va:,}"],
        [f"LIGHTING, 8 LUMINAIRES / PF {D.PF:.2f} (240 V, LEGS A AND B)", f"{light_va:,.0f}"],
        ["TOTAL CONNECTED", f"{total_va:,.0f}"],
        ["DESIGN LOAD (125%, ALL CONTINUOUS)", f"{design_va:,.0f}"],
        ["DESIGN CURRENT, LEG A / LEG B", f"{leg_a:.1f} A / {leg_b:.1f} A"],
        ["SERVICE RATING", f"{D.MAIN_A} A, 120/240 V (NEC 230.79(D) MINIMUM)"]]
    s.text("SERVICE LOAD CALCULATION (NEC 2023 ART. 220/230)", 23.8, 13.6, 0.16, lv="SHT-TITLE")
    y = s.table(23.8, 13.3, [5.2, 3.0], rows, 0.09, 0.25, right=(1,))
    notes(s, 23.8, y - 0.4, "SERVICE NOTES", [
        "Service: 120/240 V, 1-phase, 3-wire. Service lateral by the utility from the existing utility pole to the meter pedestal (#6 Cu THWN-2 minimum for the 60 A main); the utility sets the point of service and the meter.",
        f"Pedestal: {D.MAIN_A} A 2P main; signal cabinet branch {D.CABINET_BRANCH}; {D.LIGHT_BRANCH} for CKT A and B; {D.CONTACTOR}; {D.CONTROL_BRANCH}.",
        "Service grounding: two 5/8 in. x 8 ft rods 6 ft apart, #6 Cu electrode conductor; included in 680.94000008.",
        "Get the available fault current at the service from the utility before ordering the pedestal. Every breaker shall have an interrupting rating of at least that value (NEC 110.9); mark the value and the date of the calculation on the service equipment (NEC 110.24).",
        "Install a Type 2 surge protective device on the load side of the main breaker, with its own breaker if the manufacturer requires one (NEC Article 242).",
    ], 0.09, 0.19, 88)

    # 9 standard sheets ------------------------------------------------------
    s = sheets[8]; s.frame("NONE")
    reach = D.detector_reach()
    rows = [["STANDARD SHEET (NYSDOT, US CUSTOMARY)", "USED FOR"],
            ["680-01 Traffic signal pole foundations", "P1 to P4 drilled shafts and PS1 to PS8 bases (680.5001)"],
            ["680-02 Precast standard rectangular pullboxes, frames and covers", "PB-C, PB-1 to PB-8 (680.510601) and the lighting pullboxes (670.3006)"],
            ["680-03 Standard circular pullboxes, frames and covers", "24 in. circular option of 680.510601"],
            ["680-04 Pullbox, conduit and ground rod installation details", "Conduit (680.520706, 680.520708, 670.2602), trench (206.03), crossings (680.5301), ground rods and #6 ground wire (680.9403)"],
            ["680-05 Base- and pole-mounted cabinet installation details", "Cabinet base (680.5002) and cabinet (680.80149305)"],
            ["680-06 Standard traffic signal poles", "P1 to P4 mast-arm poles, arms and anchor bolts (680.621845, 680.621835)"],
            ["680-08 Mast arm and pole mounted traffic signal installation details", "10 heads on one-way mast-arm brackets (680.81210004), backplates (680.8199)"],
            ["680-10 Pedestrian signals and flashing beacon installation details", "PS1 to PS8 pedestal poles (680.670802), post-top ped heads (680.8142), APS (680.8151)"],
            ["680-11 Signal head assembly details", "Vehicle and pedestrian signal sections and modules (680.8101xx, 680.8106xx, 680.8131xx)"],
            ["680-16 Utility clearances to traffic signals", "Mast arms, heads and service near the existing utility pole and lines"],
            ["670-01 Lamppost foundations", "L1 to L8 foundations (670.0108)"],
            ["670-02 Light standard details", "L1 to L8 standards and transformer bases (670.1540, 670.19)"],
            ["670-03 Davit arm, wood pole bracket arm and deep foundations", "12 ft davit arms (670.1712)"],
            ["619 series, work zone traffic control", "Basic work zone traffic control (619.01): the sheets for each stage's closures"]]
    s.text("NYSDOT STANDARD SHEETS REFERENCED", 2.0, 20.9, 0.16, lv="SHT-TITLE")
    y = s.table(2.0, 20.6, [7.0, 8.2], rows, 0.11, 0.34)
    s.text("Sheet numbers and titles: NYSDOT US Customary standard sheets in effect 05/01/24 (680 series revised under EI 23-022). Use the sheets in effect on the letting date.", 2.0, y - 0.4, 0.11)
    notes(s, 18.0, 20.9, "SPECIAL NOTES - ACCESSIBLE PEDESTRIAN SIGNALS (680.8151)", [
        "Furnish APS units with a push-button locator tone, a percussive rapid-tick walk indication (8 to 10 ticks per second), a vibrotactile arrow, a speech push-button information message and an R10-3e sign with arrow (MUTCD 4K.03 to 4K.05, 2B.58).",
        "Mount each push button on its pedestal at 3.5 ft above the walk (4 ft max.), face parallel to the crosswalk, beside the curb ramp on the side away from the intersection and outside the flare: within 5 ft of the outer crosswalk line, not past the stop line, 1.5 to 6 ft from the curb face, with a level landing and a 4 ft clear route (MUTCD 4I.05 P04, criteria A to K).",
        "PS1 to PS8: one pedestal at each crosswalk end; the two push buttons on each corner are about 50 ft apart (10 ft min., 4I.05 P07).",
        "Set the audible walk indication to no more than 5 dBA over ambient sound, with automatic volume adjustment (4K.03).",
    ], 0.11, 0.22, 115)
    notes(s, 18.0, 13.2, "SPECIAL NOTES - RADAR DETECTION (680.05050004 / 680.05060004)", [
        "Furnish one stop-bar radar system with four approach sensors (S1 to S4) and two advance radar sensors (A1, A2) on NY 990, with cabinet interface cards, surge protection and sensor cables.",
        f"Configure the zones per the detector schedule on sheet 06: NY 990 left-turn lanes (D1, D3) 0 to {D.LT_ZONE_FT} ft with a 3 s delay; all other stop-bar zones, including the permissive CR 47 left-turn lanes (D5, D7), 0 to {D.STOPBAR_ZONE_FT} ft; NY 990 advance zones (D9, D10) {D.ADV_ZONE[0]} to {D.ADV_ZONE[1]} ft from the stop bar (45 mph dilemma zone). Set D2 and D4 as queue detectors: off once the initial queue clears, so that only D9 and D10 extend ø2 and ø6.",
        f"The sensors are on the far-side mast arms. Furnish sensors rated to detect vehicles at these distances from the sensor: {reach['NY 990 through lanes']:.0f} ft for S1 and S2, {reach['CR 47']:.0f} ft for S3 and S4, {reach['NY 990 advance zones']:.0f} ft for A1 and A2. If a stop-bar sensor cannot reach, mount it on the near-side arm, as approved by the Engineer.",
        "Sensor cables run without splices from each sensor to the cabinet and are included in the radar items; lengths are in the signal cable schedule on sheet 06.",
        "The Contractor shall demonstrate detection accuracy of 95% per zone over a 24-hour period, including night and rain, before acceptance.",
        "Provide the configuration files and a zone layout record drawing to the Engineer.",
    ], 0.11, 0.22, 115)

    cells = {}
    for f in ("signal", "lighting", "removals", "basemap"):
        cells.update(json.load(open(ROOT / "mstn/json" / f"{f}.json"))["cells"])
    out = {"levels": LEVELS, "cells": cells, "sheets": [
        {"n": s.n, "name": f"{s.n:02d} {sheet_title(TITLES[s.n - 1])}", "elements": s.el, "refs": s.refs} for s in sheets]}
    (ROOT / "mstn/json/sheets.json").write_text(json.dumps(out))
    print({s.n: len(s.el) for s in sheets})


if __name__ == "__main__":
    build()
