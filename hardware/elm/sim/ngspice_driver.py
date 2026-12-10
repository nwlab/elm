"""Minimal ngspice driver via KiCad's shared ngspice library.

The ngspice shared library (`ngspice.dll`) ships with KiCad but there is no
standalone `ngspice.exe`, so this module loads the DLL and drives it through
its C API from Python.

Set the environment variable NGSPICE_DLL to override the DLL location.
"""

import ctypes
import glob
import os

SENDCHAR = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
SENDSTAT = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_void_p)
CONTROLLED_EXIT = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_void_p)
BGTHREAD = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_bool, ctypes.c_void_p)


def _find_dll():
    env = os.environ.get("NGSPICE_DLL")
    if env:
        return env
    for pattern in (r"C:\Program Files\KiCad\*\bin\ngspice.dll",
                    "/usr/lib/*/ngspice*/*ngspice*.so*",
                    "/usr/lib/ngspice/*ngspice*.so*"):
        hits = sorted(glob.glob(pattern), reverse=True)
        if hits:
            return hits[0]
    raise FileNotFoundError("ngspice shared library not found; set NGSPICE_DLL")


lib = ctypes.CDLL(_find_dll())
_output = []


def _sendchar(msg, ident, ud):
    _output.append(ctypes.string_at(msg).decode("utf-8", "replace"))
    return 0


def _sendstat(msg, ud):
    _output.append(ctypes.string_at(msg).decode("utf-8", "replace"))
    return 0


def _exit(status, immediate, quit_, ud):
    _output.append("ngspice exit status=%d" % status)
    return 0


def _bg(running, ud):
    return 0


_cb1 = SENDCHAR(_sendchar)
_cb2 = SENDSTAT(_sendstat)
_cb3 = CONTROLLED_EXIT(_exit)
_cb4 = BGTHREAD(_bg)

lib.ngSpice_Init.argtypes = [SENDCHAR, SENDSTAT, CONTROLLED_EXIT, ctypes.c_void_p,
                            ctypes.c_void_p, BGTHREAD, ctypes.c_void_p]
lib.ngSpice_Init.restype = ctypes.c_int
lib.ngSpice_Command.argtypes = [ctypes.c_char_p]
lib.ngSpice_Command.restype = ctypes.c_int
lib.ngSpice_Circ.argtypes = [ctypes.POINTER(ctypes.c_char_p)]
lib.ngSpice_Circ.restype = ctypes.c_int

_initialized = False


def init():
    global _initialized
    if not _initialized:
        rc = lib.ngSpice_Init(_cb1, _cb2, _cb3, None, None, _cb4, None)
        if rc != 0:
            raise RuntimeError("ngSpice_Init failed: %d" % rc)
        _initialized = True


def command(cmd):
    init()
    rc = lib.ngSpice_Command(cmd.encode())
    out = "".join(_output)
    _output.clear()
    return rc, out


def load(netlist):
    init()
    lines = [ln.encode() for ln in netlist.strip().splitlines()]
    arr = (ctypes.c_char_p * (len(lines) + 1))(*lines, None)
    rc = lib.ngSpice_Circ(arr)
    out = "".join(_output)
    _output.clear()
    return rc, out


def run(netlist, commands):
    """Load a netlist and run ngspice commands; raises on failure."""
    rc, out = load(netlist)
    if rc != 0:
        raise RuntimeError("ngSpice_Circ failed (%d):\n%s" % (rc, out))
    results = []
    for cmd in commands:
        rc, out = command(cmd)
        results.append((cmd, out))
        if rc != 0:
            raise RuntimeError("command failed: %s\n%s" % (cmd, out))
    return results


def read_wrdata(path):
    """Parse an ngspice `wrdata` ascii file into a list of float rows.

    Note: for N vectors each data line holds N pairs (scale, value), i.e.
    the time column is repeated per vector.
    """
    rows = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.split()
            if not parts:
                continue
            try:
                rows.append([float(p) for p in parts])
            except ValueError:
                continue
    return rows
