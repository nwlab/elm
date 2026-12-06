# Elm — 1S Emergency Lighting Power Board

Single-cell 18650 emergency lighting module: USB-C input, Li-ion charger with power path,
on-board battery protection, and a 5 V boost that powers the light only when external power
is absent.

> **Status (2026-12-06):** the schematic and PCB are a 5 V derivative of
> [`contrib/minipc-power`](contrib/minipc-power). The PCB is placed but **not routed**, and
> the outline must be checked against the placement. The current board still carries a
> legacy **manual** enable pad (`J9`), but manual control is not part of the target design.
> The automatic "external power present -> load off" interlock and the **AOD4185**
> boost-input disconnect are **planned, not implemented**. The files in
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
- TPS61088-Q1 5 V / 2.5 A boost;
- CSD25404Q3 P-FET load switch on the boost output, driven by a 2N7002;
- **legacy manual** enable pad `J9` (`EN`) with series `R27`; `R28` is the 100 k pull-down
  and `C35` the filter. `J9`/`R27` are to be removed; `R28`/`C35` are reused by the
  automatic interlock (section 8.1);
- charge-status LED and `CHG` test pad;
- 64 placements, 58 nets, 79.2 x 22.4 mm outline, 1.6 mm, 4 layers;
- placed but **not routed**: the current DRC reports 144 unconnected items (pads) and 14
  silkscreen/board-edge warnings.

What is **not** in the current design yet:

- automatic detection of external power and automatic load shut-off;
- removal of the legacy `J9`/`R27` manual enable;
- the AOD4185 switch between `VSYS` and the boost input;
- battery-voltage sense / telemetry;
- a 2-pin output connector for soldered wires (the current `J7` is only a `+5V` pad);
- mounting holes.

Also note:

- `hardware/elm/production/` still contains the old minipc-power BOM/netlist/positions
  (12 V and 3.3 V rails, `U4`, `U6`, `CSD13202Q2`, etc.). It does **not** match the
  current schematic/PCB. Regenerate it before ordering.
- The KiCad title block still says `minipc-power: USB-C PD / 1S2P power board`, and some
  schematic notes still mention a 1S2P pack and `J5`. This board is **1S1P** and has no
  `J5`.
- The PCB outline/placement disagree: the `Edge.Cuts` rectangle is 79.2 x 22.4 mm and the
  bottom-side battery holder sits inside it, but **all top-side footprints are below that
  rectangle** (their Y coordinates run from about 59.3 mm to 72.1 mm, while the outline
  ends at 57.8 mm). Verify the outline was not left behind after the last placement move,
  then route the board and clear DRC before fabrication.

## 4. Architecture

```text
USB-C J1 ── VBUS ──┬── CH224Q U1 (CC1/CC2, CFG1 6.8k -> 9 V request)
                   ├── D1 SMF12A (TVS)
                   └── BQ25606 U2 ──┬── VSYS ── Q7 AOD4185* ── TPS61088 U5 ── Q5 ── +5 V J7*
                                    │
                                    └── BAT ── F1 ── BT1+

BT1- ── Q1 reverse block ── Q2/Q3 + HY2113 ── GND

Control: U2 PG (pin 7, open-drain, low = USB good) ── /EN ── U5 EN, Q6, Q7 gate drive*
* planned: AOD4185, 2-pin J7 output connector, PG interlock
```

Key nets:

| Net | Meaning |
|---|---|
| `VBUS` | USB-C input after the receptacle, before the charger |
| `VSYS` | BQ25606 system output; alive from USB **or** from the battery |
| `BAT` | Battery positive after the fuse, at the charger BAT pins |
| `/EN` | Enable for the boost, load switch and (planned) AOD4185 |
| `+5V` | Regulated output to the luminaire |
| `PG_CHG` | BQ25606 power-good output (active low); currently unconnected |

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
| NTC | `J4` + external 10 k B3435 | `R4` 5.23 k / `R5` 30.9 k set the 0–60 °C window |
| Status | `LED1` red + `R6` 1 k to VSYS | on while charging; `J11` is the STAT node |

