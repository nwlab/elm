# Elm — 1S Emergency Lighting Power Board

Single-cell 18650 emergency lighting module: USB-C input, Li-ion charger with power path,
on-board battery protection, and a selectable 5 V / 9 V / 12 V boost (5 V default) that
powers the light only when external power is absent.

> **Status (2026-12-22):** the schematic is a 5 V derivative of
> [`contrib/minipc-power`](contrib/minipc-power), extended with a solder-jumper feedback
> selector for 5 V (default), 9 V and 12 V output. Reference designators in this document
> match the current re-annotated schematic/PCB. The automatic "external power present ->
> load off" interlock is **implemented**: BQ25606 `U3` `PG` drives `/EN`, the legacy
> upstream `J9`/`R27` manual enable is gone, and the output is the USB-A socket `J4` plus
> two 1 mm² solder pads, `J2` (`VOUT`) and `J3` (`GND`). `J4` is USB-safe **only in the
> default 5 V setting**; use `J2`/`J3` at 9 V or 12 V. The legacy upstream `Q5`/`Q6` output
> switch (CSD25404Q3/2N7002) has been removed, so the boost's own `EN` pin does the
> switching. The **AOD4185** boost-input disconnect (`Q2`) is now **implemented** in the
> schematic and the PCB, driven by `Q1` from the same `/EN` net (section 8.2). All 67
> component footprints are placed inside the outline (along with the `REF**` YAK logo),
> including `JP1`/`JP2` and `R12`/`R13` for output selection, and all 67 reference
> designators are visible on the silkscreen (66 on `F.Silkscreen`, `BT1` on `B.Silkscreen`;
> 0.8 mm high / 0.10 mm stroke; order with JLCPCB high-precision silkscreen). The PCB
> placement and silkscreen reference layout are cleaned up: no labels overlap other
> bodies, courtyards or each other, the `VOUT SEL` legend is in the bottom-right free
> zone, and the `REF**` YAK logo is restored on `F.Silkscreen`. The board is **routed**
> (`hardware/elm/tools/route_plan.py`): 0 unconnected items, no clearance/short/via DRC
> errors, schematic parity clean, with only the known `BT1` library-mismatch warning. The
> schematic text notes, title block and top silkscreen use the current designators and
> project name (section 3). `hardware/elm/production/` has been regenerated from the
> routed board with `jlcimport-cli production`: `elm-bom.csv`, `elm-cpl.csv`,
> `elm-gerbers.zip` and `elm-report.txt`. The production check still reports one error —
> `U2` (TPS61088-Q1, `C1850351`) is **out of stock** at JLCPCB (snapshot 2026-12-22) — plus
> `D1`/`Q2` estimated-placement warnings, so review `elm-report.txt` and resolve `U2`
> before ordering.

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
`J4` USB-A must only be used with the default 5 V setting; use the `J2`/`J3` solder pads for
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
  `JP1`/`JP2` solder-jumper feedback ladder (`R12`/`R13`), with its output going directly to
  the `VOUT` rail: the USB-A socket `J4` and the `J2`/`J3` wire pads (the legacy upstream
  `Q5`/`Q6` output switch is removed);
- BQ25606 `PG` wired to `/EN`; `R1` 100 k pulls `/EN` up to `VSYS` and `C2` 100 nF
  filters it, so the boost is off while USB-C is present (section 8.1);
- `Q2` AOD4185 P-FET input switch between `VSYS` and the boost input (`BOOST_VIN`), with
  `Q1` 2N7002 gate driver, `R3` 100 R, `R2` 100 k and `C1` 10 nF (section 8.2);
- `J4` USB-A socket as the main 5 V output (USB-safe only with the default 5 V setting),
  plus `VOUT` / `GND` solder pads `J2` / `J3` (1 mm² each, wires soldered) as the output
  alternative and the only recommended connection at 9 V / 12 V, and input solder pads
  `J5` (`VIN`, on `VBUS`) / `J6` (`GND`);
- charge-status LED, and a 10 k NTC (`TH1`, 1206 on the bottom side under the cell);
- 67 component placements (68 board footprints including the `REF**` YAK logo), 241
  net-assigned pads (283 pads total), 42 multi-pin nets, 79.2 x 22.4 mm outline, 1.6 mm,
  4 layers;
- routed on 4 layers: DRC reports **0 unconnected items**, 0 clearance/short/via errors
  and one known warning — a `lib_footprint_mismatch` warning on `BT1` (match excluded);
  schematic parity is clean, ERC is clean, and courtyard checks are set to ignore in the
  project settings. The `board_lint.py` audit reports 0 problems (2 informational notes on
  exposed-pad paste coverage for `U2`/`U3`), the reference labels and top silkscreen
  legends are clear of neighbouring bodies and each other, and the `REF**` YAK logo is
  restored on `F.Silkscreen` with its reference hidden and excluded from BOM/position
  files. The `BT1` `+` polarity mark was moved clear of its pad.

