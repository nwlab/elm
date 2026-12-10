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
| `setpoints.py` | boost feedback divider (`R19`/`R20` -> +5 V regulation point), charger TS divider (`R4`/`R5` + NTC) |

## Scope and limits

- The FET models are generic level-1 models calibrated to the datasheets
  (AOD4185: Vth -1.8 V, ~20 mOhm at Vgs -4.5 V; 2N7002: Vth 2 V). There are
  no vendor SPICE models for these parts, so absolute currents are
  indicative. The benches validate on/off logic, blocking direction, gate
  drive, RC timing and relative effects.
- `TPS61088`, `BQ25606`, `HY2113` and `CH224Q` have no SPICE models, so the
  full board cannot be simulated. The boost, charger and protection
  behaviour must be verified on the bench (see the bring-up section of the
  main README).
- PD negotiation and the protection trip points are outside what these
  benches cover.
