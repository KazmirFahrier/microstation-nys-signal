"""Price calcs/out/quantities.csv from NYSDOT bid history (Pay Item Catalog bid-history API).

For each item: statewide quantity-weighted average of the low (rank 1) bids let between
START and END, the same basis as NYSDOT's Weighted Average Item Price Report. Raw responses
are cached in data/bid_history/ so the estimate can be rebuilt offline.

Run:  python3 calcs/price.py
"""
from __future__ import annotations

import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "bid_history"
OUT = ROOT / "calcs" / "out"
START, END = "12/01/2023", "12/09/2026"
API = "https://pic.dot.ny.gov/pic-api/RefItems/PICUSCustomaryBidHistory"
CONTINGENCY = 0.10
# Items whose bid history in the window is too thin to price; unit price and reason shown in the estimate.
OVERRIDES = {
    "680.80149305": (17500.00, "only one low bid in the window ($3,210, I-81 contract, likely partial); "
                     "priced at the 2021 Region 5 low bid for a full controller and cabinet"),
    "670.01111302": (1000.00, "no low bids in the window; priced from the next size up, 670.01120302 "
                     "(181-190 W), weighted average $1,000 over 6 contracts"),
}
MOBILIZATION = 0.04  # item 619.01-style mobilization allowance as a percentage


def money(s) -> float:
    return float(str(s).replace("$", "").replace(",", "")) if s not in (None, "", "NA") else 0.0


def fetch(item: str):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"{item}.json"
    if f.exists():
        return json.loads(f.read_text())
    q = urllib.parse.urlencode({"itemNumber": item, "startDate": START, "endDate": END})
    req = urllib.request.Request(f"{API}?{q}", headers={"User-Agent": "portfolio-estimate/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.loads(r.read().decode())
    if not isinstance(data, list):
        raise RuntimeError(f"{item}: unexpected response {str(data)[:200]}")
    f.write_text(json.dumps(data, indent=1))
    time.sleep(0.5)
    return data


def weighted(data):
    qty = ext = 0.0
    n = 0
    contracts = set()
    for region in data or []:
        for rec in region.get("records", []):
            if rec.get("bidRank") not in (1, "1"):
                continue
            q = float(rec.get("btoqty") or 0)
            if q <= 0:
                continue
            qty += q
            ext += money(rec.get("btxtamt"))
            n += 1
            contracts.add(rec.get("contid"))
    return (ext / qty if qty else None), qty, len(contracts)


def main():
    rows = list(csv.DictReader(open(OUT / "quantities.csv")))
    lines = []
    total = 0.0
    missing = []
    notes = []
    for r in rows:
        data = fetch(r["item"])
        price, q, ncon = weighted(data)
        if r["item"] in OVERRIDES:
            price, why = OVERRIDES[r["item"]]
            notes.append(f"{r['item']}: {why}.")
        qty = float(r["quantity"])
        amt = (price or 0) * qty
        total += amt
        if price is None:
            missing.append(r["item"])
        lines.append([r["item"], r["description"], r["unit"], r["quantity"],
                      f"{price:,.2f}" if price else "no bids", f"{amt:,.0f}", ncon])
    mob = total * MOBILIZATION
    cont = (total + mob) * CONTINGENCY
    grand = total + mob + cont
    with open(OUT / "estimate.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "description", "unit", "quantity", "unit_price", "amount", "contracts_priced"])
        w.writerows(lines)
    md = ["# Engineer's estimate (preliminary)\n",
          f"Unit prices: statewide quantity-weighted average of low bids, NYSDOT lettings {START} to {END}, "
          "from the NYSDOT Pay Item Catalog bid history. Self-directed portfolio project; fictional site.\n",
          "| Item | Description | Unit | Qty | Unit price $ | Amount $ | Contracts |",
          "|---|---|---|---|---|---|---|"]
    md += ["| " + " | ".join(str(x) for x in l) + " |" for l in lines]
    md += ["", f"| | **Subtotal, items** | | | | **{total:,.0f}** | |",
           f"| | Mobilization ({MOBILIZATION:.0%}) | | | | {mob:,.0f} | |",
           f"| | Contingency ({CONTINGENCY:.0%}) | | | | {cont:,.0f} | |",
           f"| | **Total** | | | | **{grand:,.0f}** | |", ""]
    if notes:
        md.append("Price notes: " + " ".join(notes))
    if missing:
        md.append("No bids in the window (priced at 0, need a manual price): " + ", ".join(missing))
    (OUT / "estimate.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
