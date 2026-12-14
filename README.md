# Elm — 1S Emergency Lighting Power Board

Single-cell 18650 emergency lighting module: USB-C input, Li-ion charger with power path,
on-board battery protection, and a 5 V boost that powers the light only when external power
is absent.

> **Status (2026-12-10):** the schematic is a 5 V derivative of
> [`contrib/minipc-power`](contrib/minipc-power). The automatic "external power present ->
> load off" interlock is **implemented**: BQ25606 `PG` drives `/EN`, the legacy `J9`/`R27`
> manual enable is gone, and the output is the USB-A socket `J2` plus two 1 mm² solder pads,
> `J5` (`+5V`) and `J6` (`GND`). The legacy `Q5`/`Q6`
> output switch has been removed, so the boost's own `EN` pin does the switching. The
> **AOD4185** boost-input disconnect (`Q7`) is now **implemented** in the schematic and the
> PCB, driven by `Q8` from the same `/EN` net (section 8.2). All 61 footprints are placed
> inside the outline, but the board is **not routed**. The files in
> `hardware/elm/production/` are stale and must be regenerated before ordering.

## 1. Goal

The board is the power section of an emergency luminaire:

- runs the light from one 18650 cell when external power is lost;
- charges that cell whenever USB-C power is present;
- keeps the light **off** while external power is present;
- protects the cell against over-charge, over-discharge, over-current, short circuit and
  reverse insertion.

The 5 V output is a **regulated voltage source**, not a constant-current LED driver. The
luminaire must contain its own current limiting, or be a 5 V LED module/strip designed for
this rail.

## 2. Target behaviour

| State | USB-C | Battery | Charger | 5 V boost | Light |
|---|---|---|---|---|---|
| Normal emergency | absent | has charge | off | on | **on** |
| Charging | present | charging | on | off | **off** |
| Charged, still plugged | present | full | terminated | off | **off** |
| Deep discharge / protector tripped | absent | empty | off | off | **off** |
| No pack fitted | present | missing | attempts to charge | off | **off** |

The important consequence: **the light must be off whenever USB-C is present**, even after
the battery is full. It turns on only when external power is removed and the cell is above
the protection cut-off.

## 3. Current state

What is in the current schematic/PCB:

- one 18650 holder (`BT1`, BH-18650-PC) on the bottom side; this holder is the battery
  connection, so there is no separate battery connector;
- USB-C receptacle and CH224Q PD sink, requesting 9 V and falling back to 5 V;
- BQ25606 standalone charger with NVDC power path, 4.208 V / 1.44 A;
- HY2113 cell protector with reverse-block and 10 A fuse;
- TPS61088-Q1 5 V / 2.5 A boost, with its output going directly to the `+5V` rail: the
  USB-A socket `J2` and the `J5`/`J6` wire pads (the legacy `Q5`/`Q6` output switch is
  removed);
- BQ25606 `PG` wired to `/EN`; `R28` 100 k pulls `/EN` up to `VSYS` and `C35` 100 nF
  filters it, so the boost is off while USB-C is present (section 8.1);
- `Q7` AOD4185 P-FET input switch between `VSYS` and the boost input (`BOOST_VIN`), with
  `Q8` 2N7002 gate driver, `R29` 100 R, `R30` 100 k and `C39` 10 nF (section 8.2);
- `J2` USB-A socket as the main 5 V output, plus `+5V` / `GND` solder pads `J5` / `J6`
  (1 mm² each, wires soldered) as an alternative;
- charge-status LED, and a 10 k NTC (`TH1`, 1206 on the bottom side under the cell);
- 61 placements, 231 pads, 39 nets, 79.2 x 22.4 mm outline, 1.6 mm, 4 layers;
- placed but **not routed**: the current DRC reports 28 violations plus 147 unconnected
  items (pads). 18 of the violations are courtyard flags from the `BT1` holder's
  board-sized courtyard (every through-hole pad on the board is "inside" it, and `TH1`
  "overlaps" it), 9 are silkscreen warnings (reference texts over an outline, plus the
  deliberate `J2` overhang) and one is a pre-existing `BT1` footprint local-override
  warning. There are no clearance, shorting or solder-mask errors, and no real courtyard
  overlap.

