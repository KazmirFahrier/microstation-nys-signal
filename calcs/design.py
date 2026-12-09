"""Design model for the fictional NY Route 990 at County Road 47 intersection.

Single source of truth for geometry, device counts, electrical calculations and
quantities. Coordinates are feet, origin at the centre of the intersection,
+x east, +y north. The state route runs east-west, the county road north-south.

Run:  python3 calcs/design.py      (writes calcs/out/*.md and *.csv)
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"

# ---------------------------------------------------------------- site
SR_HALF = 36.0   # state route: 6 ft shoulder + 2 x 12 ft through + 12 ft centre LT lane per side -> 72 ft curb to curb
CR_HALF = 22.0   # county road: 4 ft shoulder + 12 ft through + 12 ft centre LT lane -> 44 ft
CORNER_R = 25.0  # curb return radius
POLE_SETBACK = 6.0  # pole centre behind the curb line
ROW_SR, ROW_CR = 85.0, 70.0  # right-of-way half widths
# Crosswalks (10 ft) start 2 ft beyond the curb-return tangent points; stop bars 4 ft before them.
XW_SR = (CR_HALF + CORNER_R + 2, CR_HALF + CORNER_R + 12)   # |x| band of the crosswalks across NY 990
XW_CR = (SR_HALF + CORNER_R + 2, SR_HALF + CORNER_R + 12)   # |y| band of the crosswalks across CR 47
STOP_SR = XW_SR[1] + 4   # |x| of the NY 990 stop bars
STOP_CR = XW_CR[1] + 4   # |y| of the CR 47 stop bars

# Lane centrelines measured from the road centreline
SR_LANES = {"LT": 0.0, "TH1": 12.0, "TH2": 24.0}    # EB lanes at y = -12, -24; LT at y = 0
CR_LANES = {"LT": 0.0, "TH": 12.0}


@dataclass
class Pole:
    name: str
    x: float
    y: float
    serves: str          # approach whose heads hang on the arm
    arm_ft: int
    arm_item: str
    heads: list = field(default_factory=list)


# Each approach's heads hang on a far-side pole set at the curb-return tangent point, so the pole
# also carries the APS for the adjacent crosswalk.
SR_PY = SR_HALF + POLE_SETBACK            # 42: NY 990 poles, y offset
SR_PX = CR_HALF + CORNER_R                # 47
CR_PX = CR_HALF + POLE_SETBACK            # 28: CR 47 poles, x offset
CR_PY = SR_HALF + CORNER_R                # 61
POLES = [
    Pole("P1 (SE)", +SR_PX, -SR_PY, "EB (NY 990)", 45, "680.621845"),
    Pole("P2 (NW)", -SR_PX, +SR_PY, "WB (NY 990)", 45, "680.621845"),
    Pole("P3 (NE)", +CR_PX, +CR_PY, "NB (CR 47)", 35, "680.621835"),
    Pole("P4 (SW)", -CR_PX, -CR_PY, "SB (CR 47)", 35, "680.621835"),
]
POLE_XY = {p.name.split()[0]: (p.x, p.y) for p in POLES}
ARM_CHECK = {"EB/WB": SR_PY - SR_LANES["LT"], "NB/SB": CR_PX - CR_LANES["LT"]}
FAR_SIDE = {"EB/WB": SR_PX + STOP_SR, "NB/SB": CR_PY + STOP_CR}  # stop bar to heads, MUTCD 40-180 ft

# Pedestals: one per corner for the crossing the corner pole does not serve, 3 ft behind the curb
# on the crosswalk centreline.
PEDESTALS = {
    "PS1 (SE)": (CR_HALF + 3, -(XW_CR[0] + 5)),   # south leg
    "PS2 (NW)": (-(CR_HALF + 3), XW_CR[0] + 5),   # north leg
    "PS3 (NE)": (XW_SR[0] + 5, SR_HALF + 3),      # east leg
    "PS4 (SW)": (-(XW_SR[0] + 5), -(SR_HALF + 3)),  # west leg
}
CABINET_XY = (60.0, 75.0)
SERVICE_XY = (72.0, 75.0)

PULLBOXES = {  # signal pullboxes (680.510601)
    "PB-C": (60.0, 68.0), "PB-1": (51.0, -46.0), "PB-2": (-51.0, 46.0), "PB-3": (32.0, 65.0),
    "PB-4": (-32.0, -65.0), "PB-5": (-32.0, 65.0), "PB-6": (51.0, 46.0), "PB-7": (-51.0, -46.0),
}
LTG_PULLBOXES = {  # lighting pullboxes (670.3006)
    "LB-5": (-200.0, 46.0), "LB-6N": (-420.0, 46.0), "LB-6": (-420.0, -46.0),
    "LB-7": (200.0, -46.0), "LB-8S": (420.0, -46.0), "LB-8": (420.0, 46.0),
}
NODES = {**PULLBOXES, **LTG_PULLBOXES}
# signal trench network: (from, to, number of 3 in. conduits)
SIG_EDGES = [("PB-C", "PB-3", 2), ("PB-3", "PB-5", 2), ("PB-5", "PB-2", 2), ("PB-C", "PB-6", 2),
             ("PB-6", "PB-1", 2), ("PB-2", "PB-7", 2), ("PB-7", "PB-4", 2)]
POLE_PB = {"P1": "PB-1", "P2": "PB-2", "P3": "PB-3", "P4": "PB-4"}
PEDESTAL_PB = {"PS1 (SE)": "PB-1", "PS2 (NW)": "PB-5", "PS3 (NE)": "PB-6", "PS4 (SW)": "PB-7"}


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def edge_len(a, b):
    return dist(NODES[a], NODES[b])


# ---------------------------------------------------------------- signal heads (MUTCD 11th Ed. Part 4)
# Phasing (NEMA dual ring): ø2 EB thru, ø6 WB thru, ø1 WB LT (FYA), ø5 EB LT (FYA),
# ø4 SB thru/LT permissive, ø8 NB thru/LT permissive; peds ø2P ø4P ø6P ø8P with parallel thru.
HEADS = [
    # id, approach, type, sections, phase, position
    ("1",  "EB", "FYA 4-section (R arrow, Y arrow, FY arrow, G arrow)", 4, "ø5 / ø2 FYA", "over EB LT lane"),
    ("2",  "EB", "3-section circular (R, Y, G)", 3, "ø2", "over EB through lane 1"),
    ("3",  "EB", "3-section circular (R, Y, G)", 3, "ø2", "over EB through lane 2"),
    ("4",  "WB", "FYA 4-section (R arrow, Y arrow, FY arrow, G arrow)", 4, "ø1 / ø6 FYA", "over WB LT lane"),
    ("5",  "WB", "3-section circular (R, Y, G)", 3, "ø6", "over WB through lane 1"),
    ("6",  "WB", "3-section circular (R, Y, G)", 3, "ø6", "over WB through lane 2"),
    ("7",  "NB", "3-section circular (R, Y, G)", 3, "ø8", "over NB LT/through lane line"),
    ("8",  "NB", "3-section circular (R, Y, G)", 3, "ø8", "over NB through lane"),
    ("9",  "SB", "3-section circular (R, Y, G)", 3, "ø4", "over SB LT/through lane line"),
    ("10", "SB", "3-section circular (R, Y, G)", 3, "ø4", "over SB through lane"),
]
PED_CROSSINGS = {  # crossing: (length ft, phase)
    "North leg (across CR 47)": (2 * CR_HALF, "ø2P/ø6P"),
    "South leg (across CR 47)": (2 * CR_HALF, "ø2P/ø6P"),
    "East leg (across NY 990)": (2 * SR_HALF, "ø4P/ø8P"),
    "West leg (across NY 990)": (2 * SR_HALF, "ø4P/ø8P"),
}
WALK_SPEED = 3.5  # ft/s, MUTCD 4I.06 pedestrian clearance time
BUFFER_SPEED = 3.0  # ft/s, curb-to-far-side-push-button check

# ---------------------------------------------------------------- lighting
@dataclass
class Luminaire:
    name: str
    x: float
    y: float
    watts: float
    lumens: float
    mount_ft: float
    dist: str
    circuit: str
    node: str        # pullbox the luminaire is fed from


# Lighting circuits: one 2 in. conduit in the signal trenches, then out along NY 990.
# Each circuit is a tree rooted at PB-C (service pedestal / contactor).
LTG_EDGES = {
    "A": [("PB-C", "PB-3"), ("PB-3", "PB-5"), ("PB-5", "PB-2"), ("PB-2", "PB-7"), ("PB-7", "PB-4"),
          ("PB-2", "LB-5"), ("LB-5", "LB-6N"), ("LB-6N", "LB-6")],
    "B": [("PB-C", "PB-3"), ("PB-C", "PB-6"), ("PB-6", "PB-1"), ("PB-1", "LB-7"), ("LB-7", "LB-8S"),
          ("LB-8S", "LB-8")],
}
RISER_FT = 8 + 40 + 12   # pullbox to pole base, up the pole, along the arm
LIGHT_POLE_XY = {"L5": (-200.0, 42.0), "L6": (-420.0, -42.0), "L7": (200.0, -42.0), "L8": (420.0, 42.0)}

LUMINAIRES = [
    # on mast-arm poles (12 ft davit arm toward the intersection, 40 ft mounting)
    Luminaire("L1 on P3 (NE)", *POLE_XY["P3"], 170, 24000, 40, "Type III", "B", "PB-3"),
    Luminaire("L2 on P1 (SE)", *POLE_XY["P1"], 170, 24000, 40, "Type III", "B", "PB-1"),
    Luminaire("L3 on P2 (NW)", *POLE_XY["P2"], 170, 24000, 40, "Type III", "A", "PB-2"),
    Luminaire("L4 on P4 (SW)", *POLE_XY["P4"], 170, 24000, 40, "Type III", "A", "PB-4"),
    # standalone approach poles on NY 990, staggered
    Luminaire("L5 west 200", *LIGHT_POLE_XY["L5"], 75, 9500, 40, "Type II", "A", "LB-5"),
    Luminaire("L6 west 420", *LIGHT_POLE_XY["L6"], 75, 9500, 40, "Type II", "A", "LB-6"),
    Luminaire("L7 east 200", *LIGHT_POLE_XY["L7"], 75, 9500, 40, "Type II", "B", "LB-7"),
    Luminaire("L8 east 420", *LIGHT_POLE_XY["L8"], 75, 9500, 40, "Type II", "B", "LB-8"),
]


def _parents(ckt):
    return {b: a for a, b in LTG_EDGES[ckt]}


def route_ft(l):
    par = _parents(l.circuit)
    n, d = l.node, 0.0
    while n in par:
        d += edge_len(par[n], n)
        n = par[n]
    return d + RISER_FT


PF = 0.90
V_LIGHT = 240.0
# NEC Chapter 9 Table 8, uncoated stranded copper, ohm per 1000 ft at 75 C
R_CU = {"#12": 1.98, "#10": 1.24, "#8": 0.778, "#6": 0.491, "#4": 0.308}
LIGHT_COND = "#8"

# RP-8-22 intersection target used for the preliminary check (Major/Collector, medium pedestrian
# conflict): verify against the RP-8-22 table before final; DIALux evo run confirms.
RP8_TARGET_FC = 2.0
RP8_MAX_AVG_MIN = 4.0
CU = 0.45   # coefficient of utilization, Type III on 12 ft arms at 40 ft over the intersection box (preliminary)
LLF = 0.85  # light loss factor, LED (LLD x LDD)

# ---------------------------------------------------------------- signal cabinet load (VA)
CABINET_LOAD = {
    "Controller (ATC) and malfunction management unit": 75,
    "Vehicle signal LED modules, worst case on together (10 heads x 15 W)": 150,
    "Pedestrian countdown modules (8 x 12 W)": 96,
    "APS push-button control units (8 x 6 W)": 48,
    "Radar detection: 4 stop-bar + 2 advance sensors and interface": 120,
    "Cabinet fan and thermostat": 100,
    "Cabinet heater (thermostatic)": 500,
    "Cabinet light and GFCI receptacle (NEC 220.14(I), 180 VA)": 220,
    "Communications modem (future spare)": 30,
}


def lighting_vd():
    """Voltage drop on a radial tree: each edge carries the current of every luminaire downstream."""
    r = R_CU[LIGHT_COND] / 1000.0
    rows, out = [], {}
    for ckt in sorted(LTG_EDGES):
        lums = [l for l in LUMINAIRES if l.circuit == ckt]
        par = _parents(ckt)

        def path(node):
            p = []
            while node in par:
                p.append((par[node], node))
                node = par[node]
            return p

        load_on = {}
        for l in lums:
            i = l.watts / (V_LIGHT * PF)
            for e in path(l.node):
                load_on[e] = load_on.get(e, 0.0) + i
        res = []
        for l in sorted(lums, key=route_ft):
            i = l.watts / (V_LIGHT * PF)
            v = sum(2 * edge_len(*e) * r * load_on[e] for e in path(l.node)) + 2 * RISER_FT * r * i
            res.append((l, v))
            rows.append([ckt, l.name, l.watts, round(route_ft(l)), round(v, 2), round(100 * v / V_LIGHT, 2)])
        total_va = sum(l.watts / PF for l in lums)
        out[ckt] = (total_va, total_va / V_LIGHT, res)
    return out, rows


def illuminance():
    # intersection box to the outer crosswalk lines
    box_x = 2 * XW_SR[1]
    box_y = 2 * XW_CR[1]
    area = box_x * box_y
    lm = sum(l.lumens for l in LUMINAIRES[:4])
    e_avg = lm * CU * LLF / area
    return box_x, box_y, area, e_avg


def service():
    cab = sum(CABINET_LOAD.values())
    light = sum(l.watts / PF for l in LUMINAIRES)
    total = cab + light
    design = 1.25 * total  # all treated as continuous (NEC 215.2/230.42)
    amps = design / 240.0
    return cab, light, total, design, amps


def ped_timing():
    rows = []
    for name, (length, ph) in PED_CROSSINGS.items():
        clr = math.ceil(length / WALK_SPEED)
        total = math.ceil((length + 6) / BUFFER_SPEED)  # 6 ft from button to curb
        walk = max(7, total - clr)
        rows.append([name, length, ph, walk, clr, walk + clr])
    return rows


# ---------------------------------------------------------------- conduit and quantities
def signal_conduit():
    runs = {}
    for a_, b_, n in SIG_EDGES:
        runs[f"{a_} to {b_}"] = (round(edge_len(a_, b_)), n, "3in")
    for p, pb in POLE_PB.items():
        runs[f"{pb} to {p} base"] = (round(dist(NODES[pb], POLE_XY[p])) + 3, 1, "3in")
    for ps, pb in PEDESTAL_PB.items():
        runs[f"{pb} to {ps}"] = (round(dist(NODES[pb], PEDESTALS[ps])) + 3, 1, "2in")
    runs["Spare communications conduit, PB-C to ROW line"] = (round(ROW_SR - NODES["PB-C"][1]) + 5, 1, "2in")
    runs["Service pedestal to cabinet"] = (round(dist(SERVICE_XY, CABINET_XY)) + 4, 1, "2in")
    return runs


def lighting_conduit():
    runs = {}
    seen = set()
    for ckt, edges in LTG_EDGES.items():
        for a_, b_ in edges:
            if (a_, b_) in seen:
                continue
            seen.add((a_, b_))
            runs[f"{a_} to {b_}"] = (round(edge_len(a_, b_)), 1, "2in")
    for n, xy in LIGHT_POLE_XY.items():
        node = next(l.node for l in LUMINAIRES if l.name.startswith(n))
        runs[f"{node} to {n} base"] = (round(dist(NODES[node], xy)) + 3, 1, "2in")
    return runs


SIGNAL_CONDUIT = signal_conduit()
LIGHT_CONDUIT = lighting_conduit()


def conduit_totals(runs):
    t = {}
    for _, (ft, n, size) in runs.items():
        t[size] = t.get(size, 0) + ft * n
    return t


def _sig_parents():
    return {b_: a_ for a_, b_, _ in SIG_EDGES}


def sig_route(pb):
    par, d = _sig_parents(), 0.0
    while pb in par:
        d += edge_len(par[pb], pb)
        pb = par[pb]
    return d


def cable_lengths():
    """Cabinet to device: trench route + 10 ft slack per pullbox + pole height and arm."""
    up = 22  # pole base to arm
    slack = 20
    arm = {"P1": 45, "P2": 45, "P3": 35, "P4": 35}
    c = {"680.731914 19/C #14": 0.0, "680.730714 7/C #14": 0.0, "680.730514 5/C #14": 0.0,
         "680.71 shielded lead-in": 0.0}
    for p, pb in POLE_PB.items():
        base = sig_route(pb) + dist(NODES[pb], POLE_XY[p]) + slack
        c["680.731914 19/C #14"] += base + up + arm[p]        # heads on the arm + ped head on the pole
        c["680.730514 5/C #14"] += base + 6                    # APS on the pole
        c["680.71 shielded lead-in"] += base + up + arm[p] - 5  # stop-bar radar on the arm
    for p in ("P1", "P2"):                                     # advance radar on the NY 990 pole shafts
        pb = POLE_PB[p]
        c["680.71 shielded lead-in"] += sig_route(pb) + dist(NODES[pb], POLE_XY[p]) + slack + up
    for ps, pb in PEDESTAL_PB.items():
        c["680.730714 7/C #14"] += sig_route(pb) + dist(NODES[pb], PEDESTALS[ps]) + slack + 12
    return {k: int(math.ceil(v / 10.0) * 10) for k, v in c.items()}


def lighting_cable():
    """2 x #8 plus #6 ground along every lighting edge, risers to each luminaire, 10 ft slack per box."""
    run = sum(ft for ft, _, _ in LIGHT_CONDUIT.values() if True)
    run += len(LUMINAIRES) * RISER_FT + 10 * (len(LTG_PULLBOXES) + 6)
    return int(math.ceil(2 * run / 10) * 10), int(math.ceil(run / 10) * 10)


