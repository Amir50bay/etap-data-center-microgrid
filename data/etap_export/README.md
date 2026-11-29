# ETAP export (2026-11-27)

Source: ETAP 24.0.2, project Data_Center, Config Normal, Revision Base. File > DataX > Excel > Export (Edit mode).
Original workbook: ETAP_TabularData_2026-11-27.xlsx (same folder). CSVs below are the non-empty sheets of that workbook.
Header cells combine the multi-row ETAP headers with " | ".

| CSV | Content |
|---|---|
| Bus.csv | 15 buses, nominal kV |
| Two_Winding_Transformer.csv | TR1-TR3, US-xx: MVA, kV, %Z, X/R, tap |
| Utility.csv | Utility-A/B, 500 MVAsc, X/R 10, 34.5 kV |
| Synchronous_Generator.csv | GEN1/GEN2, 4 MW, 13.8 kV, subtransient X |
| Induction_Motor.csv, Static_Load.csv | loads |
| Inverter.csv | BESS-A/B |
| HVCB.csv, LVCB.csv | breakers (ratings, Open/Closed status) |
| Current_Transformer.csv, Universal_Relay.csv | CTs and relays |

## Known gap
The Excel export leaves the From/To (connectivity) columns empty, for transformers and breakers alike. Network topology cannot be rebuilt from these files alone. Topology comes from the one-line diagram / Design_Basis_ETAP, or from the ETAP load flow report (still to be exported).
No Cable or Transmission Line rows exist in the model.

## Short-circuit reference values (ETAP SC, 3-phase, GEN1/GEN2 breakers open)
SWGR-A 3.924 kA, LV-1A 36.195 kA, MCC-A 42.542 kA.

## Load Flow results (added 2026-11-27)

Source: ETAP 24.0.2 Load Flow, study case LF, output LF_Final, loading category Design, Newton-Raphson (Adaptive). Exported from the Report Manager (Crystal viewer, Excel data-only).

- `LF_Final_report.xlsx` is the full raw report as exported.
- `LF_Bus_Voltages.csv`: bus kV, voltage in %, angle in degrees. IT-1/IT-2/IT-4 bus (swing in ETAP) and the UPS output nodes are fixed at 100 %, 0 deg.
- `LF_Branch_Flows.csv`: per transformer, MW/Mvar at both ends, losses, voltage at both ends. For the US-xx transformers ETAP lists the LV bus as "From", so their From flows are negative (power goes SWGR to LV). Loss total: 104.0 kW, 939.9 kvar.

Key totals: source at MV-A and MV-B 10.43 MW / 5.84 Mvar total, PF 87.26 % lagging. SWGR-A/B 99.63 %, LV buses 98.03 %, MCC 98.22 %. SWGR-3 is 102.56 % because TR3 sits at -2.5 % tap with no load (ETAP marginal alert, over-voltage).

Known quirk: ETAP treats the IT buses as swing buses and the Result Analyzer aborts on the IT-1 loop (UPS-1A and UPS-1B). For pandapower, model the IT loads as plain loads (2 + 3 + 3 MW) behind the UPS and compare SWGR/LV voltages and TR1/TR2 flows with these CSVs.

## Short-circuit results (added 2026-11-29)

Source: ETAP 24.0.2, ANSI 3-phase device duty, study case SC, Max prefault (97.5 % of base on LV/13.8 kV per ETAP), generators GEN1-4 open (not contributing), Utility-A/B 500 MVAsc X/R 10 each. Output saved by ETAP as Untitled.SA1S; the model was not changed.

- `SC_Final_report.xlsx`: full raw ETAP report.
- `SC_Bus_Faults.csv`: per bus, symmetrical kA at 1/2 cycle, X/R, multiplying factor, asymmetrical rms kA, peak kA, and the 1.5 to 4 cycle symmetrical value where ETAP reports it (MV and 13.8 kV buses).
- `SC_Contributions.csv`: per faulted bus, each contributor with real/imag/magnitude kA at 1/2 cycle.

Key values (kA sym, 1/2 cycle): MV-A/MV-B/MV-3 8.477, SWGR-A/B 3.924, SWGR-3 3.671, LV-1A/B 36.195, LV-2A/B 66.915, MCC-A/B 42.542, IT-1 9.02, IT-2/IT-4 13.53. BESS contributes only about 0.05 to 0.1 kA (inverter model). For the pandapower check use the ANSI/IEC difference in mind: pandapower runs IEC 60909, so expect small differences.

## Arc-flash results (added 2026-11-29)

Source: ETAP 24.0.2 Arc Flash, IEEE 1584-2018, output AF_Base_Grid_2 (normal case, generators open). `AF_Final_report.xlsx` is the raw report.

| Bus | Bolted kA | Arcing kA | FCT (cycles) | Clearing device | Incident energy (cal/cm2) | Boundary (ft) | Working distance (in) |
|---|---|---|---|---|---|---|---|
| LV-1A | 36.195 | 27.379 | 3.6 | CB-LV1A | 3.31 | 2.83 | 18 |
| LV-1A line side of CB-LV1A | 36.195 | 24.004 | 45.63 | R-F1A (CB-F1A) | 37.03 | 12.82 | 18 |
| SWGR-A | 3.924 | 3.680 | 31.96 | R-S1 (CB-S1) | 2.87 | 5.23 | 36 |
| MCC-A | 42.542 | 30.553 | not determined | none upstream | n/a | n/a | 18 |
| SWGR-B | 3.924 | 3.680 | not determined | none upstream | n/a | n/a | 36 |
