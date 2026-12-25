# Path budget: 5 V / 0.9 A (4.5 W) at 3.0 V empty cell, hot/typ: derated thermal corner below UVLO limit

Loads: 5 V 0.9 A at J4 (4.5 W) 4.50 W out at 90 %. Naive current P/(eff x V) ignores the path; the rows below solve I x (V - I R) = P.

| Source | R corner | R total mOhm | Naive I (A) | Solved I (A) | Node V | Path loss W (on board) | Converter loss W | Max load W at this corner | Min source V for full load | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| empty 3.00 V | hot | 147.1 | 1.67 | 1.83 | 2.73 | 0.36 (0.36) | 0.50 | 5.0 | 2.97 | ok |
| empty 3.00 V | typ | 100.6 | 1.67 | 1.77 | 2.82 | 0.24 (0.24) | 0.50 | 7.2 | 2.89 | ok |

## Elements at the worst corner (highest current)

| Element | R mOhm | I (A) | P (W) | Limits |
|---|---|---|---|---|
| source 1S cell + holder (assumed) | 40.0 | 1.83 | 0.134 | - |
| copper bat_plus_discharge | 3.8 | 1.83 | 0.013 | - |
| F1 10 A fuse | 7.0 | 1.83 | 0.023 | F1 10 A at 75 % continuous / 85 C derating (6.75 A) 6.75 A |
| copper bat_fuse_charger_discharge | 9.8 | 1.83 | 0.033 | - |
| U3 BATFET (discharge) | 30.0 | 1.83 | 0.101 | BATFET_OCP 6.0 A typ, 100 us deglitch 6.00 A (latches) |
| copper vsys_discharge | 2.6 | 1.83 | 0.009 | - |
| Q2 (AP50P20K candidate) | 18.6 | 1.83 | 0.062 | Q2 TO-252 dissipation review limit (Tj checked by thermal solve) 2.50 W |
| copper boost_vin | 4.8 | 1.83 | 0.016 | - |
| copper gnd_discharge_j4 | 1.1 | 1.83 | 0.004 | - |
| Q5 pass FET | 6.5 | 1.83 | 0.022 | - |
| copper q4d_discharge | 0.7 | 1.83 | 0.002 | - |
| Q4 pass FET + HY2113 OCD sense | 6.5 | 1.83 | 0.022 | HY2113 discharge OCD 250 mV +/-15 mV over Q4+Q5 (~18 A hot est.) 18.00 A (latches) |
| copper u4vss_discharge | 5.4 | 1.83 | 0.018 | - |
| Q3 reverse-polarity FET | 6.5 | 1.83 | 0.022 | - |
| copper bat_minus_discharge | 3.7 | 1.83 | 0.012 | - |

0 corner(s) or transient(s) cross a limit or have no operating point
