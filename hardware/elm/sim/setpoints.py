"""SPICE checks of static setpoints in the elm schematic.

- boost feedback divider (R19 220k / R20 69.8k) against the TPS61088
  reference (Vref = 1.204 V) -> +5V regulation point;
- charger TS divider (R4 5.23k from REGN, R5 30.9k, 10k NTC at J4) ->
  fraction of REGN seen by the BQ25606 TS pin at 25 C and with no NTC.

Run:  python setpoints.py
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ngspice_driver as ng

TMP = tempfile.gettempdir()


def op_value(net, vector):
    out = os.path.join(TMP, "elm_setpoint.txt")
    ng.run(net, ["set filetype=ascii", "op", "wrdata %s %s" % (out, vector)])
    return ng.read_wrdata(out)[-1][-1]


def boost_setpoint():
    # Drive the output and read FB: FB = Vout * R20 / (R19 + R20).
    net = """
Boost feedback divider
Vout vout 0 5
R19 vout fb 220k
R20 fb 0 69.8k
.op
.end
"""
    vfb = op_value(net, "v(fb)")
    vout = 5.0 * 1.204 / vfb
    print("boost FB at Vout=5 V: %.4f V -> regulated Vout = %.3f V" % (vfb, vout))


def ts_divider():
    for label, rntc in (("NTC 10k (25 C)", "10k"), ("no NTC fitted", "1G")):
        net = f"""
BQ25606 TS divider ({label})
Vregn regn 0 5
R4 regn ts 5.23k
R5 ts 0 30.9k
Rn ts 0 {rntc}
.op
.end
"""
        v = op_value(net, "v(ts)")
        print("TS with %-15s: %.3f V = %.1f%% of REGN" % (label, v, 100 * v / 5.0))


if __name__ == "__main__":
    boost_setpoint()
    ts_divider()
