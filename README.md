# Traffic signal and roadway lighting design: state route intersection (MicroStation)

Self-directed portfolio project. A MicroStation plan set that replaces a span-wire traffic signal
with a mast-arm signal and adds LED roadway lighting at a fictional New York State intersection,
NY Route 990 at County Road 47, following NYSDOT practice: 680-series signal items and 670-series
lighting items, NYSDOT standard sheets, the MUTCD 11th Edition with the New York State Supplement,
ANSI/IES RP-8-22 and NEC 2023. The site, route numbers and survey are invented.

## Sheets (plan views 1 in. = 20 ft)

| No. | Title | Contents |
|---|---|---|
| 1 | Title sheet | Location map, sheet index, design criteria |
| 2 | General notes and legend | Signal and lighting symbols, abbreviations, code basis, notes |
| 3 | Estimate of quantities | Every pay item, unit and quantity |
| 4 | Removals plan | Span-wire signal, wood poles, loops and cabinet to remove |
| 5 | Traffic signal plan | Poles, mast arms, heads, pedestrian signals, APS, radar zones, cabinet, pullboxes, conduit, service |
| 6 | Signal details | Phasing diagram, head schedule, cable schedule, pole and foundation schedule |
| 7 | Lighting plan | Luminaires, circuits, conduit, pullboxes, photocell, service |
| 8 | Lighting circuits | Circuit diagram, luminaire schedule, voltage-drop table |
| 9 | Standard sheet references | NYSDOT 680-series standard sheets used, special details |

## Calculations and estimate

`calcs/design.py` holds the geometry, device counts and electrical calculations and writes
`calcs/out/calculations.md`, `quantities.csv` and `voltage_drop.csv`. `calcs/price.py` prices the
quantities from NYSDOT bid history (statewide quantity-weighted low bids, cached in
`data/bid_history/`) and writes `calcs/out/estimate.md`.

```
python3 calcs/design.py
python3 calcs/price.py
```

## Files

- `dgn/` MicroStation design and sheet models
- `pdf/` printed plan set (Print Organizer)
- `docs/` lighting report, contract notes
- `data/` NYSDOT Pay Item Catalog export and cached bid history
