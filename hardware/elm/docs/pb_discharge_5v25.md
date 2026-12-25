# Path budget: 5 V 2.5 A at J4 (12.5 W) discharge: path budget (AP50P20K Q2)

Loads: 5 V 2.5 A at J4 (12.5 W) 12.50 W out at 90 %. Naive current P/(eff x V) ignores the path; the rows below solve I x (V - I R) = P.

| Source | R corner | R total mOhm | Naive I (A) | Solved I (A) | Node V | Path loss W (on board) | Converter loss W | Max load W at this corner | Min source V for full load | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| empty 3.00 V | hot | 147.1 | 4.63 | 7.11 | 1.95 | 5.41 (5.41) | 1.39 | 5.0 | 3.46 | **U3 BATFET (discharge): BATFET_OCP 6.0 A typ, 100 us deglitch 7.11 A > 6.00 A -> LATCHES: BATFET off until USB input returns**; **node 1.95 V < TPS61088 VIN UVLO rising (2.7 V max) 2.70 V -> LATCHES: boost off until VIN recovers**; F1 10 A fuse: F1 10 A at 75 % continuous / 85 C derating (6.75 A) 7.11 A > 6.75 A |
| empty 3.00 V | typ | 100.6 | 4.63 | 5.73 | 2.42 | 2.48 (2.48) | 1.39 | 7.2 | 3.22 | **node 2.42 V < TPS61088 VIN UVLO rising (2.7 V max) 2.70 V -> LATCHES: boost off until VIN recovers** |
| nominal 3.70 V | hot | 147.1 | 3.75 | 4.59 | 3.02 | 2.26 (2.26) | 1.39 | 15.2 | 3.46 | ok |
| nominal 3.70 V | typ | 100.6 | 3.75 | 4.24 | 3.27 | 1.36 (1.36) | 1.39 | 16.7 | 3.22 | ok |
| full 4.20 V | hot | 147.1 | 3.31 | 3.82 | 3.64 | 1.56 (1.56) | 1.39 | 17.9 | 3.46 | ok |
| full 4.20 V | typ | 100.6 | 3.31 | 3.62 | 3.84 | 0.99 (0.99) | 1.39 | 19.4 | 3.22 | ok |

## Elements at the worst corner (highest current)

| Element | R mOhm | I (A) | P (W) | Limits |
|---|---|---|---|---|
| source 1S cell + holder (assumed) | 40.0 | 7.11 | 2.020 | - |
| copper bat_plus_discharge | 3.8 | 7.11 | 0.190 | - |
| F1 10 A fuse | 7.0 | 7.11 | 0.353 | F1 10 A at 75 % continuous / 85 C derating (6.75 A) 6.75 A |
| copper bat_fuse_charger_discharge | 9.8 | 7.11 | 0.497 | - |
| U3 BATFET (discharge) | 30.0 | 7.11 | 1.515 | BATFET_OCP 6.0 A typ, 100 us deglitch 6.00 A (latches) |
| copper vsys_discharge | 2.6 | 7.11 | 0.134 | - |
| Q2 (AP50P20K candidate) | 18.6 | 7.11 | 0.939 | Q2 TO-252 dissipation review limit (Tj checked by thermal solve) 2.50 W |
| copper boost_vin | 4.8 | 7.11 | 0.244 | - |
| copper gnd_discharge_j4 | 1.1 | 7.11 | 0.055 | - |
| Q5 pass FET | 6.5 | 7.11 | 0.328 | - |
| copper q4d_discharge | 0.7 | 7.11 | 0.037 | - |
| Q4 pass FET + HY2113 OCD sense | 6.5 | 7.11 | 0.328 | HY2113 discharge OCD 250 mV +/-15 mV over Q4+Q5 (~18 A hot est.) 18.00 A (latches) |
| copper u4vss_discharge | 5.4 | 7.11 | 0.275 | - |
| Q3 reverse-polarity FET | 6.5 | 7.11 | 0.328 | - |
| copper bat_minus_discharge | 3.7 | 7.11 | 0.186 | - |

2 corner(s) or transient(s) cross a limit or have no operating point
