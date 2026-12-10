"""Convert the design DXFs into JSON element lists for the MicroStation builder (build_design.py).

Each design file gets: levels, cell definitions (from the DXF blocks) and elements in survey feet.
Cells and conduit carry the NYSDOT pay item they are measured under, which the builder writes as an
Item Type on the element.
"""
import json, math, sys
from pathlib import Path
import ezdxf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "calcs"))
import design as D  # noqa: E402

OUT = Path(__file__).resolve().parent / "json"

# level: (MicroStation color index, weight, line style number, description)
LEVELS = {
    "EX-ROW": (9, 0, 4, "Existing right of way"),
    "EX-CURB": (9, 1, 0, "Existing curb and edge of pavement"),
    "EX-LANE-LINE": (9, 0, 2, "Existing lane lines"),
    "EX-PVMT-MARK": (9, 1, 0, "Existing stop bars, crosswalks, edge lines"),
    "EX-TEXT": (9, 0, 0, "Existing conditions labels"),
    "EX-SIDEWALK": (9, 0, 0, "Existing sidewalk and curb ramps"),
    "EX-UTIL": (9, 0, 0, "Existing utility pole and service lateral (by the utility)"),
    "RM-SIGNAL": (3, 2, 0, "Signal equipment to be removed"),
    "AB-LOOP": (9, 1, 2, "Existing inductive loops, abandoned in place"),
    "PR-SIG-POLE": (1, 3, 0, "Proposed mast-arm poles and arms"),
    "PR-SIG-HEAD": (1, 2, 0, "Proposed vehicle signal heads"),
    "PR-SIG-PED": (1, 2, 0, "Proposed pedestrian heads, APS, pedestals"),
    "PR-SIG-DETECT": (2, 1, 3, "Proposed radar detection zones and sensors"),
    "PR-SIG-DETECT-ADV": (2, 1, 0, "Proposed advance radar sensors"),
    "PR-SIG-SENSOR": (2, 1, 0, "Proposed stop-bar radar sensors"),
    "PR-SIG-CABINET": (1, 2, 0, "Proposed controller cabinet"),
    "PR-CONDUIT-SIG": (1, 2, "NYS Signal Conduit", "Proposed signal conduit"),
    "PR-PULLBOX": (1, 2, 0, "Proposed signal pullboxes (680.510601)"),
    "PR-LTG-PULLBOX": (6, 2, 0, "Proposed lighting pullboxes (670.3006)"),
    "PR-LTG-POLE": (6, 3, 0, "Proposed light standards, arms, luminaires"),
    "PR-CONDUIT-LTG": (6, 2, "NYS Lighting Conduit", "Proposed lighting conduit"),
    "PR-SERVICE": (1, 2, 0, "Proposed electric service (meter pedestal)"),
    "PR-CONDUIT-BORE": (1, 1, 0, "Proposed trenchless signal conduit crossings (680.5301)"),
    "PR-LTG-BORE": (6, 1, 0, "Proposed trenchless lighting conduit crossings (680.5301)"),
    "PR-REF-SIG": (8, 0, 0, "Signal equipment shown for reference on the lighting plan (not paid there)"),
    "PR-TEXT": (0, 0, 0, "Proposed labels"),
    "PR-BASELINE": (0, 0, 7, "NY 990 baseline and stationing"),
}

Q = {}
import csv
for r in csv.DictReader(open(ROOT / "calcs/out/quantities.csv")):
    Q[r["item"]] = (r["description"], r["unit"])

SIG_POLE_ITEM = {"P1": "680.621845", "P2": "680.621845", "P3": "680.621835", "P4": "680.621835"}


def conduit_runs():
    """Every conduit run in the calculation, with its drawn end points and pay quantity (ft x conduits)."""
    N, runs = D.NODES, []
    sig = D.SIGNAL_CONDUIT
    for a_, b_, n in D.SIG_EDGES:
        runs.append(("sig", N[a_], N[b_], sig[f"{a_} to {b_}"]))
    for p, pb in D.POLE_PB.items():
        runs.append(("sig", N[pb], D.POLE_XY[p], sig[f"{pb} to {p} base"]))
    for ps, pb in D.PEDESTAL_PB.items():
        runs.append(("sig", N[pb], D.PEDESTALS[ps], sig[f"{pb} to {ps}"]))
    runs.append(("sig", D.CABINET_XY, N["PB-C"], sig["Cabinet to PB-C"]))
    runs.append(("sig", D.CABINET_XY, D.SPARE_END, sig["Spare communications conduit, cabinet to ROW line"]))
    runs.append(("sig", D.SERVICE_XY, D.CABINET_XY, sig["Service pedestal to cabinet"]))
    ltg = D.LIGHT_CONDUIT
    seen = set()
    for ckt, edges in D.LTG_EDGES.items():
        for a_, b_ in edges:
            if (a_, b_) not in seen:
                seen.add((a_, b_))
                runs.append(("ltg", N[a_], N[b_], ltg[f"{a_} to {b_}"]))
    for n, xy in D.LIGHT_POLE_XY.items():
        node = next(l.node for l in D.LUMINAIRES if l.name.startswith(n))
        runs.append(("ltg", N[node], xy, ltg[f"{node} to {n} base"]))
    return runs


RUNS = conduit_runs()


def conduit_item(kind, p0, p1):
    """Match a drawn conduit line to its run (lighting lines are drawn 1.5 ft beside the trench)."""
    def near(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1]) < 3.0   # ends stop at pullbox outlines or sit 1.5 ft aside
    for k, a, b, (ft, n, size) in RUNS:
        if k == kind and ((near(p0, a) and near(p1, b)) or (near(p0, b) and near(p1, a))):
            if kind == "ltg":
                return "670.2602", ft * n
            return ("680.520708" if size == "3in" else "680.520706"), ft * n
    return None, 0