What is **not** in the current design yet:

- battery-voltage sense / telemetry;
- an `/EN` test pad;
- mounting holes.

Also note:

- `hardware/elm/production/` has been regenerated from the routed board with
  `jlcimport-cli production` (5 boards): `elm-bom.csv`, `elm-cpl.csv`,
  `elm-gerbers.zip` (Gerbers and drill files) and `elm-report.txt` (stock, cost and
  placement checks). The check reports **1 error**: `U2` TPS61088-Q1 (`C1850351`) is out
  of stock at JLCPCB's international parts library (stock snapshot 2026-12-22). It also
  reports 2 warnings: estimated placements for `D1` and `Q2`. The package has 22 extended
  parts (estimated $66 loading fees on 5 boards, parts ≈ $77.25) and 2 preferred extended
  parts. Resolve `U2` and check the flagged placements in JLC's placement preview before
  ordering. The BOM/CPL exclude the non-assembled parts (`BT1`, `TH1`, `J1`, `J4`,
  `J2`/`J3`, `J5`/`J6`, `JP1`/`JP2` and the `REF**` YAK logo).
- The KiCad title block now says `Elm`, and the schematic text notes and top silkscreen
  use the current designators: the USB-A socket is `J4`, the output pads are `J2`
  (`VOUT`) and `J3` (`GND`), the input pads are `J5` (`VIN`) and `J6` (`GND`), the
  protection block is `Q3`–`Q5` with `U4`, the feedback ladder is `R8`/`R9`/`R12`/`R13`,
  and the NTC divider is `R14`/`R15`.
- The PCB placement is **done**: all 67 component footprints sit inside the 79.2 x 22.4 mm
  `Edge.Cuts` rectangle (plus the `REF**` YAK logo); only the `J1` USB-C mouth overhangs
  the right edge, by design, and the `J4` USB-A body sits just inside the left edge. The
  board is **routed** and DRC-clean (0 unconnected items); see section 7 for the layer
  plan and `hardware/elm/tools/route_plan.py` for the reproducible copper plan.

## 4. Architecture

```text
USB-C J1 ── VBUS ──┬── CH224Q U1 (CC1/CC2, CFG1 6.8k -> 9 V request)
                   ├── D1 SMF12A (TVS)
                   └── BQ25606 U3 ──┬── VSYS ── Q2 AOD4185 ── BOOST_VIN ── TPS61088 U2 ── VOUT (5/9/12 V) ── J4 / J2

                                    └── BAT ── F1 ── BT1+

BT1- ── Q3 reverse block ── Q4/Q5 + HY2113 U4 ── GND

Control: U3 PG (pin 7, open-drain, low = USB good) ── /EN ── U2 EN, Q1 -> Q2 gate drive
```

Key nets:

| Net | Meaning |
|---|---|
| `VBUS` | USB-C input after the receptacle, before the charger |
| `VSYS` | BQ25606 system output; alive from USB **or** from the battery |
| `BOOST_VIN` | switched boost input, `VSYS` through `Q2`; the input capacitors sit here |
| `BAT` | Battery positive after the fuse, at the charger BAT pins |
| `/EN` | Boost enable; pulled up to `VSYS` by `R1`, pulled low by charger `PG` |
| `VOUT` | Selectable regulated output to the luminaire (5 V default, 9 V / 12 V via `JP1`/`JP2`), taken directly from the boost output |
| `FB` / `FB_SEL` / `FB_12` | Boost feedback node and jumper-selected ladder taps (`JP1`, `JP2`, `R12`, `R13`) |

`VSYS` is **not** an external-power presence signal. The BQ25606 NVDC power path keeps `VSYS` alive
from the battery when USB is removed, so the presence of `VSYS` says nothing about whether
external power is available. Use `VBUS` or the charger's `PG` output instead.

## 5. Electrical design (as built)

### 5.1 USB-C input and PD sink

| Item | Value / part | Notes |
|---|---|---|
| USB-C | `J1` HRO TYPE-C-31-M-12 | 16-pin SMD receptacle |
| PD sink | `U1` CH224Q | PD 3.2, BC1.2/QC on D+/D- (not wired) |
| Request | 9 V | `R5` = 6.8 k from CFG1 to GND |
| Fallback | 5 V | when the charger has no 9 V PDO |
| TVS | `D1` SMF12A | 12 V standoff, protects VBUS |
| D+/D- | open | PD uses CC1/CC2; charger input limit is set by `R10` |

### 5.2 Charger and power path

| Item | Value / part | Notes |
|---|---|---|
| Charger | `U3` BQ25606 | standalone, no I2C; NVDC power path |
| Charge voltage | 4.208 V | VSET floating |
| Charge current | 1.44 A | `R11` = 470 R; `ICHG = KICHG / R11` |
| Input current limit | 1.92 A | `R10` = 249 R; fits an 18 W / 2 A 9 V source |
| Inductor | `L2` 2.2 uH | FXL0630-2R2-M |
| PMID / VBUS / BAT caps | `C16` 10 uF, `C5`/`C14` 1 uF, `C22` 10 uF | |
| REGN / BTST | `C20` 4.7 uF, `C19` 47 nF | |
| NTC | `TH1` 10 k B3435, 1206 on the bottom side under the cell | `R14` 5.23 k / `R15` 30.9 k set the 0–60 °C window |
| Status | `LED1` red + `R16` 1 k to VSYS | on while charging |

