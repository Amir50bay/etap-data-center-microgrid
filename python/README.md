# pandapower cross-check of the ETAP model

Script: `pp_crosscheck.py` (pandapower 3.5.6). Input: only the ETAP CSV exports in `data/etap_export`. Run from the repository root: `pip install pandapower` then `python python/pp_crosscheck.py`.
Outputs: `results/PP_vs_ETAP_LF_Bus_Voltages.csv`, `results/PP_vs_ETAP_LF_Transformer_Flows.csv`, `results/PP_vs_ETAP_SC_Bus_Faults.csv`.

## Model
Normal configuration, generators open, BESS idle (0 MW). Utility-A/B 500 MVAsc, X/R 10 at MV-A/MV-B. CB-3A closed (MV-3 on MV-A), TR3 unloaded.
TR1-TR3, US-xx: rating, %Z, X/R and the -2.5 % primary tap from `Two_Winding_Transformer.csv`.
IT loads (2 + 3 + 3 MW) are plain loads at the LV buses behind the UPS: P = IT load / 0.96, input pf 0.9 (both back-calculated from the ETAP flows at US-1A and US-2A; the UPS data itself is not in the CSV export).
Motors CH1-CH4 (500 kW, 75 % load, pf 92.2 %, eff 93.4 %, LRC 600 %, R/X from starting pf 17.4 %), AUX-A/B 200 kW pf 0.9.

## Load flow: matches
- Bus voltages: all within 0.03 % of ETAP (e.g. SWGR-A 99.619 vs 99.625 %, LV-1A 98.011 vs 98.031 %, SWGR-3 102.564 % in both).
- Angles: within 0.025 deg.
- Transformer flows (HV side): TR1/TR2 5.222 vs 5.215 MW (0.007 MW), US-1A/1B 1.0470 vs 1.0469 MW, US-2A/2B 3.1410 vs 3.1408 MW, US-MA/MB 1.0077 vs 1.0006 MW. Losses 26.4 vs 26.3 kW (TR1).
- The remaining 0.007 MW at US-MA is the motor/static load model (pandapower: constant power; ETAP: voltage dependent).

## Short circuit: same order of magnitude, 0 to 11 % higher in pandapower (IEC 60909 vs ANSI)
| Bus | pandapower Ik'' (kA) | ETAP 1/2 cycle (kA) | diff |
|---|---|---|---|
| MV-A/MV-B/MV-3 | 8.472 | 8.477 | -0.1 % |
| SWGR-A/B | 4.255 | 3.924 | +8.4 % |
| SWGR-3 | 3.990 | 3.671 | +8.7 % |
| LV-1A/B | 38.65 | 36.195 | +6.8 % |
| LV-2A/B | 71.07 | 66.915 | +6.2 % |
| MCC-A/B | 47.04 | 42.542 | +10.6 % |

Reading: the MV result agrees to 0.1 %, so the utility and transformer impedances are modelled the same way. The 6 to 11 % gap on the lower buses is a standards difference, not a model error as far as I can tell: IEC 60909 uses a voltage factor c = 1.05 (LV) and 1.10 (above 1 kV) and a transformer correction factor, while the ETAP ANSI run uses its own prefault voltage setting (see README). I did not isolate the individual contributions of these effects. Not modelled in pandapower: BESS inverters (ETAP gives them only 0.05 to 0.1 kA). ETAP SWGR-A is 0.25 kA above SWGR-3, pandapower gives 0.27 kA: the motor contribution through US-MA.
