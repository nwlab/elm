"""SPICE check of the Q7 input switch, Q8 driver and /EN interlock.

Q7 (AOD4185 P-FET) disconnects the boost input (BOOST_VIN) from VSYS.
Q8 (2N7002) drives the Q7 gate from /EN; R28/C35 filter /EN from the
charger PG output, R29/R30/C39 set the gate slew.

The FETs use generic level-1 models calibrated to the datasheets
(AOD4185: Vth -1.8 V, about 20 mOhm at Vgs -4.5 V; 2N7002: Vth 2 V).
There are no vendor SPICE models for these parts, so absolute currents are
indicative - this bench checks the on/off logic, the blocking direction of
the body diode, the RC timing and the gate drive.

Run:  python input_switch.py
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ngspice_driver as ng

TMP = tempfile.gettempdir()


def netlist(vbat, c39="10n"):
    return f"""
* Elm input switch: Q7 AOD4185 + Q8 2N7002 + /EN interlock
Vbat src 0 {vbat}
Rbat src vsys 0.06
* PG open-drain: USB present (5 V) pulls /EN low; removed at 20 ms, back at 60 ms
Vusb usb 0 PWL(0 5 19.999m 5 20m 0 59.999m 0 60m 5 120m 5)
Mpg en usb 0 0 SW_N
R28 vsys en 100k
C35 en 0 100n
Mq8 nd en 0 0 NM
R29 q7g nd 100
R30 vsys q7g 100k
C39 vsys q7g {c39}
Mq7 vin q7g vsys vsys PM
* boost input caps C20-C23
C20 vin 0 10u
C21 vin 0 10u
C22 vin 0 10u
C23 vin 0 100n
* disabled boost VIN leakage
Rleak vin 0 100k
* running boost load (~3 A at 4.2 V input)
Rload vin 0 1.4
.model NM NMOS(level=1 vto=2.0 kp=0.08)
.model SW_N NMOS(level=1 vto=0.8 kp=1)
.model PM PMOS(level=1 vto=-1.8 kp=20)
.tran 2u 120m
.end
"""


def analyze(vbat, c39="10n"):
    out = os.path.join(TMP, "elm_input_switch.txt")
    ng.run(netlist(vbat, c39),
           ["set filetype=ascii", "tran 2u 120m",
            "wrdata %s v(en) v(q7g) v(vin) v(vsys) i(Vbat)" % out])
    rows = ng.read_wrdata(out)
    # wrdata writes [time, value] per vector: 10 columns for 5 vectors
    data = [(r[0], r[1], r[3], r[5], r[7], abs(r[9])) for r in rows]

    def at(t):
        return min(data, key=lambda d: abs(d[0] - t))

    off = at(0.010)
    on = at(0.050)
    turnon = [d for d in data if 0.020 <= d[0] <= 0.045]
    peak_i = max(turnon, key=lambda d: d[5])
    peak_p = max(turnon, key=lambda d: (d[4] - d[3]) * d[5])
    vgs_on = on[2] - on[4]
    rds = (on[4] - on[3]) / on[5] if on[5] > 0 else float("nan")
    print("Vbat=%s V  C39=%s" % (vbat, c39))
    print("  USB present: /EN=%.2f V gate=%.2f V VIN=%.3f V I(VSYS)=%.1f uA"
          % (off[1], off[2], off[3], off[5] * 1e6))
    print("  USB absent : /EN=%.2f V gate=%.2f V VIN=%.3f V Vgs=%.2f V "
          "Rds~%.0f mOhm" % (on[1], on[2], on[3], vgs_on, rds * 1e3))
    print("  turn-on    : peak source current %.2f A, peak Q7 power %.2f W"
          % (peak_i[5], (peak_p[4] - peak_p[3]) * peak_p[5]))
    print()


if __name__ == "__main__":
    analyze(4.2)
    analyze(3.0)
    for c in ("1n", "10n", "100n"):
        analyze(4.2, c)