The charger starts automatically when a valid USB-C source is applied. With no pack fitted
the board still runs from USB; the light stays off because external power is present: `PG`
holds `/EN` low and the boost is disabled.

### 5.3 Battery protection

| Item | Value / part | Notes |
|---|---|---|
| Cell | one 18650, 1S1P | bare cell is acceptable because protection is on-board |
| Fuse | `F1` 10 A Nano2 | backup if the protector fails short |
| Reverse block | `Q3` DMN1004UFV | in the negative lead; reversed pack turns it off |
| Protector | `U4` HY2113-MB1A | over-charge 4.28 V, over-discharge 2.80 V, over-current, short |
| Pass FETs | `Q4`, `Q5` DMN1004UFV | common-drain, low-side |
| VDD / CS | `R17` 100 R, `C23` 100 nF, `R19` 2 k | |
| Q3 gate | `R18` 10 k to BAT, `R20` 1 M gate-source | |

Trip current is roughly 18 A hot to 46 A cold, far above the ~4.6 A normal load. An
overload in the 10-18 A band is cleared by `F1`; the protector covers short circuits. The
protector is the primary safety device; the fuse is the backup.

### 5.4 Selectable boost (5 V default, 9 V / 12 V via jumpers)

| Item | Value / part | Notes |
|---|---|---|
| Boost | `U2` TPS61088-Q1 | synchronous; 5 V / 2.5 A default, 9 V / 12 V selectable within the derated envelope in section 5.5 |
| Switching frequency | 594 kHz | `R7` = 267 k to SW |
| Current limit | 7.9 A typical (6.9 A min) | `R4` = 69.8 k, MODE floating; `ILIM = 550000 / R4` |
| Inductor | `L1` 1.0 uH | FXL0630-1R0-M, 13.5 A `I_sat` (30 % drop) |
| Feedback | 5.00 / 8.98 / 11.97 V nominal | `R8` 220 k top; `R9` 69.8 k bottom; `JP1` adds `R12` 66.5 k, `JP2` adds `R13` 88.7 k (section 5.5) |
| Compensation | `R6` 28.7 k, `C10` 680 pF, `C13` 33 pF | |
| Soft start | 2.4 ms | `C7` 10 nF |
| Input switch | `Q2` AOD4185 | P-FET, `S` = `VSYS`, `D` = `BOOST_VIN` |
| Gate drive | `Q1` 2N7002, `R3` 100 R | pulls the `Q2` gate low when `/EN` is high |
| Gate bias / slew | `R2` 100 k, `C1` 10 nF | `VSYS`-to-gate, sets turn-off and slew |
| Input caps | `C3`, `C4`, `C6` 10 uF, `C8` 100 nF | on `BOOST_VIN`, behind `Q2` |
| VSYS bulk | `C21` 10 uF | stays on `VSYS`, at the switch source |
| Output caps | `C17`, `C18` 47 uF 25 V X5R 1210, `C15` 1 uF | Taiyo Yuden `TMK325ABJ476MM-T` (LCSC `C555369`); `C15` 25 V |
| Enable | `/EN` | high = on |
| MODE | floating | PFM at light load |
| NC pins | 11/12 to GND | thermal |

### 5.5 Output and voltage selection

| Item | Value / part | Notes |
|---|---|---|
| Output | `VOUT` from the boost | default 5 V; 9 V or 12 V via `JP1`/`JP2`; `U2` pins 14–16, `C17`/`C18` 47 µF 25 V X5R, `C15` 1 µF |
| Feedback | `R8` 220 k from `VOUT` to `FB` | `R9` 69.8 k from `FB` to GND; `JP1`/`JP2` switch `R12`/`R13` to GND (below) |
| Output socket | `J4` USB-A (GCT USB1046 horizontal) | VBUS pin to `VOUT`, shell to `GND`; **USB-safe only in the default 5 V setting** |
| Output pads | `J2` (`VOUT`), `J3` (`GND`) | 1 mm² solder pads; use these for 9 V / 12 V loads |
| Switching | `U2` `EN` | no series output FET |

#### Output-voltage selection (`JP1`, `JP2`)

`VOUT = 1.204 V × (1 + R8 / Rbottom)`, with `R8` = 220 k (top) and `Rbottom`
formed by `R9` = 69.8 k plus the jumper-selected resistors `R12` = 66.5 k and
`R13` = 88.7 k:

