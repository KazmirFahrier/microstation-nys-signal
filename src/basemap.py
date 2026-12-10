"""Write the base map and the design layers as DXF for import into MicroStation.

dxf/basemap.dxf   existing conditions (attached as a reference in MicroStation)
dxf/removals.dxf  existing signal equipment to remove
dxf/signal.dxf    proposed signal layout
dxf/lighting.dxf  proposed lighting layout

Units: US survey feet, true size, origin at the intersection center. Device symbols are drawn as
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
    # name: (ACI color, linetype)
    "EX-ROW": (8, "PHANTOM"),
    "EX-CURB": (8, "CONTINUOUS"),
    "EX-LANE-LINE": (8, "DASHED"),
    "EX-PVMT-MARK": (8, "CONTINUOUS"),
    "EX-TEXT": (8, "CONTINUOUS"),
    "EX-SIDEWALK": (8, "CONTINUOUS"),
    "EX-UTIL": (8, "CONTINUOUS"),
    "RM-SIGNAL": (1, "CONTINUOUS"),
    "AB-LOOP": (8, "DASHED"),
    "PR-SIG-POLE": (5, "CONTINUOUS"),
    "PR-SIG-HEAD": (5, "CONTINUOUS"),
    "PR-SIG-PED": (5, "CONTINUOUS"),
    "PR-SIG-DETECT": (3, "DASHED"),
    "PR-SIG-DETECT-ADV": (3, "CONTINUOUS"),
    "PR-SIG-SENSOR": (3, "CONTINUOUS"),
    "PR-SIG-CABINET": (5, "CONTINUOUS"),
    "PR-CONDUIT-SIG": (5, "HIDDEN"),
    "PR-PULLBOX": (5, "CONTINUOUS"),
    "PR-LTG-POLE": (6, "CONTINUOUS"),
    "PR-LTG-PULLBOX": (6, "CONTINUOUS"),
    "PR-LTG-BORE": (6, "CONTINUOUS"),
    "PR-CONDUIT-LTG": (6, "HIDDEN"),
    "PR-SERVICE": (5, "CONTINUOUS"),
    "PR-CONDUIT-BORE": (5, "CONTINUOUS"),
    "PR-REF-SIG": (8, "CONTINUOUS"),
    "PR-TEXT": (7, "CONTINUOUS"),
    "PR-BASELINE": (7, "CENTER"),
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
    b.add_line((0, 0.6), (0, 1.2))
    b = doc.blocks.new("SIG_HEAD_FYA")        # 4-section FYA head; "FYA" is added as upright text where it is placed
    b.add_lwpolyline([(-1.3, -0.6), (1.3, -0.6), (1.3, 0.6), (-1.3, 0.6)], close=True)
    b.add_line((0, 0.6), (0, 1.2))
    b = doc.blocks.new("PED_HEAD")            # countdown pedestrian head, faces +y
    b.add_lwpolyline([(-0.75, -0.75), (0.75, -0.75), (0.75, 0.75), (-0.75, 0.75)], close=True)
    b.add_line((0, 0.75), (0, 1.5))          # the "P" is added as upright text where the head is placed
    b = doc.blocks.new("APS")
    b.add_circle((0, 0), 0.6)
    b.add_text("A", height=0.7).set_placement((0, 0), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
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
    b = doc.blocks.new("UTIL_POLE")           # existing utility pole
    b.add_circle((0, 0), 0.75)
    b.add_line((-0.75, 0), (0.75, 0))
    b.add_line((0, -0.75), (0, 0.75))


def text(msp, s, x, y, h=2.5, layer="PR-TEXT", rot=0, align="MIDDLE_LEFT"):
    t = msp.add_text(s, height=h, rotation=rot, dxfattribs={"layer": layer})
    t.set_placement((x, y), align=ezdxf.enums.TextEntityAlignment[align])
    return t


# ------------------------------------------------------------------ symbols and label placement
SIG_K, LTG_K = 2.0, 2.5   # device symbol scale on the 1" = 20' and 1" = 40' plans (0.1 to 0.2 in. printed)
CHAR_W = 0.76             # printed text width per character, as a share of the text height (measured 0.69 to 0.82)


def blk(m, name, xy, layer, k=1.0, rot=0.0):
    return m.add_blockref(name, xy, dxfattribs={"layer": layer, "xscale": k, "yscale": k, "rotation": rot})


def _xf(p, ox, oy, rot, k):
    a = math.radians(rot)
    x, y = p[0] * k, p[1] * k
    return (ox + x * math.cos(a) - y * math.sin(a), oy + x * math.sin(a) + y * math.cos(a))


def _segs(doc, e):
    """Line segments of an entity, blocks expanded (for label collision checks)."""
    t = e.dxftype()
    if t == "LINE":
        return [((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y))]
    if t == "LWPOLYLINE":
        pts = [(p[0], p[1]) for p in e.get_points()]
        if e.closed:
            pts.append(pts[0])
        return list(zip(pts, pts[1:]))
    if t in ("CIRCLE", "ARC"):
        c, r = e.dxf.center, e.dxf.radius
        if t == "CIRCLE":
            a0, a1 = 0.0, 360.0
        else:
            a0, a1 = e.dxf.start_angle, e.dxf.end_angle
            if a1 <= a0:
                a1 += 360.0
        pts = [(c.x + r * math.cos(math.radians(a0 + (a1 - a0) * i / 16)),
                c.y + r * math.sin(math.radians(a0 + (a1 - a0) * i / 16))) for i in range(17)]
        return list(zip(pts, pts[1:]))
    if t == "INSERT":
        ox, oy, rot, k = e.dxf.insert.x, e.dxf.insert.y, e.dxf.rotation, e.dxf.xscale
        out = []
        for be in doc.blocks[e.dxf.name]:
            for a, b in _segs(doc, be):
                out.append((_xf(a, ox, oy, rot, k), _xf(b, ox, oy, rot, k)))
        return out
    return []


def _text_box(e, ts):
    h = e.dxf.height * ts
    w = CHAR_W * h * len(e.dxf.text)
    al = e.get_align_enum().name
    p = e.dxf.align_point if al != "LEFT" and e.dxf.hasattr("align_point") else e.dxf.insert
    x0 = -w if "RIGHT" in al else -w / 2 if "CENTER" in al else 0.0
    y0 = -h / 2 if "MIDDLE" in al else 0.0
    corners = [_xf(c, p.x, p.y, e.dxf.rotation, 1.0) for c in ((x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h))]
    xs, ys = [c[0] for c in corners], [c[1] for c in corners]
    return (min(xs), min(ys), max(xs), max(ys))


def _cross(a, b, c, d):
    """True if segments ab and cd intersect (touching counts)."""
    def orient(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)

    def on(p, q, r):
        return min(p[0], r[0]) - 1e-9 <= q[0] <= max(p[0], r[0]) + 1e-9 and min(p[1], r[1]) - 1e-9 <= q[1] <= max(p[1], r[1]) + 1e-9
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    if o1 != o2 and o3 != o4:
        return True
    return (o1 == 0 and on(a, c, b)) or (o2 == 0 and on(a, d, b)) or (o3 == 0 and on(c, a, d)) or (o4 == 0 and on(c, b, d))


def _hits(box, a, b):
    """True if segment ab touches the axis-aligned box (Liang-Barsky)."""
    x0, y0, x1, y1 = box
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
        if abs(p) < 1e-12:
            if q < 0:
                return False
        else:
            r = q / p
            if p < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
            if t0 > t1:
                return False
    return True


class Placer:
    """Puts each label at the first spot around its anchor that touches no linework and no other label."""

    def __init__(self, docs, ts=1.0, window=None, stroke=0.0):
        """stroke: extra clearance in model feet for the plotted width of the linework (the hit test uses centerlines).
        keepout: boxes (such as pullbox outlines) that leader lines may not cross."""
        self.ts, self.segs, self.boxes, self.window, self.stroke, self.keepout = ts, [], [], window, stroke, []
        for doc in docs:
            own = 1.0 if doc is docs[0] and len(docs) > 1 else ts
            for e in doc.modelspace():
                if e.dxftype() == "TEXT":
                    self.boxes.append(_text_box(e, own))
                else:
                    self.segs.extend(_segs(doc, e))

    def free(self, box, pad):
        b = (box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad)
        if self.window:
            wx0, wy0, wx1, wy1 = self.window
            if b[0] < wx0 or b[1] < wy0 or b[2] > wx1 or b[3] > wy1:
                return False
        if any(not (b[2] < o[0] or b[0] > o[2] or b[3] < o[1] or b[1] > o[3]) for o in self.boxes):
            return False
        return not any(_hits(b, a, c) for a, c in self.segs)

    def place(self, m, s, anchor, h, r=2.0, dirs=("E", "W", "N", "S", "NE", "NW", "SE", "SW"), layer="PR-TEXT",
              pad=0.35, steps=(0, 1.5, 3, 5, 8), leader=None, stroke=None, leader_clear=False):
        """leader: symbol radius; when given, a leader line runs from the symbol edge to the label
        (drawn only when the label sits far enough away for the leader to read). leader_clear: segments
        (such as conduit lines) the leader may not cross."""
        st = self.stroke if stroke is None else stroke
        hh1 = h * self.ts
        desc = 0.22 * hh1 if any(ch in s for ch in "(),;Q") else 0.0     # parentheses and commas hang below the line
        lines = s.split("\n")                       # multi-line labels: lines 1.6 x the text height apart
        hh = hh1 * (1 + 1.6 * (len(lines) - 1))
        w = CHAR_W * hh1 * max(len(t) for t in lines)
        ax, ay = anchor
        first = None
        for clear, dr, dn in [(c, dr, dn) for c in ([leader_clear, False] if leader_clear else [False])
                              for dr in steps for dn in dirs]:
            d = r + dr
            if True:
                ex = (1 if "E" in dn else -1 if "W" in dn else 0) * (0.75 if len(dn) == 2 else 1.0)
                ny = (1 if "N" in dn else -1 if "S" in dn else 0) * (0.75 if len(dn) == 2 else 1.0)
                if ex > 0:
                    x0, al = ax + d * ex, "MIDDLE_LEFT"
                elif ex < 0:
                    x0, al = ax + d * ex - w, "MIDDLE_RIGHT"
                else:
                    x0, al = ax - w / 2, "MIDDLE_CENTER"
                yc = ay + ny * d + (ny and math.copysign(hh / 2, ny))
                if ny > 0:                                 # above the anchor: lift the descenders clear of it
                    yc += desc
                box = (x0, yc - hh / 2 - desc, x0 + w, yc + hh / 2)
                ins = (x0 if al == "MIDDLE_LEFT" else x0 + w if al == "MIDDLE_RIGHT" else x0 + w / 2, yc)
                if first is None:
                    first = (box, ins, al)
                self.gap = 0.4 + 0.3 * hh1                 # leader stops short of the text, clear of the glyphs
                if self.free(box, pad * self.ts + st) and (leader is None or self._leader_ok(anchor, box, leader, clear)):
                    self._emit(m, lines, ins, h, hh1, layer, al)
                    self.boxes.append(box)
                    if leader is not None:
                        self._leader(m, anchor, box, leader, layer)
                    return box
        print(f"  label '{s}' at {anchor}: no clear spot, placed at the first choice")
        box, ins, al = first
        self._emit(m, lines, ins, h, hh1, layer, al)
        self.boxes.append(box)
        return box

    def _leader_pts(self, anchor, box, rs):
        ax, ay = anchor
        bx, by = min(max(ax, box[0]), box[2]), min(max(ay, box[1]), box[3])   # nearest point of the label box
        d = math.hypot(bx - ax, by - ay)
        g = getattr(self, "gap", 0.4)
        if d <= rs + g + 1.2 * self.ts:                 # under about 0.06 in. printed: no leader
            return None
        ux, uy = (bx - ax) / d, (by - ay) / d
        return (ax + ux * rs, ay + uy * rs), (bx - ux * g, by - uy * g)

    def _leader_ok(self, anchor, box, rs, clear=False):
        pts = self._leader_pts(anchor, box, rs)
        if pts is None:
            return True
        a, b = pts
        g = 0.3 * self.ts                                   # leaders keep a little room off other labels
        if any(_hits((o[0] - g, o[1] - g, o[2] + g, o[3] + g), a, b) for o in self.boxes):
            return False
        if any(_hits(o, a, b) for o in self.keepout):
            return False
        return not (clear and any(_cross(a, b, c, d) for c, d in clear))

    def _leader(self, m, anchor, box, rs, layer):
        pts = self._leader_pts(anchor, box, rs)
        if pts:
            m.add_line(*pts, dxfattribs={"layer": layer})
            self.segs.append(pts)

    @staticmethod
    def _emit(m, lines, ins, h, hh1, layer, al):
        n = len(lines)
        for i, t in enumerate(lines):
            text(m, t, ins[0], ins[1] + (n - 1 - 2 * i) * 0.8 * hh1, h, layer, align=al)


# ------------------------------------------------------------------ base map
def _return_angles(sx, sy):
    a0 = math.degrees(math.atan2(-sy, 0)) % 360     # toward the state route curb
    a1 = math.degrees(math.atan2(0, -sx)) % 360     # toward the county road curb
    s_, e_ = sorted([a0, a1])
    if e_ - s_ > 180:
        s_, e_ = e_, s_
    return s_, e_


def ramp(m, c, n):
    """Curb ramp at a crosswalk end: 6 ft wide, 6 ft deep, 2 ft flares. c on the curb face, n into the walk."""
    tx, ty = -n[1], n[0]
    P = lambda a, b: (c[0] + tx * a + n[0] * b, c[1] + ty * a + n[1] * b)
    SW = {"layer": "EX-SIDEWALK"}
    m.add_lwpolyline([P(-3, 0), P(3, 0), P(3, 6), P(-3, 6)], close=True, dxfattribs=SW)
    m.add_lwpolyline([P(-5, 0), P(-3, 0), P(-3, 6)], close=True, dxfattribs=SW)
    m.add_lwpolyline([P(5, 0), P(3, 0), P(3, 6)], close=True, dxfattribs=SW)
    m.add_line(P(0, 1), P(0, 4.5), dxfattribs=SW)     # slope arrow, down toward the street
    m.add_line(P(0, 1), P(-0.7, 2.2), dxfattribs=SW)
    m.add_line(P(0, 1), P(0.7, 2.2), dxfattribs=SW)


def basemap():
    doc = new_doc()
    m = doc.modelspace()
    L = {"layer": "EX-CURB"}
    SW = {"layer": "EX-SIDEWALK"}
    RW = {"layer": "EX-ROW"}
    W = D.SIDEWALK_W
    for sx in (1, -1):
        for sy in (1, -1):
            cx, cy = sx * (CR + R), sy * (SR + R)
            s_, e_ = _return_angles(sx, sy)
            # curb: state route, county road, return
            m.add_line((sx * (CR + R), sy * SR), (sx * XMAX, sy * SR), dxfattribs=L)
            m.add_line((sx * CR, sy * (SR + R)), (sx * CR, sy * YMAX), dxfattribs=L)
            m.add_arc((cx, cy), R, s_, e_, dxfattribs=L)
            # back of the 8 ft sidewalk
            m.add_line((sx * (CR + R), sy * (SR + W)), (sx * XMAX, sy * (SR + W)), dxfattribs=SW)
            m.add_line((sx * (CR + W), sy * (SR + R)), (sx * (CR + W), sy * YMAX), dxfattribs=SW)
            m.add_arc((cx, cy), R - W, s_, e_, dxfattribs=SW)
            # right of way, with its corner clip
            m.add_line((sx * (ROW_CR + 10), sy * ROW_SR), (sx * XMAX, sy * ROW_SR), dxfattribs=RW)
            m.add_line((sx * ROW_CR, sy * (ROW_SR + 10)), (sx * ROW_CR, sy * YMAX), dxfattribs=RW)
            m.add_line((sx * (ROW_CR + 10), sy * ROW_SR), (sx * ROW_CR, sy * (ROW_SR + 10)), dxfattribs=RW)
            # curb ramps at both ends of every crosswalk
            ramp(m, (sx * sum(D.XW_SR) / 2, sy * SR), (0, sy))
            ramp(m, (sx * CR, sy * sum(D.XW_CR) / 2), (sx, 0))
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
    blk(m, "UTIL_POLE", D.UTIL_POLE_XY, "EX-UTIL", SIG_K)
    doc.saveas(OUT / "basemap.dxf")
    return doc


def names20(m):
    """Street names and ROW labels for the 1" = 20' plans, in the departure lanes."""
    T = "EX-TEXT"
    text(m, "NY ROUTE 990", -262, 12, 3, T)
    text(m, "NY ROUTE 990", 212, -12, 3, T)
    text(m, "COUNTY ROAD 47", 12, 102, 3, T, rot=90)
    text(m, "COUNTY ROAD 47", -12, -150, 3, T, rot=90)
    text(m, "EX. ROW", -262, ROW_SR + 2.8, 3, T)
    text(m, "EX. ROW", 212, -ROW_SR - 2.8, 3, T)