What is **not** in the current design yet:

- battery-voltage sense / telemetry;
- an `/EN` test pad;
- mounting holes.

Also note:

- `hardware/elm/production/` still contains the old minipc-power BOM/netlist/positions
  (12 V and 3.3 V rails, `U4`, `U6`, `CSD13202Q2`, etc.). It does **not** match the
  current schematic/PCB. Regenerate it before ordering.
- The KiCad title block still says `minipc-power: USB-C PD / 1S2P power board`, and some
  schematic notes still mention a 1S2P pack and the old `J5` battery connector. This board
  is **1S1P**; `J2` is the USB-A 5 V output socket, `J5` the `+5V` wire pad and `J6` the
  `GND` wire pad.
- The PCB placement is **done**: all 61 footprints sit inside the 79.2 x 22.4 mm
  `Edge.Cuts` rectangle; only the `J1` USB-C mouth overhangs the right edge and the `J2`
  USB-A shell overhangs the left edge, both by design. The board is **not routed**; route
  it and clear DRC before fabrication.

## 4. Architecture

```text
USB-C J1 ── VBUS ──┬── CH224Q U1 (CC1/CC2, CFG1 6.8k -> 9 V request)
                   ├── D1 SMF12A (TVS)
                   └── BQ25606 U2 ──┬── VSYS ── Q7 AOD4185 ── BOOST_VIN ── TPS61088 U5 ── +5 V ── J2 / J5

                                    └── BAT ── F1 ── BT1+

BT1- ── Q1 reverse block ── Q2/Q3 + HY2113 ── GND

Control: U2 PG (pin 7, open-drain, low = USB good) ── /EN ── U5 EN, Q8 -> Q7 gate drive
```

Key nets:

| Net | Meaning |
|---|---|
| `VBUS` | USB-C input after the receptacle, before the charger |
| `VSYS` | BQ25606 system output; alive from USB **or** from the battery |
| `BOOST_VIN` | switched boost input, `VSYS` through `Q7`; the input capacitors sit here |
| `BAT` | Battery positive after the fuse, at the charger BAT pins |
| `/EN` | Boost enable; pulled up to `VSYS` by `R28`, pulled low by charger `PG` |
| `+5V` | Regulated output to the luminaire, taken directly from the boost output |

`VSYS` is **not** an external-power presence signal. The BQ25606 NVDC power path keeps `VSYS` alive
from the battery when USB is removed, so the presence of `VSYS` says nothing about whether
external power is available. Use `VBUS` or the charger's `PG` output instead.

## 5. Electrical design (as built)

### 5.1 USB-C input and PD sink

| Item | Value / part | Notes |
|---|---|---|
| USB-C | `J1` HRO TYPE-C-31-M-12 | 16-pin SMD receptacle |
| PD sink | `U1` CH224Q | PD 3.2, BC1.2/QC on D+/D- (not wired) |
| Request | 9 V | `R1` = 6.8 k from CFG1 to GND |
| Fallback | 5 V | when the charger has no 9 V PDO |
| TVS | `D1` SMF12A | 12 V standoff, protects VBUS |
| D+/D- | open | PD uses CC1/CC2; charger input limit is set by `R2` |

### 5.2 Charger and power path

| Item | Value / part | Notes |
|---|---|---|
| Charger | `U2` BQ25606 | standalone, no I2C; NVDC power path |
| Charge voltage | 4.208 V | VSET floating |
| Charge current | 1.44 A | `R3` = 470 R; `ICHG = KICHG / R3` |
| Input current limit | 1.92 A | `R2` = 249 R; fits an 18 W / 2 A 9 V source |
| Inductor | `L1` 2.2 uH | FXL0630-2R2-M |
| PMID / VBUS / BAT caps | `C3` 10 uF, `C1`/`C2` 1 uF, `C6` 10 uF | |
| REGN / BTST | `C7` 4.7 uF, `C4` 47 nF | |
| NTC | `TH1` 10 k B3435, 1206 on the bottom side under the cell | `R4` 5.23 k / `R5` 30.9 k set the 0–60 °C window |
| Status | `LED1` red + `R6` 1 k to VSYS | on while charging |

