"""Write the base map and the design layers as DXF for import into MicroStation.

dxf/basemap.dxf   existing conditions (attached as a reference in MicroStation)
dxf/removals.dxf  existing signal equipment to remove
dxf/signal.dxf    proposed signal layout
dxf/lighting.dxf  proposed lighting layout

Units: US survey feet, true size, origin at the intersection centre. Device symbols are drawn as
named blocks so MicroStation imports them as cells.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import ezdxf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "calcs"))
import design as D  # noqa: E402

OUT = ROOT / "dxf"
XMAX, YMAX = 520.0, 260.0
R = D.CORNER_R
SR, CR = D.SR_HALF, D.CR_HALF
ROW_SR, ROW_CR = D.ROW_SR, D.ROW_CR

LAYERS = {
    # name: (ACI colour, linetype)
    "EX-ROW": (8, "PHANTOM"),
    "EX-CURB": (8, "CONTINUOUS"),
    "EX-LANE-LINE": (8, "DASHED"),
    "EX-PVMT-MARK": (8, "CONTINUOUS"),
    "EX-TEXT": (8, "CONTINUOUS"),
    "RM-SIGNAL": (1, "CONTINUOUS"),
    "RM-LOOP": (1, "DASHED"),
    "PR-SIG-POLE": (5, "CONTINUOUS"),
    "PR-SIG-HEAD": (5, "CONTINUOUS"),
    "PR-SIG-PED": (5, "CONTINUOUS"),
    "PR-SIG-DETECT": (3, "DASHED"),
    "PR-SIG-CABINET": (5, "CONTINUOUS"),
    "PR-CONDUIT-SIG": (5, "HIDDEN"),
    "PR-PULLBOX": (5, "CONTINUOUS"),
    "PR-LTG-POLE": (6, "CONTINUOUS"),
    "PR-CONDUIT-LTG": (6, "HIDDEN"),
    "PR-SERVICE": (30, "CONTINUOUS"),
    "PR-TEXT": (7, "CONTINUOUS"),
}


def new_doc():
    doc = ezdxf.new("R2018", setup=True)
    doc.units = ezdxf.units.FT
    for name, (color, lt) in LAYERS.items():
        doc.layers.add(name, color=color, linetype=lt)
    blocks(doc)
    return doc


def blocks(doc):
    b = doc.blocks.new("SIG_POLE")            # mast-arm pole base, 2 ft dia
    b.add_circle((0, 0), 1.0)
    b.add_circle((0, 0), 0.4)
    b = doc.blocks.new("SIG_HEAD_3")          # 3-section head plan symbol, faces +y
    b.add_lwpolyline([(-1, -0.6), (1, -0.6), (1, 0.6), (-1, 0.6)], close=True)
    b.add_line((0, 0.6), (0, 1.6))
    b = doc.blocks.new("SIG_HEAD_FYA")        # 4-section FYA head
    b.add_lwpolyline([(-1.3, -0.6), (1.3, -0.6), (1.3, 0.6), (-1.3, 0.6)], close=True)
    b.add_line((0, 0.6), (0, 1.6))
    b.add_text("FYA", height=0.6).set_placement((0, 0), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    b = doc.blocks.new("PED_HEAD")
    b.add_lwpolyline([(-0.8, -0.8), (0.8, -0.8), (0.8, 0.8), (-0.8, 0.8)], close=True)
    b.add_line((-0.8, -0.8), (0.8, 0.8))
    b = doc.blocks.new("APS")
    b.add_circle((0, 0), 0.6)
    b.add_text("A", height=0.6).set_placement((0, 0), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    b = doc.blocks.new("PED_POST")
    b.add_circle((0, 0), 0.5)
    b.add_line((-0.5, 0), (0.5, 0))
    b = doc.blocks.new("PULLBOX")
    b.add_lwpolyline([(-1.1, -0.75), (1.1, -0.75), (1.1, 0.75), (-1.1, 0.75)], close=True)
    b.add_line((-1.1, -0.75), (1.1, 0.75))
    b = doc.blocks.new("CABINET")
    b.add_lwpolyline([(-2.5, -1.5), (2.5, -1.5), (2.5, 1.5), (-2.5, 1.5)], close=True)
    b.add_lwpolyline([(-2, -1), (2, -1), (2, 1), (-2, 1)], close=True)
    b = doc.blocks.new("SERVICE")
    b.add_lwpolyline([(-1, -1), (1, -1), (1, 1), (-1, 1)], close=True)
    b.add_text("M", height=1.0).set_placement((0, 0), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    b = doc.blocks.new("LTG_POLE")            # light standard base
    b.add_circle((0, 0), 0.9)
    b.add_line((-0.9, -0.9), (0.9, 0.9))
    b.add_line((-0.9, 0.9), (0.9, -0.9))
    b = doc.blocks.new("LUMINAIRE")           # luminaire head, faces +x along arm
    b.add_lwpolyline([(0, -0.9), (2.6, -0.9), (2.6, 0.9), (0, 0.9)], close=True)
    b = doc.blocks.new("RADAR")
    b.add_lwpolyline([(-0.6, -0.4), (0.6, -0.4), (0.6, 0.4), (-0.6, 0.4)], close=True)
    b.add_line((0, 0.4), (0, 1.2))
    b = doc.blocks.new("WOOD_POLE")
    b.add_circle((0, 0), 0.75)
    b.add_circle((0, 0), 0.1)


def text(msp, s, x, y, h=2.5, layer="PR-TEXT", rot=0, align="MIDDLE_LEFT"):
    t = msp.add_text(s, height=h, rotation=rot, dxfattribs={"layer": layer})
    t.set_placement((x, y), align=ezdxf.enums.TextEntityAlignment[align])
    return t


# ------------------------------------------------------------------ base map
def basemap():
    doc = new_doc()
    m = doc.modelspace()
    L = {"layer": "EX-CURB"}
    for sx in (1, -1):
        for sy in (1, -1):
            # state route curb from the curb return out to the sheet edge
            m.add_line((sx * (CR + R), sy * SR), (sx * XMAX, sy * SR), dxfattribs=L)
            # county road curb
            m.add_line((sx * CR, sy * (SR + R)), (sx * CR, sy * YMAX), dxfattribs=L)
            # curb return arc, centre in the corner
            cx, cy = sx * (CR + R), sy * (SR + R)
            a0 = math.degrees(math.atan2(-sy, 0))     # toward the state route curb
            a1 = math.degrees(math.atan2(0, -sx))     # toward the county road curb
            s, e = sorted([a0 % 360, a1 % 360])
            if e - s > 180:
                s, e = e, s
            m.add_arc((cx, cy), R, s, e, dxfattribs=L)
            # right of way
            m.add_line((sx * (ROW_CR + 10), sy * ROW_SR), (sx * XMAX, sy * ROW_SR), dxfattribs={"layer": "EX-ROW"})
            m.add_line((sx * ROW_CR, sy * (ROW_SR + 10)), (sx * ROW_CR, sy * YMAX), dxfattribs={"layer": "EX-ROW"})
    # lane lines and edge lines on the approaches, outside the stop bars
    stop_x, stop_y = D.STOP_SR, D.STOP_CR
    for sx in (1, -1):
        x0, x1 = sx * stop_x, sx * XMAX
        for y in (-18, -6, 6, 18):
            m.add_line((x0, y), (x1, y), dxfattribs={"layer": "EX-LANE-LINE"})
        for y in (-30, 30):
            m.add_line((x0, y), (x1, y), dxfattribs={"layer": "EX-PVMT-MARK"})
        ys = (-30, 6) if sx < 0 else (-6, 30)     # EB approach is the west leg, south half
        m.add_line((x0, ys[0]), (x0, ys[1]), dxfattribs={"layer": "EX-PVMT-MARK"})
    for sy in (1, -1):
        y0, y1 = sy * stop_y, sy * YMAX
        for x in (-6, 6):
            m.add_line((x, y0), (x, y1), dxfattribs={"layer": "EX-LANE-LINE"})
        for x in (-18, 18):
            m.add_line((x, y0), (x, y1), dxfattribs={"layer": "EX-PVMT-MARK"})
        xs = (-6, 18) if sy < 0 else (-18, 6)     # NB approach is the south leg, east half
        m.add_line((xs[0], y0), (xs[1], y0), dxfattribs={"layer": "EX-PVMT-MARK"})
    # crosswalks, 10 ft between parallel lines
    P = {"layer": "EX-PVMT-MARK"}
    for sx in (1, -1):
        for x in D.XW_SR:
            m.add_line((sx * x, -SR), (sx * x, SR), dxfattribs=P)
    for sy in (1, -1):
        for y in D.XW_CR:
            m.add_line((-CR, sy * y), (CR, sy * y), dxfattribs=P)
    T = "EX-TEXT"
    text(m, "NY ROUTE 990", -XMAX + 20, -3, 4, T)
    text(m, "NY ROUTE 990", XMAX - 120, -3, 4, T)
    text(m, "COUNTY ROAD 47", -3, YMAX - 70, 4, T, rot=90)
    text(m, "COUNTY ROAD 47", -3, -YMAX + 10, 4, T, rot=90)
    text(m, "EX. ROW", -XMAX + 20, ROW_SR + 2, 2.5, T)
    doc.saveas(OUT / "basemap.dxf")


# ------------------------------------------------------------------ removals
def removals():
    doc = new_doc()
    m = doc.modelspace()
    RM = {"layer": "RM-SIGNAL"}
    wp = [(-40, 48), (40, 48), (40, -48), (-40, -48)]
    for x, y in wp:
        m.add_blockref("WOOD_POLE", (x, y), dxfattribs=RM)
    m.add_line(wp[0], wp[2], dxfattribs=RM)   # diagonal span wires
    m.add_line(wp[1], wp[3], dxfattribs=RM)
    for i, (x, y) in enumerate([(-10, 6), (10, -6), (-6, -10), (6, 10)]):
        m.add_blockref("SIG_HEAD_3", (x, y), dxfattribs=RM)
    m.add_blockref("CABINET", (44, 56), dxfattribs=RM)
    # loops: 6 x 30 ft in each approach lane behind the stop bar
    LP = {"layer": "RM-LOOP"}
    stop_x, stop_y = D.STOP_SR, D.STOP_CR
    for sx, lanes in ((-1, (-24, -12, 0)), (1, (24, 12, 0))):
        for y in lanes:
            x0 = sx * (stop_x + 2)
            m.add_lwpolyline([(x0, y - 3), (x0 + sx * 30, y - 3), (x0 + sx * 30, y + 3), (x0, y + 3)], close=True, dxfattribs=LP)
    for sy, lanes in ((-1, (12, 0)), (1, (-12, 0))):
        for x in lanes:
            y0 = sy * (stop_y + 2)
            m.add_lwpolyline([(x - 3, y0), (x + 3, y0), (x + 3, y0 + sy * 30), (x - 3, y0 + sy * 30)], close=True, dxfattribs=LP)
    text(m, "REMOVE SPAN-WIRE SIGNAL, 4 WOOD POLES,", 60, 90, 2.5, "RM-SIGNAL")
    text(m, "HEADS, LOOPS AND CABINET (680.79000001)", 60, 86, 2.5, "RM-SIGNAL")
    doc.saveas(OUT / "removals.dxf")


# ------------------------------------------------------------------ signal plan
def signal():
    doc = new_doc()
    m = doc.modelspace()
    P = D.POLE_XY
    for n, (x, y) in P.items():
        m.add_blockref("SIG_POLE", (x, y), dxfattribs={"layer": "PR-SIG-POLE"})
        # label on the intersection side of the pole, clear of its pullbox
        text(m, n, x - math.copysign(2.5, x) - (4.5 if x > 0 else 0), y - math.copysign(3.0, y), 2.5)
    H = {"layer": "PR-SIG-HEAD"}
    A = {"layer": "PR-SIG-POLE"}
    # arms and heads; heads face approaching traffic
    x1, y1 = P["P1"]
    m.add_line((x1, y1), (x1, y1 + 45), dxfattribs=A)            # EB heads, face west
    for y, blk, n in ((0, "SIG_HEAD_FYA", "1"), (-12, "SIG_HEAD_3", "2"), (-24, "SIG_HEAD_3", "3")):
        m.add_blockref(blk, (x1, y), dxfattribs={**H, "rotation": 90})
        text(m, n, x1 + 3, y, 2.0)
    x2, y2 = P["P2"]
    m.add_line((x2, y2), (x2, y2 - 45), dxfattribs=A)            # WB heads, face east
    for y, blk, n in ((0, "SIG_HEAD_FYA", "4"), (12, "SIG_HEAD_3", "5"), (24, "SIG_HEAD_3", "6")):
        m.add_blockref(blk, (x2, y), dxfattribs={**H, "rotation": 270})
        text(m, n, x2 - 6, y, 2.0)
    x3, y3 = P["P3"]
    m.add_line((x3, y3), (x3 - 35, y3), dxfattribs=A)            # NB heads, face south
    for x, n in ((6, "7"), (12, "8")):
        m.add_blockref("SIG_HEAD_3", (x, y3), dxfattribs={**H, "rotation": 180})
        text(m, n, x - 1, y3 + 3.5, 2.0)
    x4, y4 = P["P4"]
    m.add_line((x4, y4), (x4 + 35, y4), dxfattribs=A)            # SB heads, face north
    for x, n in ((-6, "9"), (-12, "10")):
        m.add_blockref("SIG_HEAD_3", (x, y4), dxfattribs={**H, "rotation": 0})
        text(m, n, x - 1, y4 - 4.5, 2.0)
    # pedestrian heads and APS on each pole and pedestal
    PD = {"layer": "PR-SIG-PED"}
    for n, (x, y) in P.items():
        m.add_blockref("PED_HEAD", (x - math.copysign(2.2, x), y), dxfattribs=PD)
        m.add_blockref("APS", (x, y - math.copysign(2.2, y)), dxfattribs=PD)
    for n, (x, y) in D.PEDESTALS.items():
        m.add_blockref("PED_POST", (x, y), dxfattribs=PD)
        m.add_blockref("PED_HEAD", (x + math.copysign(2, x), y), dxfattribs=PD)
        m.add_blockref("APS", (x, y + math.copysign(1.8, y)), dxfattribs=PD)
        text(m, n.split()[0], x + math.copysign(3.5, x) - (6 if x < 0 else 0), y + math.copysign(3.0, y), 1.8)
    # radar detection zones: stop-bar zone 0 to 80 ft behind the stop bar on each approach
    DZ = {"layer": "PR-SIG-DETECT"}
    sx_, sy_ = D.STOP_SR, D.STOP_CR
    m.add_lwpolyline([(-sx_, -30), (-sx_ - 80, -30), (-sx_ - 80, 6), (-sx_, 6)], close=True, dxfattribs=DZ)
    m.add_lwpolyline([(sx_, 30), (sx_ + 80, 30), (sx_ + 80, -6), (sx_, -6)], close=True, dxfattribs=DZ)
    m.add_lwpolyline([(-6, sy_), (-6, sy_ + 80), (-18, sy_ + 80), (-18, sy_)], close=True, dxfattribs=DZ)
    m.add_lwpolyline([(-6, sy_), (6, sy_), (6, sy_ + 80), (-6, sy_ + 80)], close=True, dxfattribs=DZ)
    m.add_lwpolyline([(6, -sy_), (18, -sy_), (18, -sy_ - 80), (6, -sy_ - 80)], close=True, dxfattribs=DZ)
    m.add_lwpolyline([(-6, -sy_), (6, -sy_), (6, -sy_ - 80), (-6, -sy_ - 80)], close=True, dxfattribs=DZ)
    # advance radar zones 300 to 400 ft upstream on NY 990 (45 mph dilemma zone)
    m.add_lwpolyline([(-300, -30), (-400, -30), (-400, -6), (-300, -6)], close=True, dxfattribs=DZ)
    m.add_lwpolyline([(300, 30), (400, 30), (400, 6), (300, 6)], close=True, dxfattribs=DZ)
    # labels sit inside the 1" = 20' sheet window; the zones run past the sheet edge
    text(m, "ADVANCE RADAR ZONE, 300-400 FT WEST", -299, -39.5, 2.2)
    text(m, "ADVANCE RADAR ZONE, 300-400 FT EAST", 230, 39.5, 2.2)
    for x, y, r in ((x1, y1 + 38, 90), (x2, y2 - 38, 270), (x3 - 30, y3, 180), (x4 + 30, y4, 0)):
        m.add_blockref("RADAR", (x, y), dxfattribs={"layer": "PR-SIG-DETECT", "rotation": r})
    # advance (dilemma-zone) sensors near the P1 and P2 arm tips, aimed 300 to 400 ft upstream
    for x, y, r in ((x1, y1 + 43, 90), (x2, y2 - 43, 270)):
        m.add_blockref("RADAR", (x, y), dxfattribs={"layer": "PR-SIG-DETECT-ADV", "rotation": r})
    # cabinet, service, pullboxes, conduit
    m.add_blockref("CABINET", D.CABINET_XY, dxfattribs={"layer": "PR-SIG-CABINET"})
    m.add_blockref("SERVICE", D.SERVICE_XY, dxfattribs={"layer": "PR-SERVICE"})
    text(m, "CONTROLLER CABINET ON CONCRETE BASE", 64, 79, 2.0)
    text(m, "120/240 V, 60 A SERVICE, METER PEDESTAL", 76, 72, 2.0)
    for n, p in D.PULLBOXES.items():
        m.add_blockref("PULLBOX", p, dxfattribs={"layer": "PR-PULLBOX"})
        # label on the outside corner, away from the pole
        text(m, n, p[0] + (2.0 if p[0] > 0 else -2.0 - 0.9 * 1.8 * len(n)), p[1] + math.copysign(2.6, p[1]), 1.8)
    C = {"layer": "PR-CONDUIT-SIG"}
    for a_, b_, n in D.SIG_EDGES:
        m.add_line(D.NODES[a_], D.NODES[b_], dxfattribs=C)
    for p, pb in D.POLE_PB.items():
        m.add_line(D.NODES[pb], P[p], dxfattribs=C)
    for ps, pb in D.PEDESTAL_PB.items():
        m.add_line(D.NODES[pb], D.PEDESTALS[ps], dxfattribs=C)
    m.add_line(D.NODES["PB-C"], (D.NODES["PB-C"][0], ROW_SR), dxfattribs=C)
    m.add_line(D.SERVICE_XY, D.CABINET_XY, dxfattribs=C)      # service pedestal to cabinet, 2 in.
    text(m, "2-3\" RPC", 53, 0, 1.8, rot=90)
    text(m, "2-3\" RPC", -49, 0, 1.8, rot=90)
    text(m, "2-3\" RPC", -6, 67, 1.8)
    text(m, "SPARE 2\" RPC (COMM.)", 62, 83, 1.8)
    doc.saveas(OUT / "signal.dxf")


# ------------------------------------------------------------------ lighting plan
def lighting():
    doc = new_doc()
    m = doc.modelspace()
    for l in D.LUMINAIRES:
        tag = l.name.split()[0]
        if tag in D.LIGHT_POLE_XY:
            m.add_blockref("LTG_POLE", (l.x, l.y), dxfattribs={"layer": "PR-LTG-POLE"})
        # 12 ft arm toward the intersection centre
        dx, dy = -l.x, -l.y
        k = 12 / math.hypot(dx, dy) if tag not in D.LIGHT_POLE_XY else 0
        ex, ey = (l.x + dx * k, l.y + dy * k) if k else (l.x, l.y - math.copysign(12, l.y))
        m.add_line((l.x, l.y), (ex, ey), dxfattribs={"layer": "PR-LTG-POLE"})
        ang = math.degrees(math.atan2(ey - l.y, ex - l.x))
        m.add_blockref("LUMINAIRE", (ex, ey), dxfattribs={"layer": "PR-LTG-POLE", "rotation": ang})
        text(m, f"{tag} {int(l.watts)} W ({l.circuit})", l.x + 2.5, l.y + (4 if l.y > 0 else -4), 2.0)
    C = {"layer": "PR-CONDUIT-LTG"}
    drawn = set()
    for ckt, edges in D.LTG_EDGES.items():
        for a_, b_ in edges:
            if (a_, b_) not in drawn:
                drawn.add((a_, b_))
                pa, pb = D.NODES[a_], D.NODES[b_]
                off = 1.5   # draw beside the signal conduit
                m.add_line((pa[0] + off, pa[1] + off), (pb[0] + off, pb[1] + off), dxfattribs=C)
    for n, p in D.LTG_PULLBOXES.items():
        m.add_blockref("PULLBOX", p, dxfattribs={"layer": "PR-PULLBOX"})
        text(m, n, p[0] + 1.8, p[1] + 2, 1.8)
    for n, xy in D.LIGHT_POLE_XY.items():
        node = next(l.node for l in D.LUMINAIRES if l.name.startswith(n))
        m.add_line(D.NODES[node], xy, dxfattribs=C)
    text(m, "CIRCUIT A: 2#8 + #6 G IN 2\" RPC", -380, 52, 2.2)
    text(m, "CIRCUIT B: 2#8 + #6 G IN 2\" RPC", 220, -54, 2.2)
    text(m, "PHOTOCELL AND LIGHTING CONTACTOR IN SERVICE PEDESTAL", 76, 68, 2.0)
    doc.saveas(OUT / "lighting.dxf")


def main():
    OUT.mkdir(exist_ok=True)
    basemap(); removals(); signal(); lighting()
    for f in sorted(OUT.glob("*.dxf")):
        doc = ezdxf.readfile(f)
        print(f.name, len(doc.modelspace()), "entities")


if __name__ == "__main__":
    main()