| Setting | `JP1` | `JP2` | `Rbottom` | Nominal `VOUT` | Notes |
|---|---|---|---|---|---|
| **5 V (default)** | open | open | 69.8 kΩ | 4.999 V | No solder bridges; safe for `J4` USB-A |
| 9 V | short | open | 69.8 kΩ ∥ 66.5 kΩ = 34.06 kΩ | 8.982 V | `J4` must not be used |
| 12 V | short | short | 69.8 kΩ ∥ 66.5 kΩ ∥ 88.7 kΩ = 24.61 kΩ | 11.968 V | `J4` must not be used |

- The ladder topology is `VOUT -> R8 220k -> FB -> R9 69.8k -> GND`, with
  `FB -> JP1 -> FB_SEL -> R12 66.5k -> GND` and `FB_SEL -> JP2 -> FB_12 -> R13 88.7k -> GND`.
- `JP2` alone (with `JP1` open) has no effect: the 5 V setting remains. Bridging both
  jumpers selects the maximum 12 V setting; there is no jumper state above 12 V.
- The jumpers are `Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm` footprints (bare PCB
  pads, excluded from BOM and position files, `allow_soldermask_bridges`). `R12`/`R13` are
  1 % 0402 parts: `R12` 66.5 k (UNI-ROYAL `0402WGF6652TCE`, LCSC `C29381`), `R13` 88.7 k
  (UNI-ROYAL `0402WGF8872TCE`, LCSC `C25922`).
- With 1 % resistors and the TPS61088-Q1 maximum `VREF` (1.222 V), the worst-case 12 V
  setting is about 12.37 V, below the 12.7 V minimum OVP threshold and inside the TPS61088-Q1
  recommended output range (4.5–12.6 V). This still needs bench verification.
- `C17`/`C18` were upgraded from 47 µF 16 V to 47 µF 25 V X5R 1210
  (`Taiyo Yuden TMK325ABJ476MM-T`, LCSC `C555369`) because the 16 V parts are too close
  to 12 V after derating. X5R effective capacitance falls with DC bias; verify output ripple,
  loop stability and capacitor temperature at 9 V and 12 V on the bench.
- `TPS61088-Q1` has no SPICE model. `hardware/elm/sim/setpoints.py` checks only the DC
  feedback divider; 9 V / 12 V regulation, loop stability, OVP, transient response and
  thermal performance must be validated on the bench.

**`J4` warning:** `J4` is a USB-A socket wired directly to `VOUT`. USB-A devices expect
5 V, so use `J4` **only in the default 5 V setting** (`JP1` and `JP2` open). At 9 V or
12 V, use only the `J2`/`J3` solder pads with a load rated for that voltage. The warning
is also placed on the schematic and top silkscreen using those current designators
(`J4 USB-A`, `J2`/`J3`).

The legacy upstream `Q5` CSD25404Q3 load switch, its `Q6` 2N7002 driver and the
`R22`/`R23`/`C32` gate network are removed (these are upstream designators; the current
`Q5` is a DMN1004UFV protection FET). The boost output therefore feeds `J4`, `J2` and `J3`
directly, and there is no series FET in the output path. The rail is turned off by the
boost's `EN` pin, and `Q2` additionally removes the boost input (section 8.2). This is the
intended behaviour: when USB-C is present, `PG` pulls `/EN` low, `Q1` releases the `Q2`
gate, the boost stops switching and its input is disconnected; the output capacitors then
discharge into the luminaire. Removing the series FET also removes its `RDS(on)` loss and
the need for a separate output gate-drive network.

**Current/power derating.** At the default 5 V / 2.5 A output (12.5 W), the battery side
draws about 4.6 A from a 3.0 V cell and about 3.8 A from a 3.7 V cell, assuming ~90 %
efficiency. Check the 18650, fuse, protection FETs, inductor and copper for that current;
2.5 A is a bench/peak rating, not a continuous rating for every cell and enclosure.
For 9 V and 12 V, keep within the same roughly 12 W output/battery-current envelope:

| Setting | Suggested maximum output | Output power | Notes |
|---|---|---|---|
| 5 V | 2.5 A | 12.5 W | default; `J4` or `J2`/`J3` |
| 9 V | ≤1.3 A | ~12 W | `J2`/`J3` only; keeps battery-side current ≤~4.6 A at 3.0 V |
| 12 V | ≤1.0 A | ~12 W | `J2`/`J3` only; higher duty cycle/ripple, verify IC/inductor temperature |

These are starting derating limits, not validated continuous ratings. At 3.0 V input,
12 V / 1 A gives about 4.5 A average input current and ~6.4 A peak switch current
(ripple ~3.8 A p-p), close to the TPS61088-Q1 minimum current limit (~6.9 A); reduce the
load further for weak/sagging cells, high ambient temperature or if OVP/current limit is
approached.

### 5.6 Enable input (automatic PG interlock)

