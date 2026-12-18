"""SPICE checks of static setpoints in the elm schematic.

- boost feedback ladder with the JP1/JP2 solder jumpers (R19 220k top,
  R20 69.8k bottom, R31 66.5k and R32 88.7k switched to GND) against the
  TPS61088-Q1 reference (Vref = 1.204 V) -> 5 V default, 9 V and 12 V
  regulation points;
- charger TS divider (R4 5.23k from REGN, R5 30.9k, 10k NTC TH1) ->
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


def boost_setpoint(label, jp1, jp2):
    # Feedback ladder topology:
    #   VOUT -- R19 220k -- FB -- R20 69.8k -- GND
    #   FB -- JP1 -- FB_SEL -- R31 66.5k -- GND
    #   FB_SEL -- JP2 -- FB_12 -- R32 88.7k -- GND
    # Closed jumpers are ideal 0 V sources; open jumpers are omitted.
    lines = [
        "Boost feedback divider (%s)" % label,
        "Vout vout 0 5",
        "R19 vout fb 220k",
        "R20 fb 0 69.8k",
        "Vj1 fb fb_sel 0" if jp1 else "* JP1 open",
        "R31 fb_sel 0 66.5k",
        "Vj2 fb_sel fb_12 0" if jp2 else "* JP2 open",
        "R32 fb_12 0 88.7k",
        ".op",
        ".end",
    ]
    net = "\n".join(lines) + "\n"
    vfb = op_value(net, "v(fb)")
    vout = 5.0 * 1.204 / vfb
    print(
        "boost %-14s (JP1 %-5s, JP2 %-5s): VFB %.4f V at 5 V test -> regulated Vout = %.3f V"
        % (label, "short" if jp1 else "open", "short" if jp2 else "open", vfb, vout)
    )


def boost_setpoints():
    # Default (both jumpers open), 9 V (JP1 only), 12 V (both), plus the
    # JP2-alone case which must leave the 5 V divider unchanged.
    boost_setpoint("5 V default", False, False)
    boost_setpoint("9 V", True, False)
    boost_setpoint("12 V", True, True)
    boost_setpoint("5 V (JP2 only)", False, True)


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
    boost_setpoints()
    ts_divider()