The charger starts automatically when a valid USB-C source is applied. With no pack fitted
the board still runs from USB; the light stays off because external power is present: `PG`
holds `/EN` low and the boost is disabled.

### 5.3 Battery protection

| Item | Value / part | Notes |
|---|---|---|
| Cell | one 18650, 1S1P | bare cell is acceptable because protection is on-board |
| Fuse | `F1` 10 A Nano2 | backup if the protector fails short |
| Reverse block | `Q1` DMN1004UFV | in the negative lead; reversed pack turns it off |
| Protector | `U3` HY2113-MB1A | over-charge 4.28 V, over-discharge 2.80 V, over-current, short |
| Pass FETs | `Q2`, `Q3` DMN1004UFV | common-drain, low-side |
| VDD / CS | `R7` 100 R, `C8` 100 nF, `R8` 2 k | |
| Q1 gate | `R9` 10 k to BAT, `R10` 1 M gate-source | |

Trip current is roughly 18 A hot to 46 A cold, far above the ~4.6 A normal load. An
overload in the 10-18 A band is cleared by `F1`; the protector covers short circuits. The
protector is the primary safety device; the fuse is the backup.

### 5.4 5 V boost

| Item | Value / part | Notes |
|---|---|---|
| Boost | `U5` TPS61088-Q1 | synchronous, 5 V / 2.5 A |
| Switching frequency | 594 kHz | `R17` = 267 k to SW |
| Current limit | 7.9 A typical | `R18` = 69.8 k, MODE floating |
| Inductor | `L3` 1.0 uH | FXL0630-1R0-M |
| Feedback | 5.00 V | `R19` 220 k / `R20` 69.8 k |
| Compensation | `R21` 28.7 k, `C28` 680 pF, `C29` 33 pF | |
| Soft start | 2.4 ms | `C27` 10 nF |
| Input switch | `Q7` AOD4185 | P-FET, `S` = `VSYS`, `D` = `BOOST_VIN` |
| Gate drive | `Q8` 2N7002, `R29` 100 R | pulls the `Q7` gate low when `/EN` is high |
| Gate bias / slew | `R30` 100 k, `C39` 10 nF | `VSYS`-to-gate, sets turn-off and slew |
| Input caps | `C20`–`C22` 10 uF, `C23` 100 nF | on `BOOST_VIN`, behind `Q7` |
| VSYS bulk | `C5` 10 uF | stays on `VSYS`, at the switch source |
| Output caps | `C30`, `C31` 47 uF, `C38` 1 uF | |
| Enable | `/EN` | high = on |
| MODE | floating | PFM at light load |
| NC pins | 11/12 to GND | thermal |

### 5.5 Output

| Item | Value / part | Notes |
|---|---|---|
| Output | `+5V` from the boost | `U5` pins 14–16, `C30`/`C31` 47 uF, `C38` 1 uF |
| Feedback | `R19` 220 k from `+5V` | senses the same node that feeds the load |
| Output socket | `J2` USB-A (Molex 67643 horizontal) | main output; VBUS pin to `+5V`, shell to `GND` |
| Output pads | `J5` (`+5V`), `J6` (`GND`) | 1 mm² solder pads; wires soldered |
| Switching | `U5` `EN` | no series output FET |

The legacy `Q5` CSD25404Q3 load switch, its `Q6` 2N7002 driver and the `R22`/`R23`/`C32`
gate network are removed. The boost output therefore feeds `J2`, `J5` and `J6` directly, and
there is no series FET in the output path. The rail is turned off by the boost's `EN` pin,
and `Q7` additionally removes the boost input (section 8.2). This is the intended behaviour:
when USB-C is present, `PG` pulls `/EN` low, `Q8` releases the `Q7` gate, the boost stops
switching and its input is disconnected; the output capacitors then discharge into the
luminaire. Removing the series FET also removes its `RDS(on)` loss and the need for a
separate output gate-drive network.