| Item | Value / part | Notes |
|---|---|---|
| Driver | `U3` `PG`, pin 7 | open-drain, **low = input source good** |
| Pull-up | `R1` 100 k to `VSYS` | keeps `/EN` high when `PG` is high-impedance |
| Filter | `C2` 100 nF to GND | filters `PG` and slows the edge |
| Load | `U2` `EN` | high = boost on |
| Load | `Q1` gate of the input switch | high = `Q2` on; both loads share `/EN` |
| Removed | legacy upstream `J9`, `R27`, `Q5`, `Q6` | no manual enable, no output switch |

`/EN` is no longer driven by a pad. `PG` pulls it low while USB-C power is good; when the
source is removed, `PG` releases and `R1` pulls `/EN` up to `VSYS`, starting the boost and
turning `Q2` on. With `/EN` low, `Q1` is off, so `R2` holds the `Q2` gate at `VSYS` and the
P-FET blocks reverse current from the boost input.

## 6. Interfaces and connectors

| Connector | Signal | Use |
|---|---|---|
| `J1` | USB-C | 5 V / 9 V input |
| `J4` | `VOUT` / `GND` | USB-A socket, **5 V setting only**; use `J2`/`J3` for 9 V / 12 V |
| `J2` | `VOUT` | 1 mm² output pad to the luminaire; wire soldered; 9 V / 12 V safe |
| `J3` | `GND` | 1 mm² output return pad; wire soldered |
| `TH1` | `TS` | on-board 10 k NTC (1206, bottom side under the cell) |

The **USB-A socket** `J4` is at the left edge: pad 1 is `VOUT`, the shell is `GND`, and
`D-`/`D+` are unconnected. `VOUT` is wired directly to the boost output, so `J4` is
**USB-safe only in the default 5 V setting** (`JP1` and `JP2` open); at 9 V or 12 V use
only `J2`/`J3`. In parallel there are two **1 mm² solder pads** near the left side at the
top and bottom edges: `J2` is `VOUT` and `J3` is `GND`. Solder the luminaire wires directly
to the pads. Use wires of at least 0.5 mm² for 2.5 A, keep the pair short, and add a
strain-relief point.
The legacy upstream `J7` 5.08 mm terminal and the single 5 V test pad are gone, and so
are the old upstream `BAT+`/`BAT-`/`TS`/`CHG` test pads (upstream `J3`, `J4`, `J11`; those
names are now reused by the current `J3`/`J4` output pad and USB-A socket); the NTC is
now on the board.

The battery connects through the `BT1` 18650 holder, so no separate battery connector is
needed; there are no `BAT+`/`BAT-` test pads any more.

## 7. Board and mechanical

- The current `Edge.Cuts` rectangle is 79.2 x 22.4 mm, 1.6 mm thick.
- Батарейный отсек с контактными площадками под пайку на плату для одной аккумуляторной литий-ионной батареи типа 18650.
  Размер 78 х 20 х 21 мм.
- 4 layers, JLCPCB `JLC04161H-7628` stackup.
- All components on the top side; the 18650 holder and the NTC (`TH1`) on the bottom side.
- Routing is **done** and generated by `hardware/elm/tools/route_plan.py`: `In1.Cu` is a
  solid GND plane, `In2.Cu` a solid VSYS plane, `F.Cu` carries the parts, local power
  tracks, switch nodes and signals plus a GND pour, and `B.Cu` carries a GND pour, the
  long power lanes (`BAT`, `/BAT+`, `/BAT-`) and slow signals (`/FB`, `/EN`, TS, CC).
  Switch nodes (`U2`/`L1`, `U3`/`L2`) stay on short/wide `F.Cu` copper; `/FB`, `/FB_SEL`,
  `/FB_12`, `/EN`, TS and CC traces are kept away from them; the `Q2` gate loop is short;
  `BAT`, `/BAT+`, `/BAT-`, VSYS and VOUT use wide tracks and multiple vias; ground
  stitching vias tie the `F.Cu`/`B.Cu` pours to `In1.Cu`. DRC has 0 unconnected items
  and no clearance/short/via errors; only the `BT1` library-mismatch warning remains, and
  schematic parity is clean.
- The placement is **done**: 67 component footprints (68 board footprints including the
  `REF**` YAK logo). The original 61-footprint placement was weighted-HPWL optimised with
  the connectors fixed; the selector parts and input solder pads were added afterward in
  free top-side space. The boost (`U2`, `L1`, the `BOOST_VIN` caps, `Q2`/`Q1` and the
  gate network) is in the left half next to the `VOUT` output (`J4`, `J2`); the USB-C
  input, TVS, PD sink and charger (`U3`, `L2`, VBUS/PMID caps) are in the middle-right
  next to `J1`; the low-side protection FETs `Q3`–`Q5` and `U4` run along the bottom edge
  next to `BAT-`; the fuse `F1` sits next to `BAT+`; `R17`/`R19`/`C23` sit between `U4`
  and the FETs, and the `Q3` gate divider `R18`/`R20` sits in a row below `Q3` at
  `y = 55.0 mm` with the two `Net-(Q3-G)` pads facing each other across a 0.85 mm gap.
  `L1` and `L2` share the same `y = 40.65 mm` axis; `Q4` and `Q5` share `y = 54.1 mm`
  with `Q4` rotated 180° so its source pads face `Q3` and its drain tab faces `Q5`,
  keeping both shared power nodes short; `Q3` sits above and to the right at
  `(117.0, 52.175)`. No courtyards overlap; the tightest gaps are about 0.02–0.03 mm
  (`Q1`/`Q2`, `C16`/`L2`, `R7`/`U2`), and all parts are inside the outline (except the
  `J1` mouth).
