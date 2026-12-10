# Design calculations (preliminary)

Self-directed portfolio project. Fictional site: NY Route 990 at County Road 47. Preliminary values for laying out the sheets; the DIALux evo run and the drawn conduit routes replace them before the set is issued.

## 1. Mast arm lengths

- Poles at the curb-return tangent points (25 ft returns), 6 ft behind the curb: P1 (+47, -42), P2 (-47, +42), P3 (+28, +61), P4 (-28, -61).
- Stop bar to far-side heads: NY 990 110 ft, CR 47 138 ft (MUTCD 11th Ed.: 40 to 180 ft).
- NY 990 arms reach the left-turn head over the LT lane center: 42 ft needed, 45 ft arm (680.621845).
- CR 47 arms: heads 12 and 20 ft out, stop-bar sensor 30 ft out: 30 ft needed, 35 ft arm (680.621835).

## 2. Signal heads (MUTCD 11th Edition Part 4, NYS Supplement)

| Head | Approach | Type | Sections | Phase | Position |
|---|---|---|---|---|---|
| 1 | EB | FYA 4-section (R arrow, Y arrow, FY arrow, G arrow) | 4 | ø5 / ø6 FYA | over EB LT lane |
| 2 | EB | 3-section circular (R, Y, G) | 3 | ø2 | over EB through lane 1 |
| 3 | EB | 3-section circular (R, Y, G) | 3 | ø2 | over EB through lane 2 |
| 4 | WB | FYA 4-section (R arrow, Y arrow, FY arrow, G arrow) | 4 | ø1 / ø2 FYA | over WB LT lane |
| 5 | WB | 3-section circular (R, Y, G) | 3 | ø6 | over WB through lane 1 |
| 6 | WB | 3-section circular (R, Y, G) | 3 | ø6 | over WB through lane 2 |
| 7 | NB | 3-section circular (R, Y, G) | 3 | ø8 | over NB through lane, 4 ft left of center |
| 8 | NB | 3-section circular (R, Y, G) | 3 | ø8 | over NB through lane, 8 ft right of head 7 |
| 9 | SB | 3-section circular (R, Y, G) | 3 | ø4 | over SB through lane, 4 ft left of center |
| 10 | SB | 3-section circular (R, Y, G) | 3 | ø4 | over SB through lane, 8 ft right of head 9 |

At least two through signal faces per approach, one over each through lane on NY 990; a separate four-section FYA face over each NY 990 left-turn lane for protected-permissive operation, each FYA driven by the opposing through phase (head 1: ø5 protected, ø6 permissive; head 4: ø1 protected, ø2 permissive), so the permissive left never ends while the opposing through stays green. CR 47 left turns are permissive only, served by the circular faces, which are both over the through lane, 8 ft apart (MUTCD 4D.07 P03) and not over the left-turn lane (4D.07 P12). All faces 12 in. LED with retroreflective-bordered backplates (45 mph approaches).

## 3. Pedestrian signals and APS

| Crossing | Length ft | Ped phase | Walk s | FDW s (3.5 ft/s) | Buffer s (Y + R) | Walk + FDW s | Check s (3.0 ft/s) |
|---|---|---|---|---|---|---|---|
| North leg (across CR 47) | 44.0 | ø6P | 7 | 13 | 5.8 | 20 | 17 |
| South leg (across CR 47) | 44.0 | ø2P | 7 | 13 | 5.8 | 20 | 17 |
| East leg (across NY 990) | 72.0 | ø8P | 7 | 21 | 6.1 | 28 | 26 |
| West leg (across NY 990) | 72.0 | ø4P | 7 | 21 | 6.1 | 28 | 26 |

Eight 8 ft post-top pedestals (680.670802), one at each crosswalk end, each with a countdown head facing across its crosswalk and the APS for that crossing. Each sits beside its curb ramp on the side away from the intersection, 2.5 ft beyond the outer crosswalk line (inside the 4 ft to the stop bar) and 3 ft from the curb face, outside the ramp flares with a 4 ft clear route (MUTCD 11th Ed. 4I.05 P04). The two APS on each corner are about 50 ft apart, so the walk indication is the percussive rapid tick (4K.03 P07, P08). Each crossing has one pedestrian phase, in the ring of the protected left that turns across it (4F.02 P05).

## 3a. Vehicle timing (initial values)

| Phase | Movement | Min green s | Passage s | Max green s | Yellow s | Red clearance s | Recall |
|---|---|---|---|---|---|---|---|
| ø1 | WB LT, FYA (permissive with ø2) | 5 | 2.0 | 15 | 3.5 | 2.0 | NONE |
| ø2 | EB THROUGH AND RIGHT | 15 | 2.0 | 45 | 4.3 | 1.5 | MIN |
| ø4 | SB, LT PERMISSIVE | 8 | 2.5 | 30 | 3.6 | 2.5 | NONE |
| ø5 | EB LT, FYA (permissive with ø6) | 5 | 2.0 | 15 | 3.5 | 2.0 | NONE |
| ø6 | WB THROUGH AND RIGHT | 15 | 2.0 | 45 | 4.3 | 1.5 | MIN |
| ø8 | NB, LT PERMISSIVE | 8 | 2.5 | 30 | 3.6 | 2.5 | NONE |

