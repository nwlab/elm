# Path budget: Charge input via J5/J6 pads: USB 5 V through VBUS copper to BQ25606 buck (CV worst power)

Loads: charger input at 4.208 V / 1.44 A / 0.90 6.06 W out at 90 %. Naive current P/(eff x V) ignores the path; the rows below solve I x (V - I R) = P.

| Source | R corner | R total mOhm | Naive I (A) | Solved I (A) | Node V | Path loss W (on board) | Converter loss W | Max load W at this corner | Min source V for full load | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| min 4.75 V | cable_high | 193.6 | 1.42 | 1.51 | 4.46 | 0.10 (0.10) | 0.67 | 7.6 | 4.60 | ok |
| min 4.75 V | cable_low | 93.6 | 1.42 | 1.46 | 4.61 | 0.09 (0.09) | 0.67 | 7.9 | 4.45 | ok |
| nom 5.00 V | cable_high | 193.6 | 1.35 | 1.43 | 4.72 | 0.09 (0.09) | 0.67 | 8.0 | 4.60 | ok |
| nom 5.00 V | cable_low | 93.6 | 1.35 | 1.38 | 4.87 | 0.08 (0.08) | 0.67 | 8.3 | 4.45 | ok |
| max 5.25 V | cable_high | 193.6 | 1.28 | 1.35 | 4.99 | 0.08 (0.08) | 0.67 | 8.4 | 4.60 | ok |
| max 5.25 V | cable_low | 93.6 | 1.28 | 1.31 | 5.13 | 0.08 (0.08) | 0.67 | 8.8 | 4.45 | ok |

## Elements at the worst corner (highest current)

| Element | R mOhm | I (A) | P (W) | Limits |
|---|---|---|---|---|
| source USB 5 V adapter + cable (assumed) | 150.0 | 1.51 | 0.342 | - |
| VBUS J5 copper to U3 (and U1) | 43.6 | 1.51 | 0.099 | U3 input current limit IINDPM 1.92 A (path current) 1.92 A |

0 corner(s) or transient(s) cross a limit or have no operating point
