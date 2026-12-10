"""Compare the Item Type quantities read out of the MicroStation design files (mstn/out/items_*.csv,
written by item_report.py inside MicroStation) with the calculated pay quantities
(calcs/out/quantities.csv). Writes calcs/out/item_type_check.md."""
import csv, collections, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
model = collections.defaultdict(float)
count = collections.Counter()
files = sorted((root / "mstn" / "out").glob("items_*.csv"))
for f in files:
    for r in csv.DictReader(open(f)):
        model[r["PayItem"]] += float(r["Quantity"] or 0)
        count[r["PayItem"]] += 1
calc = {r["item"]: r for r in csv.DictReader(open(root / "calcs/out/quantities.csv"))}
L = ["# Item Type quantity check", "",
     "Pay quantities read from the Item Types on the elements of the MicroStation design models",
     f"({', '.join(f.stem.replace('items_', '').replace('_', ' ') for f in files)}), compared with the",
     "calculated quantities in `calcs/out/quantities.csv` that the estimate prices.", "",
     "| Item | Description | Unit | Tagged elements | Model quantity | Calculated | Check |",
     "|---|---|---|---:|---:|---:|---|"]
ok = bad = 0
for item, r in calc.items():
    q = float(r["quantity"])
    if item in model:
        m = model[item]
        if r["unit"] == "LS":
            good, mq = count[item] > 0, f"{count[item]} elements, 1 LS"
        else:
            good, mq = abs(m - q) < 0.01, f"{m:,.2f}".rstrip("0").rstrip(".")
        ok += good; bad += not good
        L.append(f"| {item} | {r['description']} | {r['unit']} | {count[item]} | {mq} | {q:g} | {'matches' if good else 'DIFFERS'} |")
    else:
        L.append(f"| {item} | {r['description']} | {r['unit']} | 0 | | {q:g} | from schedules and calcs |")
L += ["", f"{ok} pay items are measured on the model and match; {bad} differ; "
      f"{sum(1 for i in calc if i not in model)} come from the schedules and calculations "
      "(cable, signal modules, foundations, conductors) rather than from single plan elements.", "",
      "Conduit lines carry the run length times the number of conduits in the trench, plus the riser",
      "allowance used in the calculation. The stop-bar radar system is one pay unit spread over its four",
      "approach sensors (0.25 each). The removals lump sum is tagged on each element it covers."]
out = root / "calcs/out/item_type_check.md"
out.write_text("\n".join(L) + "\n")
print(out, f"{ok} match, {bad} differ")
