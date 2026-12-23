# Traffic signal and roadway lighting design: state route intersection (MicroStation)

Self-directed portfolio project. A MicroStation plan set that replaces a span-wire traffic signal
with a mast-arm signal and adds LED roadway lighting at a fictional New York State intersection,
NY Route 990 at County Road 47, following NYSDOT practice: 680-series signal items and 670-series
lighting items, NYSDOT standard sheets, the MUTCD 11th Edition with the 2010 New York State
Supplement, ANSI/IES RP-8-22 and NEC 2023. The site, route numbers and survey are invented.

**Plan set:** [`pdf/NY990_CR47_Plan_Set.pdf`](pdf/NY990_CR47_Plan_Set.pdf), nine 34 x 22 in. sheets
printed from MicroStation 2026 through a saved Print Organizer set (Bentley Education license, so
each sheet carries the "Academic use only" stamp). Single sheets are in `pdf/sheets/`.

**Portfolio PDF:** [`pdf/NY990_CR47_Portfolio.pdf`](pdf/NY990_CR47_Portfolio.pdf), a two-page
project summary followed by the nine sheets.

![The nine sheets](docs/img/sheets_overview.png)

## Highlights

- **One source for drawings, schedules and quantities.** The geometry, device counts and
  calculations live in one Python design module; the DGN models, the nine sheets, the schedules and
  the quantities are all generated from it, so they cannot drift apart.
- **Quantities carried on the model.** 20 pay items are carried as MicroStation Item Types on 137
  elements, read back out of the DGN files and checked against the calculated quantities; the check
  fails if a tag goes missing, moves to the wrong model or changes value.
- **Priced from real bid data.** All 43 items are NYSDOT pay items, checked against the Pay Item
  Catalog and priced from NYSDOT bid history: $815,727 with mobilization and contingency.