The charger starts automatically when a valid USB-C source is applied. With no pack fitted
the board still runs from USB; the target design keeps the light off because external power
is present, but the current board (which still has the legacy manual enable) does not
enforce that.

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
| VSYS / input caps | `C5`, `C20`–`C22` 10 uF, `C23` 100 nF | |
| Output caps | `C30`, `C31` 47 uF, `C38` 1 uF | |
| Enable | `/EN` | high = on |
| MODE | floating | PFM at light load |
| NC pins | 11/12 to GND | thermal |

### 5.5 Output load switch

| Item | Value / part | Notes |
|---|---|---|
| Pass FET | `Q5` CSD25404Q3 | P-FET, source = boost VOUT, drain = +5 V |
| Gate drive | `Q6` 2N7002 | pulls the gate low when `/EN` is high |
| Gate-source | `R22` 100 k | keeps Q5 off by default |
| Gate series | `R23` 10 k | with `C32` 100 nF gives soft turn-on |
| Gate-source cap | `C32` 100 nF | ~1 ms on, ~10 ms off |

Q5 disconnects the **load** from the boost output. It does not disconnect the boost from
`VSYS`; that is the job of the planned AOD4185.

At the full 5 V / 2.5 A output (12.5 W), the battery side draws about 4.6 A from a 3.0 V
cell and about 3.8 A from a 3.7 V cell, assuming ~90 % efficiency. Check the 18650, fuse,
protection FETs, inductor and copper for that current; 2.5 A is a bench/peak rating, not a
continuous rating for every cell and enclosure.

### 5.6 Enable input (legacy manual pad)

| Item | Value / part | Notes |
|---|---|---|
| Pad | `J9` (`EN (switch)`) | legacy solder pad, to be removed |
| Series | `R27` 1 k | legacy, to be removed with `J9` |
| Pull-down | `R28` 100 k to GND | default **off**; reused as the pull-up in 8.1 |
| Filter | `C35` 100 nF to GND | reused |
| Loads | `U5` EN, `Q6` gate | both active high |

On the current board the only way to turn the light on is to pull `J9` to `VSYS`; nothing
detects USB-C presence. The target design removes `J9` and `R27`, reuses `R28` as the 100 k
pull-up to `VSYS`, and drives `/EN` from the charger's `PG` output (section 8.1).

## 6. Interfaces and test pads

| Pad | Signal | Use |
|---|---|---|
| `J1` | USB-C | 5 V / 9 V input |
| `J2` | `BAT+` | battery test pad; the cell connects through `BT1` |
| `J3` | `BAT-` | battery test pad; the cell connects through `BT1` |
| `J4` | `TS` | external 10 k NTC to GND |
| `J7` | `+5V` | output to the luminaire; target is a 2-pin `+5V`/`GND` connector |
| `J11` | `CHG` | BQ25606 STAT node |

The legacy `J9` enable pad is intentionally omitted from the target interface. The battery
connects through the `BT1` 18650 holder, so no separate battery connector is needed;
`J2`/`J3` are only `BAT+`/`BAT-` test pads.

The target output is a **2-pin through-hole connector** (`+5V`, `GND`) for wires soldered
directly to the board. The default is a 2.54 mm header; use a larger pitch, or two pins per
rail, if the luminaire draws the full 2.5 A continuously. The current PCB has only the
single `J7` `+5V` pad and no output connector.

## 7. Board and mechanical

- The current `Edge.Cuts` rectangle is 79.2 x 22.4 mm, 1.6 mm thick.
- 4 layers, JLCPCB `JLC04161H-7628` stackup.
- All components on the top side; 18650 holder on the bottom side.
- All top-side footprints currently lie below the `Edge.Cuts` rectangle; fix the outline
  before routing/fabrication (see the DRC note above).
- Put the 2-pin output connector at the board edge, with silkscreen `+5V`/`GND` and a
  strain-relief point for the luminaire wires. The battery needs no separate connector:
  the `BT1` holder is the battery connection.
- The planned AOD4185 is a **DPAK/TO-252** part. Check that it fits the 22.4 mm width,
  does not collide with the holder on the bottom, and has enough copper for its losses.

## 8. Planned changes

### 8.1 Automatic external-power / load interlock