At the full 5 V / 2.5 A output (12.5 W), the battery side draws about 4.6 A from a 3.0 V
cell and about 3.8 A from a 3.7 V cell, assuming ~90 % efficiency. Check the 18650, fuse,
protection FETs, inductor and copper for that current; 2.5 A is a bench/peak rating, not a
continuous rating for every cell and enclosure.

### 5.6 Enable input (automatic PG interlock)

| Item | Value / part | Notes |
|---|---|---|
| Driver | `U2` `PG`, pin 7 | open-drain, **low = input source good** |
| Pull-up | `R28` 100 k to `VSYS` | keeps `/EN` high when `PG` is high-impedance |
| Filter | `C35` 100 nF to GND | filters `PG` and slows the edge |
| Load | `U5` `EN` | high = boost on |
| Load | `Q8` gate of the input switch | high = `Q7` on; both loads share `/EN` |
| Removed | `J9`, `R27`, `Q5`, `Q6` | no manual enable, no output switch |

`/EN` is no longer driven by a pad. `PG` pulls it low while USB-C power is good; when the
source is removed, `PG` releases and `R28` pulls `/EN` up to `VSYS`, starting the boost and
turning `Q7` on. With `/EN` low, `Q8` is off, so `R30` holds the `Q7` gate at `VSYS` and the
P-FET blocks reverse current from the boost input.

## 6. Interfaces and connectors

| Connector | Signal | Use |
|---|---|---|
| `J1` | USB-C | 5 V / 9 V input |
| `J2` | `+5V` / `GND` | USB-A socket, main 5 V output to the luminaire |
| `J5` | `+5V` | 1 mm² output pad to the luminaire; wire soldered |
| `J6` | `GND` | 1 mm² output return pad; wire soldered |
| `TH1` | `TS` | on-board 10 k NTC (1206, bottom side under the cell) |

The main output is the **USB-A socket** `J2` at the left edge: pad 1 is `+5V`, the shell is
`GND`, and `D-`/`D+` are unconnected. In parallel there are two **1 mm² solder pads** at the
left edge: `J5` is `+5V` and `J6` is `GND`. Solder the luminaire wires directly to the pads.
Use wires of at least 0.5 mm² for 2.5 A, keep the pair short, and add a strain-relief point.
The legacy `J7` 5.08 mm terminal and the single `+5V` test pad are gone, and so are the old
`BAT+`/`BAT-`/`TS`/`CHG` test pads (`J3`, `J4`, `J11`); the NTC is now on the board.

The battery connects through the `BT1` 18650 holder, so no separate battery connector is
needed; there are no `BAT+`/`BAT-` test pads any more.

## 7. Board and mechanical

- The current `Edge.Cuts` rectangle is 79.2 x 22.4 mm, 1.6 mm thick.
- 4 layers, JLCPCB `JLC04161H-7628` stackup.
- All components on the top side; 18650 holder on the bottom side.
- The placement is **done**: 61 footprints, weighted-HPWL optimised with the connectors
  fixed. The boost (`U5`, `L3`, the `BOOST_VIN` caps, `Q7`/`Q8` and the gate network) is in
  the left half next to the `+5V` output (`J2`, `J5`); the USB-C input, TVS, PD sink and
  charger (`U2`, `L1`, VBUS/PMID caps) are in the middle-right next to `J1`; the low-side
  protection FETs `Q1`-`Q3` and `U3` run along the bottom edge next to `BAT-`; the fuse `F1`
  sits next to `BAT+`; `R7`-`R10`/`C8` sit between `U3` and the FETs. All courtyards are at
  least 0.17 mm apart and inside the outline (except the `J1` and `J2` mouths). Weighted
  HPWL (GND excluded) is 276 mm.
- `J1` is at the right edge with the mouth overhanging it, so the USB-C cable exits to the
  right. **Mechanical caveat:** the `BT1` `BAT-` through-hole pad at `(127.845, 46.6)` lies
  under the `J1` shell; keep the top-side solder fillet low, or move `J1` / use a mid-mount
  receptacle, if the shell cannot clear the joint. The courtyard flags in DRC are a false
  positive of the holder's board-sized courtyard against through-hole pads.