Yellow = t + 1.47v/2a (t = 1.0 s, a = 10 ft/s2, level): NY 990 45 mph 4.3 s, CR 47 35 mph 3.6 s; protected lefts 3.5 s. Red clearance = (W + L)/1.47v, L = 20 ft, W from the stop bar to the far edge of the last conflicting lane: NY 990 81 ft 1.5 s, CR 47 107 ft 2.5 s; protected lefts 2.0 s. Initial values; the timing study sets the final ones.

## 3b. Radar detection

| Zone | Lanes | Ft from stop bar | Calls | Extends | Delay s | Sensor |
|---|---|---|---|---|---|---|
| D1 | EB left-turn lane | 0-60 | ø5 | ø5 | 3 | S1 (P1 arm) |
| D2 | EB through lanes | 0-80 | ø2 | ø2 | 0 | S1 (P1 arm) |
| D3 | WB left-turn lane | 0-60 | ø1 | ø1 | 3 | S2 (P2 arm) |
| D4 | WB through lanes | 0-80 | ø6 | ø6 | 0 | S2 (P2 arm) |
| D5 | NB left-turn lane | 0-80 | ø8 | ø8 | 0 | S3 (P3 arm) |
| D6 | NB through lane | 0-80 | ø8 | ø8 | 0 | S3 (P3 arm) |
| D7 | SB left-turn lane | 0-80 | ø4 | ø4 | 0 | S4 (P4 arm) |
| D8 | SB through lane | 0-80 | ø4 | ø4 | 0 | S4 (P4 arm) |
| D9 | EB through lanes, advance | 165-365 | - | ø2 (dilemma zone) | 0 | A1 (P1 arm) |
| D10 | WB through lanes, advance | 165-365 | - | ø6 (dilemma zone) | 0 | A2 (P2 arm) |

Advance zones 165 to 365 ft from the stop bar: 2.5 to 5.5 s of travel at 45 mph (66 ft/s). Sensor cables are included in the radar items (special specification 680.05050004, Basis of Payment).

## 4. Intersection illuminance (lumen method check)

