# Item Type quantity check

Pay quantities read from the Item Types on the elements of the MicroStation design models
(Lighting Plan, Removals, Signal Plan), compared with the
calculated quantities in `calcs/out/quantities.csv` that the estimate prices. The 20 items carried on the models are listed in `mstn/compare_items.py`; a missing, misplaced or extra tag fails the check.

| Item | Description | Unit | Model | Tagged elements | Model quantity | Calculated | Check |
|---|---|---|---|---:|---:|---:|---|
| 619.01 | Basic work zone traffic control | LS | | 0 | | 1 | from schedules and calcs |
| 680.79000001 | Remove traffic signal equipment (span and tether wires, 4 wood poles, heads, cabinet, service, loop lead-ins) | LS | Removals | 9 | 9 elements, 1 LS | 1 | matches |
| 206.03 | Conduit excavation and backfill including surface restoration (open-cut trench) | LF | | 0 | | 1200 | from schedules and calcs |
| 680.5001 | Pole excavation and concrete foundation | CY | | 0 | | 15.7 | from schedules and calcs |
| 680.5002 | Concrete base for controller cabinet | EACH | | 0 | | 1 | from schedules and calcs |
| 680.510601 | Pullbox, 26x18 in. rectangular or 24 in. circular, reinforced concrete | EACH | Signal Plan | 9 | 9 | 9 | matches |
| 680.520708 | Traffic signal conduit, rigid plastic, class 1 or 2, 3 in. | LF | Signal Plan | 14 | 829 | 829 | matches |
| 680.520706 | Traffic signal conduit, rigid plastic, class 1 or 2, 2 in. | LF | Signal Plan | 10 | 249 | 249 | matches |
| 680.5301 | Trenchless installation method for conduit (road crossings, pullbox to pullbox) | LF | Signal Plan, Lighting Plan | 6 | 534 | 534 | matches |
| 680.621845 | Traffic signal pole, mast arm, 18 ft mounting height, 45 ft arm | EACH | Signal Plan | 2 | 2 | 2 | matches |
| 680.621835 | Traffic signal pole, mast arm, 18 ft mounting height, 35 ft arm | EACH | Signal Plan | 2 | 2 | 2 | matches |
| 680.670802 | Pedestrian signal pole, post top mount, 8 ft overall, aluminum | EACH | Signal Plan | 8 | 8 | 8 | matches |
| 680.810601 | Traffic signal section, polycarbonate, type I, 12 in. | EACH | Signal Plan | 10 | 32 | 32 | matches |
| 680.810101 | Traffic signal module, 12 in., red ball, LED | EACH | | 0 | | 8 | from schedules and calcs |
| 680.810103 | Traffic signal module, 12 in., yellow ball, LED | EACH | | 0 | | 8 | from schedules and calcs |
| 680.810105 | Traffic signal module, 12 in., green ball, LED | EACH | | 0 | | 8 | from schedules and calcs |
| 680.810102 | Traffic signal module, 12 in., red arrow, LED | EACH | | 0 | | 2 | from schedules and calcs |
| 680.810104 | Traffic signal module, 12 in., yellow arrow, LED (steady and flashing) | EACH | | 0 | | 4 | from schedules and calcs |
| 680.810106 | Traffic signal module, 12 in., green arrow, LED | EACH | | 0 | | 2 | from schedules and calcs |
| 680.8199 | Backplates for traffic signal heads (retroreflective border) | EACH | | 0 | | 10 | from schedules and calcs |
| 680.81210004 | Traffic signal bracket assembly, one way, mast arm mount | EACH | | 0 | | 10 | from schedules and calcs |
| 680.813109 | Pedestrian signal section, polycarbonate, for 16x18 in. module | EACH | | 0 | | 8 | from schedules and calcs |
| 680.815002 | Pedestrian signal module, 16x18 in., hand/man with countdown, LED | EACH | Signal Plan | 8 | 8 | 8 | matches |
| 680.8142 | Pedestrian signal post top mount assembly | EACH | | 0 | | 8 | from schedules and calcs |
| 680.8151 | Accessible pedestrian signal (APS), without post | EACH | Signal Plan | 8 | 8 | 8 | matches |
| 680.05050004 | Radar detection system, stop bar (one system, four approach sensors, cables included) | EACH | Signal Plan | 4 | 1 | 1 | matches |
| 680.05060004 | Advance radar sensor assembly (cable included) | EACH | Signal Plan | 2 | 2 | 2 | matches |
| 680.80149305 | NEMA TS 2 actuated traffic signal controller and cabinet | EACH | Signal Plan | 1 | 1 | 1 | matches |
| 680.94000008 | Traffic signal service entrance | EACH | Signal Plan | 1 | 1 | 1 | matches |
| 680.731914 | Signal cable, 19 conductor, 14 AWG | LF | | 0 | | 930 | from schedules and calcs |
| 680.730714 | Signal cable, 7 conductor, 14 AWG | LF | | 0 | | 1540 | from schedules and calcs |
| 680.9403 | Ground wire, #6 bare stranded copper (traffic signal grounding system) | LF | | 0 | | 1340 | from schedules and calcs |
| 670.1540 | Aluminum light standard for single davit arm, 40 ft mounting height | EACH | Lighting Plan | 8 | 8 | 8 | matches |
| 670.1712 | Aluminum davit arm, 12 ft | EACH | | 0 | | 8 | from schedules and calcs |
| 670.0108 | Foundation for light standards, 8 ft long | EACH | | 0 | | 8 | from schedules and calcs |
| 670.19 | Breakaway transformer base (aluminum) | EACH | | 0 | | 8 | from schedules and calcs |
| 670.01101302 | LED highway luminaire, 10-135 W, Type III distribution, metallic titanium | EACH | Lighting Plan | 4 | 4 | 4 | matches |
| 670.01100302 | LED highway luminaire, 10-135 W, Type II distribution, metallic titanium | EACH | Lighting Plan | 4 | 4 | 4 | matches |
| 670.2602 | Rigid plastic conduit, 2 in. (lighting) | LF | Lighting Plan | 21 | 1,414 | 1414 | matches |
| 670.3006 | Pullboxes 5 to 7.5 cu ft inside volume (lighting) | EACH | Lighting Plan | 6 | 6 | 6 | matches |
| 670.7005 | Single conductor cable, no. 8 | LF | | 0 | | 4110 | from schedules and calcs |
| 670.7501 | Ground wire, no. 6 AWG | LF | | 0 | | 2040 | from schedules and calcs |
| 670.60 | Photoelectric controls | EACH | | 0 | | 1 | from schedules and calcs |

20 of 20 pay items carried on the models match; 0 differ or are missing; 23 come from the schedules and calculations (cable, signal modules, foundations, conductors) rather than from single plan elements.

Conduit lines carry the run length times the number of conduits in the trench, plus the riser
allowance used in the calculation. The stop-bar radar system is one pay unit spread over its four
approach sensors (0.25 each). The removals lump sum is tagged on each element it covers.