- `J2` is a horizontal USB-A socket at the left edge: `(59.505, 43.1)`, rotated 270°, with
  the mouth overhanging the left edge by 5.8 mm. **Mechanical caveat:** its shell and
  through-hole pads span `y = 38.0 … 55.2` mm, so it sits above the `BT1` `BAT+` joint at
  `(54.945, 46.6)`; keep that fillet low or move the socket if the shell cannot clear it.
- The AOD4185 (`Q7`) is a **DPAK/TO-252** part at `(87.55, 50.1)`, rotated 180° so the tab
  (`D`/`BOOST_VIN`) faces the boost input capacitors `C20`-`C23` and `L3`, and the source
  lead (`S`/`VSYS`) faces the charger/battery side. `Q8` sits to its right at `(98.55, 50.0)`,
  with `R29`/`R30`/`C39` between them at `x = 94.7 … 97.9`; keep that gate loop short when
  routing. The DPAK fits the 22.4 mm width, does not collide with the holder, and has room
  for copper.
- The `/EN` run from `U2` pin 7 to `U5` `EN` and `Q8` is about 25 mm. It is filtered and
  slow, but route it away from the `L3`/`L1` switch nodes.
- The output goes to `J2` and to the `J5`/`J6` pads on the left edge; add strain relief. The
  battery needs no separate connector: the `BT1` holder is the battery connection.

## 8. Design changes

### 8.1 Automatic external-power / load interlock (implemented)

The charger already has the right signal: `U2` pin 7 is `PG`, an open-drain output that is
**low when the input source is good** and high-impedance when it is not. It forces `/EN`
low while USB-C is present.

Implemented in the schematic:

```text
                    VSYS
                     │
        R28 100k     │
                     ├──── /EN ──── U5 EN
                     │       │
   U2 PG (pin 7) ────┘       └── C35 100nF ── GND
   open-drain,
   low = USB good
```

- `J9` and `R27` are removed; there is no manual enable input.
- `R28` is the 100 k pull-up to `VSYS`: its bottom connection now goes to `VSYS` instead of
  GND. This keeps `/EN` high when `PG` is high-impedance. There is no pull-down left to
  divide the node.
- `PG` is connected to `/EN`. `PG` only pulls low; it does not drive high.
- `C35` 100 nF remains as the filter.
- `U5` EN and the `Q8` gate driver of the AOD4185 switch share the same `/EN` net, so one
  signal disables the boost and cuts its input at the same time.
- `Q5`, `Q6`, `R22`, `R23` and `C32` are removed; the boost output feeds `J5` directly.

Resulting logic:

| USB-C | `PG` | `/EN` | Boost | `+5V` | Light |
|---|---|---|---|---|---|
| present | low | low | off | off | off |
| absent | high-Z | high via 100 k | on | on | on |

Bench-check the 5 V -> 9 V PD transition: `PG` may briefly release while the CH224Q
renegotiates. `C35` plus the 100 k pull-up gives a short delay, but verify there is no
visible load flash. If there is, add a small RC/retriggerable delay or use a supply
voltage monitor with hysteresis.

### 8.2 AOD4185 boost-input disconnect (implemented)

The boost `EN` pin already turns the 5 V rail off. The AOD4185 is an **input-side** switch:
it removes `VSYS` from the TPS61088 so the converter is completely unpowered while
charging. This is stronger than `EN` alone and removes input leakage.

Placement and gate drive (as built):

```text
VSYS ── S ── Q7 AOD4185 ── D ── BOOST_VIN ── U5 VIN
             │ G
             ├── R30 100k ── S (VSYS)
             ├── C39 10nF ── S (slew)
             └── R29 100R ── Q8 drain

Q8 2N7002: G = /EN, S = GND
```

- `Q7` AOD4185 P-FET, `S` at `VSYS`, `D` at the boost input (net `BOOST_VIN`). The body
  diode (anode at drain, cathode at source) then blocks `VSYS -> VIN` when `Q7` is off.
  **Do not swap source and drain**, or the body diode will conduct and the switch will do
  nothing.