- All 67 reference designators are visible: 66 on `F.Silkscreen` (including `TH1`,
  `J5`/`J6`) and `BT1` on `B.Silkscreen`, at 0.8 mm text height and 0.10 mm stroke. This
  is below JLCPCB's standard 1.0 mm / 0.15 mm silkscreen minimum, so order the board with
  the high-precision silkscreen option (minimum 0.8 mm height / 0.10 mm stroke); the
  project DRC minimum text thickness is set to 0.10 mm to match. The silkscreen placement
  pass is complete: every label is clear of other component bodies, courtyards, pads and
  neighbouring labels (0 `board_lint.py` problems), the `ELM 2027`/`DIANA` text is kept,
  the `VOUT SEL` legend sits in the bottom-right free zone, and the `REF**` YAK logo is
  restored on `F.Silkscreen` with hidden reference/value fields and excluded from
  BOM/position outputs.
- `J1` is at the right edge with the mouth overhanging it, so the USB-C cable exits to the
  right. The `BT1` `BAT-` through-hole pad at `(127.845, 46.6)` under the `J1` shell is
  **intentional**; keep the top-side solder fillet low so the shell still clears the joint.
  Courtyard checks are set to ignore in the project settings (otherwise the holder's
  board-sized courtyard flags through-hole pads as inside or overlapping it).
- `J4` is a horizontal USB-A socket (GCT USB1046) at the left edge: `(59.025, 46.6)`,
  rotated 270°, body `0.47 mm` inside the outline. The `BT1` `BAT+` through-hole joint at
  `(54.945, 46.6)` under the socket body is **intentional** (the shell pins sit further
  right, at `x = 62.575`, `y = 40.2 / 53.0`); just keep that fillet low.
- The AOD4185 (`Q2`) is a **DPAK/TO-252** part at `(88.7, 52.4)`, rotated 180°; its
  gate/source leads are on the right (toward the charger/battery side) and the drain tab
  (`D`/`BOOST_VIN`) is on the left; route `BOOST_VIN` to the boost input capacitors
  `C3`/`C4`/`C6`/`C8` and `L1`. `Q1` sits to its right at `(96.8, 51.0)`, with
  `R3`/`R2`/`C1` in a row below it at `y = 54.5`; keep that gate loop short when routing.
  The DPAK fits the 22.4 mm width, does not collide with the holder, and has room for
  copper.
- The `/EN` run from `U3` pin 7 to `U2` `EN` is about 13 mm, with a short branch to `Q1`.
  It is filtered and slow, but route it away from the `L1`/`L2` switch nodes.
- Output selector: `JP1` and `JP2` are open 2-pad solder jumpers on the top side at
  `(116.5, 38.0)` and `(120.2, 38.0)` (top-right, above `L2`/`J1`); `R12`/`R13` are 0402
  resistors directly below them at `(116.5, 40.2)` and `(119.1, 40.2)`, so the high-impedance
  `FB`/`FB_SEL`/`FB_12` runs stay short. The top-left silkscreen carries the warning
  `J4 USB-A: 5V ONLY` / `9V/12V: USE J2/J3` (the USB-A socket is `J4`; the output pads
  are `J2` (`VOUT`) and `J3` (`GND`)). The bottom-right `VOUT SEL` legend lists
  the jumper settings (`JP1`/`JP2` names are unchanged). Jumper footprints are bare PCB
  features (`exclude_from_bom`, `exclude_from_pos_files`, `allow_soldermask_bridges`). Keep
  `FB`/`FB_SEL`/`FB_12` traces short and away from the switch nodes when routing; the
  feedback node is high impedance.
- The output goes to `J4` (5 V setting only) and to the `J2`/`J3` pads near the left side;
  add strain relief. The battery needs no separate connector: the `BT1` holder is the
  battery connection.

## 8. Design changes

### 8.1 Automatic external-power / load interlock (implemented)

The charger already has the right signal: `U3` pin 7 is `PG`, an open-drain output that is
**low when the input source is good** and high-impedance when it is not. It forces `/EN`
low while USB-C is present.

Implemented in the schematic:

```text
                    VSYS
                     │
        R1 100k      │
                     ├──── /EN ──── U2 EN
                     │       │
   U3 PG (pin 7) ────┘       └── C2 100nF ── GND
   open-drain,
   low = USB good
```