def foundations_cy():
    # mast-arm pole drilled shaft 3.0 ft dia x 12 ft; pedestal 1.5 ft x 4 ft
    shaft = math.pi * 1.5 ** 2 * 12 / 27
    ped = math.pi * 0.75 ** 2 * 4 / 27
    return round(4 * shaft + 4 * ped, 1)


def quantities():
    sc = conduit_totals(SIGNAL_CONDUIT)
    lc = conduit_totals(LIGHT_CONDUIT)
    cab = cable_lengths()
    l8, g6 = lighting_cable()
    q = [
        # item, description, unit, qty, sheet
        ("680.79000001", "Remove traffic signal equipment (span wire, 4 wood poles, heads, loops, cabinet)", "LS", 1, 4),
        ("680.5001", "Pole excavation and concrete foundation", "CY", foundations_cy(), 6),
        ("680.5002", "Concrete base for controller cabinet", "EACH", 1, 6),
        ("680.510601", "Pullbox, 26x18 in. rectangular or 24 in. circular, reinforced concrete", "EACH", len(PULLBOXES), 5),
        ("680.520708", "Traffic signal conduit, rigid plastic, class 1 or 2, 3 in.", "LF", sc.get("3in", 0), 5),
        ("680.520706", "Traffic signal conduit, rigid plastic, class 1 or 2, 2 in.", "LF", sc.get("2in", 0), 5),
        ("680.621845", "Traffic signal pole, mast arm, 18 ft mounting height, 45 ft arm", "EACH", 2, 5),
        ("680.621835", "Traffic signal pole, mast arm, 18 ft mounting height, 35 ft arm", "EACH", 2, 5),
        ("680.671002", "Pedestrian signal pole, post top mount, 10 ft, aluminum", "EACH", 4, 5),
        ("680.810601", "Traffic signal section, polycarbonate, type I, 12 in.", "EACH", sum(h[3] for h in HEADS), 6),
        ("680.810101", "Traffic signal module, 12 in., red ball, LED", "EACH", 8, 6),
        ("680.810103", "Traffic signal module, 12 in., yellow ball, LED", "EACH", 8, 6),
        ("680.810105", "Traffic signal module, 12 in., green ball, LED", "EACH", 8, 6),
        ("680.810102", "Traffic signal module, 12 in., red arrow, LED", "EACH", 2, 6),
        ("680.810104", "Traffic signal module, 12 in., yellow arrow, LED (steady and flashing)", "EACH", 4, 6),
        ("680.810106", "Traffic signal module, 12 in., green arrow, LED", "EACH", 2, 6),
        ("680.8199", "Backplates for traffic signal heads (retroreflective border)", "EACH", len(HEADS), 6),
        ("680.813109", "Pedestrian signal section, polycarbonate, for 16x18 in. module", "EACH", 8, 6),
        ("680.815002", "Pedestrian signal module, 16x18 in., hand/man with countdown, LED", "EACH", 8, 6),
        ("680.8141", "Pedestrian signal bracket mount assembly", "EACH", 4, 6),
        ("680.8142", "Pedestrian signal post top mount assembly", "EACH", 4, 6),
        ("680.8151", "Accessible pedestrian signal (APS), without post", "EACH", 8, 5),
        ("680.05050004", "Radar detection system, stop bar (one system, four approach sensors)", "EACH", 1, 5),
        ("680.05060004", "Advance radar sensor assembly", "EACH", 2, 5),
        ("680.80149305", "NEMA TS 2 actuated traffic signal controller and cabinet", "EACH", 1, 5),
        ("680.94000008", "Traffic signal service entrance", "EACH", 1, 5),
        ("680.731914", "Signal cable, 19 conductor, 14 AWG", "LF", cab["680.731914 19/C #14"], 6),
        ("680.730714", "Signal cable, 7 conductor, 14 AWG", "LF", cab["680.730714 7/C #14"], 6),
        ("680.730514", "Signal cable, 5 conductor, 14 AWG", "LF", cab["680.730514 5/C #14"], 6),
        ("680.71", "Shielded lead-in cable", "LF", cab["680.71 shielded lead-in"], 6),
        ("670.1540", "Aluminum light standard for single davit arm, 40 ft mounting height", "EACH", 4, 7),
        ("670.1712", "Aluminum davit arm, 12 ft (on mast-arm poles)", "EACH", 4, 7),
        ("670.0108", "Foundation for light standards, 8 ft long", "EACH", 4, 7),
        ("670.19", "Breakaway transformer base (aluminum)", "EACH", 4, 7),
        ("670.01111302", "LED highway luminaire, 136-180 W, Type III distribution, metallic titanium", "EACH", 4, 7),
        ("670.01100202", "LED highway luminaire, 10-135 W, Type II distribution, gray", "EACH", 4, 7),
        ("670.2602", "Rigid plastic conduit, 2 in. (lighting)", "LF", lc.get("2in", 0), 7),
        ("670.3006", "Pullboxes 5 to 7.5 cu ft inside volume (lighting)", "EACH", len(LTG_PULLBOXES), 7),
        ("670.7005", "Single conductor cable, no. 8", "LF", l8, 8),
        ("670.7501", "Ground wire, no. 6 AWG", "LF", g6, 8),
        ("670.60", "Photoelectric controls", "EACH", 1, 8),
    ]
    return q