- Place `Q7` before the boost input capacitors (`C20`–`C23`) so those capacitors discharge
  when `Q7` is off. `C5` 10 uF stays on `VSYS` as bulk at the switch source.
- `R30` 100 k keeps the `Q7` gate at `VSYS` (off) if the control node floats.
- `Q8` pulls the gate low when `/EN` is high. `R29` and `C39` set the gate slew; start
  with 100 Ω / 10 nF and increase `R29` if the inrush into `C20`–`C23` is too high. `R30`
  sets the turn-off (100 k × `C39`).
- Keep the gate loop short and place `R30`/`C39` right at `Q7`.
- AOD4185 is a **-40 V, -40 A DPAK** P-FET with `RDS(on)` around 12-15 mΩ at
  `VGS = -10 V` (check the exact datasheet). At a 1S gate drive of -3.0 to -4.2 V it is
  not fully enhanced; check the -4.5 V curve and calculate `I²R`. At 4.6 A input and
  30 mΩ that is about 0.63 W in a DPAK, which is acceptable only with copper and thermal
  relief.
- The DPAK tab is the drain (`BOOST_VIN`), not the source. Plan the copper accordingly.
- The AOD4185 is **not** part of the battery safety path. Keep `Q1`–`Q3`, the fuse and
  the HY2113 directly on the cell.

In the PCB, `Q7` uses `Package_TO_SOT_SMD:TO-252-3_TabPin2` (pad 1 = gate, pad 2 = tab =
drain, pad 3 = source). At `(87.55, 50.1)` rotated 180°, the tab (`D`/`BOOST_VIN`) faces
the boost input capacitors and `L3`, and the source lead (`S`/`VSYS`) faces the battery
side. `Q8` sits to its right, with `R29`/`R30`/`C39` between them; keep that gate loop short
when routing.

The AOD4185 is still optional if the only goal is "light off while charging": `PG -> EN`
already does that. It is useful when you want the boost truly unpowered and want to
eliminate its input leakage. The 5 V output is taken directly from the boost, so there is
no output FET to reuse for the input disconnect.

### 8.3 Cleanup before the next revision

- Update the title block from `minipc-power` to `Elm`, and fix the `1S2P` / `J5` notes.
- Add `/EN` and `VBAT_SENSE` test pads (470 k top / 1 M bottom from `BAT` is enough).
- Add mounting holes and check the DPAK keep-out.
- Route the board (currently 147 unconnected items), clear the silkscreen warnings, re-run
  DRC until clean, then regenerate
  `production/` (BOM, positions, netlist, zip).
- Update the BOM: `J2` USB-A socket, `TH1` NTC, `J5`/`J6` 1 mm² solder pads, the AOD4185
  (`Q7`) and its gate-drive parts (`Q8`, `R29`, `R30`, `C39`) are added; `Q5`, `Q6`, `R22`,
  `R23` and `C32` are removed. The AOD4185 and 2N7002 LCSC codes are still blank.
- Verify the 1.44 A charge current against the chosen cell's datasheet. `R3` sets it;
  scale `R3` if the cell is rated below ~1 A charge.
- Confirm the NTC `TH1` is fitted (it is on the board); if it is left unpopulated, the
  charger may go into a temperature fault.

## 9. Bring-up and validation

Do not connect a real 18650 until the protection and charger have been checked on a
current-limited supply.

1. **Visual / no battery:** inspect for shorts, apply 5 V through a current-limited supply,
   check `VBUS`, `VSYS`, `REGN`, `BAT`, and `+5V` (boost disabled).
2. **Charge profile:** with a real cell, verify CC/CV, 4.208 V limit, termination, and
   `STAT` LED behaviour.
3. **NTC:** replace the NTC with resistors for 0 °C, 25 °C and 60 °C; verify charge
   suspend/resume.
4. **PG / EN logic:** at 5 V and 9 V, verify `PG` low, `/EN` low, boost off, `+5V` off as
   the output capacitors discharge. Remove USB and verify `PG` releases, `/EN` rises, boost
   starts, light on.
5. **Hot-plug:** plug/unplug 5 V and 9 V sources; check for load flash, VSYS ringing and
   charger OCP. Check the 5 V -> 9 V PD renegotiation.