- `J9` and `R27` (legacy upstream names) are removed; there is no manual enable input.
- `R1` is the 100 k pull-up to `VSYS`: its bottom connection now goes to `VSYS` instead of
  GND. This keeps `/EN` high when `PG` is high-impedance. There is no pull-down left to
  divide the node.
- `PG` is connected to `/EN`. `PG` only pulls low; it does not drive high.
- `C2` 100 nF remains as the filter.
- `U2` EN and the `Q1` gate driver of the AOD4185 switch (`Q2`) share the same `/EN` net,
  so one signal disables the boost and cuts its input at the same time.
- The legacy upstream `Q5`, `Q6`, `R22`, `R23` and `C32` are removed (the current `Q5` is
  a DMN1004UFV protection FET); the boost output feeds `J2` (`VOUT`) directly.

Resulting logic:

| USB-C | `PG` | `/EN` | Boost | `VOUT` | Light |
|---|---|---|---|---|---|
| present | low | low | off | off | off |
| absent | high-Z | high via 100 k | on | on | on |

Bench-check the 5 V -> 9 V PD transition: `PG` may briefly release while the CH224Q
renegotiates. `C2` plus the 100 k pull-up gives a short delay, but verify there is no
visible load flash. If there is, add a small RC/retriggerable delay or use a supply
voltage monitor with hysteresis.

### 8.2 AOD4185 boost-input disconnect (implemented)

The boost `EN` pin already turns the `VOUT` rail off. The AOD4185 is an **input-side** switch:
it removes `VSYS` from the TPS61088 so the converter is completely unpowered while
charging. This is stronger than `EN` alone and removes input leakage.

Placement and gate drive (as built):

```text
VSYS ── S ── Q2 AOD4185 ── D ── BOOST_VIN ── U2 VIN
             │ G
             ├── R2 100k ── S (VSYS)
             ├── C1 10nF ── S (slew)
             └── R3 100R ── Q1 drain

Q1 2N7002: G = /EN, S = GND
```

- `Q2` AOD4185 P-FET, `S` at `VSYS`, `D` at the boost input (net `BOOST_VIN`). The body
  diode (anode at drain, cathode at source) then blocks `VSYS -> VIN` when `Q2` is off.
  **Do not swap source and drain**, or the body diode will conduct and the switch will do
  nothing.
- Place `Q2` before the boost input capacitors (`C3`/`C4`/`C6`/`C8`) so those capacitors
  discharge when `Q2` is off. `C21` 10 uF stays on `VSYS` as bulk at the switch source.
- `R2` 100 k keeps the `Q2` gate at `VSYS` (off) if the control node floats.
- `Q1` pulls the gate low when `/EN` is high. `R3` and `C1` set the gate slew; start
  with 100 Ω / 10 nF and increase `R3` if the inrush into `C3`/`C4`/`C6`/`C8` is too high.
  `R2` sets the turn-off (100 k × `C1`).
- Keep the gate loop short and place `R2`/`C1` close to `Q2` when routing.
- AOD4185 is a **-40 V, -40 A DPAK** P-FET with `RDS(on)` around 12-15 mΩ at
  `VGS = -10 V` (check the exact datasheet). At a 1S gate drive of -3.0 to -4.2 V it is
  not fully enhanced; check the -4.5 V curve and calculate `I²R`. At 4.6 A input and
  30 mΩ that is about 0.63 W in a DPAK, which is acceptable only with copper and thermal
  relief.
- The DPAK tab is the drain (`BOOST_VIN`), not the source. Plan the copper accordingly.
- The AOD4185 is **not** part of the battery safety path. Keep `Q3`–`Q5`, the fuse `F1`
  and `U4` (HY2113) directly on the cell.

In the PCB, `Q2` uses `Package_TO_SOT_SMD:TO-252-3_TabPin2` (pad 1 = gate, pad 2 = tab =
drain, pad 3 = source). At `(88.7, 52.4)` rotated 180°, its gate/source leads are on the
right and the drain tab points left; route `BOOST_VIN` to the boost input capacitors
`C3`/`C4`/`C6`/`C8` and `L1`. `Q1` sits to its right at `(96.8, 51.0)`, with
`R3`/`R2`/`C1` below it; keep that gate loop short when routing.

The AOD4185 is still optional if the only goal is "light off while charging": `PG -> EN`
already does that. It is useful when you want the boost truly unpowered and want to
eliminate its input leakage. The `VOUT` output is taken directly from the boost, so there is
no output FET to reuse for the input disconnect.

### 8.3 Cleanup before the next revision

- Add `/EN` and `VBAT_SENSE` test pads (470 k top / 1 M bottom from `BAT` is enough).
- Add mounting holes and check the DPAK keep-out.
- The silkscreen reference placement and legend cleanup is done (`board_lint.py`: 0
  problems, 2 informational notes on `U2`/`U3` exposed-pad paste coverage). The
  production package has been regenerated from the routed board; before ordering,
  resolve the `U2` out-of-stock error and review the `D1`/`Q2` estimated-placement
  warnings in `production/elm-report.txt`.