def names40(m, k=1.8):
    """Street names for the 1" = 40' plan (text is scaled by k on export), centered on the roads."""
    T = "EX-TEXT"
    text(m, "NY ROUTE 990", -XMAX + 20, 12, 5 / k, T)
    text(m, "NY ROUTE 990", XMAX - 80, -12, 5 / k, T)
    text(m, "COUNTY ROAD 47", 0, YMAX - 72, 5 / k, T, rot=90, align="MIDDLE_LEFT")
    text(m, "COUNTY ROAD 47", 0, -YMAX + 8, 5 / k, T, rot=90, align="MIDDLE_LEFT")
    text(m, "EX. ROW", -XMAX + 20, ROW_SR + 4, 4 / k, T)
    text(m, "EX. ROW", XMAX - 80, -ROW_SR - 4, 4 / k, T)


def baseline(m, pl, x0, x1, tick, every, h, k=1.0, skip=(), tag_at=150.0, lbl_lim=None, r=1.9, tk=1.6, pad=0.35):
    """NY 990 baseline on y = 0, STA 10+00.00 at the CR 47 centerline, stationing increasing eastward.
    Ticks every `tick` ft, station labels every `every` ft. The line breaks at the x ranges in `skip`
    (symbols that sit on the baseline). Its segments go into the placer so later labels keep off it."""
    BL = {"layer": "PR-BASELINE"}
    cuts = sorted(skip)
    xa = x0
    for c0, c1 in cuts + [(x1, x1)]:
        if c0 > xa:
            m.add_line((xa, 0), (c0, 0), dxfattribs=BL)
            pl.segs.append(((xa, 0.0), (c0, 0.0)))
        xa = max(xa, c1)
    xs = range(int(math.ceil(x0 / tick)) * tick, int(x1) + 1, tick)
    for x in xs:
        t = (tk if x % every == 0 else 0.6 * tk) * k
        if any(c0 <= x <= c1 for c0, c1 in cuts):
            continue
        m.add_line((x, -t), (x, t), dxfattribs=BL)
        pl.segs.append(((x, -t), (x, t)))
    lim = lbl_lim if lbl_lim is not None else max(abs(x0), abs(x1))
    for x in xs:
        if x % every == 0 and abs(x) <= lim and not any(c0 <= x <= c1 for c0, c1 in cuts):
            v = 1000 + x
            pl.place(m, f"{v // 100}+{v % 100:02d}", (x, 0), h, r=r * k, dirs=("S", "N"), layer="PR-BASELINE",
                     steps=(0, 0.3, 0.6, 1.2, 2.0), pad=pad, stroke=0.0)
    pl.place(m, "NY 990 BASELINE", (tag_at, 0), h, r=r * k, dirs=("N", "S"), layer="PR-BASELINE",
             steps=(0, 0.3, 0.6, 1.2, 2.0), pad=pad, stroke=0.0)


