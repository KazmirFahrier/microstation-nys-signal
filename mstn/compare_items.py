"""Compare the Item Type quantities read out of the MicroStation design files (mstn/out/items_*.csv,
written by item_report.py inside MicroStation) with the calculated pay quantities
(calcs/out/quantities.csv). Writes calcs/out/item_type_check.md.

MODEL_ITEMS lists every pay item that must be carried on the models, with the model that carries it. The
check fails (exit status 1) when any of them has no tagged elements, is tagged in the wrong model, or differs
from the calculated quantity, and when the models carry a pay item that is not on this list or not in the
estimate. So a drawing revision that drops or retags elements cannot pass silently. The tagged quantities
are calculated in calcs/design.py: the check proves the models and the estimate agree, not the lengths."""
import csv, collections, pathlib, sys

root = pathlib.Path(__file__).resolve().parent.parent

# Pay item -> the design model(s) whose elements carry it (the model names item_report.py writes).
MODEL_ITEMS = {
    "680.79000001": "Removals",        # remove existing signal, lump sum spread over the removed elements
    "680.510601": "Signal Plan",       # pullboxes
    "680.520708": "Signal Plan",       # 3 in. RPC
    "680.520706": "Signal Plan",       # 2 in. RPC
    "680.5301": "Signal Plan, Lighting Plan",   # trenchless crossings: signal bores and the lighting-only bores
    "680.621845": "Signal Plan",       # mast-arm poles, 45 ft arm
    "680.621835": "Signal Plan",       # mast-arm poles, 35 ft arm
    "680.670802": "Signal Plan",       # pedestal poles
    "680.810601": "Signal Plan",       # signal sections
    "680.815002": "Signal Plan",       # pedestrian signal modules
    "680.8151": "Signal Plan",         # accessible pedestrian signals
    "680.05050004": "Signal Plan",     # stop-bar radar system
    "680.05060004": "Signal Plan",     # advance radar sensors
    "680.80149305": "Signal Plan",     # controller cabinet
    "680.94000008": "Signal Plan",     # electric service
    "670.1540": "Lighting Plan",       # light standards
    "670.01101302": "Lighting Plan",   # Type III luminaires, corners
    "670.01100302": "Lighting Plan",   # Type II luminaires, NY 990 approaches
    "670.2602": "Lighting Plan",       # lighting conduit
    "670.3006": "Lighting Plan",       # lighting pullboxes
}

model = collections.defaultdict(float)
count = collections.Counter()
where = collections.defaultdict(set)
files = sorted((root / "mstn" / "out").glob("items_*.csv"))
for f in files:
    for r in csv.DictReader(open(f)):
        model[r["PayItem"]] += float(r["Quantity"] or 0)
        count[r["PayItem"]] += 1
        where[r["PayItem"]].add(r["Model"])
calc = {r["item"]: r for r in csv.DictReader(open(root / "calcs/out/quantities.csv"))}

problems = []
for item, m in MODEL_ITEMS.items():
    if item not in calc:
        problems.append(f"{item}: expected on the {m} model but not in the calculated quantities")
    if count[item] == 0:
        problems.append(f"{item}: no tagged elements in the models (expected on the {m} model)")
    elif where[item] != set(m.split(", ")):
        problems.append(f"{item}: tagged in {', '.join(sorted(where[item]))}, expected in {m}")
for item in sorted(set(model) - set(MODEL_ITEMS)):
    problems.append(f"{item}: tagged in the models ({count[item]} elements) but not on the expected list"
                    + ("" if item in calc else " and not in the estimate"))

L = ["# Item Type quantity check", "",
     "Pay quantities read from the Item Types on the elements of the MicroStation design models",
     f"({', '.join(f.stem.replace('items_', '').replace('_', ' ') for f in files)}), compared with the",
     "calculated quantities in `calcs/out/quantities.csv` that the estimate prices. The "
     f"{len(MODEL_ITEMS)} items carried on the models are listed in `mstn/compare_items.py`; a missing, "
     "misplaced or extra tag fails the check.", "",
     "| Item | Description | Unit | Model | Tagged elements | Model quantity | Calculated | Check |",
     "|---|---|---|---|---:|---:|---:|---|"]
ok = bad = 0
for item, r in calc.items():
    q = float(r["quantity"])
    if item in MODEL_ITEMS:
        if count[item] == 0:
            good, mq = False, "none"
        elif r["unit"] == "LS":
            good, mq = True, f"{count[item]} elements, 1 LS"
        else:
            good, mq = abs(model[item] - q) < 0.01, f"{model[item]:,.2f}".rstrip("0").rstrip(".")
        if not good and count[item]:
            problems.append(f"{item}: model {mq}, calculated {q:g}")
        ok += good; bad += not good
        L.append(f"| {item} | {r['description']} | {r['unit']} | {MODEL_ITEMS[item]} | {count[item]} | {mq} | "
                 f"{q:g} | {'matches' if good else 'DIFFERS' if count[item] else 'MISSING'} |")
    else:
        L.append(f"| {item} | {r['description']} | {r['unit']} | | 0 | | {q:g} | from schedules and calcs |")
L += ["", f"{ok} of {len(MODEL_ITEMS)} pay items carried on the models match; {bad} differ or are missing; "
      f"{sum(1 for i in calc if i not in MODEL_ITEMS)} come from the schedules and calculations "
      "(cable, signal modules, foundations, conductors) rather than from single plan elements.", "",
      "Conduit lines carry the run length times the number of conduits in the trench, plus the riser",
      "allowance used in the calculation. The stop-bar radar system is one pay unit spread over its four",
      "approach sensors (0.25 each). The removals lump sum is tagged on each element it covers."]
if problems:
    L += ["", "## Problems", ""] + [f"- {p}" for p in problems]
out = root / "calcs/out/item_type_check.md"
out.write_text("\n".join(L) + "\n")
print(out, f"{ok} match, {bad} differ or missing, {len(problems)} problems")
for p in problems:
    print("  " + p)
sys.exit(1 if problems else 0)
