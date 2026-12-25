# Path budget: 12 V 1.0 A at J2/J3 (12.0 W) discharge: path budget (AP50P20K Q2)

Loads: 12 V 1.0 A at J2/J3 (12.0 W) 12.00 W out at 90 %. Naive current P/(eff x V) ignores the path; the rows below solve I x (V - I R) = P.

| Source | R corner | R total mOhm | Naive I (A) | Solved I (A) | Node V | Path loss W (on board) | Converter loss W | Max load W at this corner | Min source V for full load | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| empty 3.00 V | hot | 147.1 | 4.44 | 6.54 | 2.04 | 4.58 (4.58) | 1.33 | 5.0 | 3.43 | **U3 BATFET (discharge): BATFET_OCP 6.0 A typ, 100 us deglitch 6.54 A > 6.00 A -> LATCHES: BATFET off until USB input returns**; **node 2.04 V < TPS61088 VIN UVLO rising (2.7 V max) 2.70 V -> LATCHES: boost off until VIN recovers** |
| empty 3.00 V | typ | 100.6 | 4.44 | 5.43 | 2.45 | 2.23 (2.23) | 1.33 | 7.2 | 3.20 | **node 2.45 V < TPS61088 VIN UVLO rising (2.7 V max) 2.70 V -> LATCHES: boost off until VIN recovers** |
| nominal 3.70 V | hot | 147.1 | 3.60 | 4.36 | 3.06 | 2.03 (2.03) | 1.33 | 15.2 | 3.43 | ok |
| nominal 3.70 V | typ | 100.6 | 3.60 | 4.05 | 3.29 | 1.24 (1.24) | 1.33 | 16.7 | 3.20 | ok |
| full 4.20 V | hot | 147.1 | 3.17 | 3.64 | 3.66 | 1.42 (1.42) | 1.33 | 17.9 | 3.43 | ok |
| full 4.20 V | typ | 100.6 | 3.17 | 3.46 | 3.85 | 0.91 (0.91) | 1.33 | 19.4 | 3.20 | ok |

## Elements at the worst corner (highest current)

| Element | R mOhm | I (A) | P (W) | Limits |
|---|---|---|---|---|
| source 1S cell + holder (assumed) | 40.0 | 6.54 | 1.713 | - |
| copper bat_plus_discharge | 3.8 | 6.54 | 0.162 | - |
| F1 10 A fuse | 7.0 | 6.54 | 0.300 | F1 10 A at 75 % continuous / 85 C derating (6.75 A) 6.75 A |
| copper bat_fuse_charger_discharge | 9.8 | 6.54 | 0.421 | - |
| U3 BATFET (discharge) | 30.0 | 6.54 | 1.284 | BATFET_OCP 6.0 A typ, 100 us deglitch 6.00 A (latches) |
| copper vsys_discharge | 2.6 | 6.54 | 0.113 | - |
| Q2 (AP50P20K candidate) | 18.6 | 6.54 | 0.796 | Q2 TO-252 dissipation review limit (Tj checked by thermal solve) 2.50 W |
| copper boost_vin | 4.8 | 6.54 | 0.207 | - |
| copper gnd_discharge_j2 | 1.0 | 6.54 | 0.044 | - |
| Q5 pass FET | 6.5 | 6.54 | 0.278 | - |
| copper q4d_discharge | 0.7 | 6.54 | 0.031 | - |
| Q4 pass FET + HY2113 OCD sense | 6.5 | 6.54 | 0.278 | HY2113 discharge OCD 250 mV +/-15 mV over Q4+Q5 (~18 A hot est.) 18.00 A (latches) |
| copper u4vss_discharge | 5.4 | 6.54 | 0.233 | - |
| Q3 reverse-polarity FET | 6.5 | 6.54 | 0.278 | - |
| copper bat_minus_discharge | 3.7 | 6.54 | 0.157 | - |

2 corner(s) or transient(s) cross a limit or have no operating point
