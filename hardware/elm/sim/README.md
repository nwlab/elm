# SPICE testbenches

Small ngspice benches for the analog sub-circuits of the elm board.

There is no standalone `ngspice.exe` on this machine, but KiCad ships the
ngspice shared library (`ngspice.dll`). `ngspice_driver.py` loads it via
`ctypes` and drives it through its C API. Set `NGSPICE_DLL` if the DLL is not
under `C:\Program Files\KiCad\*\bin\`.

```sh
python hardware/elm/sim/input_switch.py
python hardware/elm/sim/setpoints.py
```

| Script | Checks |
|---|---|
| `input_switch.py` | `Q7` input switch, `Q8` driver, `/EN` RC interlock: on/off logic, body-diode blocking, gate drive at 4.2 V and 3.0 V cell, turn-on inrush, effect of `C39` |
| `setpoints.py` | boost feedback ladder (`R19` 220 k / `R20` 69.8 k, plus `R31` 66.5 k via `JP1` and `R32` 88.7 k via `JP2`) for the 5 V default, 9 V and 12 V DC setpoints, plus the JP2-alone case; charger TS divider (`R4`/`R5` + NTC) |

## Scope and limits

- The FET models are generic level-1 models calibrated to the datasheets
  (AOD4185: Vth -1.8 V, ~20 mOhm at Vgs -4.5 V; 2N7002: Vth 2 V). There are
  no vendor SPICE models for these parts, so absolute currents are
  indicative. The benches validate on/off logic, blocking direction, gate
  drive, RC timing and relative effects.
- `TPS61088`, `BQ25606`, `HY2113` and `CH224Q` have no SPICE models, so the
  full board cannot be simulated. `setpoints.py` only checks the DC feedback
  divider with ideal jumpers; it does not model the TPS61088-Q1 loop
  stability, over-voltage protection, switching ripple, output-capacitor DC
  bias or thermal limits. The boost, charger and protection behaviour, and
  the 9 V / 12 V regulation and loop stability in particular, must be
  verified on the bench (see the bring-up section of the main README).
- PD negotiation and the protection trip points are outside what these
  benches cover.
