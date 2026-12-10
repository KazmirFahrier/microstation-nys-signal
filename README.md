# Traffic signal and roadway lighting design: state route intersection (MicroStation)

Self-directed portfolio project. A MicroStation plan set that replaces a span-wire traffic signal
with a mast-arm signal and adds LED roadway lighting at a fictional New York State intersection,
NY Route 990 at County Road 47, following NYSDOT practice: 680-series signal items and 670-series
lighting items, NYSDOT standard sheets, the MUTCD 11th Edition with the New York State Supplement,
ANSI/IES RP-8-22 and NEC 2023. The site, route numbers and survey are invented.

**Plan set:** [`pdf/NY990_CR47_Plan_Set.pdf`](pdf/NY990_CR47_Plan_Set.pdf), nine 34 x 22 in. sheets
printed from MicroStation 2026 (Bentley Education license, so each sheet carries the
"Academic use only" stamp). Single sheets are in `pdf/sheets/`.

## Sheets

| No. | Title | Scale | Contents |
|---|---|---|---|
| 1 | Title sheet | none | Location sketch, index of sheets, design summary |
| 2 | General notes and legend | none | General notes, legend cells for every device |
| 3 | Estimate of quantities | none | 41 pay items, unit prices, mobilization, contingency, total $508,862 |
| 4 | Removals plan | 1" = 20' | Span-wire signal, wood poles, heads, cabinet and loops to remove |
| 5 | Signal plan | 1" = 20' | Mast-arm poles, heads, pedestrian signals, APS, radar zones and sensors, cabinet, service, pullboxes, conduit |
| 6 | Signal details and schedules | none | Pole and head schedules, pedestrian timing, signal faces, NEMA dual-ring phasing, cable schedule |
| 7 | Lighting plan | 1" = 40' | Light standards, luminaires on signal poles, circuits A and B, conduit, pullboxes |
| 8 | Lighting circuits and calculations | none | One-line diagram, luminaire schedule with voltage drop, illuminance check, service load |
| 9 | Standard sheets and special notes | none | NYSDOT standard sheet subjects used, APS and radar detection special notes |

## MicroStation features used

| Feature | Where |
|---|---|
| Design models in US survey feet, annotation scale 1" = 20' | `dgn/basemap.dgn`, `removals.dgn`, `signal.dgn`, `lighting.dgn` |
| Levels by discipline (EX-, RM-, PR-, SHT-), colour and weight by level | every file |
| Base map attached as a reference to each design model | removals, signal and lighting models |
| Cells for poles, heads, pedestrian signals, APS, radar sensors, pullboxes, cabinet, service, light standards and luminaires | design models, legend on sheet 2 |
| Item Types: library `NYSDOT_PayItems`, type `PayItem` (PayItem, Description, Unit, Quantity) on every pay element | design models |
| Report definition Reports > NYSDOT > Pay Item Quantities | design files |
| Sheet models 34 x 22 in. with border and title block; design models referenced at 1" = 20' and 1" = 40' with clip boundaries (base map nested) | `dgn/NY990_CR47_Sheets.dgn` |
| PDF output through the PDF printer driver (`pdf.pltcfg`, ANSI D, 1:1) | `pdf/` |

## Quantity check

The pay quantities are taken off the model. Each pole, head, pedestrian signal, APS, radar sensor,
pullbox, cabinet, service, light standard, luminaire and conduit run carries its pay item in an Item
Type, conduit runs with their length times the number of conduits. `mstn/item_report.py` reads the
Item Types back out of the DGN files inside MicroStation and `mstn/compare_items.py` checks them
against the calculated quantities: see [`calcs/out/item_type_check.md`](calcs/out/item_type_check.md).
The other pay items (cable, signal modules, foundations, conductors) come from the schedules and
calculations.

## Calculations and estimate

`calcs/design.py` holds the geometry, device counts and electrical calculations and writes
`calcs/out/calculations.md`, `quantities.csv` and `voltage_drop.csv`. `calcs/price.py` prices the
quantities from NYSDOT bid history (statewide quantity-weighted low bids, cached in
`data/bid_history/`) and writes `calcs/out/estimate.md`.

```
python3 calcs/design.py
python3 calcs/price.py
```

## How the drawings were built

The plan geometry is generated from the same design module as the calculations, so the drawings,
schedules and quantities cannot drift apart.

1. `src/basemap.py` writes the base map, removals, signal and lighting layouts to `dxf/`.
2. `mstn/export_json.py` turns them into element lists with levels, cells and pay-item tags
   (`mstn/json/`); `mstn/sheets_json.py` lays out the nine sheets.
3. Inside MicroStation, through its Python API: `mstn/build_design.py` creates each design model
   (working units, levels, cells, elements, Item Type library, base map reference),
   `mstn/tag_all.py` attaches the Item Types, and `mstn/build_sheets.py` creates the sheet models,
   draws the sheets and attaches the design models at plan scale.
4. Each sheet model is printed with MicroStation print key-ins (`printall` in `mstn/vmrun.sh`) and
   `mstn/merge_pdfs.py` binds the set.
5. `mstn/item_report.py` (inside MicroStation) and `mstn/compare_items.py` check the quantities.

MicroStation ran in a Windows 11 ARM virtual machine (UTM) on a Mac and was driven from the Mac:
`mstn/vmrun.sh` pushes the scripts in, starts MicroStation through a scheduled task in the user's
session (`mstn/run_as_a.bat`, `mstn/mrun.ps1`) and sends `python load` and print key-ins through
MicroStation's COM interface.

## Files

- `dgn/` MicroStation design files and the sheet file
- `pdf/` printed plan set and single sheets
- `calcs/` design calculations, quantities, estimate and the Item Type check
- `dxf/` generated layouts (DXF)
- `mstn/` MicroStation build scripts
- `data/` NYSDOT Pay Item Catalog export and cached bid history
- `docs/` build plan and notes

## Open items

- Conduit is drawn with a standard dashed line code; a custom line style with a "C" or "L" symbol
  every 20 ft is not built yet.
- The set is printed sheet by sheet with print key-ins rather than from a saved Print Organizer set.
- Lighting: DIALux evo point-by-point run for average and uniformity; the lumen-method check gives
  2.1 fc average against the 2.0 fc RP-8-22 intersection target.
