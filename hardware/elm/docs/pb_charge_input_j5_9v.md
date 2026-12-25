# Path budget: Charge input via J5/J6 pads: USB-C PD 9 V through VBUS copper to BQ25606 buck (CV worst power)

Loads: charger input at 4.208 V / 1.44 A / 0.90 6.06 W out at 90 %. Naive current P/(eff x V) ignores the path; the rows below solve I x (V - I R) = P.

| Source | R corner | R total mOhm | Naive I (A) | Solved I (A) | Node V | Path loss W (on board) | Converter loss W | Max load W at this corner | Min source V for full load | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| min 8.55 V | cable_high | 193.6 | 0.79 | 0.80 | 8.39 | 0.03 (0.03) | 0.67 | 14.1 | 4.60 | ok |
| min 8.55 V | cable_low | 93.6 | 0.79 | 0.79 | 8.48 | 0.03 (0.03) | 0.67 | 14.5 | 4.45 | ok |
| nom 9.00 V | cable_high | 193.6 | 0.75 | 0.76 | 8.85 | 0.03 (0.03) | 0.67 | 14.9 | 4.60 | ok |
| nom 9.00 V | cable_low | 93.6 | 0.75 | 0.75 | 8.93 | 0.02 (0.02) | 0.67 | 15.2 | 4.45 | ok |
| max 9.45 V | cable_high | 193.6 | 0.71 | 0.72 | 9.31 | 0.02 (0.02) | 0.67 | 15.7 | 4.60 | ok |
| max 9.45 V | cable_low | 93.6 | 0.71 | 0.72 | 9.38 | 0.02 (0.02) | 0.67 | 16.0 | 4.45 | ok |

## Elements at the worst corner (highest current)

| Element | R mOhm | I (A) | P (W) | Limits |
|---|---|---|---|---|
| source USB-C 9 V PD source + cable (assumed) | 150.0 | 0.80 | 0.096 | - |
| VBUS J5 copper to U3 (and U1) | 43.6 | 0.80 | 0.028 | U3 input current limit IINDPM 1.92 A (path current) 1.92 A |

0 corner(s) or transient(s) cross a limit or have no operating point