6. **Load step:** 0 -> 2.5 A and back through the output pads; measure 5 V ripple,
   transient, switch-node waveform, and connector voltage drop.
7. **Output pads:** verify `+5V`/`GND` polarity, solder joints, and temperature at
   full load; check that the wires and strain relief cannot pull on the pads.
8. **AOD4185 (`Q7`/`Q8`):** gate waveform, turn-on inrush into `C20`–`C23`, `VDS` and
   temperature at full load, and behaviour at a 3.0 V cell. Confirm the switch blocks
   `VSYS -> BOOST_VIN` with `/EN` low (no light, no boost input current).
9. **Protection:** over-discharge, over-charge, over-current and short-circuit tests on a
   current-limited supply first; verify the HY2113, then the fuse as backup.
10. **Reverse polarity:** use a dummy cell / supply, never a real cell first.
11. **Thermal:** full load in the intended enclosure; check charger, boost, Q7 and the
    output pads.

## 10. Repository layout

```text
hardware/elm/                 KiCad 10 project, schematic, PCB, footprints, 3D models
hardware/elm/sim/             SPICE testbenches (ngspice shared library from KiCad)
hardware/elm/production/      fabrication outputs - currently stale, regenerate
contrib/minipc-power/         upstream reference design and design notes
contrib/TP4056-LiPo-charger-with-DW01A-and-FS8205A-MOSFET-protection/
                              TP4056 protection/charger reference
contrib/kicad-skills/         KiCad automation skills used by the upstream project
```

Open `hardware/elm/elm.kicad_pro` in **KiCad 10**. The `contrib/` directories are git
submodules:

```sh
git clone --recurse-submodules git@github.com:nwlab/elm.git
# or, after a normal clone:
git submodule update --init --recursive
```

Most component values and equations come from
[`contrib/minipc-power/docs/power-design.md`](contrib/minipc-power/docs/power-design.md).
That document describes the full 12 V / 5 V / 3.3 V board; this board keeps only the 5 V
rail and the battery/charger section.

## 11. References

- [`contrib/minipc-power/docs/power-design.md`](contrib/minipc-power/docs/power-design.md) —
  component sizing, equations, layout references.
- [`contrib/minipc-power/docs/requirements.md`](contrib/minipc-power/docs/requirements.md) —
  upstream requirements and architecture.
- [`contrib/minipc-power/docs/thermal.md`](contrib/minipc-power/docs/thermal.md) — thermal
  budget (for the three-rail board; use as a starting point).
- Datasheets are linked in the KiCad symbol properties:
  BQ25606 (TI), TPS61088-Q1 (TI), CH224Q (WCH), HY2113 (HYCON), DMN1004UFV (Diodes).
- AOD4185: [Alpha & Omega AOD4185](https://www.aosmd.com/res/datasheets/AOD4185.pdf) —
  -40 V P-channel, DPAK.

## 12. Open decisions

1. **Load definition:** is the luminaire a 5 V LED module/strip, or a bare LED that needs a
   constant-current driver? The board currently provides a 5 V voltage source.
2. **Charge current:** is 1.44 A acceptable for the selected 18650? If not, change `R3`.
3. **AOD4185:** the DPAK is now placed (`Q7`). Is its loss at 1S gate drive acceptable in
   the enclosure, or should a smaller logic-level P-FET be used for the input disconnect?
4. **Automatic control:** is BQ25606 `PG` reliable enough during PD renegotiation, or is a
   separate VBUS comparator with hysteresis needed?
5. **Mechanical:** confirm the USB-A output (`J2`) and the output pads / wire gauge and
   strain relief, plus mounting holes, enclosure, battery holder clearance and the shell
   clearance over the `BT1` `BAT+` joint.
6. **Fail-safe:** should a control failure leave the light on (emergency priority) or off
   (battery priority)? The boost is off only while `PG` pulls `/EN` low; with USB absent,
   `R28` pulls `/EN` high and turns the light on. An open `R28` leaves `/EN` undefined.
   Define the desired fault state.
7. **Production:** regenerate the fabrication package from the current schematic/PCB
   before the first order.
