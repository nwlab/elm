# Elm — 1S Emergency Lighting Power Board

Single-cell 18650 emergency lighting module: USB-C input, Li-ion charger with power path,
on-board battery protection, and a selectable 5 V / 9 V / 12 V boost (5 V default) that
powers the light only when external power is absent.

> **Status (2026-12-15):** the schematic is a 5 V derivative of
> [`contrib/minipc-power`](contrib/minipc-power), extended with a solder-jumper feedback
> selector for 5 V (default), 9 V and 12 V output. The automatic "external power present ->
> load off" interlock is **implemented**: BQ25606 `PG` drives `/EN`, the legacy `J9`/`R27`
> manual enable is gone, and the output is the USB-A socket `J2` plus two 1 mm² solder pads,
> `J5` (`VOUT`) and `J6` (`GND`). `J2` is USB-safe **only in the default 5 V setting**; use
> `J5`/`J6` at 9 V or 12 V. The legacy `Q5`/`Q6`
> output switch has been removed, so the boost's own `EN` pin does the switching. The
> **AOD4185** boost-input disconnect (`Q7`) is now **implemented** in the schematic and the
> PCB, driven by `Q8` from the same `/EN` net (section 8.2). All 65 footprints are placed
> inside the outline, including `JP1`/`JP2` and `R31`/`R32` for output selection, and all
> 65 reference designators are visible on the silkscreen (0.8 mm high / 0.10 mm stroke;
> order with JLCPCB high-precision silkscreen), but the board is **not routed**. The files
> in `hardware/elm/production/` are stale and must be regenerated before ordering.

## 1. Goal

The board is the power section of an emergency luminaire:

- runs the light from one 18650 cell when external power is lost;
- charges that cell whenever USB-C power is present;
- keeps the light **off** while external power is present;
- protects the cell against over-charge, over-discharge, over-current, short circuit and
  reverse insertion.

The output is a **regulated selectable voltage source** (5 V by default, 9 V or 12 V with
solder jumpers), not a constant-current LED driver. The luminaire must contain its own
current limiting, or be a 5 V / 9 V / 12 V LED module/strip designed for the selected rail.
`J2` USB-A must only be used with the default 5 V setting; use the `J5`/`J6` solder pads for
9 V or 12 V loads.

## 2. Target behaviour

| State | USB-C | Battery | Charger | Boost output | Light |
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
- TPS61088-Q1 boost, 5 V / 2.5 A default with selectable 9 V or 12 V output via the
  `JP1`/`JP2` solder-jumper feedback ladder (`R31`/`R32`), with its output going directly to
  the `VOUT` rail: the USB-A socket `J2` and the `J5`/`J6` wire pads (the legacy `Q5`/`Q6`
  output switch is removed);
- BQ25606 `PG` wired to `/EN`; `R28` 100 k pulls `/EN` up to `VSYS` and `C35` 100 nF
  filters it, so the boost is off while USB-C is present (section 8.1);
- `Q7` AOD4185 P-FET input switch between `VSYS` and the boost input (`BOOST_VIN`), with
  `Q8` 2N7002 gate driver, `R29` 100 R, `R30` 100 k and `C39` 10 nF (section 8.2);
- `J2` USB-A socket as the main 5 V output (USB-safe only with the default 5 V setting),
  plus `VOUT` / `GND` solder pads `J5` / `J6` (1 mm² each, wires soldered) as the output
  alternative and the only recommended connection at 9 V / 12 V;
- charge-status LED, and a 10 k NTC (`TH1`, 1206 on the bottom side under the cell);
- 65 placements, 239 net-assigned pads (283 pads total), 41 multi-pin nets, 79.2 x 22.4 mm
  outline, 1.6 mm, 4 layers;
- placed but **not routed**: the current DRC reports 14 violations plus 154 unconnected
  items (pads). The selector parts add 6 expected unconnected items because the board is
  not routed yet. 12 of the 14 violations are "pad inside courtyard" flags and one is a
  courtyard "overlap" from the `BT1` holder's board-sized courtyard (every through-hole pad
  on the board is "inside" it, and `TH1` "overlaps" it); the last is a pre-existing `BT1`
  footprint local-override warning. The `BT1` `+` polarity mark was moved clear of its pad.
  There are no clearance, shorting or solder-mask errors, and no real courtyard or
  silkscreen issues.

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
  is **1S1P**; `J2` is the USB-A output socket (USB-safe only at the default 5 V), `J5`
  the `VOUT` wire pad and `J6` the `GND` wire pad.