- Intersection box incl. crosswalks: 118 ft x 146 ft = 17,228 sq ft.
- Four 170 W Type III luminaires on the corner light standards (L1 to L4, 40 ft mounting, 12 ft arms toward the center), 24,000 lm each, CU 0.45, LLF 0.85.
- E_avg = 96,000 x 0.45 x 0.85 / 17,228 = **2.13 fc** against 22 lux (2.04 fc; RP-8-22 Major/Collector, medium pedestrian conflict).
- Preliminary: the lumen method checks the average only and the margin is small. RP-8-22 also requires Eavg/Emin <= 3.0; the point-by-point run (DIALux evo with the manufacturer's IES files, LLF as above) must confirm the average and the uniformity on the pavement inside the crosswalks before the set is issued.

## 5. Service load

| Load | VA |
|---|---|
| Controller (NEMA TS 2) and malfunction management unit | 75 |
| Vehicle signal LED modules, worst case on together (10 heads x 15 W) | 150 |
| Pedestrian countdown modules (8 x 12 W) | 96 |
| APS push-button control units (8 x 6 W) | 48 |
| Radar detection: 4 stop-bar + 2 advance sensors and interface | 120 |
| Cabinet fan and thermostat | 100 |
| Cabinet heater (thermostatic) | 500 |
| Cabinet light (40 VA) and GFCI receptacle (180 VA, NEC 220.14(I)) | 220 |
| Communications modem (future spare) | 30 |
| **Signal cabinet subtotal** | **1,339** |
| Lighting: 4 x 170 W + 4 x 75 W at PF 0.9 | 1,089 |
| **Connected load** | **2,428** |
| Design load x 1.25 (continuous) | 3,035 |

Design current: leg A **19.6 A** (the 120 V cabinet plus half of the 240 V lighting), leg B **5.7 A**. Service: 120/240 V, 1-phase, 3-wire, 60 A main, the minimum for this service under NEC 230.79(D); #6 Cu THWN-2 service conductors from the utility pole to the meter pedestal at the NE corner (point of service per the utility). Branch circuits in the pedestal: signal cabinet 1P 30 A, 120 V, 2#8 + #8 G (NYSDOT cabinet main is 30 A); lighting circuits A and B 2P 20 A, 240 V, #8 Cu with a #6 Cu equipment ground; both lighting circuits switched after their breakers by a 4P 30 A lighting contactor, 120 V coil, controlled by the photocell (670.60) on a 1P 15 A, 120 V (photocell and contactor coil) circuit. Grounding: at the service, two 5/8 in. x 8 ft ground rods at least 6 ft apart (NEC 250.53(A)(2) and (A)(3)) with a #6 Cu grounding electrode conductor (NEC 250.66), included in 680.94000008. Traffic signal grounding system (NYSDOT Standard Specifications 680-3.12, standard sheet 680-04): a 5/8 in. x 10 ft copper-clad ground rod at each mast-arm pole and pedestal pole, included in the pole items (680-5.11), and a #6 bare stranded copper ground wire (680.9403, 1,340 LF) in every conduit between the cabinet, pullboxes, poles and pedestals (both conduits where a run has two; not the spare communications conduit or the service feeder conduit), bonded to each rod, each pole's grounding lug and the cabinet ground bus and closed into one loop around the intersection through the four road crossings (the PB-4 to PB-8 crossing under the CR 47 south leg carries only the ground wire); the cabinet ground bus bonds to the service electrodes through the cabinet feeder's equipment grounding conductor. The ground wire is also the equipment grounding conductor of the signal cables in each conduit (NEC 250.118(A)(1) and 300.3(B); 250.119(A) Exception No. 3 lets the green signal conductors carry the green indications). Light standards: a 5/8 in. x 10 ft copper-clad rod at each foundation, bonded to the pole base with #6 bare stranded copper (670-3.05), included in the foundation item 670.0108 (670-5.02); the #6 Cu equipment grounding conductor of the lighting circuits (670.7501) also bonds each standard.

## 6. Voltage drop, lighting circuits (240 V, 2-wire, distributed loads)

| Circuit | Luminaire | W | Route ft | VD V | VD % |
|---|---|---|---|---|---|
| A | L3 NW corner | 170 | 179 | 0.49 | 0.2 |
| A | L4 SW corner | 170 | 280 | 0.61 | 0.26 |
| A | L5 west 200 | 75 | 342 | 0.62 | 0.26 |
| A | L6 west 420 | 75 | 673 | 0.8 | 0.33 |
| B | L1 NE corner | 170 | 102 | 0.22 | 0.09 |
| B | L2 SE corner | 170 | 203 | 0.45 | 0.19 |
| B | L7 east 200 | 75 | 366 | 0.59 | 0.24 |
| B | L8 east 420 | 75 | 698 | 0.77 | 0.32 |

Worst branch drop **0.33%** (limit 3%); service-to-panel feeder 0.10%; overall 0.43% (limit 5%). #8 is kept for pulling strength and NYSDOT practice, not for voltage drop.

## 6a. Signal conduit fill (NEC Chapter 9, Table 1: 40% for three or more conductors, 31% for two)

| Run | Conduits | Size | Cables | Cable area (sq in.) | All cables in one conduit, with a #6 | Cables split over the conduits, a #6 in each |
|---|---|---|---|---|---|---|
| Cabinet to PB-C | 2 | 3 in. | 18 | 3.80 | 52.7% | 26.5% |
| PB-C to PB-3 | 2 | 3 in. | 12 | 2.62 | 36.5% | 18.4% |
| PB-3 to PB-5 | 2 | 3 in. | 9 | 1.90 | 26.5% | 13.5% |
| PB-5 to PB-2 | 2 | 3 in. | 8 | 1.74 | 24.2% | 12.3% |
| PB-C to PB-6 | 2 | 3 in. | 6 | 1.18 | 16.6% | 8.5% |
| PB-6 to PB-1 | 2 | 3 in. | 5 | 1.01 | 14.3% | 7.3% |

Cable diameters: 19/C #14 0.74 in. and 7/C #14 0.46 in. (IMSA 19-1), radar sensor cable 0.40 in. (assumed; confirm with the radar supplier), #6 bare 0.184 in.; 3 in. conduit 7.268 sq in., 2 in. 3.291 sq in. (Chapter 9, Table 4, PVC Schedule 40 and HDPE). All 18 cables leave the cabinet through the two cabinet to PB-C conduits: in one conduit they would fill 52.7%, so they are split between both (26.5% each). Every other run is at or below 36.5% even with all its cables in one conduit; the six fullest runs are listed. Each listed run holds three or more conductors (a multiconductor cable counts as one, Chapter 9 Note 9, and the #6 counts, Note 3), so 40% applies. The pedestal conduits and PB-1 to PB-8 hold one 7/C cable and the #6, two conductors, so 31% applies: they fill 5.9% or less. The PB-4 to PB-8 crossing holds only the #6.

## 7. Quantities

See `quantities.csv`; priced in `estimate.md`.
