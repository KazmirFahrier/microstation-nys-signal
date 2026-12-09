# MicroStation build plan

Status 2026-12-09: design, calculations, quantities and estimate drafted on the Mac. MicroStation
is not installed yet; the Windows VM is in use by another drawing set.

## Install (when the VM is free)

1. Grow the VM disk: 21.1 GB free of 64 GB on 2026-12-09, MicroStation needs 25 to 42 GB. With the VM
   shut down, resize the qcow2 to about 110 GB in UTM (it stays sparse, so the Mac only spends what is
   written), then extend C: in Windows; move or delete the recovery partition if it sits after C:.
   Check the Mac keeps at least 20 GB free.
2. Make sure Windows 11 ARM is fully updated: MicroStation needs AVX, which Windows on ARM's x64
   emulation (Prism) provides only from the late-2025 cumulative updates on.
3. Sign in to Bentley Education with the person's Georgia Tech account, confirm the MicroStation
   student entitlement, download and install MicroStation (latest release) and the Bentley
   Infrastructure Cloud Connection client. The person accepts the license agreement.
4. Smoke test: open a blank DGN, draw, save, print to PDF. UTM has no 3D acceleration, so
   MicroStation runs with software rendering; fine for 2D plan sheets.

## Build

| Step | MicroStation feature the plan asks for |
|---|---|
| Seed file in US survey feet, levels from the DXF layer names (EX-, RM-, PR-), aligned to HDM Chapter 20 | Levels by discipline |
| `basemap.dgn` from `dxf/basemap.dxf` | Base map attached as a reference to every design file |
| `removals.dgn`, `signal.dgn`, `lighting.dgn` design models from the DXF layers | Design models |
| DXF blocks (SIG_HEAD_3, SIG_HEAD_FYA, PED_HEAD, APS, PULLBOX, LTG_POLE ...) into a cell library | Cells for heads, poles and pull boxes |
| Conduit linestyle with a "C" or "L" symbol every 20 ft | Custom line style |
| Annotation scale 1" = 20' on plan models | Annotation scale |
| Item Types on poles, heads, pullboxes, conduit, luminaires carrying the pay item number; Report back to `quantities.csv` for a check | Item Types and a quantity report |
| Sheet models 1 to 9 on a 22 x 34 border with title block | Sheet models |
| Print Organizer set to one PDF | Print Organizer |

Scripting: MicroStation key-ins and its Python API through a scheduled task in the user's session,
the same way the AutoCAD sets were driven.

## Open items

- Lighting report: DIALux evo point-by-point run for average and uniformity; the lumen-method check
  in `calcs/out/calculations.md` gives 2.1 fc average with four 24,000 lm luminaires.
- Confirm the RP-8-22 intersection table values used (2.0 fc, Eavg/Emin 4.0) against the standard.
- Sheet 9: list the NYSDOT 680-series standard sheets used (mast-arm poles and foundations,
  pedestal poles, pullboxes, conduit, cabinet base, service).
- Contract notes for APS push buttons and the radar detection system.