The charger already has the right signal: `U2` pin 7 is `PG`, an open-drain output that is
**low when the input source is good** and high-impedance when it is not. Use it to force
`/EN` low while USB-C is present.

Proposed changes:

```text
                    VSYS
                     │
        R28 100k     │
                     ├──── /EN ──── U5 EN
                     │       │
   U2 PG (pin 7) ────┘       ├── Q6 gate (existing)
   open-drain,               └── C35 100nF ── GND
   low = USB good
```

- Remove `J9` and `R27`; there is no manual enable input in the target design.
- Reuse `R28` as the 100 k pull-up: move its bottom connection from GND to `VSYS`. This
  keeps `/EN` high by default when `PG` is high-impedance. There is no pull-down left to
  divide the node.
- Connect `PG` to `/EN`. `PG` only pulls low; it does not drive high.
- Keep `C35` 100 nF for filtering.
- Keep `U5` EN, `Q6` and the planned AOD4185 control on the same `/EN` net.

Resulting logic:

| USB-C | `PG` | `/EN` | Boost | Q5 | Light |
|---|---|---|---|---|---|
| present | low | low | off | off | off |
| absent | high-Z | high via 100 k | on | on | on |

Bench-check the 5 V -> 9 V PD transition: `PG` may briefly release while the CH224Q
renegotiates. `C35` plus the 100 k pull-up gives a short delay, but verify there is no
visible load flash. If there is, add a small RC/retriggerable delay or use a supply
voltage monitor with hysteresis.

### 8.2 AOD4185 boost-input disconnect

Q5 already disconnects the load. The AOD4185 is an **input-side** switch: it removes
`VSYS` from the TPS61088 so the converter is completely unpowered while charging. This is
stronger than `EN` alone and removes input leakage.

Placement and gate drive:

```text
VSYS ── S ── Q7 AOD4185 ── D ── U5 VIN
             │ G
             ├── R_GS 100k ── S (VSYS)
             ├── C_GS 10nF ── S (optional slew)
             └── R_G 100R ── Q8 drain

Q8 2N7002: G = /EN, S = GND
```

- Source at `VSYS`, drain at `U5 VIN`. The body diode (anode at drain, cathode at source)
  then blocks `VSYS -> VIN` when Q7 is off. **Do not swap source and drain**, or the body
  diode will conduct and the switch will do nothing.
- Place Q7 before the boost input capacitors so those capacitors discharge when Q7 is off.
- `R_GS` 100 k keeps Q7 off if the control node floats.
- `Q8` pulls the gate low when `/EN` is high. `R_G` and `C_GS` set the gate slew; start
  with 100 Ω / 10 nF and increase `R_G` if the inrush into the boost input capacitors is
  too high. `R_GS` sets the turn-off (100 k × `C_GS`).
- Keep the gate loop short and place `R_GS`/`C_GS` right at Q7.
- AOD4185 is a **-40 V, -40 A DPAK** P-FET with `RDS(on)` around 12-15 mΩ at
  `VGS = -10 V` (check the exact datasheet). At a 1S gate drive of -3.0 to -4.2 V it is
  not fully enhanced; check the -4.5 V curve and calculate `I²R`. At 4.6 A input and
  30 mΩ that is about 0.63 W in a DPAK, which is acceptable only with copper and thermal
  relief.
- The DPAK tab is the drain (`U5 VIN`), not the source. Plan the copper accordingly.
- The AOD4185 is **not** part of the battery safety path. Keep `Q1`–`Q3`, the fuse and
  the HY2113 directly on the cell.

The AOD4185 is optional if the only goal is "light off while charging": `PG -> EN` already
does that. It is useful when you want the boost truly unpowered and want to eliminate its
input leakage. Using it on the output instead of Q5 is not recommended: Q5 is a smaller,
lower-`RDS(on)` part at 1S gate drive, and the output is already switched.

### 8.3 Cleanup before the next revision

- Update the title block from `minipc-power` to `Elm`, and fix the `1S2P` / `J5` notes.
- Remove `J9` and `R27`; move `R28` from GND to `VSYS`; connect `PG` to `/EN` (section 8.1).
- Add `/EN` and `VBAT_SENSE` test pads (470 k top / 1 M bottom from `BAT` is enough).
- Add the 2-pin through-hole output connector (`+5V`, `GND`) and strain relief for the
  luminaire. Use a 2.54 mm header by default; increase the pitch or use two pins per rail
  for continuous 2.5 A.
