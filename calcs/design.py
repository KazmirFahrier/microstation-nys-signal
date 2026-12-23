"""Design model for the fictional NY Route 990 at County Road 47 intersection.

Single source of truth for geometry, device counts, electrical calculations and
quantities. Coordinates are feet, origin at the center of the intersection,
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
SR_HALF = 36.0   # state route: 6 ft shoulder + 2 x 12 ft through + 12 ft center LT lane per side -> 72 ft curb to curb
CR_HALF = 22.0   # county road: 4 ft shoulder + 12 ft through + 12 ft center LT lane -> 44 ft
CORNER_R = 25.0  # curb return radius
POLE_SETBACK = 6.0  # pole center behind the curb line
ROW_SR, ROW_CR = 85.0, 70.0  # right-of-way half widths
# Crosswalks (10 ft) start 2 ft beyond the curb-return tangent points; stop bars 4 ft before them.
XW_SR = (CR_HALF + CORNER_R + 2, CR_HALF + CORNER_R + 12)   # |x| band of the crosswalks across NY 990
XW_CR = (SR_HALF + CORNER_R + 2, SR_HALF + CORNER_R + 12)   # |y| band of the crosswalks across CR 47
STOP_SR = XW_SR[1] + 4   # |x| of the NY 990 stop bars
STOP_CR = XW_CR[1] + 4   # |y| of the CR 47 stop bars

# Lane centerlines measured from the road centerline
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

# Pedestals: one at each end of each crosswalk (8), each with a post-top countdown head facing across its
# crosswalk and the APS push button for that crossing. MUTCD 11th Ed. 4I.05 P04: on the side of the curb ramp
# away from the intersection, within 5 ft of the outer crosswalk line and no farther out than the stop line
# (the stop bars are 4 ft beyond the crosswalks), 1.5 to 6 ft from the curb face, outside the ramp flares,
# leaving a 4 ft clear route. The two APS on each corner end up 51.6 ft apart (percussive walk tone).
PED_SETBACK = 3.0   # pedestal center behind the curb face
PED_BEYOND = 2.5    # pedestal center beyond the outer crosswalk line
_XE, _YE = XW_SR[1] + PED_BEYOND, SR_HALF + PED_SETBACK      # crosswalks across NY 990
_XN, _YN = CR_HALF + PED_SETBACK, XW_CR[1] + PED_BEYOND      # crosswalks across CR 47
PEDESTALS = {
    "PS1 (SE)": (+_XE, -_YE), "PS2 (SE)": (+_XN, -_YN),
    "PS3 (NE)": (+_XE, +_YE), "PS4 (NE)": (+_XN, +_YN),
    "PS5 (NW)": (-_XN, +_YN), "PS6 (NW)": (-_XE, +_YE),
    "PS7 (SW)": (-_XE, -_YE), "PS8 (SW)": (-_XN, -_YN),
}
PEDESTAL_CROSSING = {  # crossing whose push button and departure end the pedestal serves
    "PS1 (SE)": "East leg (across NY 990)", "PS3 (NE)": "East leg (across NY 990)",
    "PS6 (NW)": "West leg (across NY 990)", "PS7 (SW)": "West leg (across NY 990)",
    "PS4 (NE)": "North leg (across CR 47)", "PS5 (NW)": "North leg (across CR 47)",
    "PS2 (SE)": "South leg (across CR 47)", "PS8 (SW)": "South leg (across CR 47)",
}
CABINET_XY = (60.0, 75.0)
SERVICE_XY = (72.0, 75.0)
UTIL_POLE_XY = (120.0, 75.0)   # existing utility pole; the utility brings the service lateral to the meter pedestal
# Spare communications conduit: from the cabinet to the nearest point of the ROW line, which is the corner clip
# from (ROW_CR + 10, ROW_SR) to (ROW_CR, ROW_SR + 10). Capped there for a future interconnect.
_c = (ROW_CR + 10 + ROW_SR - CABINET_XY[0] - CABINET_XY[1]) / 2.0
SPARE_END = (CABINET_XY[0] + _c, CABINET_XY[1] + _c)

# Pullboxes sit behind the 8 ft sidewalk. The road crossings run box to box clear of the crosswalks and
# curb ramps: under NY 990 at x = +/-39 (between the curb returns) and under CR 47 at y = +/-57. The four
# crossings close the traffic signal ground wire into a loop around the intersection (Std. Spec. 680-3.12).
# The south one (PB-4 to PB-8) carries only the ground wire and is spare otherwise.
SIDEWALK_W = 8.0
PULLBOXES = {  # signal pullboxes (680.510601)
    "PB-C": (60.0, 68.0), "PB-1": (39.0, -50.5), "PB-2": (-39.0, 50.5), "PB-3": (33.0, 57.0),
    "PB-4": (-33.0, -57.0), "PB-5": (-33.0, 57.0), "PB-6": (39.0, 50.5), "PB-7": (-39.0, -50.5),
    "PB-8": (33.0, -57.0),
}
LTG_PULLBOXES = {  # lighting pullboxes (670.3006)
    "LB-5": (-200.0, 50.0), "LB-6N": (-428.0, 50.0), "LB-6": (-428.0, -50.0),
    "LB-7": (200.0, -50.0), "LB-8S": (428.0, -50.0), "LB-8": (428.0, 50.0),
}
NODES = {**PULLBOXES, **LTG_PULLBOXES, "SVC": SERVICE_XY}   # SVC: service pedestal (breakers, contactor, photocell)
# signal trench network: (from, to, number of 3 in. conduits)
SIG_EDGES = [("PB-C", "PB-3", 2), ("PB-3", "PB-5", 2), ("PB-5", "PB-2", 2), ("PB-C", "PB-6", 2),
             ("PB-6", "PB-1", 2), ("PB-2", "PB-7", 2), ("PB-7", "PB-4", 2), ("PB-1", "PB-8", 1),
             ("PB-4", "PB-8", 1)]
GROUND_LOOP_EDGE = ("PB-4", "PB-8")   # closes the ground loop; no cable is routed through it
POLE_PB = {"P1": "PB-1", "P2": "PB-2", "P3": "PB-3", "P4": "PB-4"}
PEDESTAL_PB = {"PS1 (SE)": "PB-1", "PS2 (SE)": "PB-8", "PS3 (NE)": "PB-6", "PS4 (NE)": "PB-3",
               "PS5 (NW)": "PB-5", "PS6 (NW)": "PB-2", "PS7 (SW)": "PB-7", "PS8 (SW)": "PB-4"}


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def edge_len(a, b):
    return dist(NODES[a], NODES[b])


# ---------------------------------------------------------------- signal heads (MUTCD 11th Ed. Part 4)
# Phasing (NEMA dual ring, lead-lead): ø2 EB thru, ø6 WB thru, ø1 WB LT, ø5 EB LT (protected/permissive;
# each FYA is driven by the opposing through phase, so it never ends while the opposing through stays green),
# ø4 SB thru/LT permissive, ø8 NB thru/LT permissive. Each crossing has one pedestrian phase, in the ring of
# the protected left that turns across it so the two never run together (MUTCD 4F.02 P05): north crossing
# ø6P (the EB left ø5 turns across it), south ø2P (WB left ø1), east ø8P, west ø4P.
HEADS = [
    # id, approach, type, sections, phase, position
    ("1",  "EB", "FYA 4-section (R arrow, Y arrow, FY arrow, G arrow)", 4, "ø5 / ø6 FYA", "over EB LT lane"),
    ("2",  "EB", "3-section circular (R, Y, G)", 3, "ø2", "over EB through lane 1"),
    ("3",  "EB", "3-section circular (R, Y, G)", 3, "ø2", "over EB through lane 2"),
    ("4",  "WB", "FYA 4-section (R arrow, Y arrow, FY arrow, G arrow)", 4, "ø1 / ø2 FYA", "over WB LT lane"),
    ("5",  "WB", "3-section circular (R, Y, G)", 3, "ø6", "over WB through lane 1"),
    ("6",  "WB", "3-section circular (R, Y, G)", 3, "ø6", "over WB through lane 2"),
    ("7",  "NB", "3-section circular (R, Y, G)", 3, "ø8", "over NB through lane, 4 ft left of center"),
    ("8",  "NB", "3-section circular (R, Y, G)", 3, "ø8", "over NB through lane, 8 ft right of head 7"),
    ("9",  "SB", "3-section circular (R, Y, G)", 3, "ø4", "over SB through lane, 4 ft left of center"),
    ("10", "SB", "3-section circular (R, Y, G)", 3, "ø4", "over SB through lane, 8 ft right of head 9"),
]
# CR 47 through faces: both over the through lane (6 to 18 ft), 8 ft apart center to center (MUTCD 4D.07 P03),
# none over the permissive left-turn lane (4D.07 P12).
CR_HEAD_X = (8.0, 16.0)
PED_CROSSINGS = {  # crossing: (length ft, pedestrian phase, concurrent vehicle phase)
    "North leg (across CR 47)": (2 * CR_HALF, "ø6P", "ø6"),
    "South leg (across CR 47)": (2 * CR_HALF, "ø2P", "ø2"),
    "East leg (across NY 990)": (2 * SR_HALF, "ø8P", "ø8"),
    "West leg (across NY 990)": (2 * SR_HALF, "ø4P", "ø4"),
}
WALK_SPEED = 3.5  # ft/s, MUTCD 4I.06 pedestrian clearance time
CHECK_SPEED = 3.0  # ft/s, push button to the far side of the traveled way (walk + clearance check)

# ---------------------------------------------------------------- vehicle timing (initial values)
PERCEPTION_S, DECEL, VEH_LEN = 1.0, 10.0, 20.0   # s, ft/s2, ft
W_SR = STOP_SR + 18.0     # NY 990 stop bar to the far edge of the last conflicting CR 47 lane
W_CR = STOP_CR + 30.0     # CR 47 stop bar to the far edge of the last conflicting NY 990 lane
LT_YELLOW, LT_RED = 3.5, 2.0   # protected left turns: initial values, confirmed in the timing study


def yellow(mph):
    """ITE kinematic yellow change interval, level grade, to the nearest 0.1 s."""
    return round(PERCEPTION_S + 1.467 * mph / (2 * DECEL), 1)


def red_clear(w_ft, mph):
    """Red clearance (W + L) / v, to the nearest 0.1 s."""
    return round((w_ft + VEH_LEN) / (1.467 * mph), 1)


def vehicle_timing():
    """(phase, movement, min green, passage, max green, yellow, red clearance, recall), initial values."""
    y_sr, r_sr = yellow(45), red_clear(W_SR, 45)
    y_cr, r_cr = yellow(35), red_clear(W_CR, 35)
    return [
        ("ø1", "WB LT, FYA (permissive with ø2)", 5, 2.0, 15, LT_YELLOW, LT_RED, "NONE"),
        ("ø2", "EB THROUGH AND RIGHT", 15, 2.0, 45, y_sr, r_sr, "MIN"),
        ("ø4", "SB, LT PERMISSIVE", 8, 2.5, 30, y_cr, r_cr, "NONE"),
        ("ø5", "EB LT, FYA (permissive with ø6)", 5, 2.0, 15, LT_YELLOW, LT_RED, "NONE"),
        ("ø6", "WB THROUGH AND RIGHT", 15, 2.0, 45, y_sr, r_sr, "MIN"),
        ("ø8", "NB, LT PERMISSIVE", 8, 2.5, 30, y_cr, r_cr, "NONE"),
    ]


# ---------------------------------------------------------------- radar detection
# Stop-bar zones by lane group: NY 990 left-turn lanes (D1, D3) 60 ft with a 3 s delay; all other lanes, including
# the permissive CR 47 left-turn lanes (D5, D7), 80 ft. NY 990 advance zones over the 45 mph dilemma
# zone, 2.5 to 5.5 s of travel from the stop bar (66 ft/s: 165 to 365 ft). D2 and D4 are queue detectors: they
# extend ø2 and ø6 only until the initial queue clears; then the advance zones alone extend the green.
LT_ZONE_FT, STOPBAR_ZONE_FT = 60, 80
ADV_ZONE = (165, 365)
STOPBAR_SENSOR_ARM_FT = {"P1": 36, "P2": 36, "P3": 30, "P4": 30}   # P1/P2: between heads 1 and 2   # sensor position out along each arm
ADV_SENSOR_ARM_FT = 24     # advance sensors between heads 2 and 3 (P1) and 5 and 6 (P2), clear of the heads
# CR 47 arms carry no head over the LT lane: the farthest device is the stop-bar sensor
ARM_CHECK["NB/SB"] = max(CR_PX - min(CR_HEAD_X), STOPBAR_SENSOR_ARM_FT["P3"])
DETECTORS = [
    # zone, approach and lanes, ft from the stop bar, calls, extends, delay s, sensor
    ("D1", "EB left-turn lane", f"0-{LT_ZONE_FT}", "ø5", "ø5", 3, "S1 (P1 arm)"),
    ("D2", "EB through lanes", f"0-{STOPBAR_ZONE_FT}", "ø2", "ø2 (initial queue)", 0, "S1 (P1 arm)"),
    ("D3", "WB left-turn lane", f"0-{LT_ZONE_FT}", "ø1", "ø1", 3, "S2 (P2 arm)"),
    ("D4", "WB through lanes", f"0-{STOPBAR_ZONE_FT}", "ø6", "ø6 (initial queue)", 0, "S2 (P2 arm)"),
    ("D5", "NB left-turn lane", f"0-{STOPBAR_ZONE_FT}", "ø8", "ø8", 0, "S3 (P3 arm)"),
    ("D6", "NB through lane", f"0-{STOPBAR_ZONE_FT}", "ø8", "ø8", 0, "S3 (P3 arm)"),
    ("D7", "SB left-turn lane", f"0-{STOPBAR_ZONE_FT}", "ø4", "ø4", 0, "S4 (P4 arm)"),
    ("D8", "SB through lane", f"0-{STOPBAR_ZONE_FT}", "ø4", "ø4", 0, "S4 (P4 arm)"),
    ("D9", "EB through lanes, advance", f"{ADV_ZONE[0]}-{ADV_ZONE[1]}", "-", "ø2 (dilemma zone)", 0, "A1 (P1 arm)"),
    ("D10", "WB through lanes, advance", f"{ADV_ZONE[0]}-{ADV_ZONE[1]}", "-", "ø6 (dilemma zone)", 0, "A2 (P2 arm)"),
]


def detector_reach():
    """Distance from the far-side sensors to the far edge of the zones they cover, ft."""
    return {"NY 990 left-turn lanes": FAR_SIDE["EB/WB"] + LT_ZONE_FT,
            "NY 990 through lanes": FAR_SIDE["EB/WB"] + STOPBAR_ZONE_FT,
            "CR 47": FAR_SIDE["NB/SB"] + STOPBAR_ZONE_FT,
            "NY 990 advance zones": FAR_SIDE["EB/WB"] + ADV_ZONE[1]}


def headway(zone_ft, mph=45):
    """Longest gap between vehicles that still holds the green (ø2, ø6): zone plus vehicle length at speed,
    plus the passage time."""
    passage = next(r[3] for r in vehicle_timing() if r[0] == "ø2")
    return (zone_ft + VEH_LEN) / (1.467 * mph) + passage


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


# Lighting circuits: each is a tree rooted at the service pedestal (SVC), which holds the 2-pole 20 A
# circuit breakers, the lighting contactor and the photocell. From the pedestal one shared 2 in. conduit
# runs to PB-C; from there each circuit has its own 2 in. conduit in the signal trenches, then out along
# NY 990, with a 2 in. conduit from the pullbox into every light standard base.
LTG_EDGES = {
    "A": [("SVC", "PB-C"), ("PB-C", "PB-3"), ("PB-3", "PB-5"), ("PB-5", "PB-2"), ("PB-2", "PB-7"),
          ("PB-2", "LB-5"), ("LB-5", "LB-6N"), ("LB-6N", "LB-6")],
    "B": [("SVC", "PB-C"), ("PB-C", "PB-6"), ("PB-6", "PB-1"), ("PB-1", "LB-7"), ("LB-7", "LB-8S"),
          ("LB-8S", "LB-8")],
}
ARM_FT = 12.0          # davit arm (670.1712)
LTG_SETBACK = 6.0      # light standard center behind the curb


def _corner_light(sx, sy):
    """Intersection light standard on the middle of a curb return, LTG_SETBACK behind the curb."""
    cx, cy = sx * (CR_HALF + CORNER_R), sy * (SR_HALF + CORNER_R)
    k = (CORNER_R - LTG_SETBACK) / math.sqrt(2)
    return (round(cx - sx * k, 1), round(cy - sy * k, 1))


# All eight luminaires are on 40 ft aluminum light standards (670.1540) with 12 ft davit arms (670.1712):
# L1 to L4 on the corner returns, arm radial to the return (45 deg, toward the intersection); L5 to L8
# staggered along NY 990, arm square to the road. The arm direction was set by the point-by-point check
# (calcs/photometry.py): aimed at the intersection center instead, the corner lights throw less onto the
# CR 47 crosswalks and Eavg/Emin rises from 2.48 to 2.66 (limit 3.0; 2.88 with the first, brighter luminaires).
LIGHT_POLE_XY = {"L1": _corner_light(1, 1), "L2": _corner_light(1, -1), "L3": _corner_light(-1, 1),
                 "L4": _corner_light(-1, -1),
                 "L5": (-200.0, 42.0), "L6": (-420.0, -42.0), "L7": (200.0, -42.0), "L8": (420.0, 42.0)}

LUMINAIRES = [
    # intersection light standards on the corner returns (12 ft davit arm radial to the return, 40 ft mounting)
    Luminaire("L1 NE corner", *LIGHT_POLE_XY["L1"], 100, 14790, 40, "Type III", "B", "PB-6"),
    Luminaire("L2 SE corner", *LIGHT_POLE_XY["L2"], 100, 14790, 40, "Type III", "B", "PB-1"),
    Luminaire("L3 NW corner", *LIGHT_POLE_XY["L3"], 100, 14790, 40, "Type III", "A", "PB-2"),
    Luminaire("L4 SW corner", *LIGHT_POLE_XY["L4"], 100, 14790, 40, "Type III", "A", "PB-7"),
    # standalone approach poles on NY 990, staggered
    Luminaire("L5 west 200", *LIGHT_POLE_XY["L5"], 59, 9710, 40, "Type II", "A", "LB-5"),
    Luminaire("L6 west 420", *LIGHT_POLE_XY["L6"], 59, 9710, 40, "Type II", "A", "LB-6"),
    Luminaire("L7 east 200", *LIGHT_POLE_XY["L7"], 59, 9710, 40, "Type II", "B", "LB-7"),
    Luminaire("L8 east 420", *LIGHT_POLE_XY["L8"], 59, 9710, 40, "Type II", "B", "LB-8"),
]
# Photometry basis (watts and lumens above are from these files, data/photometry/; or approved equal):
LUM_CATALOG = {"Type III": "Leotek GCM2-60J-MV-40K-3R-XX-155", "Type II": "Leotek GCM1-60J-MV-40K-2R-XX-095"}
LUM_ITEM = {"Type III": "670.01101302", "Type II": "670.01100302"}   # both 10-135 W, metallic titanium


def arm_end(l):
    """Luminaire position at the end of its davit arm: corner lights radial to the curb return (45 deg toward
    the intersection), approach lights square to NY 990 over the road."""
    if abs(l.x) < 100:
        k = ARM_FT / math.sqrt(2)
        return (l.x - math.copysign(k, l.x), l.y - math.copysign(k, l.y))
    return (l.x, l.y - math.copysign(ARM_FT, l.y))


def _parents(ckt):
    return {b: a for a, b in LTG_EDGES[ckt]}


def tail_ft(l):
    """Pullbox to the light standard base (+3 ft into the base), up the pole and out the davit arm."""
    return dist(NODES[l.node], (l.x, l.y)) + 3 + l.mount_ft + ARM_FT


def route_ft(l):
    par = _parents(l.circuit)
    n, d = l.node, 0.0
    while n in par:
        d += edge_len(par[n], n)
        n = par[n]
    return d + tail_ft(l)


PF = 0.90
V_LIGHT = 240.0
# NEC Chapter 9 Table 8, uncoated stranded copper, ohm per 1000 ft at 75 C
R_CU = {"#12": 1.98, "#10": 1.24, "#8": 0.778, "#6": 0.491, "#4": 0.308}
LIGHT_COND = "#8"

# RP-8-22 intersection criteria (Major/Collector, medium pedestrian conflict): 22 lux (2.0 fc) average,
# Eavg/Emin 3.0 or less. Checked point by point with the manufacturer's IES files in calcs/photometry.py.
RP8_TARGET_LUX = 22          # IES RP-8-22 intersection, Major/Collector, medium pedestrian conflict
RP8_TARGET_FC = RP8_TARGET_LUX / 10.764
RP8_MAX_AVG_MIN = 3.0
LLF = 0.85  # light loss factor, LED (LLD x LDD)

# ---------------------------------------------------------------- signal cabinet load (VA)
CABINET_LOAD = {
    "Controller (NEMA TS 2) and malfunction management unit": 75,
    "Vehicle signal LED modules, worst case on together (10 heads x 15 W)": 150,
    "Pedestrian countdown modules (8 x 12 W)": 96,
    "APS push-button control units (8 x 6 W)": 48,
    "Radar detection: 4 stop-bar + 2 advance sensors and interface": 120,
    "Cabinet fan and thermostat": 100,
    "Cabinet heater (thermostatic)": 500,
    "Cabinet light (40 VA) and GFCI receptacle (180 VA, NEC 220.14(I))": 220,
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
            v = sum(2 * edge_len(*e) * r * load_on[e] for e in path(l.node)) + 2 * tail_ft(l) * r * i
            res.append((l, v))
            rows.append([ckt, l.name, l.watts, round(route_ft(l)), round(v, 2), round(100 * v / V_LIGHT, 2)])
        total_va = sum(l.watts / PF for l in lums)
        out[ckt] = (total_va, total_va / V_LIGHT, res)
    return out, rows


def cabinet_vd(leg_a):
    """Percent voltage drop at the signal cabinet, on its 120 V base: (service conductors, cabinet branch).
    The cabinet is a 120 V load on leg A, so its current returns on the neutral: 2 x length x R x I. Leg A
    current is used on both service conductors, which is slightly conservative."""
    svc = 2 * SERVICE_COND_FT * R_CU["#6"] / 1000 * leg_a / 120 * 100
    ft = SIGNAL_CONDUIT["Service pedestal to cabinet"][0]
    amps = 1.25 * sum(CABINET_LOAD.values()) / 120.0
    return svc, 2 * ft * R_CU["#8"] / 1000 * amps / 120 * 100


def _min_where(pt):
    x, y = pt
    if XW_SR[0] - 1 <= abs(x) <= XW_SR[1]:
        return (f"in the NY 990 {'east' if x > 0 else 'west'} crosswalk at the {'north' if y > 0 else 'south'} curb "
                f"({x:+.1f}, {y:+.1f} ft)")
    if XW_CR[0] - 1 <= abs(y) <= XW_CR[1]:
        return f"in the CR 47 {'north' if y > 0 else 'south'} crosswalk ({x:+.1f}, {y:+.1f} ft)"
    return f"at ({x:+.1f}, {y:+.1f} ft)"


def dark_crosswalks(pt):
    """Where a layout is darkest, for the report: the crosswalks across NY 990 (east and west legs) or across
    CR 47 (north and south legs)."""
    x, y = pt
    if XW_SR[0] - 1 <= abs(x) <= XW_SR[1]:
        return "the outer corners of the NY 990 crosswalks (east and west legs)"
    if XW_CR[0] - 1 <= abs(y) <= XW_CR[1]:
        return "the outer corners of the CR 47 crosswalks (north and south legs)"
    return f"the pavement around ({x:+.1f}, {y:+.1f} ft)"


def illuminance():
    """Point-by-point result on the intersection pavement (calcs/photometry.py)."""
    import photometry
    return photometry.compute()


# Service pedestal branch circuits (one-line diagram, sheet 8)
SERVICE_COND_FT = 12         # service conductors, meter to breakers
MAIN_A = 60                  # NEC 230.79(D) minimum for a 120/240 V service
CABINET_BRANCH = "1P 30 A, 120 V, 2#8 + #8 G"   # NYSDOT cabinet main breaker is 30 A; #8 ground sized up with the #8 conductors (NEC 250.122(B))
LIGHT_BRANCH = "2P 20 A, 240 V"
CONTACTOR = "4P 30 A lighting contactor, 120 V coil"
CONTROL_BRANCH = "1P 15 A, 120 V (photocell and contactor coil)"


def service():
    """Connected and design load; the 120 V cabinet is on leg A, the 240 V lighting on both legs."""
    cab = sum(CABINET_LOAD.values())
    light = sum(l.watts / PF for l in LUMINAIRES)
    total = cab + light
    design = 1.25 * total  # all treated as continuous (NEC 215.2/230.42)
    leg_a = 1.25 * cab / 120.0 + 1.25 * light / 240.0
    leg_b = 1.25 * light / 240.0
    return cab, light, total, design, leg_a, leg_b


def ped_timing():
    """(crossing, length, ped phase, walk, FDW, buffer, walk + FDW, check).
    FDW = crossing length / 3.5 ft/s and ends at the start of the concurrent vehicle yellow, so the buffer
    (steady DON'T WALK before conflicting traffic is released) is that phase's yellow plus red clearance, at
    least 2 s (MUTCD 11th Ed. 4I.06 P04). Walk + FDW covers the push button (6 ft from the curb) to the far
    curb at 3.0 ft/s."""
    vt = {r[0]: r for r in vehicle_timing()}
    rows = []
    for name, (length, ph, veh) in PED_CROSSINGS.items():
        fdw = math.ceil(length / WALK_SPEED)
        check = math.ceil((length + 6) / CHECK_SPEED)
        walk = max(7, check - fdw)
        buf = round(max(2.0, vt[veh][5] + vt[veh][6]), 1)
        rows.append([name, length, ph, walk, fdw, buf, walk + fdw, check])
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
    runs["Cabinet to PB-C"] = (round(dist(CABINET_XY, NODES["PB-C"])) + 4, 2, "3in")
    runs["Spare communications conduit, cabinet to ROW line"] = (round(dist(CABINET_XY, SPARE_END)) + 5, 1, "2in")
    runs["Service pedestal to cabinet"] = (round(dist(SERVICE_XY, CABINET_XY)) + 3 + 4, 1, "2in")   # up into both
    return runs


def lighting_conduit():
    runs = {}
    seen = set()
    for ckt, edges in LTG_EDGES.items():
        for a_, b_ in edges:
            if (a_, b_) in seen:
                continue
            seen.add((a_, b_))
            # the run from the service pedestal rises into the pedestal: 3 ft, like the pole and pedestal runs
            runs[f"{a_} to {b_}"] = (round(edge_len(a_, b_)) + (3 if a_ == "SVC" else 0), 1, "2in")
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
    """Cable routing tree: every signal edge except the ground loop closure."""
    return {b_: a_ for a_, b_, _ in SIG_EDGES if (a_, b_) != GROUND_LOOP_EDGE}


def sig_route(pb):
    par, d = _sig_parents(), 0.0
    while pb in par:
        d += edge_len(par[pb], pb)
        pb = par[pb]
    return d


def sig_boxes(pb):
    """Pullboxes a cable passes through from PB-C to pullbox pb, both ends included."""
    par, n = _sig_parents(), 1
    while pb in par:
        n += 1
        pb = par[pb]
    return n


CAB_LEG = dist(CABINET_XY, NODES["PB-C"]) + 5   # cabinet to PB-C, plus the rise into the cabinet
PB_SLACK_FT = 5      # per cable at each pullbox it passes through (Std. Spec. 680-3.15: 3 to 5 ft)
CAB_SLACK_FT = 10    # per cable at the cabinet, for dressing and termination
UP_FT = 22           # pole base to the mast arm
ARM = {"P1": 45, "P2": 45, "P3": 35, "P4": 35}
CABLE_19 = "680.731914 19/C #14"
CABLE_7 = "680.730714 7/C #14"
RADAR_CABLE = "Radar sensor cable"   # included in 680.05050004 / 680.05060004 (special specification)


def cable_runs():
    """Every signal cable run from the cabinet: (cable, to, length ft before rounding, paid separately).
    The radar sensor cables are included in the radar items (special specification 680.05050004, Basis of
    Payment); their lengths are listed for the shop drawings only."""
    out = []
    for p, pb in POLE_PB.items():
        base = CAB_LEG + sig_route(pb) + dist(NODES[pb], POLE_XY[p]) + PB_SLACK_FT * sig_boxes(pb) + CAB_SLACK_FT
        out.append((CABLE_19, f"{p}: vehicle heads on the arm", base + UP_FT + ARM[p], True))
        out.append((RADAR_CABLE, f"{p}: stop-bar sensor S{p[1]} on the arm", base + UP_FT + STOPBAR_SENSOR_ARM_FT[p], False))
    for k, p in enumerate(("P1", "P2"), 1):
        pb = POLE_PB[p]
        base = CAB_LEG + sig_route(pb) + dist(NODES[pb], POLE_XY[p]) + PB_SLACK_FT * sig_boxes(pb) + CAB_SLACK_FT
        out.append((RADAR_CABLE, f"{p}: advance sensor A{k} on the arm", base + UP_FT + ADV_SENSOR_ARM_FT, False))
    for ps, pb in PEDESTAL_PB.items():
        base = CAB_LEG + sig_route(pb) + dist(NODES[pb], PEDESTALS[ps]) + PB_SLACK_FT * sig_boxes(pb) + CAB_SLACK_FT
        out.append((CABLE_7, f"{ps.split()[0]}: ped head and APS on the pedestal", base + 12, True))
    return out


# Conduit fill, NEC Chapter 9 Table 1 (40% for three or more conductors). Cable diameters: IMSA 19-1 14 AWG
# signal cable, 19/C 0.74 in. and 7/C 0.46 in. (manufacturer data); radar sensor cable 0.40 in., assumed until the
# radar supplier's cable is known; #6 bare stranded 0.184 in. (Chapter 9 Table 8). Conduit areas from Chapter 9
# Table 4 (rigid PVC Schedule 40 and HDPE): 2 in. 3.291 sq in., 3 in. 7.268 sq in.
CABLE_OD = {CABLE_19: 0.74, CABLE_7: 0.46, RADAR_CABLE: 0.40}
GW6_OD = 0.184
CONDUIT_AREA = {"2in": 3.291, "3in": 7.268}


def _area(od):
    return math.pi * od * od / 4


def conduit_fill():
    """Signal conduit fill, fullest first: (run, conduits, size, cables, sq in. of cable, % with every cable in one
    conduit, % with the cables split evenly over the run's conduits or None for a one-conduit run). Every conduit
    also carries a #6 bare ground wire. Cables follow the routing tree (_sig_parents), so the ground loop crossing
    carries none."""
    par = _sig_parents()
    load = {}

    def through(pb, cables):
        load.setdefault(("Cabinet", "PB-C"), []).extend(cables)
        while pb in par:
            load.setdefault((par[pb], pb), []).extend(cables)
            pb = par[pb]

    for p, pb in POLE_PB.items():
        c = [CABLE_19, RADAR_CABLE] + ([RADAR_CABLE] if p in ("P1", "P2") else [])
        through(pb, c)
        load[(pb, p)] = c
    for ps, pb in PEDESTAL_PB.items():
        through(pb, [CABLE_7])
        load[(pb, ps.split()[0])] = [CABLE_7]
    rows = []
    for (a_, b_), cables in load.items():
        if (a_, b_) == ("Cabinet", "PB-C"):
            n, size = 2, "3in"
        elif b_ in PULLBOXES:
            n, size = next((k, "3in") for x, y, k in SIG_EDGES if (x, y) == (a_, b_))
        else:
            n, size = 1, ("3in" if b_ in POLE_XY else "2in")
        area = sum(_area(CABLE_OD[c]) for c in cables)
        one = 100 * (area + _area(GW6_OD)) / CONDUIT_AREA[size]
        split = 100 * (area / n + _area(GW6_OD)) / CONDUIT_AREA[size] if n > 1 else None
        rows.append((f"{a_} to {b_}", n, size.replace("in", " in."), len(cables), round(area, 2), round(one, 1),
                     None if split is None else round(split, 1)))
    return sorted(rows, key=lambda r: -r[5])


def cable_lengths():
    """Totals by cable type, each rounded up to 10 ft (radar cable for information only)."""
    c = {}
    for k, _, ft, _ in cable_runs():
        c[k] = c.get(k, 0.0) + ft
    return {k: int(math.ceil(v / 10.0) * 10) for k, v in c.items()}


def ltg_edge_use():
    """Number of lighting circuits in each conduit run (2 on the shared service pedestal to PB-C run)."""
    use = {}
    for edges in LTG_EDGES.values():
        for e in edges:
            use[e] = use.get(e, 0) + 1
    return use


def lighting_cable():
    """No. 8: two conductors per circuit on every run (four on the shared run) plus the tail to each
    luminaire; no. 6 ground: one per conduit run and tail (NEC 250.122(C)); 10 ft slack per conductor at
    each pullbox and light standard base."""
    use = ltg_edge_use()
    n8 = sum(2 * k * edge_len(*e) for e, k in use.items())
    g6 = sum(edge_len(*e) for e in use)
    for l in LUMINAIRES:
        n8 += 2 * tail_ft(l)
        g6 += tail_ft(l)
    boxes = {n for e in use for n in e if n != "SVC"} | {l.name for l in LUMINAIRES}
    n8 += 2 * 10 * len(boxes)
    g6 += 10 * len(boxes)
    return int(math.ceil(n8 / 10) * 10), int(math.ceil(g6 / 10) * 10)


GW_END_FT = 5     # ground wire at each end of each conduit, for the bond to the rod, lug, bushing or ground bus


def signal_ground_wire():
    """#6 bare stranded copper ground wire (680.9403; NYSDOT Standard Specifications 680-3.12 and standard sheet
    680-04): one in every conduit between the cabinet, the pullboxes, the poles and the pedestals, both conduits
    where a run has two, so each signal cable has its equipment grounding conductor in the same conduit whichever
    conduit it is pulled in (NEC 300.3(B)); not in the spare communications conduit or the service feeder conduit,
    which carries its own #8 equipment ground. Bonded to the ground rod and grounding lug at each pole and pedestal
    and to the cabinet ground bus; the four road crossings close it into one loop around the intersection, which
    ties every rod together (680-3.12). It is the equipment grounding conductor for the signal cables (NEC
    250.118(A)(1), 250.119(A) Exception No. 3). 5 ft at each end of each wire for bonding; rounded up to 10 ft."""
    runs = [(f, n) for name, (f, n, size) in SIGNAL_CONDUIT.items() if not name.startswith(("Spare", "Service"))]
    ft = sum(f * n for f, n in runs) + 2 * GW_END_FT * sum(n for _, n in runs)
    return int(math.ceil(ft / 10) * 10)


# Foundations paid under 680.5001: drilled shafts for the mast-arm poles (depth by arm length, assumed for
# the estimate; the standard sheet table and the soil borings set the final depth) and the pedestal bases.
FOUNDATIONS = [("P1", 3.0, 14.0, "45 ft arm"), ("P2", 3.0, 14.0, "45 ft arm"), ("P3", 3.0, 12.0, "35 ft arm"),
               ("P4", 3.0, 12.0, "35 ft arm")] + [(ps.split()[0], 1.5, 4.0, "8 ft pedestal") for ps in PEDESTALS]


def foundation_cy(dia, depth):
    return math.pi * (dia / 2) ** 2 * depth / 27


def foundations_cy():
    return round(sum(foundation_cy(d, h) for _, d, h, _ in FOUNDATIONS), 1)


# Conduit under NY 990 and CR 47 by trenchless installation (680.5301), pullbox to pullbox. The lighting
# conduit shares the signal bores where it runs in the signal trench.
CROSSINGS = [("PB-6", "PB-1"), ("PB-2", "PB-7"), ("PB-3", "PB-5"), ("PB-4", "PB-8"), ("LB-6N", "LB-6"),
             ("LB-8S", "LB-8")]


def trenchless_lf():
    return sum(round(edge_len(a_, b_)) for a_, b_ in CROSSINGS)


def is_crossing(a_, b_):
    return (a_, b_) in CROSSINGS or (b_, a_) in CROSSINGS


def conduit_schedule():
    """Rows for the conduit schedules: (plan, run, conduits, size, length ft, total LF, method)."""
    rows = []
    for name, (ft, n, size) in SIGNAL_CONDUIT.items():
        ends = name.split(" to ")
        method = "TRENCHLESS (680.5301)" if len(ends) == 2 and is_crossing(*ends) else "TRENCH"
        rows.append(("signal", name, n, size.replace("in", " IN."), ft, ft * n, method))
    use = ltg_edge_use()
    for name, (ft, n, size) in LIGHT_CONDUIT.items():
        ends = name.replace(" base", "").split(" to ")
        crossing = len(ends) == 2 and is_crossing(*ends)
        in_sig = len(ends) == 2 and any({a_, b_} == set(ends) for a_, b_, _ in SIG_EDGES)
        method = ("TRENCHLESS (680.5301)" if crossing and not in_sig else
                  "IN SIGNAL BORE" if crossing else "SIGNAL TRENCH" if in_sig else "TRENCH")
        k = use.get(tuple(ends), 1) if len(ends) == 2 else 1
        rows.append(("lighting", name, n, size.replace("in", " IN."), ft, ft * n, method, k))
    return rows


def trench_runs():
    """Open-cut conduit trench (206.03), one length per trench whatever the number of conduits in it. The
    road crossings (680.5301) and the lighting conduits laid in the signal trenches are not counted again."""
    rows = []
    for a_, b_, n in SIG_EDGES:
        if not is_crossing(a_, b_):
            rows.append((f"{a_} to {b_}", edge_len(a_, b_)))
    for p, pb in POLE_PB.items():
        rows.append((f"{pb} to {p}", dist(NODES[pb], POLE_XY[p])))
    for ps, pb in PEDESTAL_PB.items():
        rows.append((f"{pb} to {ps.split()[0]}", dist(NODES[pb], PEDESTALS[ps])))
    rows.append(("Cabinet to PB-C", dist(CABINET_XY, NODES["PB-C"])))
    rows.append(("Cabinet to ROW line (spare)", dist(CABINET_XY, SPARE_END)))
    rows.append(("Service pedestal to cabinet", dist(SERVICE_XY, CABINET_XY)))
    sig_pairs = {frozenset((a_, b_)) for a_, b_, _ in SIG_EDGES}
    seen = set()
    for edges in LTG_EDGES.values():
        for a_, b_ in edges:
            k = frozenset((a_, b_))
            if k in seen or k in sig_pairs or is_crossing(a_, b_):
                continue
            seen.add(k)
            rows.append((f"{a_} to {b_} (lighting)", edge_len(a_, b_)))
    for n, xy in LIGHT_POLE_XY.items():
        node = next(l.node for l in LUMINAIRES if l.name.startswith(n))
        rows.append((f"{node} to {n} (lighting)", dist(NODES[node], xy)))
    return rows


def trench_lf():
    return int(math.ceil(sum(ft for _, ft in trench_runs()) / 10.0) * 10)


def quantities():
    sc = conduit_totals(SIGNAL_CONDUIT)
    lc = conduit_totals(LIGHT_CONDUIT)
    cab = cable_lengths()
    l8, g6 = lighting_cable()
    q = [
        # item, description, unit, qty, sheet
        ("619.01", "Basic work zone traffic control", "LS", 1, 2),
        ("680.79000001", "Remove traffic signal equipment (span and tether wires, 4 wood poles, heads, cabinet, service, loop lead-ins)", "LS", 1, 4),
        ("206.03", "Conduit excavation and backfill including surface restoration (open-cut trench)", "LF", trench_lf(), 5),
        ("680.5001", "Pole excavation and concrete foundation", "CY", foundations_cy(), 6),
        ("680.5002", "Concrete base for controller cabinet", "EACH", 1, 6),
        ("680.510601", "Pullbox, 26x18 in. rectangular or 24 in. circular, reinforced concrete", "EACH", len(PULLBOXES), 5),
        ("680.520708", "Traffic signal conduit, rigid plastic, class 1 or 2, 3 in.", "LF", sc.get("3in", 0), 5),
        ("680.520706", "Traffic signal conduit, rigid plastic, class 1 or 2, 2 in.", "LF", sc.get("2in", 0), 5),
        ("680.5301", "Trenchless installation method for conduit (road crossings, pullbox to pullbox)", "LF", trenchless_lf(), 5),
        ("680.621845", "Traffic signal pole, mast arm, 18 ft mounting height, 45 ft arm", "EACH", 2, 5),
        ("680.621835", "Traffic signal pole, mast arm, 18 ft mounting height, 35 ft arm", "EACH", 2, 5),
        ("680.670802", "Pedestrian signal pole, post top mount, 8 ft overall, aluminum", "EACH", len(PEDESTALS), 5),
        ("680.810601", "Traffic signal section, polycarbonate, type I, 12 in.", "EACH", sum(h[3] for h in HEADS), 6),
        ("680.810101", "Traffic signal module, 12 in., red ball, LED", "EACH", 8, 6),
        ("680.810103", "Traffic signal module, 12 in., yellow ball, LED", "EACH", 8, 6),
        ("680.810105", "Traffic signal module, 12 in., green ball, LED", "EACH", 8, 6),
        ("680.810102", "Traffic signal module, 12 in., red arrow, LED", "EACH", 2, 6),
        ("680.810104", "Traffic signal module, 12 in., yellow arrow, LED (steady and flashing)", "EACH", 4, 6),
        ("680.810106", "Traffic signal module, 12 in., green arrow, LED", "EACH", 2, 6),
        ("680.8199", "Backplates for traffic signal heads (retroreflective border)", "EACH", len(HEADS), 6),
        ("680.81210004", "Traffic signal bracket assembly, one way, mast arm mount", "EACH", len(HEADS), 6),
        ("680.813109", "Pedestrian signal section, polycarbonate, for 16x18 in. module", "EACH", 8, 6),
        ("680.815002", "Pedestrian signal module, 16x18 in., hand/man with countdown, LED", "EACH", 8, 6),
        ("680.8142", "Pedestrian signal post top mount assembly", "EACH", len(PEDESTALS), 6),
        ("680.8151", "Accessible pedestrian signal (APS), without post", "EACH", 8, 5),
        ("680.05050004", "Radar detection system, stop bar (one system, four approach sensors, cables included)", "EACH", 1, 5),
        ("680.05060004", "Advance radar sensor assembly (cable included)", "EACH", 2, 5),
        ("680.80149305", "NEMA TS 2 actuated traffic signal controller and cabinet", "EACH", 1, 5),
        ("680.94000008", "Traffic signal service entrance", "EACH", 1, 5),
        ("680.731914", "Signal cable, 19 conductor, 14 AWG", "LF", cab[CABLE_19], 6),
        ("680.730714", "Signal cable, 7 conductor, 14 AWG", "LF", cab[CABLE_7], 6),
        ("680.9403", "Ground wire, #6 bare stranded copper (traffic signal grounding system)", "LF", signal_ground_wire(), 6),
        ("670.1540", "Aluminum light standard for single davit arm, 40 ft mounting height", "EACH", len(LIGHT_POLE_XY), 7),
        ("670.1712", "Aluminum davit arm, 12 ft", "EACH", len(LIGHT_POLE_XY), 7),
        ("670.0108", "Foundation for light standards, 8 ft long", "EACH", len(LIGHT_POLE_XY), 7),
        ("670.19", "Breakaway transformer base (aluminum)", "EACH", len(LIGHT_POLE_XY), 7),
        ("670.01101302", "LED highway luminaire, 10-135 W, Type III distribution, metallic titanium", "EACH", 4, 7),
        ("670.01100302", "LED highway luminaire, 10-135 W, Type II distribution, metallic titanium", "EACH", 4, 7),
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
    ill = illuminance()
    cab, light, total, design, leg_a, leg_b = service()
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
    feeder_vd = 2 * SERVICE_COND_FT * R_CU["#6"] / 1000 * leg_a / 240 * 100  # on the lighting's 240 V base
    cab_svc_vd, cab_branch_vd = cabinet_vd(leg_a)
    L = []
    L.append("# Design calculations\n")
    L.append("Self-directed portfolio project. Fictional site: NY Route 990 at County Road 47. Every number on the "
             "sheets comes from this module. Still assumed: the signal timing (initial settings for the Engineer's "
             "timing study) and the soils behind the foundation depths (to be confirmed by borings).\n")
    L.append("## 1. Mast arm lengths\n")
    L.append(f"- Poles at the curb-return tangent points ({CORNER_R:.0f} ft returns), {POLE_SETBACK:.0f} ft behind the curb: "
             + ", ".join(f"{k} ({x:+.0f}, {y:+.0f})" for k, (x, y) in POLE_XY.items()) + ".")
    L.append(f"- Stop bar to far-side heads: NY 990 {FAR_SIDE['EB/WB']:.0f} ft, CR 47 {FAR_SIDE['NB/SB']:.0f} ft "
             "(MUTCD 11th Ed.: 40 to 180 ft).")
    L.append(f"- NY 990 arms reach the left-turn head over the LT lane center: {ARM_CHECK['EB/WB']:.0f} ft needed, 45 ft arm (680.621845).")
    L.append(f"- CR 47 arms: heads {CR_PX - CR_HEAD_X[1]:.0f} and {CR_PX - CR_HEAD_X[0]:.0f} ft out, stop-bar sensor {STOPBAR_SENSOR_ARM_FT['P3']} ft out: "
             f"{ARM_CHECK['NB/SB']:.0f} ft needed, 35 ft arm (680.621835).\n")
    L.append("## 2. Signal heads (MUTCD 11th Edition Part 4, NYS Supplement 2010)\n")
    L.append("| Head | Approach | Type | Sections | Phase | Position |")
    L.append("|---|---|---|---|---|---|")
    for h in HEADS:
        L.append(f"| {h[0]} | {h[1]} | {h[2]} | {h[3]} | {h[4]} | {h[5]} |")
    L.append("\nAt least two through signal faces per approach, one over each through lane on NY 990; a separate "
             "four-section FYA face over each NY 990 left-turn lane for protected-permissive operation, each FYA "
             "driven by the opposing through phase (head 1: ø5 protected, ø6 permissive; head 4: ø1 protected, ø2 "
             "permissive), so the permissive left never ends while the opposing through stays green. CR 47 left "
             "turns are permissive only, served by the circular faces, which are both over the through lane, 8 ft "
             "apart (MUTCD 4D.07 P03) and not over the left-turn lane (4D.07 P12). All faces 12 in. LED with "
             "retroreflective-bordered backplates (45 mph approaches).\n")
    L.append("## 3. Pedestrian signals and APS\n")
    L.append("| Crossing | Length ft | Ped phase | Walk s | FDW s (3.5 ft/s) | Buffer s (Y + R) | Walk + FDW s | Check s (3.0 ft/s) |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in ped:
        L.append("| " + " | ".join(str(x) for x in r) + " |")
    L.append("\nEight 8 ft post-top pedestals (680.670802), one at each crosswalk end, each with a countdown head "
             "facing across its crosswalk and the APS for that crossing. Each sits beside its curb ramp on the side "
             f"away from the intersection, {PED_BEYOND} ft beyond the outer crosswalk line (inside the 4 ft to the stop "
             f"bar) and {PED_SETBACK:.0f} ft from the curb face, outside the ramp flares with a 4 ft clear route "
             "(MUTCD 11th Ed. 4I.05 P04). The two APS on each corner are about 50 ft apart, so the walk indication is "
             "the percussive rapid tick (4K.03 P07, P08). Each crossing has one pedestrian phase, in the ring of the "
             "protected left that turns across it (4F.02 P05).\n")
    L.append("## 3a. Vehicle timing (initial values)\n")
    L.append("| Phase | Movement | Min green s | Passage s | Max green s | Yellow s | Red clearance s | Recall |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in vehicle_timing():
        L.append("| " + " | ".join(str(x) for x in r) + " |")
    L.append(f"\nYellow = t + 1.47v/2a (t = {PERCEPTION_S} s, a = {DECEL:.0f} ft/s2, level): NY 990 45 mph {yellow(45)} s, "
             f"CR 47 35 mph {yellow(35)} s; protected lefts {LT_YELLOW} s. Red clearance = (W + L)/1.47v, L = {VEH_LEN:.0f} ft, "
             f"W from the stop bar to the far edge of the last conflicting lane: NY 990 {W_SR:.0f} ft {red_clear(W_SR, 45)} s, "
             f"CR 47 {W_CR:.0f} ft {red_clear(W_CR, 35)} s; protected lefts {LT_RED} s. Initial values; the timing study sets "
             "the final ones.\n")
    L.append("## 3b. Radar detection\n")
    L.append("| Zone | Lanes | Ft from stop bar | Calls | Extends | Delay s | Sensor |")
    L.append("|---|---|---|---|---|---|---|")
    for r in DETECTORS:
        L.append("| " + " | ".join(str(x) for x in r) + " |")
    L.append(f"\nAdvance zones {ADV_ZONE[0]} to {ADV_ZONE[1]} ft from the stop bar: 2.5 to 5.5 s of travel at 45 mph (66 ft/s). "
             "Sensor cables are included in the radar items (special specification 680.05050004, Basis of Payment).\n")
    reach = detector_reach()
    L.append("Range needed from the far-side sensors to the far edge of the zones: "
             + ", ".join(f"{k} {v:.0f} ft" for k, v in reach.items())
             + ". Some stop-bar radars are rated to only about 140 ft, so the special note on sheet 9 states the range; "
             "a sensor that cannot reach goes on the near-side arm.\n")
    adv, both = headway(ADV_ZONE[1] - ADV_ZONE[0]), headway(ADV_ZONE[1])
    L.append("D2 and D4 are set as queue detectors: they extend ø2 and ø6 only until the initial queue clears, then stay "
             "off until a conflicting phase starts. D9 and D10 alone then extend the green.\n")
    L.append(f"Maximum allowable headway on NY 990 at 45 mph, (zone + {VEH_LEN:.0f} ft vehicle) / speed + passage time: "
             f"**{adv:.1f} s** once the queue has cleared and only the advance zones extend. If D2 and D4 kept extending it "
             f"would be {both:.1f} s, because a vehicle reaches them before the passage time runs out: too long to gap out in "
             f"steady traffic. The FHWA Traffic Signal Timing Manual (5.4.2, 5.6.5) turns the stop-bar zones off the same way "
             "and makes the passage time part of the detection design, so the timing study should confirm the 2.0 s used here.\n")
    L.append("## 4. Intersection illuminance (point by point, IES RP-8-22)\n")
    chk, cs = ill["check"], ill["cases"]
    first, center = cs["first layout"], cs["final luminaires, arms at the center"]
    ok = all(r["avg"] >= RP8_TARGET_FC and r["avg_min"] <= RP8_MAX_AVG_MIN for r in (ill, chk))
    L.append(f"- Method: `calcs/photometry.py` sums the direct horizontal illuminance of all eight luminaires, "
             f"E = I(C, gamma) cos(gamma) / d^2, from the manufacturer's LM-63 photometric files "
             f"({LUM_CATALOG['Type III']} Type III, scaled by Leotek from its LM-79 test of the 190 drive-current "
             f"version, and {LUM_CATALOG['Type II']} Type II, LM-79 test by UL; `data/photometry/`), times LLF "
             f"{LLF}. Each luminaire is at the end of its 12 ft arm, 40 ft up, street side along the arm.")
    L.append(f"- Calculation zone: the pavement inside the outer crosswalk lines, both roads curb to curb plus the "
             f"corner returns ({ill['area']:,.0f} sq ft). Design grid {ill['grid_ft']:.0f} ft ({ill['points']} points, "
             f"evenly spaced with half a space at the edges); check grid {ill['check_ft']:.0f} ft "
             f"({chk['points']:,} points), so the minimum is not missed between design points.\n")
    L.append("| Grid | Average | Minimum | Maximum | Eavg/Emin | Emax/Emin |")
    L.append("|---|---|---|---|---|---|")
    for g, r in ((f"{ill['grid_ft']:.0f} ft (design)", ill), (f"{ill['check_ft']:.0f} ft (check)", chk)):
        L.append(f"| {g} | {r['avg']:.2f} fc ({r['avg'] * 10.764:.0f} lux) | {r['min']:.2f} fc | {r['max']:.2f} fc "
                 f"| **{r['avg_min']:.2f}** | {r['max_min']:.2f} |")
    L.append("")
    L.append(f"- Criteria (RP-8-22 intersection, Major/Collector, medium pedestrian conflict): {RP8_TARGET_LUX} lux "
             f"({RP8_TARGET_FC:.2f} fc) average, Eavg/Emin {RP8_MAX_AVG_MIN:.1f} or less: "
             + ("**met on both grids**" if ok else "**NOT MET**")
             + f"; the average is {100 * (ill['avg'] / RP8_TARGET_FC - 1):.0f}% above the target. The darkest point "
             f"is {_min_where(chk['at_min'])}.")
    L.append(f"- How the check changed the design: the first layout, sized by the lumen method, had 170 W corner "
             f"luminaires (24,000 lm assumed) with the arms aimed at the intersection center. Point by point, with "
             f"the file of a real luminaire in that class (Leotek GCL1-80J-MV-40K-3R-XX-255, "
             f"{first['watts']:.0f} W, {first['lumens']:,.0f} lm), it gave {first['avg']:.1f} fc, "
             f"{first['avg'] / RP8_TARGET_FC:.1f} times the target, and Eavg/Emin {first['avg_min']:.2f} on the design "
             f"grid but {first['avg_min_check']:.2f} on the check grid, over the limit: "
             f"{dark_crosswalks(first['at_min_check'])} fall behind the corner lights. The final design uses the "
             f"100 W, "
             f"{LUMINAIRES[0].lumens:,} lm luminaire (pay item 670.01101302, 10-135 W) with the arms radial to the "
             f"curb returns (45 deg). With the arms aimed at the center instead, the final luminaires give "
             f"Eavg/Emin {center['avg_min']:.2f} and {center['avg_min_check']:.2f}; an arm-angle sweep from 20 to "
             f"70 deg found nothing better than radial by more than a few percent.")
    L.append(f"- Direct light only (no pavement interreflection), so the result is slightly conservative. Design grid "
             f"values: `calcs/out/photometry_grid.csv`; plot: `docs/img/illuminance_grid.png`.\n")
    L.append("## 5. Service load\n")
    L.append("| Load | VA |")
    L.append("|---|---|")
    for k, v in CABINET_LOAD.items():
        L.append(f"| {k} | {v} |")
    L.append(f"| **Signal cabinet subtotal** | **{cab:,.0f}** |")
    L.append(f"| Lighting: " + " + ".join(f"{n} x {w:.0f} W" for w, n in sorted(__import__('collections').Counter(l.watts for l in LUMINAIRES).items(), reverse=True)) + f" at PF {PF} | {light:,.0f} |")
    L.append(f"| **Connected load** | **{total:,.0f}** |")
    L.append(f"| Design load x 1.25 (continuous) | {design:,.0f} |")
    L.append(f"\nDesign current: leg A **{leg_a:.1f} A** (the 120 V cabinet plus half of the 240 V lighting), "
             f"leg B **{leg_b:.1f} A**. Service: 120/240 V, 1-phase, 3-wire, {MAIN_A} A main, the minimum for "
             "this service under NEC 230.79(D); #6 Cu THWN-2 service conductors from the utility pole to "
             "the meter pedestal at the NE corner (point of service per the utility). Branch circuits in the "
             f"pedestal: signal cabinet {CABINET_BRANCH} (NYSDOT cabinet main is 30 A); lighting circuits A "
             f"and B {LIGHT_BRANCH}, {LIGHT_COND} Cu with a #6 Cu equipment ground; both lighting circuits "
             f"switched after their breakers by a {CONTACTOR}, controlled by the photocell (670.60) on a "
             f"{CONTROL_BRANCH} circuit. Grounding: at the service, two 5/8 in. x 8 ft ground rods at least 6 ft "
             "apart (NEC 250.53(A)(2) and (A)(3)) with a #6 Cu grounding electrode conductor (NEC 250.66), "
             "included in 680.94000008. Traffic signal grounding system (NYSDOT Standard Specifications 680-3.12, "
             "standard sheet 680-04): a 5/8 in. x 10 ft copper-clad ground rod at each mast-arm pole and pedestal "
             "pole, included in the pole items (680-5.11), and a #6 bare stranded copper ground wire (680.9403, "
             f"{signal_ground_wire():,} LF) in every conduit between the cabinet, pullboxes, poles and pedestals "
             "(both conduits where a run has two; not the spare communications conduit or the service feeder "
             "conduit), bonded to each rod, each pole's grounding lug and the cabinet ground bus and closed into "
             "one loop around the intersection through the four road crossings (the PB-4 to PB-8 crossing under "
             "the CR 47 south leg carries only the ground wire); the cabinet ground bus bonds to the service "
             "electrodes through the cabinet feeder's equipment grounding conductor. The ground wire is also the "
             "equipment grounding conductor of the signal cables in each conduit (NEC 250.118(A)(1) and 300.3(B); "
             "250.119(A) Exception No. 3 lets the green signal conductors carry the green indications). Light standards: a 5/8 in. x 10 ft copper-clad rod at each foundation, bonded to "
             "the pole base with #6 bare stranded copper (670-3.05), included in the "
             "foundation item 670.0108 (670-5.02); the #6 Cu equipment grounding conductor of the lighting circuits "
             "(670.7501) also bonds each standard.\n")
    L.append("## 6. Voltage drop, lighting circuits (240 V, 2-wire, distributed loads)\n")
    L.append("| Circuit | Luminaire | W | Route ft | VD V | VD % |")
    L.append("|---|---|---|---|---|---|")
    for r in vd_rows:
        L.append("| " + " | ".join(str(x) for x in r) + " |")
    L.append(f"\nWorst branch drop **{worst:.2f}%** (limit 3%); service-to-panel feeder {feeder_vd:.2f}%; "
             f"overall {worst + feeder_vd:.2f}% (limit 5%). #8 is kept for pulling strength and NYSDOT practice, "
             "not for voltage drop.\n")
    L.append(f"Signal cabinet, on its own 120 V base: service-to-panel feeder {cab_svc_vd:.2f}% and the "
             f"{SIGNAL_CONDUIT['Service pedestal to cabinet'][0]} ft #8 cabinet branch {cab_branch_vd:.2f}%, "
             f"**{cab_svc_vd + cab_branch_vd:.2f}%** at the cabinet (limit 5%).\n")
    L.append("## 6a. Signal conduit fill (NEC Chapter 9, Table 1: 40% for three or more conductors, 31% for two)\n")
    L.append("| Run | Conduits | Size | Cables | Cable area (sq in.) | All cables in one conduit, with a #6 | "
             "Cables split over the conduits, a #6 in each |")
    L.append("|---|---|---|---|---|---|---|")
    fill = conduit_fill()
    for r in fill[:6]:
        L.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]:.2f} | {r[5]:.1f}% | "
                 + ("-" if r[6] is None else f"{r[6]:.1f}%") + " |")
    L.append(f"\nCable diameters: 19/C #14 {CABLE_OD[CABLE_19]:.2f} in. and 7/C #14 {CABLE_OD[CABLE_7]:.2f} in. "
             f"(IMSA 19-1), radar sensor cable {CABLE_OD[RADAR_CABLE]:.2f} in. (assumed; confirm with the radar "
             f"supplier), #6 bare {GW6_OD} in.; 3 in. conduit {CONDUIT_AREA['3in']} sq in., 2 in. "
             f"{CONDUIT_AREA['2in']} sq in. (Chapter 9, Table 4, PVC Schedule 40 and HDPE). All {fill[0][3]} cables "
             f"leave the cabinet through the two cabinet to PB-C conduits: in one conduit they would fill "
             f"{fill[0][5]:.1f}%, so they are split between both ({fill[0][6]:.1f}% each). Every other run is at or "
             f"below {fill[1][5]:.1f}% even with all its cables in one conduit; the six fullest runs are listed. Each listed "
             f"run holds three or more conductors (a multiconductor cable counts as one, Chapter 9 Note 9, and the #6 "
             f"counts, Note 3), so 40% applies. The pedestal conduits and PB-1 to PB-8 hold one 7/C cable and the #6, "
             f"two conductors, so 31% applies: they fill {max(r[5] for r in fill if r[3] == 1):.1f}% or less. The "
             f"PB-4 to PB-8 crossing holds only the #6.\n")
    L.append("## 7. Quantities\n")
    L.append("See `quantities.csv`; priced in `estimate.md`.\n")
    (OUT / "calculations.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
