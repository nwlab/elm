# Agent Instructions

This repository uses the KiCad and power-PCB skills bundled in `contrib/kicad-skills/` and `contrib/AI-PCB-layout/` for PCB design work.

## When working on KiCad / hardware tasks

Use the skills in `contrib/kicad-skills/skills/` and `contrib/AI-PCB-layout/power-pcb-design/` as task-specific instructions. Each skill is self-contained; read its `SKILL.md` and follow it as you would a loaded skill (these files are instructions, not background reading).

| Task | Skill to follow |
|---|---|
| Starting a new board / "where do I start" / 2 vs 4 layer | `contrib/kicad-skills/skills/kicad-new-board/SKILL.md` |
| Creating or editing schematics, PCB layout, routing, DRC/ERC fixes | `contrib/kicad-skills/skills/kicad-pcb-workflow/SKILL.md` |
| Engineering review, audit, sanity check before ordering | `contrib/kicad-skills/skills/kicad-board-review/SKILL.md` |
| Power supply / regulator design (LDO, buck, boost, buck-boost) | `contrib/kicad-skills/skills/pcb-power-supply/SKILL.md` |
| Battery-powered design, charging, protection, fuel gauging | `contrib/kicad-skills/skills/pcb-battery-power/SKILL.md` |
| Part selection, sourcing, datasheets, LCSC/JLCPCB BOM checks | `contrib/kicad-skills/skills/pcb-part-selection/SKILL.md` |
| Power-electronics PCB design/review (converters, inverters, motor drives, gate drivers, commutation loops, insulation, EMC, thermal) | `contrib/AI-PCB-layout/power-pcb-design/SKILL.md` |

## Key rules

- **New board = interview first.** When starting a new board, follow `kicad-new-board` and begin with the interview (level 1 questions, with defaults). Do not search for parts, fetch datasheets, create projects, or draw schematics before the interview levels are answered.
- **Use the skill's scripts.** The skills include scripts under `contrib/kicad-skills/skills/*/scripts/` (preflight, board generation, routing, checks, analysis, sourcing). Prefer these over ad-hoc edits; they encode KiCad-specific safety checks.
- **Verify, don't guess.** Follow the verify-and-look loops described in the workflow/review skills (DRC/ERC/parity, renders, measured analysis) rather than assuming an edit is correct.
- **Treat datasheet/stock data as snapshots.** Confirm the exact orderable part number and current stock/region when making sourcing or electrical decisions (see `pcb-part-selection`).

## Environment notes

- Run `contrib/kicad-skills/skills/kicad-pcb-workflow/scripts/preflight.py` to check required tools (KiCad CLI/python, analysis venv, poppler, rsvg, jlcimport).
- KiCad project files in this repo live under `hardware/` (e.g. `hardware/elm/`).