def nearest_pole(x, y):
    return min(D.POLE_XY, key=lambda n: math.hypot(D.POLE_XY[n][0] - x, D.POLE_XY[n][1] - y))


def item_for(block, layer, x, y, fname):
    if layer == "PR-REF-SIG":          # signal equipment shown for reference on the lighting plan: paid on sheet 05
        return None, 0
    if layer.startswith("RM-"):
        return "680.79000001", 1
    if block == "SIG_POLE":
        return SIG_POLE_ITEM[nearest_pole(x, y)], 1
    if block == "SIG_HEAD_3":
        return "680.810601", 3
    if block == "SIG_HEAD_FYA":
        return "680.810601", 4
    if block == "PED_HEAD":
        return "680.815002", 1
    if block == "APS":
        return "680.8151", 1
    if block == "PED_POST":
        return "680.670802", 1
    if block == "PULLBOX":
        return ("670.3006" if fname == "lighting" else "680.510601"), 1
    if block == "CABINET":
        return "680.80149305", 1
    if block == "SERVICE":
        return "680.94000008", 1
    if block == "RADAR":
        # the stop-bar system is one pay unit spread over its four approach sensors
        return ("680.05060004", 1) if layer == "PR-SIG-DETECT-ADV" else ("680.05050004", 0.25)
    if block == "LTG_POLE":
        return "670.1540", 1
    if block == "LUMINAIRE":
        return (D.LUM_ITEM["Type III"] if math.hypot(x, y) < 120 else D.LUM_ITEM["Type II"]), 1
    return None, 0


def ent(e):
    t = e.dxftype()
    L = e.dxf.layer
    if t == "LINE":
        return {"t": "line", "lv": L, "p": [[e.dxf.start.x, e.dxf.start.y], [e.dxf.end.x, e.dxf.end.y]]}
    if t == "ARC":
        return {"t": "arc", "lv": L, "c": [e.dxf.center.x, e.dxf.center.y], "r": e.dxf.radius,
                "a0": e.dxf.start_angle, "a1": e.dxf.end_angle}
    if t == "CIRCLE":
        return {"t": "circle", "lv": L, "c": [e.dxf.center.x, e.dxf.center.y], "r": e.dxf.radius}
    if t == "LWPOLYLINE":
        return {"t": "shape" if e.closed else "lstr", "lv": L, "p": [[p[0], p[1]] for p in e.get_points()]}
    if t == "TEXT":
        al = e.get_align_enum().name if hasattr(e, "get_align_enum") else "LEFT"
        p = e.dxf.align_point if e.dxf.hasattr("align_point") and al not in ("LEFT",) else e.dxf.insert
        return {"t": "text", "lv": L, "p": [p.x, p.y], "h": e.dxf.height, "rot": e.dxf.rotation,
                "s": e.dxf.text, "j": al}
    return None


def export(name):
    doc = ezdxf.readfile(ROOT / "dxf" / f"{name}.dxf")
    cells = {}
    for b in doc.blocks:
        if b.name.startswith("*"):
            continue
        items = [x for x in (ent(e) for e in b) if x]
        if items:
            cells[b.name] = items
    els = []
    for e in doc.modelspace():
        if e.dxftype() == "INSERT":
            x, y = e.dxf.insert.x, e.dxf.insert.y
            it, q = item_for(e.dxf.name, e.dxf.layer, x, y, name)
            d = {"t": "cell", "lv": e.dxf.layer, "name": e.dxf.name, "p": [x, y], "rot": e.dxf.rotation,
                 "scale": e.dxf.xscale}
            if it:
                d["item"] = {"PayItem": it, "Description": Q[it][0], "Unit": Q[it][1], "Quantity": q}
            els.append(d)
        else:
            d = ent(e)
            if not d:
                continue
            if d["t"] == "text" and name == "lighting":
                d["h"] *= 1.8   # lighting plan prints at 1" = 40'

            if d["lv"] in ("PR-CONDUIT-BORE", "PR-LTG-BORE") and d["t"] == "shape":
                # the outline stops at the pullbox edges; the pay length is pullbox to pullbox (D.CROSSINGS)
                pts = d["p"]
                mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
                N = D.NODES
                a_, b_ = min(D.CROSSINGS, key=lambda e: math.hypot((N[e[0]][0] + N[e[1]][0]) / 2 - mx,
                                                                   (N[e[0]][1] + N[e[1]][1]) / 2 - my))
                ft = round(D.edge_len(a_, b_))
                d["item"] = {"PayItem": "680.5301", "Description": Q["680.5301"][0], "Unit": "LF", "Quantity": ft}
            if d["lv"] in ("PR-CONDUIT-SIG", "PR-CONDUIT-LTG") and d["t"] == "line":
                it, q = conduit_item("sig" if d["lv"] == "PR-CONDUIT-SIG" else "ltg", *d["p"])
                if it:
                    d["item"] = {"PayItem": it, "Description": Q[it][0], "Unit": "LF", "Quantity": q}
                else:
                    print("  conduit line not matched to a run:", d["p"])
            els.append(d)
    cells = {k: v for k, v in cells.items() if any(d.get("name") == k for d in els)}
    used = {d["lv"] for d in els} | {c["lv"] for v in cells.values() for c in v}
    out = {"file": name, "levels": {k: v for k, v in LEVELS.items() if k in used or name != "basemap"},
           "cells": cells, "elements": els}
    (OUT / f"{name}.json").write_text(json.dumps(out))
    print(name, len(els), "elements,", len(cells), "cells")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for n in ("basemap", "removals", "signal", "lighting"):
        export(n)