- BOM: `Q1` (`C8545`), `Q2` (`C400894`) and `R13` (`C25922`) LCSC codes are populated.
  `BT1`, `TH1`, `J1`, `J2`, `J3`, `J4`, `J5`, `J6`, `JP1`, `JP2` and the `REF**` YAK
  logo are excluded from the assembly BOM/CPL. The legacy upstream `Q5`/`Q6` output
  switch, `R22`, `R23` and `C32` are removed (the current `Q5` is a DMN1004UFV protection
  FET). `R12`/`R13` (66.5 k / 88.7 k 1 %) and the 25 V `C17`/`C18` are included.
- Verify the 1.44 A charge current against the chosen cell's datasheet. `R11` sets it;
  scale `R11` if the cell is rated below ~1 A charge.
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
7. **9 V setting (bench only):** with no USB-A load, bridge `JP1` only; use `J2`/`J3` with a
   load rated for 9 V. Verify `VOUT` ≈ 8.98 V, start-up, load regulation at ≤1.3 A, ripple,
   switch-node waveform, loop stability and `U2`/`L1`/`C17`/`C18` temperature. Do not use
   `J4`.
8. **12 V setting (bench only):** with no load, bridge `JP1` and `JP2`; use `J2`/`J3` with a
   load rated for 12 V. Verify `VOUT` ≈ 11.97 V with margin below the OVP threshold, start-up,
   load regulation at ≤1.0 A (reduce further if needed), ripple, switch-node waveform, loop
   stability and thermal behaviour. Do not use `J4`.
9. **`JP2`-alone check:** with only `JP2` bridged, verify `VOUT` remains at the 5 V setting;
   this confirms the ladder only enables 12 V when both jumpers are closed. Open both
   jumpers before reconnecting `J4`.
10. **Output pads/output socket:** verify `VOUT`/`GND` polarity, solder joints, and
    temperature at full load; check that the wires and strain relief cannot pull on the pads.
    Confirm the `J4 USB-A: 5V ONLY` warning and the board legend are legible.
11. **AOD4185 (`Q2`/`Q1`):** gate waveform, turn-on inrush into `C3`/`C4`/`C6`/`C8`, `VDS` and
    temperature at full load, and behaviour at a 3.0 V cell. Confirm the switch blocks
    `VSYS -> BOOST_VIN` with `/EN` low (no light, no boost input current).
12. **Protection:** over-discharge, over-charge, over-current and short-circuit tests on a
    current-limited supply first; verify the HY2113, then the fuse as backup.
13. **Reverse polarity:** use a dummy cell / supply, never a real cell first.
14. **Thermal:** full load in the intended enclosure; check charger, boost (including the
    9 V / 12 V settings), `Q2` and the output pads.
15. **Simulation caveat:** `TPS61088-Q1` has no SPICE model; `setpoints.py` only verifies
    the DC feedback ladder. All 9 V / 12 V regulation, loop-stability, OVP and thermal
    behaviour must be confirmed on the bench.

> **Warning:** `J4` USB-A is connected directly to `VOUT`. Use `J4` only with `JP1` and `JP2`
> open (5 V setting). At 9 V or 12 V use only the `J2`/`J3` solder pads and a load rated for
> that voltage.

## 10. Repository layout

```text
hardware/elm/                 KiCad 10 project, schematic, PCB, footprints, 3D models
hardware/elm/tools/           explicit route plan (`route_plan.py`, applied with the workflow router)
hardware/elm/sim/             SPICE testbenches (ngspice shared library from KiCad)
hardware/elm/production/      order files from the routed board: elm-bom.csv, elm-cpl.csv,
                              elm-gerbers.zip, elm-report.txt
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
2. **Charge current:** is 1.44 A acceptable for the selected 18650? If not, change `R11`.
3. **AOD4185:** the DPAK is now placed (`Q2`). Is its loss at 1S gate drive acceptable in
   the enclosure, or should a smaller logic-level P-FET be used for the input disconnect?
4. **Automatic control:** is BQ25606 `PG` reliable enough during PD renegotiation, or is a
   separate VBUS comparator with hysteresis needed?
5. **Mechanical:** confirm the USB-A output (`J4`, 5 V setting only) and the output pads /
   wire gauge and strain relief, plus mounting holes, enclosure and battery holder clearance.
   Verify the `JP1`/`JP2` jumper pads and `VOUT SEL` legend are accessible after assembly.
6. **Fail-safe:** should a control failure leave the light on (emergency priority) or off
   (battery priority)? The boost is off only while `PG` pulls `/EN` low; with USB absent,
   `R1` pulls `/EN` high and turns the light on. An open `R1` leaves `/EN` undefined.
   Define the desired fault state.
7. **Production:** the package in `production/` was regenerated from the routed board,
   but `U2` is out of stock and the `D1`/`Q2` placement estimates need review
   (`production/elm-report.txt`) before the first order.