def main():
    OUT.mkdir(exist_ok=True)
    vd, vd_rows = lighting_vd()
    bx, by, area, e_avg = illuminance()
    cab, light, total, design, amps = service()
    ped = ped_timing()
    q = quantities()

    with open(OUT / "quantities.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "description", "unit", "quantity", "sheet"])
        w.writerows(q)
    with open(OUT / "voltage_drop.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["circuit", "luminaire", "watts", "route_ft", "vd_volts", "vd_percent"])
        w.writerows(vd_rows)

    worst = max(r[5] for r in vd_rows)
    feeder_vd = 2 * 12 * R_CU["#6"] / 1000 * amps / 240 * 100  # service pedestal to panel
    L = []
    L.append("# Design calculations (preliminary)\n")
    L.append("Self-directed portfolio project. Fictional site: NY Route 990 at County Road 47. "
             "Preliminary values for laying out the sheets; the DIALux evo run and the drawn conduit "
             "routes replace them before the set is issued.\n")
    L.append("## 1. Mast arm lengths\n")
    L.append(f"- Poles at the curb-return tangent points ({CORNER_R:.0f} ft returns), {POLE_SETBACK:.0f} ft behind the curb: "
             + ", ".join(f"{k} ({x:+.0f}, {y:+.0f})" for k, (x, y) in POLE_XY.items()) + ".")
    L.append(f"- Stop bar to far-side heads: NY 990 {FAR_SIDE['EB/WB']:.0f} ft, CR 47 {FAR_SIDE['NB/SB']:.0f} ft "
             "(MUTCD 11th Ed.: 40 to 180 ft).")
    L.append(f"- NY 990 arms reach the left-turn head over the LT lane centre: {ARM_CHECK['EB/WB']:.0f} ft needed, 45 ft arm (680.621845).")
    L.append(f"- CR 47 arms: {ARM_CHECK['NB/SB']:.0f} ft needed, 35 ft arm (680.621835) leaves room for the radar sensor.\n")
    L.append("## 2. Signal heads (MUTCD 11th Edition Part 4, NYS Supplement)\n")
    L.append("| Head | Approach | Type | Sections | Phase | Position |")
    L.append("|---|---|---|---|---|---|")
    for h in HEADS:
        L.append(f"| {h[0]} | {h[1]} | {h[2]} | {h[3]} | {h[4]} | {h[5]} |")
    L.append("\nAt least two through signal faces per approach, one over each through lane on NY 990; a separate "
             "four-section FYA face over each NY 990 left-turn lane for protected-permissive operation. CR 47 "
             "left turns are permissive only, served by the circular faces. All faces 12 in. LED with "
             "retroreflective-bordered backplates (45 mph approaches).\n")
    L.append("## 3. Pedestrian signals and APS\n")
    L.append("| Crossing | Length ft | Phase | Walk s | Clearance s (3.5 ft/s) | Total s |")
    L.append("|---|---|---|---|---|---|")
    for r in ped:
        L.append("| " + " | ".join(str(x) for x in r) + " |")
    L.append("\nTwo countdown pedestrian heads per crossing (8). One APS push button per crossing end (8), two per "
             "corner at least 10 ft apart, each within 5 ft of the crosswalk and 10 ft of the curb, on a level "
             "landing: one on the mast-arm pole beside its crosswalk, one on a 10 ft pedestal for the other crossing.\n")
    L.append("## 4. Intersection illuminance (lumen method check)\n")
    L.append(f"- Intersection box incl. crosswalks: {bx:.0f} ft x {by:.0f} ft = {area:,.0f} sq ft.")
    L.append(f"- Four 170 W Type III luminaires, 24,000 lm each, CU {CU}, LLF {LLF}.")
    L.append(f"- E_avg = {sum(l.lumens for l in LUMINAIRES[:4]):,.0f} x {CU} x {LLF} / {area:,.0f} = **{e_avg:.1f} fc** "
             f"against a {RP8_TARGET_FC} fc target (RP-8-22, Major/Collector, medium pedestrian conflict; "
             f"Eavg/Emin <= {RP8_MAX_AVG_MIN}). Uniformity needs the point-by-point DIALux run.\n")
    L.append("## 5. Service load\n")
    L.append("| Load | VA |")
    L.append("|---|---|")
    for k, v in CABINET_LOAD.items():
        L.append(f"| {k} | {v} |")
    L.append(f"| **Signal cabinet subtotal** | **{cab:,.0f}** |")
    L.append(f"| Lighting: " + " + ".join(f"{n} x {w:.0f} W" for w, n in sorted(__import__('collections').Counter(l.watts for l in LUMINAIRES).items(), reverse=True)) + f" at PF {PF} | {light:,.0f} |")
    L.append(f"| **Connected load** | **{total:,.0f}** |")
    L.append(f"| Design load x 1.25 (continuous) | {design:,.0f} |")
    L.append(f"\nDesign current at 240 V: **{amps:.1f} A**. Service: 120/240 V, 1-phase, 3-wire, 60 A main "
             "(NEC 230.79(D) minimum), #6 Cu THWN-2 service conductors, meter pedestal at the NE corner. "
             "Branch circuits: signal cabinet 120 V, 30 A, 1-pole (NYSDOT cabinet standard), #8 Cu; "
             f"lighting circuits A and B 240 V, 20 A, 2-pole, {LIGHT_COND} Cu with #6 bare ground, "
             "through a photocell-controlled 30 A contactor. Service grounding: two 5/8 in. x 8 ft rods "
             "6 ft apart (NEC 250.53(A)(2)); one rod at each pole foundation bonded to the #6 ground.\n")
    L.append("## 6. Voltage drop, lighting circuits (240 V, 2-wire, distributed loads)\n")
    L.append("| Circuit | Luminaire | W | Route ft | VD V | VD % |")
    L.append("|---|---|---|---|---|---|")
    for r in vd_rows:
        L.append("| " + " | ".join(str(x) for x in r) + " |")
    L.append(f"\nWorst branch drop **{worst:.2f}%** (limit 3%); service-to-panel feeder {feeder_vd:.2f}%; "
             f"overall {worst + feeder_vd:.2f}% (limit 5%). #8 is kept for pulling strength and NYSDOT practice, "
             "not for voltage drop.\n")
    L.append("## 7. Quantities\n")
    L.append("See `quantities.csv`; priced in `estimate.md`.\n")
    (OUT / "calculations.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