- The PCB placement is **done**: all 65 footprints sit inside the 79.2 x 22.4 mm
  `Edge.Cuts` rectangle; only the `J1` USB-C mouth overhangs the right edge, by design, and
  the `J2` USB-A body sits just inside the left edge. The board is **not routed**; route
  it and clear DRC before fabrication.

## 4. Architecture

```text
USB-C J1 ── VBUS ──┬── CH224Q U1 (CC1/CC2, CFG1 6.8k -> 9 V request)
                   ├── D1 SMF12A (TVS)
                   └── BQ25606 U2 ──┬── VSYS ── Q7 AOD4185 ── BOOST_VIN ── TPS61088 U5 ── VOUT (5/9/12 V) ── J2 / J5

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
| `VOUT` | Selectable regulated output to the luminaire (5 V default, 9 V / 12 V via `JP1`/`JP2`), taken directly from the boost output |
| `FB` / `FB_SEL` / `FB_12` | Boost feedback node and jumper-selected ladder taps (`JP1`, `JP2`, `R31`, `R32`) |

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

### 5.4 Selectable boost (5 V default, 9 V / 12 V via jumpers)

| Item | Value / part | Notes |
|---|---|---|
| Boost | `U5` TPS61088-Q1 | synchronous; 5 V / 2.5 A default, 9 V / 12 V selectable within the derated envelope in section 5.5 |
| Switching frequency | 594 kHz | `R17` = 267 k to SW |
| Current limit | 7.9 A typical (6.9 A min) | `R18` = 69.8 k, MODE floating; `ILIM = 550000 / R18` |
| Inductor | `L3` 1.0 uH | FXL0630-1R0-M, 13.5 A `I_sat` (30 % drop) |
| Feedback | 5.00 / 8.98 / 11.97 V nominal | `R19` 220 k top; `R20` 69.8 k bottom; `JP1` adds `R31` 66.5 k, `JP2` adds `R32` 88.7 k (section 5.5) |
| Compensation | `R21` 28.7 k, `C28` 680 pF, `C29` 33 pF | |
| Soft start | 2.4 ms | `C27` 10 nF |
| Input switch | `Q7` AOD4185 | P-FET, `S` = `VSYS`, `D` = `BOOST_VIN` |
| Gate drive | `Q8` 2N7002, `R29` 100 R | pulls the `Q7` gate low when `/EN` is high |
| Gate bias / slew | `R30` 100 k, `C39` 10 nF | `VSYS`-to-gate, sets turn-off and slew |
| Input caps | `C20`–`C22` 10 uF, `C23` 100 nF | on `BOOST_VIN`, behind `Q7` |
| VSYS bulk | `C5` 10 uF | stays on `VSYS`, at the switch source |
| Output caps | `C30`, `C31` 47 uF 25 V X5R 1210, `C38` 1 uF | Taiyo Yuden `TMK325ABJ476MM-T` (LCSC `C555369`); `C38` 25 V |
| Enable | `/EN` | high = on |
| MODE | floating | PFM at light load |
| NC pins | 11/12 to GND | thermal |

### 5.5 Output and voltage selection

| Item | Value / part | Notes |
|---|---|---|
| Output | `VOUT` from the boost | default 5 V; 9 V or 12 V via `JP1`/`JP2`; `U5` pins 14–16, `C30`/`C31` 47 µF 25 V X5R, `C38` 1 µF |
| Feedback | `R19` 220 k from `VOUT` to `FB` | `R20` 69.8 k from `FB` to GND; `JP1`/`JP2` switch `R31`/`R32` to GND (below) |
| Output socket | `J2` USB-A (GCT USB1046 horizontal) | VBUS pin to `VOUT`, shell to `GND`; **USB-safe only in the default 5 V setting** |
| Output pads | `J5` (`VOUT`), `J6` (`GND`) | 1 mm² solder pads; use these for 9 V / 12 V loads |
| Switching | `U5` `EN` | no series output FET |

#### Output-voltage selection (`JP1`, `JP2`)

`VOUT = 1.204 V × (1 + R19 / Rbottom)`, with `R19` = 220 k (top) and `Rbottom`
formed by `R20` = 69.8 k plus the jumper-selected resistors `R31` = 66.5 k and
`R32` = 88.7 k:

| Setting | `JP1` | `JP2` | `Rbottom` | Nominal `VOUT` | Notes |
|---|---|---|---|---|---|
| **5 V (default)** | open | open | 69.8 kΩ | 4.999 V | No solder bridges; safe for `J2` USB-A |
| 9 V | short | open | 69.8 kΩ ∥ 66.5 kΩ = 34.06 kΩ | 8.982 V | `J2` must not be used |
| 12 V | short | short | 69.8 kΩ ∥ 66.5 kΩ ∥ 88.7 kΩ = 24.61 kΩ | 11.968 V | `J2` must not be used |

- The ladder topology is `VOUT -> R19 220k -> FB -> R20 69.8k -> GND`, with
  `FB -> JP1 -> FB_SEL -> R31 66.5k -> GND` and `FB_SEL -> JP2 -> FB_12 -> R32 88.7k -> GND`.
- `JP2` alone (with `JP1` open) has no effect: the 5 V setting remains. Bridging both
  jumpers selects the maximum 12 V setting; there is no jumper state above 12 V.
- The jumpers are `Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm` footprints (bare PCB
  pads, excluded from BOM and position files, `allow_soldermask_bridges`). `R31`/`R32` are
  1 % 0402 parts: `R31` 66.5 k (UNI-ROYAL `0402WGF6652TCE`, LCSC `C29381`), `R32` 88.7 k
  (FH `RC-02K8872FT`, LCSC `C453773`).
- With 1 % resistors and the TPS61088-Q1 maximum `VREF` (1.222 V), the worst-case 12 V
  setting is about 12.37 V, below the 12.7 V minimum OVP threshold and inside the TPS61088-Q1
  recommended output range (4.5–12.6 V). This still needs bench verification.
- `C30`/`C31` were upgraded from 47 µF 16 V to 47 µF 25 V X5R 1210
  (`Taiyo Yuden TMK325ABJ476MM-T`, LCSC `C555369`) because the 16 V parts are too close
  to 12 V after derating. X5R effective capacitance falls with DC bias; verify output ripple,
  loop stability and capacitor temperature at 9 V and 12 V on the bench.
- `TPS61088-Q1` has no SPICE model. `hardware/elm/sim/setpoints.py` checks only the DC
  feedback divider; 9 V / 12 V regulation, loop stability, OVP, transient response and
  thermal performance must be validated on the bench.

**`J2` warning:** `J2` is a USB-A socket wired directly to `VOUT`. USB-A devices expect
5 V, so use `J2` **only in the default 5 V setting** (`JP1` and `JP2` open). At 9 V or
12 V, use only the `J5`/`J6` solder pads with a load rated for that voltage. This warning is
also on the schematic and top silkscreen.

The legacy `Q5` CSD25404Q3 load switch, its `Q6` 2N7002 driver and the `R22`/`R23`/`C32`
gate network are removed. The boost output therefore feeds `J2`, `J5` and `J6` directly, and
there is no series FET in the output path. The rail is turned off by the boost's `EN` pin,
and `Q7` additionally removes the boost input (section 8.2). This is the intended behaviour:
when USB-C is present, `PG` pulls `/EN` low, `Q8` releases the `Q7` gate, the boost stops
switching and its input is disconnected; the output capacitors then discharge into the
luminaire. Removing the series FET also removes its `RDS(on)` loss and the need for a
separate output gate-drive network.

**Current/power derating.** At the default 5 V / 2.5 A output (12.5 W), the battery side
draws about 4.6 A from a 3.0 V cell and about 3.8 A from a 3.7 V cell, assuming ~90 %
efficiency. Check the 18650, fuse, protection FETs, inductor and copper for that current;
2.5 A is a bench/peak rating, not a continuous rating for every cell and enclosure.
For 9 V and 12 V, keep within the same roughly 12 W output/battery-current envelope:

| Setting | Suggested maximum output | Output power | Notes |
|---|---|---|---|
| 5 V | 2.5 A | 12.5 W | default; `J2` or `J5`/`J6` |
| 9 V | ≤1.3 A | ~12 W | `J5`/`J6` only; keeps battery-side current ≤~4.6 A at 3.0 V |
| 12 V | ≤1.0 A | ~12 W | `J5`/`J6` only; higher duty cycle/ripple, verify IC/inductor temperature |

These are starting derating limits, not validated continuous ratings. At 3.0 V input,
12 V / 1 A gives about 4.5 A average input current and ~6.4 A peak switch current
(ripple ~3.8 A p-p), close to the TPS61088-Q1 minimum current limit (~6.9 A); reduce the
load further for weak/sagging cells, high ambient temperature or if OVP/current limit is
approached.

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
| `J2` | `VOUT` / `GND` | USB-A socket, **5 V setting only**; use `J5`/`J6` for 9 V / 12 V |
| `J5` | `VOUT` | 1 mm² output pad to the luminaire; wire soldered; 9 V / 12 V safe |
| `J6` | `GND` | 1 mm² output return pad; wire soldered |
| `TH1` | `TS` | on-board 10 k NTC (1206, bottom side under the cell) |

The **USB-A socket** `J2` is at the left edge: pad 1 is `VOUT`, the shell is `GND`, and
`D-`/`D+` are unconnected. `VOUT` is wired directly to the boost output, so `J2` is
**USB-safe only in the default 5 V setting** (`JP1` and `JP2` open); at 9 V or 12 V use
only `J5`/`J6`. In parallel there are two **1 mm² solder pads** at the left edge: `J5` is
`VOUT` and `J6` is `GND`. Solder the luminaire wires directly to the pads. Use wires of at
least 0.5 mm² for 2.5 A, keep the pair short, and add a strain-relief point.
The legacy `J7` 5.08 mm terminal and the single 5 V test pad are gone, and so are the old
`BAT+`/`BAT-`/`TS`/`CHG` test pads (`J3`, `J4`, `J11`); the NTC is now on the board.

The battery connects through the `BT1` 18650 holder, so no separate battery connector is
needed; there are no `BAT+`/`BAT-` test pads any more.

## 7. Board and mechanical

- The current `Edge.Cuts` rectangle is 79.2 x 22.4 mm, 1.6 mm thick.
- Батарейный отсек с контактными площадками под пайку на плату для одной аккумуляторной литий-ионной батареи типа 18650.
  Размер 78 х 20 х 21 мм.
- 4 layers, JLCPCB `JLC04161H-7628` stackup.
- All components on the top side; the 18650 holder and the NTC (`TH1`) on the bottom side.
- The placement is **done**: 65 footprints. The original 61-footprint placement was
  weighted-HPWL optimised with the connectors fixed; the four selector parts were added in
  free top-side space. The boost (`U5`, `L3`, the `BOOST_VIN` caps, `Q7`/`Q8` and the gate
  network) is in the left half next to the `VOUT` output (`J2`, `J5`); the USB-C input, TVS,
  PD sink and charger (`U2`, `L1`, VBUS/PMID caps) are in the middle-right next to `J1`; the
  low-side protection FETs `Q1`-`Q3` and `U3` run along the bottom edge next to `BAT-`; the
  fuse `F1` sits next to `BAT+`; `R7`/`R8`/`C8` sit between `U3` and the FETs, and the `Q1`
  gate divider `R9`/`R10` sits in a row below `Q1` with the two `Q1-G` pads facing each
  other. `L1` and `L3` share the same `y = 40.65 mm` axis, and `Q1`-`Q3` share
  `y = 54.1 mm` with equal 0.85 mm pad gaps (`Q2` is mirrored 180° so its source pads
  face `Q1` and its drain tab faces `Q3`, keeping both shared power nodes short). The
  passives were then snapped to a 0.5 mm grid, non-polarised two-terminal parts normalised
  to 0°/90°, the references moved onto silkscreen and the value fields hidden. No courtyards
  overlap; the tightest gaps are about 0.06-0.12 mm (`C3`/`L1`, `R17`/`U5`, `C1`/`C8`), and
  all parts are inside the outline (except the `J1` mouth).
- All 65 reference designators are visible: 63 on `F.Silkscreen` and `BT1`/`TH1` on
  `B.Silkscreen`, at 0.8 mm text height and 0.10 mm stroke. This is below JLCPCB's standard
  1.0 mm / 0.15 mm silkscreen minimum, so order the board with the high-precision
  silkscreen option (minimum 0.8 mm height / 0.10 mm stroke); the project DRC minimum text
  thickness is set to 0.10 mm to match. Every label clears pads by at least 0.15 mm, other
  silk by at least 0.05 mm, the board edge by at least 0.25 mm and other labels by at
  least 0.20 mm. Dense clusters are laid out to stay unambiguous: `R2`/`R3`/`C3` sit above
  their top-row pads, `R28`/`C35` directly below theirs, `U2` alongside its right edge,
  `C6` and `R4`/`R5` immediately above/left/right of their own pads, and the bottom
  `R30`/`R29`/`C39`/`C5` labels form one aligned row below their parts. A few labels
  extend into another footprint's courtyard margin by at most 0.43 mm (`C6`/`U2` 0.425 mm;
  others 0.06-0.20 mm: `U2`/`L1`, `R28`/`U2`, `C35`/`U2`, `R4`/`C6`, `R4`/`Q8`,
  `C21`/`L3`, `C22`/`C21`, `C39`/`C5`); these are text-over-courtyard margins only, with
  no pad, silk, board-edge or label collision.
- `J1` is at the right edge with the mouth overhanging it, so the USB-C cable exits to the
  right. The `BT1` `BAT-` through-hole pad at `(127.845, 46.6)` under the `J1` shell is
  **intentional**; keep the top-side solder fillet low so the shell still clears the joint.
  The courtyard flags in DRC are a false positive of the holder's board-sized courtyard
  against through-hole pads.
- `J2` is a horizontal USB-A socket (GCT USB1046) at the left edge: `(59.025, 46.6)`,
  rotated 270°, body `0.47 mm` inside the outline. The `BT1` `BAT+` through-hole joint at
  `(54.945, 46.6)` under the socket body is **intentional** (the shell pins sit further
  right, at `x = 62.575`, `y = 40.2 / 53.0`); just keep that fillet low.
- The AOD4185 (`Q7`) is a **DPAK/TO-252** part at `(88.7, 52.4)`, rotated 180° so the tab
  (`D`/`BOOST_VIN`) faces the boost input capacitors `C20`-`C23` and `L3`, and the source
  lead (`S`/`VSYS`) faces the charger/battery side. `Q8` sits to its right at `(96.8, 51.0)`,
  with `R29`/`R30`/`C39` in a row below it at `y = 54.5`; keep that gate loop short when
  routing. The DPAK fits the 22.4 mm width, does not collide with the holder, and has room
  for copper.
- The `/EN` run from `U2` pin 7 to `U5` `EN` is about 13 mm, with a short branch to `Q8`.
  It is filtered and slow, but route it away from the `L3`/`L1` switch nodes.
- Output selector: `JP1` and `JP2` are open 2-pad solder jumpers on the top side at
  `(116.5, 38.0)` and `(120.2, 38.0)` (top-right, above `L1`/`J1`); `R31`/`R32` are 0402
  resistors directly below them at `(116.5, 40.2)` and `(119.1, 40.2)`, so the high-impedance
  `FB`/`FB_SEL`/`FB_12` runs stay short. The top-left
  silkscreen warns `J2 USB-A: 5V ONLY`; the bottom-right legend lists the jumper settings.
  Jumper footprints are bare PCB features (`exclude_from_bom`,
  `exclude_from_pos_files`, `allow_soldermask_bridges`). Keep `FB`/`FB_SEL`/`FB_12` traces
  short and away from the switch nodes when routing; the feedback node is high impedance.
- The output goes to `J2` (5 V setting only) and to the `J5`/`J6` pads on the left edge; add
  strain relief. The battery needs no separate connector: the `BT1` holder is the battery
  connection.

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

| USB-C | `PG` | `/EN` | Boost | `VOUT` | Light |
|---|---|---|---|---|---|
| present | low | low | off | off | off |
| absent | high-Z | high via 100 k | on | on | on |

Bench-check the 5 V -> 9 V PD transition: `PG` may briefly release while the CH224Q
renegotiates. `C35` plus the 100 k pull-up gives a short delay, but verify there is no
visible load flash. If there is, add a small RC/retriggerable delay or use a supply
voltage monitor with hysteresis.

### 8.2 AOD4185 boost-input disconnect (implemented)

The boost `EN` pin already turns the `VOUT` rail off. The AOD4185 is an **input-side** switch:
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
drain, pad 3 = source). At `(88.7, 52.4)` rotated 180°, the tab (`D`/`BOOST_VIN`) faces
the boost input capacitors and `L3`, and the source lead (`S`/`VSYS`) faces the battery
side. `Q8` sits to its right at `(96.8, 51.0)`, with `R29`/`R30`/`C39` below it; keep
that gate loop short when routing.

The AOD4185 is still optional if the only goal is "light off while charging": `PG -> EN`
already does that. It is useful when you want the boost truly unpowered and want to
eliminate its input leakage. The `VOUT` output is taken directly from the boost, so there is
no output FET to reuse for the input disconnect.

### 8.3 Cleanup before the next revision

- Update the title block from `minipc-power` to `Elm`, and fix the `1S2P` / `J5` notes.
- Add `/EN` and `VBAT_SENSE` test pads (470 k top / 1 M bottom from `BAT` is enough).
- Add mounting holes and check the DPAK keep-out.
- Route the board (currently 154 unconnected items, including 6 from the new selector
  pads), clear the silkscreen warnings, re-run DRC until clean, then regenerate
  `production/` (BOM, positions, netlist, zip).
- Update the BOM: `J2` USB-A socket, `TH1` NTC, `J5`/`J6` 1 mm² solder pads, the AOD4185
  (`Q7`) and its gate-drive parts (`Q8`, `R29`, `R30`, `C39`) are added; `Q5`, `Q6`, `R22`,
  `R23` and `C32` are removed. `R31`/`R32` (66.5 k / 88.7 k 1 %) and the 25 V `C30`/`C31`
  are in the current schematic/PCB but not yet in the stale `production/` files. `JP1`/`JP2`
  are bare-PCB solder jumpers and are excluded from BOM/position outputs. The AOD4185 and
  2N7002 LCSC codes are still blank.
- Verify the 1.44 A charge current against the chosen cell's datasheet. `R3` sets it;
  scale `R3` if the cell is rated below ~1 A charge.
- Confirm the NTC `TH1` is fitted (it is on the board); if it is left unpopulated, the
  charger may go into a temperature fault.

## 9. Bring-up and validation

Do not connect a real 18650 until the protection and charger have been checked on a
current-limited supply.

1. **Visual / no battery:** inspect for shorts, apply 5 V through a current-limited supply,
   check `VBUS`, `VSYS`, `REGN`, `BAT`, and `VOUT` (boost disabled). Confirm `JP1`/`JP2`
   are open (default setting) before any USB-A load is attached.
2. **Charge profile:** with a real cell, verify CC/CV, 4.208 V limit, termination, and
   `STAT` LED behaviour.
3. **NTC:** replace the NTC with resistors for 0 °C, 25 °C and 60 °C; verify charge
   suspend/resume.
4. **PG / EN logic:** at 5 V and 9 V, verify `PG` low, `/EN` low, boost off, `VOUT` off as
   the output capacitors discharge. Remove USB and verify `PG` releases, `/EN` rises, boost
   starts, light on.
5. **Hot-plug:** plug/unplug 5 V and 9 V sources; check for load flash, VSYS ringing and
   charger OCP. Check the 5 V -> 9 V PD renegotiation.
6. **Default 5 V load step:** with `JP1`/`JP2` open, step 0 -> 2.5 A and back through the
   output pads; measure `VOUT` ripple, transient, switch-node waveform, and connector
   voltage drop. Verify nominally 5.00 V.
7. **9 V setting (bench only):** with no USB-A load, bridge `JP1` only; use `J5`/`J6` with a
   load rated for 9 V. Verify `VOUT` ≈ 8.98 V, start-up, load regulation at ≤1.3 A, ripple,
   switch-node waveform, loop stability and `U5`/`L3`/`C30`/`C31` temperature. Do not use
   `J2`.
8. **12 V setting (bench only):** with no load, bridge `JP1` and `JP2`; use `J5`/`J6` with a
   load rated for 12 V. Verify `VOUT` ≈ 11.97 V with margin below the OVP threshold, start-up,
   load regulation at ≤1.0 A (reduce further if needed), ripple, switch-node waveform, loop
   stability and thermal behaviour. Do not use `J2`.
9. **`JP2`-alone check:** with only `JP2` bridged, verify `VOUT` remains at the 5 V setting;
   this confirms the ladder only enables 12 V when both jumpers are closed. Open both
   jumpers before reconnecting `J2`.
10. **Output pads/output socket:** verify `VOUT`/`GND` polarity, solder joints, and
    temperature at full load; check that the wires and strain relief cannot pull on the pads.
    Confirm the `J2 USB-A: 5V ONLY` silkscreen and the board legend remain visible.
11. **AOD4185 (`Q7`/`Q8`):** gate waveform, turn-on inrush into `C20`–`C23`, `VDS` and
    temperature at full load, and behaviour at a 3.0 V cell. Confirm the switch blocks
    `VSYS -> BOOST_VIN` with `/EN` low (no light, no boost input current).
12. **Protection:** over-discharge, over-charge, over-current and short-circuit tests on a
    current-limited supply first; verify the HY2113, then the fuse as backup.
13. **Reverse polarity:** use a dummy cell / supply, never a real cell first.
14. **Thermal:** full load in the intended enclosure; check charger, boost (including the
    9 V / 12 V settings), Q7 and the output pads.
15. **Simulation caveat:** `TPS61088-Q1` has no SPICE model; `setpoints.py` only verifies
    the DC feedback ladder. All 9 V / 12 V regulation, loop-stability, OVP and thermal
    behaviour must be confirmed on the bench.

> **Warning:** `J2` USB-A is connected directly to `VOUT`. Use `J2` only with `JP1` and `JP2`
> open (5 V setting). At 9 V or 12 V use only the `J5`/`J6` solder pads and a load rated for
> that voltage.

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
That document describes the full 12 V / 5 V / 3.3 V board; this board keeps a single
selectable 5 V / 9 V / 12 V boost output (5 V default) and the battery/charger section.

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

1. **Load definition:** is the luminaire a 5 V / 9 V / 12 V LED module/strip, or a bare LED
   that needs a constant-current driver? The board provides a selectable regulated voltage
   source (5 V default, 9 V / 12 V via solder jumpers).
2. **Charge current:** is 1.44 A acceptable for the selected 18650? If not, change `R3`.
3. **AOD4185:** the DPAK is now placed (`Q7`). Is its loss at 1S gate drive acceptable in
   the enclosure, or should a smaller logic-level P-FET be used for the input disconnect?
4. **Automatic control:** is BQ25606 `PG` reliable enough during PD renegotiation, or is a
   separate VBUS comparator with hysteresis needed?
5. **Mechanical:** confirm the USB-A output (`J2`, 5 V setting only) and the output pads /
   wire gauge and strain relief, plus mounting holes, enclosure and battery holder clearance.
   Verify the `JP1`/`JP2` jumper pads and `VOUT SEL` legend are accessible after assembly.
6. **Fail-safe:** should a control failure leave the light on (emergency priority) or off
   (battery priority)? The boost is off only while `PG` pulls `/EN` low; with USB absent,
   `R28` pulls `/EN` high and turns the light on. An open `R28` leaves `/EN` undefined.
   Define the desired fault state.
7. **Production:** regenerate the fabrication package from the current schematic/PCB
   before the first order.
