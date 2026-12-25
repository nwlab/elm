# Path budget: 5 V 2.5 A discharge: baseline AOD4185 Q2 (R from self-consistent 3.7 V gate-drive solution; indicative)

Loads: 5 V 2.5 A at J4 (12.5 W, baseline AOD4185) 12.50 W out at 90 %. Naive current P/(eff x V) ignores the path; the rows below solve I x (V - I R) = P.

| Source | R corner | R total mOhm | Naive I (A) | Solved I (A) | Node V | Path loss W (on board) | Converter loss W | Max load W at this corner | Min source V for full load | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| empty 3.00 V | hot | 217.6 | 4.63 | - | - | - | - | 3.3 | 3.82 | no operating point: 13.89 W cannot pass 217.6 mOhm from 3.00 V (at most 10.34 W) |
| empty 3.00 V | typ | 126.0 | 4.63 | 6.29 | 2.21 | 4.00 (4.00) | 1.39 | 5.8 | 3.35 | **U3 BATFET (discharge): BATFET_OCP 6.0 A typ, 100 us deglitch 6.29 A > 6.00 A -> LATCHES: BATFET off until USB input returns**; **node 2.21 V < TPS61088 VIN UVLO rising (2.7 V max) 2.70 V -> LATCHES: boost off until VIN recovers** |
| nominal 3.70 V | hot | 217.6 | 3.75 | 5.60 | 2.48 | 5.56 (5.56) | 1.39 | 11.2 | 3.82 | **node 2.48 V < TPS61088 VIN UVLO rising (2.7 V max) 2.70 V -> LATCHES: boost off until VIN recovers**; Q2 AOD4185 (baseline, fixed R at 3.7 V operating point): Q2 TO-252 dissipation review limit (Tj checked by thermal solve) 2.79 W > 2.50 W |
| nominal 3.70 V | typ | 126.0 | 3.75 | 4.42 | 3.14 | 1.97 (1.97) | 1.39 | 15.9 | 3.35 | ok |
| full 4.20 V | hot | 217.6 | 3.31 | 4.24 | 3.28 | 3.19 (3.19) | 1.39 | 14.5 | 3.82 | ok |
| full 4.20 V | typ | 126.0 | 3.31 | 3.72 | 3.73 | 1.40 (1.40) | 1.39 | 18.6 | 3.35 | ok |

3 corner(s) or transient(s) cross a limit or have no operating point