- Add mounting holes and check the DPAK keep-out.
- Route the board (currently 144 unconnected items), re-run DRC until clean, then regenerate
  `production/` (BOM, positions, netlist, zip).
- Update the BOM for the AOD4185, the output connector and any new passives.
- Verify the 1.44 A charge current against the chosen cell's datasheet. `R3` sets it;
  scale `R3` if the cell is rated below ~1 A charge.
- Confirm the NTC is fitted or replaced with the correct fixed resistor; leaving `J4`
  open may put the charger into a temperature fault.

## 9. Bring-up and validation

Do not connect a real 18650 until the protection and charger have been checked on a
current-limited supply.

1. **Visual / no battery:** inspect for shorts, apply 5 V through a current-limited supply,
   check `VBUS`, `VSYS`, `REGN`, `BAT`, and `+5V` (boost disabled).
2. **Charge profile:** with a real cell, verify CC/CV, 4.208 V limit, termination, and
   `STAT` LED behaviour.
3. **NTC:** replace the NTC with resistors for 0 °C, 25 °C and 60 °C; verify charge
   suspend/resume.
4. **PG / EN logic (after 8.1):** at 5 V and 9 V, verify `PG` low, `/EN` low, boost off,
   Q5 off. Remove USB and verify `PG` releases, `/EN` rises, boost starts, light on.
5. **Hot-plug:** plug/unplug 5 V and 9 V sources; check for load flash, VSYS ringing and
   charger OCP. Check the 5 V -> 9 V PD renegotiation.
6. **Load step:** 0 -> 2.5 A and back through the output connector; measure 5 V ripple,
   transient, Q5 gate, and connector voltage drop.
7. **Output connector:** verify `+5V`/`GND` polarity, solder joints, and temperature at
   full load; check that the wires and strain relief cannot pull on the pads.
8. **AOD4185 (after 8.2):** gate waveform, turn-on inrush, `VDS` and temperature at full
   load, and behaviour at 3.0 V cell.
9. **Protection:** over-discharge, over-charge, over-current and short-circuit tests on a
   current-limited supply first; verify the HY2113, then the fuse as backup.
10. **Reverse polarity:** use a dummy cell / supply, never a real cell first.
11. **Thermal:** full load in the intended enclosure; check charger, boost, Q5, Q7 and the
    output connector.

## 10. Repository layout

```text
hardware/elm/                 KiCad 10 project, schematic, PCB, footprints, 3D models
hardware/elm/production/      fabrication outputs — currently stale, regenerate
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
  BQ25606 (TI), TPS61088-Q1 (TI), CH224Q (WCH), HY2113 (HYCON),
  DMN1004UFV (Diodes), CSD25404Q3 (TI).
- AOD4185: [Alpha & Omega AOD4185](https://www.aosmd.com/res/datasheets/AOD4185.pdf) —
  -40 V P-channel, DPAK.

## 12. Open decisions

1. **Load definition:** is the luminaire a 5 V LED module/strip, or a bare LED that needs a
   constant-current driver? The board currently provides a 5 V voltage source.
2. **Charge current:** is 1.44 A acceptable for the selected 18650? If not, change `R3`.
3. **AOD4185:** is the DPAK package and its loss at 1S gate drive acceptable, or should a
   smaller logic-level P-FET be used for the input disconnect?
4. **Automatic control:** is BQ25606 `PG` reliable enough during PD renegotiation, or is a
   separate VBUS comparator with hysteresis needed?
5. **Mechanical:** confirm the output-connector pitch/current rating and strain relief,
   plus mounting holes, enclosure, and battery holder clearance.
6. **Fail-safe:** should a control failure leave the light on (emergency priority) or off
   (battery priority)? Q5 and the proposed AOD4185 default to off; the reused `R28`
   pull-up defaults `/EN` high. Define the desired fault state.
7. **Production:** regenerate the fabrication package from the current schematic/PCB
   before the first order.
