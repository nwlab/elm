"""SPICE check of the Q2 input switch, Q1 driver and /EN interlock.

Q2 (AP50P20K P-FET) disconnects the boost input (BOOST_VIN) from VSYS.
Q1 (2N7002) drives the Q2 gate from /EN; R1/C2 filter /EN from the
charger PG output, R3/R2/C1 set the gate slew.

The FETs use generic level-1 models calibrated to the datasheets
(AP50P20K: Vth -0.65 V, ~6 mOhm at Vgs -4.5 V / 12 mOhm at -2.5 V; 2N7002: Vth 2 V).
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


def netlist(vbat, c1="10n"):
    return f"""
* Elm input switch: Q2 AP50P20K + Q1 2N7002 + /EN interlock
Vbat src 0 {vbat}
Rbat src vsys 0.06
* PG open-drain: USB present (5 V) pulls /EN low; removed at 20 ms, back at 60 ms
Vusb usb 0 PWL(0 5 19.999m 5 20m 0 59.999m 0 60m 5 120m 5)
Mpg en usb 0 0 SW_N
R1 vsys en 100k
C2 en 0 100n
Mq1 nd en 0 0 NM
R3 q2g nd 100
R2 vsys q2g 100k
C1 vsys q2g {c1}
Mq2 vin q2g vsys vsys PM
* boost input caps C3, C4, C6, C8
C3 vin 0 10u
C4 vin 0 10u
C6 vin 0 10u
C8 vin 0 100n
* disabled boost VIN leakage
Rleak vin 0 100k
* running boost load (~3 A at 4.2 V input)
Rload vin 0 1.4
.model NM NMOS(level=1 vto=2.0 kp=0.08)
.model SW_N NMOS(level=1 vto=0.8 kp=1)
.model PM PMOS(level=1 vto=-0.65 kp=45)
.tran 2u 120m
.end
"""


def analyze(vbat, c1="10n"):
    out = os.path.join(TMP, "elm_input_switch.txt")
    ng.run(netlist(vbat, c1),
           ["set filetype=ascii", "tran 2u 120m",
            "wrdata %s v(en) v(q2g) v(vin) v(vsys) i(Vbat)" % out])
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
    print("Vbat=%s V  C1=%s" % (vbat, c1))
    print("  USB present: /EN=%.2f V gate=%.2f V VIN=%.3f V I(VSYS)=%.1f uA"
          % (off[1], off[2], off[3], off[5] * 1e6))
    print("  USB absent : /EN=%.2f V gate=%.2f V VIN=%.3f V Vgs=%.2f V "
          "Rds~%.0f mOhm" % (on[1], on[2], on[3], vgs_on, rds * 1e3))
    print("  turn-on    : peak source current %.2f A, peak Q2 power %.2f W"
          % (peak_i[5], (peak_p[4] - peak_p[3]) * peak_p[5]))
    print()


if __name__ == "__main__":
    analyze(4.2)
    analyze(3.0)
    for c in ("1n", "10n", "100n"):
        analyze(4.2, c)
