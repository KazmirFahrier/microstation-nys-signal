# Design calculations (preliminary)

Self-directed portfolio project. Fictional site: NY Route 990 at County Road 47. Preliminary values for laying out the sheets; the DIALux evo run and the drawn conduit routes replace them before the set is issued.

## 1. Mast arm lengths

- Poles at the curb-return tangent points (25 ft returns), 6 ft behind the curb: P1 (+47, -42), P2 (-47, +42), P3 (+28, +61), P4 (-28, -61).
- Stop bar to far-side heads: NY 990 110 ft, CR 47 138 ft (MUTCD 11th Ed.: 40 to 180 ft).
- NY 990 arms reach the left-turn head over the LT lane centre: 42 ft needed, 45 ft arm (680.621845).
- CR 47 arms: 28 ft needed, 35 ft arm (680.621835) leaves room for the radar sensor.

## 2. Signal heads (MUTCD 11th Edition Part 4, NYS Supplement)

| Head | Approach | Type | Sections | Phase | Position |
|---|---|---|---|---|---|
| 1 | EB | FYA 4-section (R arrow, Y arrow, FY arrow, G arrow) | 4 | ø5 / ø2 FYA | over EB LT lane |
| 2 | EB | 3-section circular (R, Y, G) | 3 | ø2 | over EB through lane 1 |
| 3 | EB | 3-section circular (R, Y, G) | 3 | ø2 | over EB through lane 2 |
| 4 | WB | FYA 4-section (R arrow, Y arrow, FY arrow, G arrow) | 4 | ø1 / ø6 FYA | over WB LT lane |
| 5 | WB | 3-section circular (R, Y, G) | 3 | ø6 | over WB through lane 1 |
| 6 | WB | 3-section circular (R, Y, G) | 3 | ø6 | over WB through lane 2 |
| 7 | NB | 3-section circular (R, Y, G) | 3 | ø8 | over NB LT/through lane line |
| 8 | NB | 3-section circular (R, Y, G) | 3 | ø8 | over NB through lane |
| 9 | SB | 3-section circular (R, Y, G) | 3 | ø4 | over SB LT/through lane line |
| 10 | SB | 3-section circular (R, Y, G) | 3 | ø4 | over SB through lane |

At least two through signal faces per approach, one over each through lane on NY 990; a separate four-section FYA face over each NY 990 left-turn lane for protected-permissive operation. CR 47 left turns are permissive only, served by the circular faces. All faces 12 in. LED with retroreflective-bordered backplates (45 mph approaches).

## 3. Pedestrian signals and APS

| Crossing | Length ft | Phase | Walk s | Clearance s (3.5 ft/s) | Total s |
|---|---|---|---|---|---|
| North leg (across CR 47) | 44.0 | ø2P/ø6P | 7 | 13 | 20 |
| South leg (across CR 47) | 44.0 | ø2P/ø6P | 7 | 13 | 20 |
| East leg (across NY 990) | 72.0 | ø4P/ø8P | 7 | 21 | 28 |
| West leg (across NY 990) | 72.0 | ø4P/ø8P | 7 | 21 | 28 |

Two countdown pedestrian heads per crossing (8). One APS push button per crossing end (8), two per corner at least 10 ft apart, each within 5 ft of the crosswalk and 10 ft of the curb, on a level landing: one on the mast-arm pole beside its crosswalk, one on a 10 ft pedestal for the other crossing.

## 4. Intersection illuminance (lumen method check)

- Intersection box incl. crosswalks: 118 ft x 146 ft = 17,228 sq ft.
- Four 170 W Type III luminaires, 24,000 lm each, CU 0.45, LLF 0.85.
- E_avg = 96,000 x 0.45 x 0.85 / 17,228 = **2.1 fc** against a 2.0 fc target (RP-8-22, Major/Collector, medium pedestrian conflict; Eavg/Emin <= 4.0). Uniformity needs the point-by-point DIALux run.

## 5. Service load

| Load | VA |
|---|---|
| Controller (ATC) and malfunction management unit | 75 |
| Vehicle signal LED modules, worst case on together (10 heads x 15 W) | 150 |
| Pedestrian countdown modules (8 x 12 W) | 96 |
| APS push-button control units (8 x 6 W) | 48 |
| Radar detection: 4 stop-bar + 2 advance sensors and interface | 120 |
| Cabinet fan and thermostat | 100 |
| Cabinet heater (thermostatic) | 500 |
| Cabinet light and GFCI receptacle (NEC 220.14(I), 180 VA) | 220 |
| Communications modem (future spare) | 30 |
| **Signal cabinet subtotal** | **1,339** |
| Lighting: 4 x 170 W + 4 x 75 W at PF 0.9 | 1,089 |
| **Connected load** | **2,428** |
| Design load x 1.25 (continuous) | 3,035 |

Design current at 240 V: **12.6 A**. Service: 120/240 V, 1-phase, 3-wire, 60 A main (NEC 230.79(D) minimum), #6 Cu THWN-2 service conductors, meter pedestal at the NE corner. Branch circuits: signal cabinet 120 V, 30 A, 1-pole (NYSDOT cabinet standard), #8 Cu; lighting circuits A and B 240 V, 20 A, 2-pole, #8 Cu with #6 bare ground, through a photocell-controlled 30 A contactor. Service grounding: two 5/8 in. x 8 ft rods 6 ft apart (NEC 250.53(A)(2)); one rod at each pole foundation bonded to the #6 ground.

## 6. Voltage drop, lighting circuits (240 V, 2-wire, distributed loads)

| Circuit | Luminaire | W | Route ft | VD V | VD % |
|---|---|---|---|---|---|
| A | L3 on P2 (NW) | 170 | 179 | 0.49 | 0.21 |
| A | L4 on P4 (SW) | 170 | 298 | 0.64 | 0.27 |
| A | L5 west 200 | 75 | 328 | 0.61 | 0.26 |
| A | L6 west 420 | 75 | 640 | 0.78 | 0.33 |
| B | L1 on P3 (NE) | 170 | 88 | 0.11 | 0.04 |
| B | L2 on P1 (SE) | 170 | 176 | 0.34 | 0.14 |
| B | L7 east 200 | 75 | 325 | 0.46 | 0.19 |
| B | L8 east 420 | 75 | 637 | 0.63 | 0.26 |

Worst branch drop **0.33%** (limit 3%); service-to-panel feeder 0.06%; overall 0.39% (limit 5%). #8 is kept for pulling strength and NYSDOT practice, not for voltage drop.

## 7. Quantities

See `quantities.csv`; priced in `estimate.md`.
