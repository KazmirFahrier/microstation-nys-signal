# MicroStation build notes

Status 2026-12-10: design models, sheet models and the printed set are built in MicroStation 2026
(Bentley Education license) running in a Windows 11 ARM virtual machine.

## Environment

- MicroStation 2026 (26.00.02.39), x64 under Windows 11 ARM emulation; needs a recent Windows
  cumulative update for AVX emulation. No 3D acceleration in the VM, which is fine for 2D sheets.
- Seed file: MicroStation's `seed2d.dgn`; the design models are switched to US survey feet
  (annotation scale 1" = 20'), the sheet models to inches.
- Scripting: MicroStation's Python (PowerPlatformPython) loaded with `python load <script>`; key-ins
  are sent through the COM object `MicroStationDGN.Application` from a scheduled task that runs in
  the signed-in user's session (`mstn/run_as_a.bat`, `mstn/mrun.ps1`).

## As built

| Step | Script | MicroStation feature |
|---|---|---|
| Levels EX-, RM-, PR-, SHT- with colour and weight by level | `build_design.py`, `build_sheets.py` | Levels by discipline |
| `basemap.dgn` from the base map layout | `build_design.py` | Base map |
| `removals.dgn`, `signal.dgn`, `lighting.dgn`, each referencing `basemap.dgn` | `build_design.py` | Design models, references |
| Device symbols built as cells from the layout blocks | `build_design.py` | Cells |
| Item Type library `NYSDOT_PayItems` with type `PayItem`; attached to every pay element in a second run | `build_design.py`, `tag_all.py` | Item Types |
| Report definition NYSDOT > Pay Item Quantities, CSV of the tagged elements | `item_report.py` | Reports |
| Nine 34 x 22 in. sheet models; design models attached at 1" = 20' (sheets 4, 5) and 1" = 40' (sheet 7), clipped to the sheet window, base map nested | `build_sheets.py` | Sheet models, reference clipping |
| PDF of each sheet model through `pdf.pltcfg`, ANSI D, fit to the sheet frame at 1:1 | `vmrun.sh` (`printall`) | Printing |

Lessons kept for the next build:

- Create the Item Type library in one `python load` run and attach the items in a later run; doing
  both in one run hangs on the second element.
- Reference clip points are given in sheet units relative to the attachment's master origin.
- Print key-ins that work from a script: `print driver pdf.pltcfg`, `print boundary fit master`,
  `print papername ANSI D`, `print maximize`, `print execute <file>`. `print boundary sheet` came out
  blank with the sheet definition written from Python.

## Open items

- Custom conduit line style with a "C" (signal) or "L" (lighting) symbol every 20 ft.
- A saved Print Organizer set (`.pset`) for the nine sheets.
- Lighting report: DIALux evo point-by-point run for average and uniformity; the lumen-method check
  in `calcs/out/calculations.md` gives 2.1 fc average with four 24,000 lm luminaires.
- Confirm the RP-8-22 intersection values used (2.0 fc, Eavg/Emin 4.0) against the standard.
