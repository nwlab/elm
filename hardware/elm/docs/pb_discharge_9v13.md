# Path budget: 9 V 1.3 A at J2/J3 (11.7 W) discharge: path budget (AP50P20K Q2)

Loads: 9 V 1.3 A at J2/J3 (11.7 W) 11.70 W out at 90 %. Naive current P/(eff x V) ignores the path; the rows below solve I x (V - I R) = P.

| Source | R corner | R total mOhm | Naive I (A) | Solved I (A) | Node V | Path loss W (on board) | Converter loss W | Max load W at this corner | Min source V for full load | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| empty 3.00 V | hot | 147.1 | 4.33 | 6.25 | 2.08 | 4.18 (4.18) | 1.30 | 5.0 | 3.41 | **U3 BATFET (discharge): BATFET_OCP 6.0 A typ, 100 us deglitch 6.25 A > 6.00 A -> LATCHES: BATFET off until USB input returns**; **node 2.08 V < TPS61088 VIN UVLO rising (2.7 V max) 2.70 V -> LATCHES: boost off until VIN recovers** |
| empty 3.00 V | typ | 100.6 | 4.33 | 5.26 | 2.47 | 2.09 (2.09) | 1.30 | 7.2 | 3.18 | **node 2.47 V < TPS61088 VIN UVLO rising (2.7 V max) 2.70 V -> LATCHES: boost off until VIN recovers** |
| nominal 3.70 V | hot | 147.1 | 3.51 | 4.22 | 3.08 | 1.91 (1.91) | 1.30 | 15.2 | 3.41 | ok |
| nominal 3.70 V | typ | 100.6 | 3.51 | 3.93 | 3.30 | 1.17 (1.17) | 1.30 | 16.7 | 3.18 | ok |
| full 4.20 V | hot | 147.1 | 3.10 | 3.53 | 3.68 | 1.34 (1.34) | 1.30 | 17.9 | 3.41 | ok |
| full 4.20 V | typ | 100.6 | 3.10 | 3.37 | 3.86 | 0.86 (0.86) | 1.30 | 19.4 | 3.18 | ok |

## Elements at the worst corner (highest current)

| Element | R mOhm | I (A) | P (W) | Limits |
|---|---|---|---|---|
| source 1S cell + holder (assumed) | 40.0 | 6.25 | 1.560 | - |
| copper bat_plus_discharge | 3.8 | 6.25 | 0.147 | - |
| F1 10 A fuse | 7.0 | 6.25 | 0.273 | F1 10 A at 75 % continuous / 85 C derating (6.75 A) 6.75 A |
| copper bat_fuse_charger_discharge | 9.8 | 6.25 | 0.384 | - |
| U3 BATFET (discharge) | 30.0 | 6.25 | 1.170 | BATFET_OCP 6.0 A typ, 100 us deglitch 6.00 A (latches) |
| copper vsys_discharge | 2.6 | 6.25 | 0.103 | - |
| Q2 (AP50P20K candidate) | 18.6 | 6.25 | 0.726 | Q2 TO-252 dissipation review limit (Tj checked by thermal solve) 2.50 W |
| copper boost_vin | 4.8 | 6.25 | 0.189 | - |
| copper gnd_discharge_j2 | 1.0 | 6.25 | 0.040 | - |
| Q5 pass FET | 6.5 | 6.25 | 0.254 | - |
| copper q4d_discharge | 0.7 | 6.25 | 0.029 | - |
| Q4 pass FET + HY2113 OCD sense | 6.5 | 6.25 | 0.254 | HY2113 discharge OCD 250 mV +/-15 mV over Q4+Q5 (~18 A hot est.) 18.00 A (latches) |
| copper u4vss_discharge | 5.4 | 6.25 | 0.212 | - |
| Q3 reverse-polarity FET | 6.5 | 6.25 | 0.254 | - |
| copper bat_minus_discharge | 3.7 | 6.25 | 0.143 | - |

2 corner(s) or transient(s) cross a limit or have no operating point
