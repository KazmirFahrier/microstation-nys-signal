# MicroStation build notes

Status 2026-12-10: design models, sheet models, the Print Organizer set and the printed set are
built in MicroStation 2026 (Bentley Education license) running in a Windows 11 ARM virtual machine.

## Environment

- MicroStation 2026 (26.00.02.39), x64 under Windows 11 ARM emulation; needs a recent Windows
  cumulative update for AVX emulation. No 3D acceleration in the VM, which is fine for 2D sheets.
- Seed file: MicroStation's `seed2d.dgn`; the design models are switched to US survey feet with
  annotation scale 1" = 20' (removals, signal) or 1" = 40' (lighting), the sheet models to inches.
- Scripting: MicroStation's Python (PowerPlatformPython) loaded with `python load <script>`; key-ins
  are sent through the COM object `MicroStationDGN.Application` from a scheduled task that runs in
  the signed-in user's session (`mstn/run_as_a.bat`, `mstn/mrun.ps1`).

## As built

| Step | Script | MicroStation feature |
|---|---|---|
| Levels EX-, AB-, RM-, PR-, SHT- with color, weight and line style by level | `build_design.py`, `build_sheets.py` | Levels by discipline |
| Custom line styles `NYS Signal Conduit` and `NYS Lighting Conduit` (dash patterns in plotted inches) | `build_design.py` | Line styles |
| `basemap.dgn` from the base map layout | `build_design.py` | Base map |
| `removals.dgn`, `signal.dgn`, `lighting.dgn`, each referencing `basemap.dgn` | `build_design.py` | Design models, references |
| Device symbols built as cells from the layout blocks, placed at the layout's symbol scale | `build_design.py` | Cells |
| Item Type library `NYSDOT_PayItems` with type `PayItem`; attached to 133 pay elements in a second run | `build_design.py`, `tag_all.py` | Item Types |
| Report definition NYSDOT > Pay Item Quantities, CSV of the tagged elements | `item_report.py` | Reports |
| Nine 34 x 22 in. sheet models with sheet definitions (ANSI D, sheet number and name); design models attached at 1" = 20' (sheets 4, 5) and 1" = 40' (sheet 7), clipped to the sheet window, base map nested | `build_sheets.py`, `sheetdef_fix.py` | Sheet models, reference clipping |
| Print Organizer set of the sheet file, PDF driver, one 9-page PDF | `vmrun.sh` (`porg`) | Print Organizer |
| PDF of each sheet model through `pdf.pltcfg`, ANSI D, by sheet boundary at 1:1 | `vmrun.sh` (`printall`) | Printing |

A full rebuild (base map, three design models with tagging, sheet file, Item Type report, nine
sheet prints and the Print Organizer print) takes about 25 minutes.

Lessons kept for the next build:

- Create the Item Type library in one `python load` run and attach the items in a later run; doing
  both in one run hangs on the second element.
- Reference clip points are given in sheet units relative to the attachment's master origin.
- The sheet definition's size and origin are in storage units (UORs); the units only set how the
  size is shown. Written that way, `print boundary sheet` prints each sheet model by its own sheet
  boundary.
- Print key-ins that work from a script: `print driver pdf.pltcfg`, `print boundary sheet`,
  `print papername ANSI D`, `print execute <file>`.
- Print Organizer key-ins that work from a script: `mdl load bentley.printorganizer.dll`,
  `printorganizer new`, `printorganizer printerdriver pdf.pltcfg`, `printorganizer add file <dgn>`,
  `printorganizer submitas single`, `printorganizer printdestination <pdf>`,
  `printorganizer saveas <pset>`, `printorganizer print all`.
- `utmctl file pull` locks the file it reads, so log writers inside the VM retry on errors.

## Open items

- Conduit line style with a "C" (signal) or "L" (lighting) symbol every 20 ft.
- Lighting report: DIALux evo point-by-point run for average and uniformity; the lumen-method check
  in `calcs/out/calculations.md` gives 2.1 fc average with four 24,000 lm luminaires over the
  intersection box, against the RP-8-22 intersection criteria used (2.0 fc average, Eavg/Emin 3.0
  or less).
