# ETAP Model of a ~10 MW Data Center Microgrid

A design study of a generic 10.4 MW hyperscale data center power system, modelled in ETAP 24.0.2. It covers short-circuit duty against equipment ratings (ANSI C37 method), independent hand-calculation checks, and load flow in four switching states. Phase 2 adds protection coordination (time-current curves in ETAP Star), IEEE 1584 arc flash on one critical path, and an independent load-flow and short-circuit check in Python (pandapower). It is **not** a model of any real facility.

## System

- Two 34.5 kV utility feeds (500 MVAsc, X/R 10) into MV-A and MV-B with a normally open tie
- Three 7.5 MVA 34.5/13.8 kV transformers: TR1 and TR2 in service, TR3 as a swing path
- 13.8 kV switchgear SWGR-A and SWGR-B, low-resistance grounded (400 A resistors)
- Four 4 MW diesel generators (N+1) and two 2.5 MVA battery storage units (5.05 MWh nominal each)
- 13.8/0.48 kV unit substations, dual-corded UPS and IT load (8.0 MW IT, 1.5 MW cooling, 0.4 MW auxiliary)
- IT block 1 is modelled in detail; IT blocks 2 to 4 are lumped

## Main results

All values come from ETAP runs. Details and sources are in the report.

| Check | Result |
|---|---|
| Load flow, normal state | Converged at 10.41 MW against a 10.3 MW design load |
| Transformer loading, any single utility or transformer loss | 77 % at most |
| Bus voltages, all four states | 98.0 % to 102.6 % |
| Island, utilities lost | Four generators carry 10 380 kW, 56 to 60 % of their 5 MVA rating |
| 3-phase fault at 13.8 kV SWGR-A | 6.710 kA with generators, 3.924 kA grid only |
| Line-to-ground fault at SWGR-A | 1.168 kA (resistance grounding) |
| Highest equipment utilization | 33 % (34.5 kV switchgear bracing); breakers 26 to 29 % |
| Hand calculation versus ETAP | Within 1.1 % |

The 0.48 kV fault current at the lumped boards LV-2A and LV-2B (87.5 kA) is an artifact of lumping three 2.5 MVA units into one 7.5 MVA transformer. Boards fed by single 2.5 MVA units see about 41 to 44 kA. This is explained in the report.

## Phase 2: protection coordination and arc flash

Critical path: 34.5 kV utility → TR1 → SWGR-A → US-1A → LV-1A (relays R-T1, R-S1, R-F1A and the LV breaker CB-LV1A), normal configuration, generators open. Pickups and time dials are my own settings on library devices. Details, settings and figures are in `protection_arc_flash/`.

| Check | Result |
|---|---|
| Fault on SWGR-A (3.924 kA) | R-S1 operates at 430 ms, R-T1 would operate at 918 ms as backup |
| Fault on LV-1A (36.195 kA) | CB-LV1A 60 ms, R-F1A 457 ms, R-S1 1959 ms, R-T1 4716 ms |
| Smallest gap between neighbouring devices | 397 ms (target 200 to 300 ms) |
| Arc flash, SWGR-A (36 in) | 2.87 cal/cm², clearing time 0.533 s, level B |
| Arc flash, LV-1A (18 in) | 3.31 cal/cm², clearing time 0.06 s, level B |
| Arc flash, line side of CB-LV1A (18 in) | 37.03 cal/cm², clearing time 0.76 s, level E (highest value in the study) |
| SWGR-A with a temporary instantaneous element on R-S1 (1600 A, 0.05 s) | 0.719 cal/cm², clearing time 0.133 s, level A. What-if run only, settings reverted |
| MCC-A and SWGR-B | Not evaluated: no device with a curve upstream |
| pandapower vs ETAP, load flow | Bus voltages within 0.03 %, transformer flows within 0.01 MW |
| pandapower vs ETAP, short circuit | 34.5 kV within 0.1 %; 6 to 11 % higher at 0.48 and 13.8 kV (IEC 60909 vs ANSI) |

All protection and arc-flash numbers come from ETAP runs; the hand check with the U3 curve equation reproduces the ETAP trip times. The pandapower model rebuilds the network from the ETAP exports; the UPS efficiency (96 %) and input power factor (0.9) were back-calculated from the ETAP flows because they are not in the export, so the flows at the unit substations are not an independent check. See `python/README.md`.

## Method

Every input in the Design Basis table carries one label: **Public** (published source, named), **Library** (ETAP library data), **Assumed** (typical for the application, no source claimed) or **Calculated**. Only one input, the 5.75 % unit-substation impedance, traces to a published document; the rest is assumed.

Short-circuit study: ANSI C37, 1/2 cycle network, maximum case. Load flow: four steady-state end states (normal, Utility-A lost, TR1 lost, island), with breakers set by hand to the position that automatic transfer would reach.

## Repository contents

| Path | What it is |
|---|---|
| `report/Design_Basis_ETAP_v3.pdf` | Design Basis, short-circuit results, hand calculation, load flow, limitations (also `.docx`) |
| `etap_reports/SC_01_momentary_duty.pdf` | ETAP momentary duty report |
| `etap_reports/SC_02_interrupting_duty.pdf` | ETAP interrupting duty report |
| `etap_reports/SC_03_line_to_ground_max.pdf` | ETAP line-to-ground fault report, maximum case |
| `screenshots/LF_01_normal.png` to `LF_04_island.png` | Load flow: normal, Utility-A lost, TR1 lost, island |
| `screenshots/SC_01_3ph_max.png` | 3-phase fault currents, generators in service |
| `screenshots/SC_02_3ph_grid_only.png` | 3-phase fault currents, generators out of service |
| `screenshots/SC_03_lg_max.png` | Line-to-ground fault currents, generators in service |
| `protection_arc_flash/Protection_Arc_Flash_ETAP_Phase2.pdf` | Phase 2 report: settings, coordination results, arc flash, limitations (also `.docx`) |
| `protection_arc_flash/protection_settings.md` | Protection settings and ETAP trip-time tables |
| `protection_arc_flash/figures/` | ETAP Star time-current curves, sequence of operation, arc-flash one-line |
| `data/etap_export/` | ETAP exports (model data, load flow, short circuit, arc flash) as CSV and xlsx, with a README |
| `python/pp_crosscheck.py` | pandapower cross-check of load flow and short circuit; results in `python/results/` |
| `concept/Concept_One_Line_v1.pdf` | Initial concept diagram. Some values were revised during the build; the report holds the final data |

The ETAP project file is not included. The screenshots and reports show all results.

## Limitations

- Lumped IT blocks inflate the fault current at LV-2A and LV-2B
- Breaker close-and-latch ratings use legacy multipliers (1.6 and 2.7); duty is below a third of every rating, so no conclusion changes
- 0.48 kV breakers are not modelled; the 0.48 kV duty is compared by hand with a 65 kA rating
- Part of the generator reactance set comes from ETAP typical data
- Load flow is steady state: transfer time, generator start and battery response are not modelled, and the batteries carry no load in the four states
- The grid-only fault currents are read from the one-line diagram, not from a printed report
- Phase 2 covers one path only; MCC-A and SWGR-B have no arc-flash result, ground faults are not modelled, and the 34.5 kV level is outside IEEE 1584
- Protection settings and breaker opening time (83.3 ms) are my own assumptions on library devices; the arc-flash enclosure data are generic

## Tools

ETAP 24.0.2 (ANSI C37 short circuit, Star protection coordination, IEEE 1584-2018 arc flash), Python with pandapower 3.5.