# ------------------------------------------------------------------ removals
WIN20 = (-306.0, -168.0, 306.0, 168.0)    # 1" = 20' sheet window, model feet, less a margin


EX_WOOD_POLES = [(-44, 59), (52, 52), (43, -59), (-48, -54)]   # NW, NE, SE, SW span-wire poles 1 to 4
EX_CABINET_XY = (58, 54)


def removals(base):
    doc = new_doc()
    m = doc.modelspace()
    names20(m)
    K = SIG_K
    # existing span-wire poles and cabinet (fictional survey), at least 6 ft clear of every new pullbox, bore pit,
    # foundation and trench, so the new work can be built while the old signal runs (general note 3)
    wp = EX_WOOD_POLES
    for xy in wp:
        blk(m, "WOOD_POLE", xy, "RM-SIGNAL", K)
    m.add_line(wp[0], wp[2], dxfattribs={"layer": "RM-SIGNAL"})   # span wire NW to SE
    m.add_line(wp[1], wp[3], dxfattribs={"layer": "RM-SIGNAL"})   # span wire NE to SW

    def on_span(a, b, x):
        return (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
    # one head per approach, on the span wires, facing its approach
    heads = ((on_span(wp[0], wp[2], 10), 90), (on_span(wp[0], wp[2], -10), 270),
             (on_span(wp[1], wp[3], 10), 180), (on_span(wp[1], wp[3], -10), 0))
    for xy, rot in heads:
        blk(m, "SIG_HEAD_3", xy, "RM-SIGNAL", K, rot)
    blk(m, "CABINET", EX_CABINET_XY, "RM-SIGNAL")
    # loops: 6 x 30 ft in each approach lane behind the stop bar, abandoned in place
    LP = {"layer": "AB-LOOP"}
    stop_x, stop_y = D.STOP_SR, D.STOP_CR
    for sx, lanes in ((-1, (-24, -12, 0)), (1, (24, 12, 0))):
        for y in lanes:
            x0 = sx * (stop_x + 2)
            m.add_lwpolyline([(x0, y - 3), (x0 + sx * 30, y - 3), (x0 + sx * 30, y + 3), (x0, y + 3)], close=True, dxfattribs=LP)
    for sy, lanes in ((-1, (12, 0)), (1, (-12, 0))):
        for x in lanes:
            y0 = sy * (stop_y + 2)
            m.add_lwpolyline([(x - 3, y0), (x + 3, y0), (x + 3, y0 + sy * 30), (x - 3, y0 + sy * 30)], close=True, dxfattribs=LP)
    pl = Placer([base, doc], window=WIN20, stroke=0.3)
    for i, xy in enumerate(wp, 1):
        pl.place(m, f"EX. WOOD POLE {i}", xy, 2.0, r=3.0, layer="RM-SIGNAL")
    pl.place(m, "EX. CABINET", EX_CABINET_XY, 2.0, r=3.4, layer="RM-SIGNAL")
    pl.place(m, "EX. UTILITY POLE TO REMAIN", D.UTIL_POLE_XY, 2.0, r=2.2, dirs=("E", "NE", "SE"), layer="EX-UTIL")
    pl.place(m, "EX. SIGNAL HEAD (TYP.)", heads[2][0], 2.0, r=3.0, dirs=("E", "NE", "SE"), layer="RM-SIGNAL")
    pl.place(m, "EX. SPAN AND TETHER WIRE (TYP.)", on_span(wp[1], wp[3], 30), 2.0, r=1.2, dirs=("SE", "E", "NW", "W"),
             layer="RM-SIGNAL")
    pl.place(m, "EX. LOOP, ABANDON IN PLACE (TYP.)", (-stop_x - 32, -24), 2.0, r=1.5, dirs=("W", "SW", "NW"), layer="EX-TEXT")
    text(m, "REMOVE SPAN-WIRE SIGNAL: 4 WOOD POLES, SPAN AND TETHER WIRES,", 84, 104, 2.5, "RM-SIGNAL")
    text(m, "4 HEADS, CABINET, SERVICE AND LOOP LEAD-INS (680.79000001)", 84, 99.5, 2.5, "RM-SIGNAL")
    text(m, "EX. LOOPS (GRAY, DASHED): ABANDON IN PLACE. REMOVE THE LEAD-IN", -250, -52, 2.5, "RM-SIGNAL")
    text(m, "CABLES TO THE EX. CABINET; ABANDON THE EX. LEAD-IN CONDUIT.", -250, -56.5, 2.5, "RM-SIGNAL")
    doc.saveas(OUT / "removals.dxf")


# ------------------------------------------------------------------ signal plan
def signal(base):
    doc = new_doc()
    m = doc.modelspace()
    names20(m)
    K = SIG_K
    P = D.POLE_XY
    A = {"layer": "PR-SIG-POLE"}
    H = "PR-SIG-HEAD"
    x1, y1 = P["P1"]; x2, y2 = P["P2"]; x3, y3 = P["P3"]; x4, y4 = P["P4"]
    for n, xy in P.items():
        blk(m, "SIG_POLE", xy, "PR-SIG-POLE", K)
    fya = 1.3 * K                                         # half length of the FYA head box along the arm
    m.add_line((x1, y1), (x1, -fya), dxfattribs=A)        # EB heads, face west; arm tip under head 1 (FYA)
    m.add_line((x2, y2), (x2, fya), dxfattribs=A)         # WB heads, face east; arm tip under head 4 (FYA)
    m.add_line((x3, y3), (x3 - 35, y3), dxfattribs=A)     # NB heads, face south
    m.add_line((x4, y4), (x4 + 35, y4), dxfattribs=A)     # SB heads, face north
    heads = []
    for y, b_, n in ((0, "SIG_HEAD_FYA", "1"), (-12, "SIG_HEAD_3", "2"), (-24, "SIG_HEAD_3", "3")):
        blk(m, b_, (x1, y), H, K, 90); heads.append((n, (x1, y), "E"))
    for y, b_, n in ((0, "SIG_HEAD_FYA", "4"), (12, "SIG_HEAD_3", "5"), (24, "SIG_HEAD_3", "6")):
        blk(m, b_, (x2, y), H, K, 270); heads.append((n, (x2, y), "W"))
    for x, n in zip(D.CR_HEAD_X, ("7", "8")):
        blk(m, "SIG_HEAD_3", (x, y3), H, K, 180); heads.append((n, (x, y3), "N"))
    for x, n in zip(D.CR_HEAD_X, ("9", "10")):
        blk(m, "SIG_HEAD_3", (-x, y4), H, K, 0); heads.append((n, (-x, y4), "S"))
    for hx in (x1, x2):                                   # "FYA" reads bottom to top in both heads
        text(m, "FYA", hx, 0, 0.8 * K, H, rot=90, align="MIDDLE_CENTER")
    # radar sensors: stop-bar S1 to S4 (680.05050004) and advance A1, A2 (680.05060004), clear of the heads
    SB = D.STOPBAR_SENSOR_ARM_FT
    sensors = [("S1", (x1, y1 + SB["P1"]), 90, "PR-SIG-SENSOR", "E"), ("S2", (x2, y2 - SB["P2"]), 270, "PR-SIG-SENSOR", "W"),
               ("S3", (x3 - SB["P3"], y3), 180, "PR-SIG-SENSOR", "N"), ("S4", (x4 + SB["P4"], y4), 0, "PR-SIG-SENSOR", "S"),
               ("A1", (x1, y1 + D.ADV_SENSOR_ARM_FT), 90, "PR-SIG-DETECT-ADV", "E"),
               ("A2", (x2, y2 - D.ADV_SENSOR_ARM_FT), 270, "PR-SIG-DETECT-ADV", "W")]
    for tag, xy, rot, lay, _ in sensors:
        blk(m, "RADAR", xy, lay, K, rot)
    # pedestals: post, countdown head (deeper into the walk), APS (away from its crosswalk)
    PD = "PR-SIG-PED"
    ped_lbl = []
    for ps, (x, y) in D.PEDESTALS.items():
        if abs(x) > abs(y):          # crossing NY 990: curb is the NY 990 curb
            nc, nx = (0.0, math.copysign(1, y)), (math.copysign(1, x), 0.0)
        else:                        # crossing CR 47
            nc, nx = (math.copysign(1, x), 0.0), (0.0, math.copysign(1, y))
        blk(m, "PED_POST", (x, y), PD, K)
        face = math.degrees(math.atan2(-nc[1], -nc[0])) - 90.0     # across the crosswalk
        blk(m, "PED_HEAD", (x + 3.0 * nc[0], y + 3.0 * nc[1]), PD, K, face)        # inside the 8 ft walk
        text(m, "P", x + 3.0 * nc[0], y + 3.0 * nc[1], 0.8 * K, PD, align="MIDDLE_CENTER")   # upright at any face
        blk(m, "APS", (x + 2.8 * nx[0], y + 2.8 * nx[1]), PD, K)
        ped_lbl.append((ps.split()[0], (x + 1.6 * nx[0] + 1.6 * nc[0], y + 1.6 * nx[1] + 1.6 * nc[1])))
    # radar detection zones by lane group: NY 990 left-turn lanes (D1, D3) 0-60 ft, all other lanes 0-80 ft
    DZ = {"layer": "PR-SIG-DETECT"}
    sx_, sy_, lt, th = D.STOP_SR, D.STOP_CR, D.LT_ZONE_FT, D.STOPBAR_ZONE_FT

    def zone(x0, x1_, y0, y1_, tag=None):
        m.add_lwpolyline([(x0, y0), (x1_, y0), (x1_, y1_), (x0, y1_)], close=True, dxfattribs=DZ)

    zone(-sx_, -sx_ - lt, -6, 6); zone(-sx_, -sx_ - th, -30, -6)          # EB: D1 left, D2 through
    zone(sx_, sx_ + lt, -6, 6); zone(sx_, sx_ + th, 6, 30)                # WB: D3, D4
    zone(-6, 6, -sy_, -sy_ - th); zone(6, 18, -sy_, -sy_ - th)            # NB: D5 left, D6 through
    zone(-6, 6, sy_, sy_ + th); zone(-18, -6, sy_, sy_ + th)              # SB: D7 left, D8 through
    a0, a1 = D.ADV_ZONE
    zone(-sx_ - a0, -sx_ - a1, -30, -6); zone(sx_ + a0, sx_ + a1, 6, 30)  # advance D9 (EB), D10 (WB)
    for tag, xy in (("D1", (-sx_ - lt / 2, 3)), ("D2", (-sx_ - th / 2, -12)), ("D3", (sx_ + lt / 2, 3)),
                    ("D4", (sx_ + th / 2, 12)), ("D5", (0, -sy_ - th / 2)), ("D6", (12, -sy_ - th / 2)),
                    ("D7", (0, sy_ + th / 2)), ("D8", (-12, sy_ + th / 2))):
        text(m, tag, xy[0], xy[1], 1.8, "PR-SIG-DETECT", align="MIDDLE_CENTER")
    text(m, f"D9: ADVANCE ZONE {a0}-{a1} FT (CONTINUES WEST)", -308, -12, 1.8, "PR-SIG-DETECT")
    text(m, f"D10: ADVANCE ZONE {a0}-{a1} FT (CONTINUES EAST)", 308, 12, 1.8, "PR-SIG-DETECT", align="MIDDLE_RIGHT")
    # cabinet, service, pullboxes
    blk(m, "CABINET", D.CABINET_XY, "PR-SIG-CABINET")
    blk(m, "SERVICE", D.SERVICE_XY, "PR-SERVICE", 1.5)
    for n, p in D.PULLBOXES.items():
        blk(m, "PULLBOX", p, "PR-PULLBOX", K)
    C = {"layer": "PR-CONDUIT-SIG"}
    PBH = (1.1 * K, 0.75 * K)                                    # pullbox half width and half depth

    def pb_edge(c, toward):
        """Where the conduit from pullbox center c toward `toward` crosses the pullbox outline."""
        dx_, dy_ = toward[0] - c[0], toward[1] - c[1]
        L_ = math.hypot(dx_, dy_)
        ux_, uy_ = dx_ / L_, dy_ / L_
        t_ = min(PBH[0] / abs(ux_) if abs(ux_) > 1e-9 else 1e9, PBH[1] / abs(uy_) if abs(uy_) > 1e-9 else 1e9)
        return (c[0] + ux_ * t_, c[1] + uy_ * t_)

    def conduit(a_xy, b_xy, a_pb=False, b_pb=False):            # conduits stop at the pullbox outlines
        m.add_line(pb_edge(a_xy, b_xy) if a_pb else a_xy, pb_edge(b_xy, a_xy) if b_pb else b_xy, dxfattribs=C)

    for a_, b_, n in D.SIG_EDGES:
        conduit(D.NODES[a_], D.NODES[b_], a_ in D.PULLBOXES, b_ in D.PULLBOXES)
    for p, pb in D.POLE_PB.items():
        conduit(D.NODES[pb], P[p], True)
    for ps, pb in D.PEDESTAL_PB.items():
        conduit(D.NODES[pb], D.PEDESTALS[ps], True)
    cx, cy = D.CABINET_XY
    conduit((cx, cy - 1.5), D.NODES["PB-C"], False, True)       # cabinet to PB-C, (2) 3 in.
    m.add_line((cx + 1.5, cy + 1.5), D.SPARE_END, dxfattribs=C)  # spare 2 in. for communications, to the ROW line
    m.add_line((D.SERVICE_XY[0] - 1.5, D.SERVICE_XY[1]), (cx + 2.5, cy), dxfattribs=C)   # service pedestal to cabinet, 2 in.
    for a_, b_ in D.CROSSINGS:                                   # road crossings by trenchless method
        if a_ in D.PULLBOXES and b_ in D.PULLBOXES:
            bore(m, D.NODES[a_], D.NODES[b_], half=1.0, box=PBH)       # 2 ft band, clear of the CR 47 arm heads
    ux, uy = D.UTIL_POLE_XY
    m.add_line((ux - 1.5, uy), (D.SERVICE_XY[0] + 1.5, D.SERVICE_XY[1]), dxfattribs={"layer": "EX-UTIL"})
    # labels: fixed ones first, then the placer for the rest
    ex = D.PULLBOXES["PB-1"][0]
    ny = D.PULLBOXES["PB-3"][1]
    text(m, '(2) 3 IN. RPC, TRENCHLESS', ex - 3.6, 2.5, 1.8, rot=90)
    text(m, '(2) 3 IN. RPC, TRENCHLESS', -ex + 3.6, 2.5, 1.8, rot=90)
    text(m, '(2) 3 IN. RPC, TRENCHLESS', -16, ny - 3.6, 1.8)
    text(m, '(1) 3 IN. RPC, TRENCHLESS', 0, -ny + 6.3, 1.8, align="MIDDLE_CENTER")   # PB-4 to PB-8, ground wire only;
    text(m, '(GROUND LOOP)', 0, -ny + 3.6, 1.8, align="MIDDLE_CENTER")              # two lines fit between the curbs
    pl = Placer([base, doc], window=WIN20, stroke=0.3)
    pl.keepout = [(x - PBH[0], y - PBH[1], x + PBH[0], y + PBH[1]) for x, y in D.PULLBOXES.values()]
    feeds = [sg for e in m if e.dxf.layer == "PR-CONDUIT-SIG" for sg in _segs(doc, e)]   # pole tag leaders stay off these
    # the baseline breaks at the FYA heads 1 and 4 (on y = 0), including their mounting stubs
    baseline(m, pl, -306, 306, 50, 100, 1.8, skip=((x2 - 1.8, x2 + 3.6), (x1 - 3.6, x1 + 1.8)))
    for n, xy, d in heads:
        d = {"1": "N", "4": "S"}.get(n, d)       # heads 1 and 4 are on the baseline; their arm comes from the other side
        pl.place(m, n, xy, 2.0, r=1.6 if d in "EW" else (3.6 if n in ("1", "4") else 3.0), dirs=(d,), steps=(0, 0.8, 1.6, 2.6, 4))
    for tag, xy, rot, lay, d in sensors:
        pl.place(m, tag, xy, 1.8, r=1.6, dirs=(d,), layer=lay if lay == "PR-SIG-DETECT" else "PR-SIG-DETECT",
                 steps=(0, 0.8, 1.6, 2.6, 4))
    for n, xy in P.items():                               # a leader when the tag sits away from its pole
        pl.place(m, n, xy, 2.5, r=3.4, leader=1.0 * K + 0.4, leader_clear=feeds, steps=(0, 1.5, 3, 5, 8, 11))
    for tag, xy in ped_lbl:
        pl.place(m, tag, xy, 1.8, r=3.4)
    for n, p in D.PULLBOXES.items():
        pl.place(m, n, p, 1.8, r=3.2, dirs=("E", "W", "N", "S", "NE", "NW", "SE", "SW") if n != "PB-3" else ("E", "NE", "N"))
    pl.place(m, "CONTROLLER\nCABINET ON\nCONCRETE BASE", D.CABINET_XY, 2.0, r=3.2, dirs=("NW", "N", "W", "SW"))
    pl.place(m, "120/240 V, 60 A SERVICE, METER PEDESTAL", D.SERVICE_XY, 2.0, r=2.2, dirs=("SE", "S", "E"))
    pl.place(m, "EX. UTILITY POLE; SERVICE LATERAL BY UTILITY", D.UTIL_POLE_XY, 2.0, r=2.2, dirs=("E", "NE", "SE"))
    pl.place(m, 'SPARE 2 IN. RPC (COMM.),\nCAPPED AT THE ROW LINE', D.SPARE_END, 1.8, r=2.0, dirs=("NE", "E", "N", "NW"))
    doc.saveas(OUT / "signal.dxf")


# ------------------------------------------------------------------ lighting plan
def bore(m, a, b, off=(0.0, 0.0), half=1.5, box=(0.0, 0.0), layer="PR-CONDUIT-BORE"):
    """Trenchless crossing (680.5301): outline 3 ft wide around the conduit, from pullbox edge to pullbox edge
    (box = pullbox half width and half depth). The pay length is the pullbox-to-pullbox length."""
    L0 = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L0, (b[1] - a[1]) / L0
    t = min(box[0] / abs(ux) if abs(ux) > 1e-9 else 1e9, box[1] / abs(uy) if abs(uy) > 1e-9 else 1e9) if any(box) else 0.0
    ax, ay = a[0] + off[0] + ux * t, a[1] + off[1] + uy * t
    bx, by = b[0] + off[0] - ux * t, b[1] + off[1] - uy * t
    L = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / L * half, (bx - ax) / L * half
    m.add_lwpolyline([(ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny)],
                     close=True, dxfattribs={"layer": layer})


def ltg_offset(a, b):
    """Lighting conduit is drawn 1.5 ft beside its trench line, on the side away from the road. Mainly north-south
    runs shift sideways only and mainly east-west runs up or down only, so each still runs box to box."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    ox, oy = (math.copysign(1.5, mx) if abs(mx) > 1 else 1.5, math.copysign(1.5, my) if abs(my) > 1 else 1.5)
    dx, dy = abs(b[0] - a[0]), abs(b[1] - a[1])
    if dy > 2 * dx:
        return (ox, 0.0)
    if dx > 2 * dy:
        return (0.0, oy)
    return (ox, oy)


WIN40 = (-600.0, -330.0, 600.0, 330.0)


def lighting(base):
    doc = new_doc()
    m = doc.modelspace()
    names40(m)
    K = LTG_K
    # signal equipment for reference (gray; paid on the signal plan)
    RF = {"layer": "PR-REF-SIG"}
    arm = {"P1": (0, 45), "P2": (0, -45), "P3": (-35, 0), "P4": (35, 0)}
    for n, (x, y) in D.POLE_XY.items():
        m.add_circle((x, y), 2.0, dxfattribs=RF)
        m.add_line((x, y), (x + arm[n][0], y + arm[n][1]), dxfattribs=RF)
    for n, (x, y) in D.PULLBOXES.items():
        m.add_lwpolyline([(x - 2.2, y - 1.5), (x + 2.2, y - 1.5), (x + 2.2, y + 1.5), (x - 2.2, y + 1.5)],
                         close=True, dxfattribs=RF)
    cx, cy = D.CABINET_XY
    m.add_lwpolyline([(cx - 2.5, cy - 1.5), (cx + 2.5, cy - 1.5), (cx + 2.5, cy + 1.5), (cx - 2.5, cy + 1.5)],
                     close=True, dxfattribs=RF)
    sx, sy = D.SERVICE_XY
    blk(m, "SERVICE", (sx, sy), "PR-REF-SIG", 2.0)          # meter pedestal, the legend symbol in gray
    for a_, b_ in D.CROSSINGS:                              # signal bores, which also carry the lighting conduit
        if a_ in D.PULLBOXES and b_ in D.PULLBOXES:
            bore(m, D.NODES[a_], D.NODES[b_], half=1.0, box=(2.2, 1.5), layer="PR-REF-SIG")
    # light standards: L1 to L4 on the corner returns, arm toward the intersection center;
    # L5 to L8 along NY 990, arm square to the road
    lum_lbl = []
    for l in D.LUMINAIRES:
        tag = l.name.split()[0]
        blk(m, "LTG_POLE", (l.x, l.y), "PR-LTG-POLE", K)
        if abs(l.x) < 100:
            k = D.ARM_FT / math.hypot(l.x, l.y)
            ex, ey = l.x - l.x * k, l.y - l.y * k
        else:
            ex, ey = l.x, l.y - math.copysign(D.ARM_FT, l.y)
        m.add_line((l.x, l.y), (ex, ey), dxfattribs={"layer": "PR-LTG-POLE"})
        ang = math.degrees(math.atan2(ey - l.y, ex - l.x))
        blk(m, "LUMINAIRE", (ex, ey), "PR-LTG-POLE", K, ang)
        lum_lbl.append((f"{tag} {int(l.watts)} W ({l.circuit})", (l.x, l.y)))
    C = {"layer": "PR-CONDUIT-LTG"}
    drawn, bores = set(), []
    for ckt, edges in D.LTG_EDGES.items():
        for a_, b_ in edges:
            if (a_, b_) in drawn:
                continue
            drawn.add((a_, b_))
            pa, pb = D.NODES[a_], D.NODES[b_]
            if a_ == "SVC":       # from the pedestal edge straight to PB-C, both circuits in one conduit
                L0 = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
                ux, uy = (pb[0] - pa[0]) / L0, (pb[1] - pa[1]) / L0
                t = min(2.0 / abs(ux), 2.0 / abs(uy))
                m.add_line((pa[0] + ux * t, pa[1] + uy * t), pb, dxfattribs=C)
                continue
            # road crossings: the conduit runs down the middle of its bore (the gray signal bores carry it too)
            o = (0.0, 0.0) if D.is_crossing(a_, b_) else ltg_offset(pa, pb)
            start = pa if a_ == "PB-C" else (pa[0] + o[0], pa[1] + o[1])     # PB-C runs leave from the box center
            m.add_line(start, (pb[0] + o[0], pb[1] + o[1]), dxfattribs=C)
            if D.is_crossing(a_, b_) and a_ in D.LTG_PULLBOXES and b_ in D.LTG_PULLBOXES:
                bore(m, pa, pb, o, box=(1.1 * K, 0.75 * K), layer="PR-LTG-BORE")
                bores.append((pa[0] + o[0], 0.0))
    for n, p in D.LTG_PULLBOXES.items():
        blk(m, "PULLBOX", p, "PR-LTG-PULLBOX", K)
    for n, xy in D.LIGHT_POLE_XY.items():
        node = next(l.node for l in D.LUMINAIRES if l.name.startswith(n))
        m.add_line(D.NODES[node], xy, dxfattribs=C)
    pl = Placer([base, doc], ts=1.8, window=WIN40, stroke=0.5)
    LBH = (1.1 * K, 0.75 * K)
    pl.keepout = ([(x - 2.2, y - 1.5, x + 2.2, y + 1.5) for x, y in D.PULLBOXES.values()] +
                  [(x - LBH[0], y - LBH[1], x + LBH[0], y + LBH[1]) for x, y in D.LTG_PULLBOXES.values()])
    # 1" = 40': only 6 ft (0.15 in.) between the baseline and the lane lines, so short ticks and a tight pad
    baseline(m, pl, -XMAX, XMAX, 50, 100, 1.8, k=1.8, tag_at=325.0, lbl_lim=500, r=1.0, tk=0.8, pad=0.15)
    # gray signal pullbox tags first, close to their boxes (the lighting location table is "fed from" them);
    # the gray poles are not tagged here (sheet 05)
    for n, (x, y) in D.PULLBOXES.items():
        pl.place(m, n, (x, y), 1.8, r=2.8, layer="PR-REF-SIG", pad=0.45, steps=(0, 1, 2, 3.5, 5, 8, 12),
                 dirs=("E", "W", "N", "S", "NE", "NW", "SE", "SW"), leader=2.7)
    away = {"NE": ("NE", "N", "E"), "SE": ("SE", "S", "E"), "NW": ("NW", "N", "W"), "SW": ("SW", "S", "W")}
    for (s_, xy), l in zip(lum_lbl, D.LUMINAIRES):
        corner = l.name.split()[1] if abs(l.x) < 100 else None
        if corner:     # crowded corner returns: label out past the sidewalk, with a leader to the light standard
            pl.place(m, s_, xy, 2.0, r=10.0, dirs=away[corner], steps=(0, 3, 6, 10, 14, 19, 25), leader=0.9 * K + 0.6,
                     pad=0.2)
        else:          # beside the pole in the sidewalk band, clear of the lighting pullbox behind it
            pl.place(m, s_, (xy[0], math.copysign(D.SR_HALF + D.SIDEWALK_W / 2, xy[1])), 2.0, r=4.6,
                     dirs=("E", "W", "N", "S", "NE", "NW", "SE", "SW"))
    for n, p in D.LTG_PULLBOXES.items():
        pl.place(m, n, p, 1.8, r=4.5)
    for bx_, _ in bores:     # horizontal, behind the curb on the outer side of each crossing, leader to the bore
        pl.place(m, '2 IN. RPC, TRENCHLESS', (bx_, D.SR_HALF + D.SIDEWALK_W / 2 + 0.2), 1.5, r=2.5, leader=0.6,
                 dirs=("E", "NE") if bx_ > 0 else ("W", "NW"), steps=(0, 1, 2, 4, 7, 10))
    pl.place(m, "EX. UTILITY POLE", D.UTIL_POLE_XY, 1.8, r=2.2, dirs=("E", "NE", "N", "SE"), layer="EX-UTIL")
    pl.place(m, "SIGNAL\nCABINET", D.CABINET_XY, 1.8, r=3.0, layer="PR-REF-SIG", dirs=("N", "W", "NW"))
    svc = pl.place(m, "SERVICE PEDESTAL: METER, 60 A MAIN, CKT A AND B BREAKERS, CONTACTOR, PHOTOCELL",
                   (sx, sy), 1.8, r=7.0, dirs=("E", "NE", "SE"))
    ld = ((sx + 2.0, sy), (svc[0] - 0.6, (svc[1] + svc[3]) / 2))
    m.add_line(*ld, dxfattribs={"layer": "PR-TEXT"})   # leader to the pedestal
    pl.segs.append(ld)
    pl.place(m, 'TO PB-C: CKT A + B, 4#8 + #6 G IN 2 IN. RPC', ((sx + D.NODES["PB-C"][0]) / 2, (sy + D.NODES["PB-C"][1]) / 2),
             1.8, r=2.4, dirs=("SE", "E", "S"), steps=(0, 1.5, 3, 5, 8, 12, 16))
    pl.place(m, 'CIRCUIT A: 2#8 + #6 G IN 2 IN. RPC', (-310, 51.5), 2.2, r=2.0, dirs=("N", "S"))
    pl.place(m, 'CIRCUIT B: 2#8 + #6 G IN 2 IN. RPC', (310, -51.5), 2.2, r=2.0, dirs=("S", "N"))
    doc.saveas(OUT / "lighting.dxf")


def main():
    OUT.mkdir(exist_ok=True)
    base = basemap()
    removals(base); signal(base); lighting(base)
    for f in sorted(OUT.glob("*.dxf")):
        doc = ezdxf.readfile(f)
        print(f.name, len(doc.modelspace()), "entities")


if __name__ == "__main__":
    main()