- **Lighting checked point by point.** The manufacturer's photometric files show
  2.41 fc average on the intersection pavement and an average-to-minimum ratio of
  2.48 (2.91 on a 1 ft grid), against the RP-8-22 criteria of
  2.04 fc and 3.0. The check changed the design: see [Lighting](#lighting).
- **Built to NYSDOT practice.** 680 and 670 series items and standard sheets, the 2025 Standard
  Specifications (grounding loop, cable slack), the MUTCD 11th Edition with the 2010 NYS Supplement and
  NEC 2023 (conduit fill, equipment grounding).

![Signal plan, intersection detail](docs/img/signal_plan_detail.png)

## Design summary

| Element | Design |
|---|---|
| Roads | NY 990: 72 ft curb to curb, 5 lanes, 45 mph. CR 47: 44 ft curb to curb, 3 lanes, 35 mph |
| Signal support | 4 mast-arm poles: 2 with 45 ft arms over NY 990, 2 with 35 ft arms over CR 47; one-way mast-arm brackets |
| Vehicle heads | 10 heads, 12 in. LED with retroreflective-border backplates; 4-section flashing yellow arrow heads for the NY 990 left turns |
| Phasing | NEMA dual ring: lead-lead protected-permissive lefts on NY 990, each flashing yellow arrow tied to the opposing through phase; permissive lefts on CR 47 |
| Vehicle timing | Yellow 4.3 s and red clearance 1.5 s on NY 990 (45 mph), 3.6 s and 2.5 s on CR 47 (35 mph); initial values for the timing study |
| Pedestrians | 8 push-button pedestals (8 ft) at the MUTCD 4I.05 locations, each with a countdown head and APS; walk 7 s, flashing don't walk at 3.5 ft/s (13 s and 21 s), buffer 5.8 to 6.1 s, total checked at 3.0 ft/s |
| Detection | Radar: stop-bar zones by lane group from four approach sensors (NY 990 left-turn lanes 0 to 60 ft with a 3 s delay, all other lanes 0 to 80 ft), plus two advance sensors on NY 990 for the dilemma zone (165 to 365 ft) |
| Lighting | 8 LED luminaires on 40 ft standards: 4 x 100 W Type III at the corners, arms radial to the curb returns, and 4 x 59 W Type II along NY 990, all metallic titanium; point by point from the manufacturer's photometric files: 2.41 fc (26 lux) average, avg/min 2.48 (2.91 on a 1 ft grid), against the RP-8-22 intersection criteria of 22 lux and 3.0 |
| Service | 120/240 V, 1-phase, 3-wire, 60 A service pedestal; lighting circuits A and B at 240 V; voltage drop 0.24% on the worst branch, 0.33% with the feeder, 0.52% at the signal cabinet |
| Conduit | Signal RPC: 829 LF of 3 in. and 249 LF of 2 in. (including a spare to the ROW line); lighting RPC: 1,414 LF of 2 in.; 1,200 LF of open-cut trench (206.03); 534 LF of trenchless road crossings (680.5301: 334 LF signal under all four legs, 200 LF lighting) |
| Grounding | NYSDOT Standard Specifications 680-3.12: #6 bare stranded copper ground wire (680.9403) in every conduit between the cabinet, pullboxes, poles and pedestals (both conduits where a run has two; not the spare or the service feeder conduit), bonding the 5/8 in. x 10 ft rods at the poles and pedestals and the cabinet ground bus and closed into a loop around the intersection through the four road crossings (the one under the CR 47 south leg carries only the ground wire); it is also the equipment grounding conductor for the signal cables in each conduit (NEC 250.119(A) Exc. 3, 300.3(B)) |
| Estimate | 43 pay items, $815,727 including 4% mobilization and 10% contingency |

## Sheets

| No. | Title | Scale | Contents |
|---|---|---|---|
| 1 | Title sheet | none | Location sketch, index of sheets, design summary |
| 2 | General notes and legend | none | 14 general notes, legend cells for every device and line type, 63 abbreviations |
| 3 | Estimate of quantities | none | 43 pay items priced from NYSDOT bid history, mobilization, contingency, total $815,727, pricing notes |
| 4 | Removals plan | 1" = 20' | Span-wire signal to remove: wood poles, span and tether wires, heads, cabinet, service equipment and loop lead-in cables; loops and lead-in conduit abandoned in place; existing service disconnected by the utility |
| 5 | Signal plan | 1" = 20' | Mast-arm poles, heads, push-button pedestals with countdown heads and APS, radar zones and sensors, cabinet, service, pullboxes, conduit, trenchless crossings, NY 990 baseline with stationing, equipment locations by station and offset |
| 6 | Signal details and schedules | as noted | Pole and head schedules, vehicle and pedestrian timing, detector schedule, signal faces, head and cabinet materials, NEMA dual-ring phasing, conduit, cable and foundation schedules, typical push-button pedestal location (1" = 5') |
| 7 | Lighting plan | 1" = 40' | Light standards and luminaires, circuits A and B, lighting conduit and pullboxes, road crossings, NY 990 baseline with stationing, locations by station and offset |
| 8 | Lighting circuits and calculations | none | One-line diagram, luminaire schedule with voltage drop, point-by-point illuminance check, lighting conduit and cable schedule, service load calculation |
| 9 | Standard sheets and special notes | none | NYSDOT US Customary standard sheets used (680-01 to 680-16, 670-01 to 670-03, 619 series), APS and radar detection special notes |

## MicroStation features used

| Feature | Where |
|---|---|
| Design models in US survey feet with annotation scale: 1" = 20' (removals, signal), 1" = 40' (lighting) | `dgn/basemap.dgn`, `removals.dgn`, `signal.dgn`, `lighting.dgn` |
| Levels by discipline (EX-, AB-, RM-, PR-, SHT-) with color, weight and line style by level | every file |
| Base map attached as a reference to each design model | removals, signal and lighting models |
| Cells for poles, heads, pedestrian signals, APS, pedestals, radar sensors, pullboxes, cabinet, service, light standards and luminaires | design models, legend on sheet 2 |
| Custom line styles `NYS Signal Conduit` (dash-dot) and `NYS Lighting Conduit` (dash-dot-dot), defined in plotted inches | conduit on sheets 5 and 7, legend on sheet 2 |
| Item Types: library `NYSDOT_PayItems`, type `PayItem` (PayItem, Description, Unit, Quantity) on 137 pay elements | design models |
| Report definition Reports > NYSDOT > Pay Item Quantities | design files |
| Sheet models 34 x 22 in. with sheet definitions (ANSI D, sheet numbers), border and title block; design models referenced at 1" = 20' and 1" = 40' with clip boundaries (base map nested) | `dgn/NY990_CR47_Sheets.dgn` |
| Print Organizer set of the nine sheet models: PDF printer driver (`pdf.pltcfg`), ANSI D, each sheet by its sheet boundary at 1:1 | `dgn/NY990_CR47_Plan_Set.pset`, `pdf/` |

## Quantity check

The pay quantities are carried on the model. Each pole, head, pedestal, pedestrian signal, APS,
radar sensor, pullbox, cabinet, service, light standard, luminaire, conduit run and trenchless
crossing carries its pay item in an Item Type; conduit runs carry their length times the number of
conduits. `mstn/item_report.py` reads the Item Types back out of the DGN files inside MicroStation
(`mstn/out/items_*.csv`) and `mstn/compare_items.py` checks them against the calculated quantities:
20 of the 43 pay items are carried on the model and all 20 match (the lump-sum removal item,
680.79000001, is carried by the nine elements it removes and counted once); see
[`calcs/out/item_type_check.md`](calcs/out/item_type_check.md). The other 23 (cable, signal
modules, foundations, conductors, ground wire, trench) come from the schedules and calculations.
The 20 model items and the model that carries each are listed in `compare_items.py`; the script
exits with an error if any of them has no tags, is tagged in the wrong model or differs from the
calculation, or if the models carry a pay item that is not on the list, so a drawing revision that
drops or retags elements cannot pass unnoticed. The tagged lengths and counts are calculated in
`calcs/design.py`, so the check proves that the models and the estimate agree; it does not measure
the drawn lines.

## Lighting

`calcs/photometry.py` computes the horizontal illuminance over the pavement inside the outer
crosswalk lines (12,289 sq ft), summing the direct light of all eight luminaires from the
manufacturer's LM-63 photometric files (Leotek GCM series, `data/photometry/`) with a light loss
factor of 0.85. It runs on a 5 ft design grid (504 points) and again on a 1 ft check
grid (12,276 points), so the minimum is not missed between points:

| Grid | Average | Minimum | Avg/min |
|---|---|---|---|
| 5 ft (design) | 2.41 fc (26 lux) | 0.97 fc | 2.48 |
| 1 ft (check) | 2.39 fc (26 lux) | 0.82 fc | 2.91 |

Both meet RP-8-22 for a Major/Collector intersection with medium pedestrian conflict (22 lux =
2.04 fc average, avg/min 3.0 or less).

The check changed the design. The first layout, sized by the lumen method, put 170 W luminaires
on the corners with the arms aimed at the intersection center. Checked point by point with the
photometric file of a real luminaire in that class (172 W, 25,800 lm), it lit the
intersection to 4.1 fc, twice the target, and on the 1 ft grid its avg/min was
3.46, over the limit: the outer corners of the CR 47 crosswalks (north and south legs)
fell behind the corner lights. The final design uses a 100 W luminaire with the arms radial to the curb returns;
none of the other arm angles tried (20 to 70 deg) did more than a few percent better. The change
also moved the corner luminaires to a 10-135 W pay item that has real NYSDOT bid history, unlike
the 136-180 W item.

![Illuminance grid](docs/img/illuminance_grid.png)

## Calculations and estimate

`calcs/design.py` holds the geometry, device counts and the signal and electrical calculations
(mast arms, heads, pedestrian and vehicle timing, radar zones, illuminance, service load, voltage
drop, quantities) and writes `calcs/out/calculations.md`, `quantities.csv` and `voltage_drop.csv`.
`calcs/price.py` prices the quantities from NYSDOT bid history (statewide quantity-weighted low
bids, lettings 12/2023 to 12/2026, cached in `data/bid_history/`) and writes
`calcs/out/estimate.md`. `calcs/item_catalog.py` checks every item number and unit against the
NYSDOT Pay Item Catalog: 43 items, 0 problems
([`calcs/out/item_catalog_check.md`](calcs/out/item_catalog_check.md)).

```
python3 calcs/design.py        # also runs the point-by-point lighting check (calcs/photometry.py)
python3 calcs/price.py
python3 calcs/item_catalog.py
```

These three need only the Python standard library. The drawing scripts and the plots need `ezdxf`,
`pymupdf` and `matplotlib` (`pip install -r requirements.txt`).

## How the drawings were built

The plan geometry is generated from the same design module as the calculations, so the drawings,
schedules and quantities cannot drift apart.

1. `src/basemap.py` writes the base map, removals, signal and lighting layouts to `dxf/`, placing
   labels with a simple collision check.
2. `mstn/export_json.py` turns them into element lists with levels, cells and pay-item tags
   (`mstn/json/`); `mstn/sheets_json.py` lays out the nine sheets from the same calculations.
3. Inside MicroStation, through its Python API: `mstn/build_design.py` creates each design model
   (working units, annotation scale, levels, line styles, cells, elements, Item Type library, base
   map reference), `mstn/tag_all.py` attaches the Item Types, and `mstn/build_sheets.py` creates
   the sheet models and sheet definitions, draws the sheets and attaches the design models at plan
   scale.
4. The set is printed from the saved Print Organizer set (`porg` in `mstn/vmrun.sh`) and
   `mstn/merge_pdfs.py --po` adds the bookmarks and document properties; `printall` prints each
   sheet model to its own PDF with print key-ins.
5. `mstn/item_report.py` (inside MicroStation) and `mstn/compare_items.py` check the quantities.
6. `mstn/portfolio_pdf.py` puts the two-page summary in front of the printed set.

MicroStation ran in a Windows 11 ARM virtual machine (UTM) on a Mac and was driven from the Mac:
`mstn/vmrun.sh` pushes the scripts in, starts MicroStation through a scheduled task in the user's
session (`mstn/run_as_a.bat`, `mstn/mrun.ps1`) and sends `python load` and print key-ins through
MicroStation's COM interface. Build notes and lessons: [`docs/build_plan.md`](docs/build_plan.md).

## Files

- `dgn/` MicroStation design files, the sheet file and the Print Organizer set
- `pdf/` printed plan set, single sheets and the portfolio PDF
- `calcs/` design calculations, quantities, estimate, pay item catalog check and Item Type check
- `dxf/` generated layouts (DXF)
- `mstn/` MicroStation build scripts and the Item Type report output
- `data/` NYSDOT Pay Item Catalog export, cached catalog lookups, bid history and the luminaire
  photometric files
- `docs/` build notes and the README images

## Open items

- The conduit line styles are dash patterns; a version with a "C" or "L" symbol every 20 ft is
  not built.
- Lighting: the point-by-point check uses direct light only (no pavement reflectance) and checks
  illuminance; a full RP-8 roadway design for the NY 990 approaches (luminance and veiling luminance
  ratio) is outside this intersection's scope.
- Signal timing values are initial settings; the Engineer's timing study sets the final timing.
- Foundation depths are assumed; confirm them by borings.
- RP-8-22 is the lighting basis. RP-8-25 has been published since; compare its criteria before
  reusing the design.
- The $17,500 controller cabinet price is a 2021 bid, not escalated. Replace it with a current quote.
- The available fault current at the service has to come from the utility. Sheet 8 asks for it and for
  breakers rated for it (NEC 110.9, 110.24).
- The breakaway fuse holders at the light standards (670.40010008 in the NYSDOT catalog) and the surge
  protective device at the service are called out on sheet 8 but not priced. Read the special
  specification for the basis of payment, then add them to the estimate.
- New York uses the 2010 State Supplement with the MUTCD 11th Edition, subject to NYSDOT's interim
  guidance, until the revised Supplement is adopted.

### Sheet corrections waiting for a print

The sheet source (`mstn/sheets_json.py`, `mstn/json/sheets.json`) has these corrections.
`dgn/NY990_CR47_Sheets.dgn` and `pdf/` still show the old text until the sheet file is rebuilt and printed.

| Sheet | Correction |
|---|---|
| 5, 6, 9 | Stop-bar zones D2 and D4 extend ø2 and ø6 only until the initial queue clears, then only the advance zones extend. The longest gap that holds the green drops from 7.8 s to 5.3 s ([calculations](calcs/out/calculations.md), 3b) |
| 9 | Range the radar sensors need from the far-side arms: 190 ft on NY 990, 218 ft on CR 47, 475 ft for the advance zones |
| 2, 3 | Note 11 and the estimate notes: quantities come from the calculations; 20 items are also carried on the models, not measured on them. Estimate note 7 now points to note 5 for the 619.01 allowance |
| 7, 8 | Breakaway fuse holders in the base of each light standard |
| 8 | One-line diagram and service notes: available fault current, breaker interrupting ratings and a surge protective device |
| All | Title block (and general note 1): 2010 edition of the State Supplement |

The design models do not change, so only the sheet file is rebuilt. On the Mac, with the Windows VM running
and signed in, run these in zsh from the repository folder:

```zsh
cd mstn && source vmrun.sh
N='C:\Users\a\Documents\NYS-Signal'
sheets
printall
vexec "Remove-Item '$N\NY990_CR47_Plan_Set.pset' -EA 0"
porg
```

`sheets` rebuilds the nine sheet models from `json/sheets.json`; its log should show 0 failed elements for
every sheet. `printall` prints the single sheets to `pdf/sheets/`. Run it before `porg`, because it clears the
PDF folder in the VM. The next line removes the old Print Organizer set so that `porg` can save it again.
Wait until `NY990_CR47_Print_Organizer.pdf` is complete in the VM, then:

```zsh
pull "$N\pdf\NY990_CR47_Print_Organizer.pdf" > /tmp/plan_set.pdf
pull "$N\NY990_CR47_Plan_Set.pset" > ../dgn/NY990_CR47_Plan_Set.pset
vexec "Get-Process microstation -EA 0 | Stop-Process -Force"
pull "$N\dgn\NY990_CR47_Sheets.dgn" > ../dgn/NY990_CR47_Sheets.dgn
cd ..
python3 mstn/merge_pdfs.py --po /tmp/plan_set.pdf
python3 mstn/portfolio_pdf.py
```

Look through the nine sheets, then commit `dgn/`, `pdf/` and `docs/img/` and delete this section.
