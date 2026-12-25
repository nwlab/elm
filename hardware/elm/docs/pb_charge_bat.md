# Path budget: Charge battery loop: 1.44 A constant current through BATFET, F1, protector FETs and copper

Loads: cell charge current ICHG 1.44 A 1.440 A. Naive current P/(eff x V) ignores the path; the rows below solve I x (V - I R) = P.

| Source | R corner | R total mOhm | Naive I (A) | Solved I (A) | Node V | Path loss W (on board) | Converter loss W | Max load W at this corner | Min source V for full load | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| cv 4.35 V | hot | 124.4 | 0.00 | 1.44 | 4.17 | 0.26 (0.18) | 0.00 | 0.0 | 0.50 | ok |
| cv 4.35 V | typ | 88.5 | 0.00 | 1.44 | 4.22 | 0.18 (0.13) | 0.00 | 0.0 | 0.50 | ok |

## Elements at the worst corner (highest current)

| Element | R mOhm | I (A) | P (W) | Limits |
|---|---|---|---|---|
| source L2 buck output (VSYS) at CV (cell 4.208 V + path drop) | 0.0 | 1.44 | 0.000 | - |
| copper vsys_charge_only | 3.6 | 1.44 | 0.008 | - |
| U3 BATFET (charge) | 30.0 | 1.44 | 0.062 | BATFET_OCP 6.0 A typ, 100 us deglitch 6.00 A (latches) |
| copper bat_charge_only | 9.9 | 1.44 | 0.021 | - |
| F1 10 A fuse | 7.0 | 1.44 | 0.015 | F1 10 A at 75 % continuous / 85 C derating (6.75 A) 6.75 A |
| copper bat_plus_charge | 4.0 | 1.44 | 0.008 | - |
| cell + holder contact (off board) | 40.0 | 1.44 | 0.083 | - |
| copper bat_minus_charge | 3.4 | 1.44 | 0.007 | - |
| Q3 reverse-polarity FET | 6.5 | 1.44 | 0.013 | - |
| copper u4vss_charge | 5.6 | 1.44 | 0.012 | - |
| Q4 pass FET + HY2113 charge OCD sense | 6.5 | 1.44 | 0.013 | HY2113 charge OCD -100 mV +/-? over Q4+Q5 (~7.7 A hot est.) 7.70 A (latches) |
| copper q4d_charge | 0.8 | 1.44 | 0.002 | - |
| Q5 pass FET | 6.5 | 1.44 | 0.013 | - |
| copper gnd_charge_return | 0.6 | 1.44 | 0.001 | - |

0 corner(s) or transient(s) cross a limit or have no operating point
