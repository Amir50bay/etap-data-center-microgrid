# Protection settings and ETAP trip times (critical path 34.5 kV → TR1 → SWGR-A → US-1A → LV-1A)

Source: ETAP 24.0.2, Star mode, Sequence-of-Operation (SQOP), 3-phase symmetrical fault, study case SM, Config Normal (GEN1/GEN2 breakers open). Times are read from ETAP, not hand-calculated.

Label legend: Library = from ETAP device library; Assumed = my design choice or placeholder; Calculated = derived from model results or FLA.

## 1. Settings

| Device | Type / model | CT | Function | Setting (relay A) | Primary equivalent | Source label |
|---|---|---|---|---|---|---|
| CB-LV1A | ABB Emax2 E4.2 S-A 3600 A, Ekip Dip LSI | built-in | L (I1, t1) | I1 = 1.0·In, t1 = 3 | 3600 A | Library device, settings Assumed |
| | | | S (I2, t2) | I2 = 2.0·In, t2 = 0.1 s | 7200 A | Assumed |
| | | | I (I3) | I3 = 4.0·In | 14400 A | Assumed |
| R-F1A | SEL 751A | 200:5 | 51, curve U3 | pickup 3.75 A, TD 3 | 150 A at 13.8 kV (143 % of US-1A FLA 104.6 A) | Relay Library; settings Assumed/Calculated |
| | | | 50 | 50 A, 0.01 s | 2000 A | Assumed |
| R-S1 | SEL 751A | 400:5 | 51, curve U3 | pickup 5 A, TD 3 | 400 A at 13.8 kV (127 % of TR1 FLA 313.8 A) | Relay Library; settings Assumed/Calculated |
| | | | 50 | disabled | n/a | Assumed |
| R-T1 | SEL 751A | 200:5 (34.5 kV side) | 51, curve U3 | pickup 4.5 A, TD 6 | 180 A at 34.5 kV = 450 A at 13.8 kV (143 % of TR1 FLA 125.5 A) | Relay Library; settings Assumed/Calculated |
| | | | 50 | 75 A, 0.01 s | 3000 A at 34.5 kV | Assumed |

Breaker opening time for CB-F1A, CB-S1 and CB-T1: 83.3 ms (5 cycles), as set in ETAP (Assumed).
R-T1 TD was raised from 5 to 6 to keep at least 0.3 s margin to R-S1 at the SWGR-A fault.

## 2. ETAP Sequence-of-Operation results

### 2a. Fault on LV-1A (3-phase, 36.195 kA)

| Order | Device | Current seen | Operate time (ms) | Breaker opens (ms) |
|---|---|---|---|---|
| 1 | CB-LV1A (LSI) | 36.195 kA | 60 | 60 |
| 2 | R-F1A (51) → CB-F1A | 1.259 kA | 457 | 540 |
| 3 | R-S1 (51) → CB-S1 | 1.129 kA | 1959 | 2042 |
| 4 | R-T1 (51) → CB-T1 | 0.463 kA (34.5 kV side) | 4716 | 4799 |

### 2b. Fault on SWGR-A (3-phase, 3.924 kA)

| Order | Device | Current seen | Operate time (ms) | Breaker opens (ms) |
|---|---|---|---|---|
| 1 | R-S1 (51) → CB-S1 | 3.658 kA | 430 | 513 |
| 2 | R-T1 (51) → CB-T1 | 1.501 kA (34.5 kV side) | 918 | 1001 |

Note: SQOP lists every device that would operate if the fault were not cleared first. The first device in each list is the one that actually clears the fault.

## 3. Coordination margins

| Pair | Fault | Operate-time gap | Meets 0.2–0.3 s target |
|---|---|---|---|
| CB-LV1A → R-F1A | LV-1A | 457 − 60 = 397 ms | yes |
| R-F1A → R-S1 | LV-1A | 1959 − 457 = 1502 ms | yes |
| R-S1 → R-T1 | LV-1A | 4716 − 1959 = 2757 ms | yes |
| R-S1 → R-T1 | SWGR-A | 918 − 430 = 488 ms | yes |

Gap between R-S1 breaker opening (513 ms) and R-T1 operating (918 ms) at the SWGR-A fault: 405 ms.

## 4. Cross-checks and limits

- Hand check with the U3 equation t = TD·(0.0963 + 3.88/(M²−1)), M = I/pickup, matches ETAP for R-F1A (0.457 s), R-S1 (1.96 s and 0.430 s) and R-T1 (0.918 s).
- Arc flash final clearing time for SWGR-A was 31.96 cycles (0.533 s) against 0.513 s here; the 20 ms gap is not explained yet.
- Only one critical path is documented. Path B (SWGR-B) is assumed symmetric; not checked in detail.
- Ground-fault protection is not modeled.
- CB-LV1A interrupting rating (65 kA) is a library value (Library/Assumed).
