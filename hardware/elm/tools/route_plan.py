"""Explicit route plan for hardware/elm/elm.kicad_pcb (apply with the KiCad workflow router).

Layer plan (JLC04161H-7628, 4 layers):
  In1.Cu  solid GND plane
  In2.Cu  solid VSYS plane
  F.Cu    parts, local power tracks, switch nodes and signals; GND pour
  B.Cu    GND pour, long power lanes (BAT, BAT+, BAT-), slow signals (FB, /EN, TS, CC)

Reproduce from the unrouted placement snapshot (or check against it):
  python3 .opencode/skills/kicad-pcb-workflow/scripts/router.py check PACK.json hardware/elm/tools/route_plan.py
  python3 .opencode/skills/kicad-pcb-workflow/scripts/router.py apply BOARD.kicad_pcb PACK.json hardware/elm/tools/route_plan.py -o OUT.kicad_pcb
Then refill zones and run DRC twice (`kicad-cli pcb drc --refill-zones --save-board`).
"""
X0, Y0, X1, Y1 = 51.8, 35.4, 131.0, 57.8
M = 0.3

def build(r):
    # ---- inner ground plane, VSYS plane, outer ground pours
    r.rect('GND', 'In1.Cu', X0+M, Y0+M, X1-M, Y1-M, prio=0, name='GND_IN1')
    r.rect('VSYS', 'In2.Cu', X0+M, Y0+M, X1-M, Y1-M, prio=0, name='VSYS_PLANE')
    r.rect('GND', 'F.Cu', X0+M, Y0+M, X1-M, Y1-M, prio=0, name='GND_TOP')
    r.rect('GND', 'B.Cu', X0+M, Y0+M, X1-M, Y1-M, prio=0, name='GND_BOTTOM')

    # ================= VOUT =================
    r.track('F.Cu', 0.3, ('U2','14'), (83.56, 42.55), (83.56, 43.55), ('U2','16'))
    r.track('F.Cu', 0.3, (83.56, 43.05), ('U2','15'), net='VOUT')
    r.track('F.Cu', 0.3, (83.56, 42.55), (83.56, 40.50), (82.30, 40.40), net='VOUT')
    r.track('F.Cu', 0.3, ('R8','1'), (83.56, 41.48), net='VOUT')
    r.via((82.30, 40.40), 'VOUT')
    r.track('F.Cu', 0.8, (82.30, 40.40), (80.50, 40.475), ('C18','1'), net='VOUT')
    r.track('F.Cu', 1.2, ('C18','1'), ('C17','1'))
    r.track('F.Cu', 0.6, ('C17','1'), ('C15','1'))
    r.track('F.Cu', 1.2, ('J2','1'), (73.0, 40.475), ('C17','1'))
    r.track('F.Cu', 1.0, ('J4','1'), (67.8, 43.10), (69.3, 41.60), (74.8, 41.60), (76.0, 40.80))
    r.track('B.Cu', 1.2, (82.30, 40.40), (77.50, 41.80), (73.50, 39.20), ('J2','1'), net='VOUT')

    # ================= BOOST_VIN =================
    r.track('F.Cu', 1.2, ('Q2','2',1), (90.60, 52.40), (90.60, 46.80), (93.80, 46.80), ('C3','1'))
    r.track('F.Cu', 0.9, ('C3','1'), ('C4','1'))
    r.track('F.Cu', 0.9, ('C4','1'), ('C6','1'))
    r.track('F.Cu', 0.9, ('C6','1'), ('C8','1'))
    r.track('F.Cu', 1.0, ('Q2','2',1), ('Q2','2'))
    r.via((96.00, 43.20), '/BOOST_VIN')
    r.track('F.Cu', 1.2, (96.00, 43.20), (96.00, 42.00), ('L1','1'), net='/BOOST_VIN')
    r.track('F.Cu', 1.0, (96.00, 43.20), ('C4','1'), net='/BOOST_VIN')
    r.via((88.40, 41.00), '/BOOST_VIN')
    r.track('F.Cu', 0.3, (88.40, 41.00), ('U2','9'), net='/BOOST_VIN')
    r.track('B.Cu', 1.2, (88.40, 41.00), (88.40, 43.80), (95.80, 43.80), (96.00, 43.20), net='/BOOST_VIN')

    # ================= VSYS =================
    # Q2 source pin3 -> vias to the In2 VSYS plane
    r.via((91.70, 50.10), 'VSYS')
    r.via((93.20, 51.26), 'VSYS')
    r.via((94.20, 51.26), 'VSYS')
    r.track('F.Cu', 0.5, ('Q2','3'), (91.70, 50.10), net='VSYS')
    r.track('F.Cu', 0.4, ('Q2','3'), (93.20, 51.26), net='VSYS')
    r.track('F.Cu', 0.4, ('Q2','3'), (94.20, 51.26), net='VSYS')
    # R2/C1 pads -> via
    r.via((96.60, 53.20), 'VSYS')
    r.track('F.Cu', 0.4, (96.60, 53.20), ('R2','1'), net='VSYS')
    r.track('F.Cu', 0.4, ('R2','1'), ('C1','1'))
    # R16 pad2 -> via
    r.via((99.00, 51.50), 'VSYS')
    r.track('F.Cu', 0.5, (99.00, 51.50), ('R16','2'), net='VSYS')
    # C21 pad1 -> two vias
    r.via((104.40, 55.20), 'VSYS')
    r.via((101.60, 55.20), 'VSYS')
    r.track('F.Cu', 0.8, (104.40, 55.20), ('C21','1'), net='VSYS')
    r.track('F.Cu', 0.8, (101.60, 55.20), ('C21','1'), net='VSYS')
    # U3 pins 15/16 -> vias
    r.via((102.00, 47.35), 'VSYS', size=0.45, drill=0.2)
    r.via((102.60, 47.35), 'VSYS', size=0.45, drill=0.2)
    r.via((102.60, 48.30), 'VSYS')
    r.track('F.Cu', 0.25, ('U3','15'), ('U3','16'))
    r.track('F.Cu', 0.25, ('U3','15'), (101.85, 47.35), (102.00, 47.35), net='VSYS')
    r.track('F.Cu', 0.25, ('U3','16'), (102.35, 47.35), (102.60, 47.35), net='VSYS')
    r.track('F.Cu', 0.4, (102.60, 47.35), (102.60, 48.30), net='VSYS')
    # R1 pad1 -> via
    r.via((99.00, 41.30), 'VSYS')
    r.track('F.Cu', 0.5, (99.00, 41.30), ('R1','1'), net='VSYS')
    # L2 pad2 -> three vias
    r.via((111.20, 43.30), 'VSYS')
    r.via((112.85, 43.30), 'VSYS')
    r.via((114.50, 43.30), 'VSYS')
    r.track('F.Cu', 1.0, (111.20, 43.30), (112.85, 43.30), (114.50, 43.30), (114.50, 41.50), (112.85, 41.50), net='VSYS')

    # ================= VBUS =================
    r.track('F.Cu', 0.8, ('D1','1'), (119.30, 46.60), (115.00, 46.60), ('C5','1'))
    r.track('F.Cu', 0.8, ('C5','1'), (112.00, 46.60), (109.00, 46.60), (108.925, 45.60), ('C14','1'))
    r.track('F.Cu', 0.6, ('C14','1'), (108.925, 37.70), (103.35, 37.70))
    r.track('F.Cu', 0.3, (103.35, 37.70), (103.35, 42.20), ('U3','1'), net='VBUS')
    r.track('F.Cu', 0.3, ('U3','1'), ('U3','24'))
    # U1.1 VBUS around left of U1 to D1.1
    r.track('F.Cu', 0.25, ('U1','1'), (118.20, 42.30))
    r.track('F.Cu', 0.4, (118.20, 42.30), (118.20, 45.55), ('D1','1'), net='VBUS')
    # J1.A4/B9 VBUS around left of D1.2 to D1.1
    r.track('F.Cu', 0.5, ('J1','A4'), (121.30, 49.05), (121.30, 49.70))
    r.track('F.Cu', 0.8, (121.30, 49.70), (119.00, 49.70), (119.00, 45.55), ('D1','1'), net='VBUS')
    # J1.B4/A9 VBUS via B.Cu lane to V_D1 and D1.1; U1.8 via on same lane
    r.track('F.Cu', 0.4, ('J1','B4'), (121.75, 44.15))
    r.via((121.75, 44.15), 'VBUS', size=0.5, drill=0.25)
    r.track('B.Cu', 0.5, (121.75, 44.15), (122.30, 44.15), (122.30, 46.30), (121.30, 46.30), net='VBUS')
    r.via((121.30, 46.30), 'VBUS', size=0.5, drill=0.25)
    r.track('F.Cu', 0.4, (121.30, 46.30), ('D1','1'), net='VBUS')
    r.via((121.70, 43.10), 'VBUS', size=0.45, drill=0.2)
    r.track('F.Cu', 0.2, ('U1','8'), (121.70, 43.10), net='VBUS')
    r.track('B.Cu', 0.3, (121.70, 43.10), (122.25, 43.10), (122.25, 44.15), net='VBUS')

    # ================= BAT / BAT+ / BAT- =================
    # /BAT+: BT1 P -> F1 pad1
    r.via((68.60, 46.60), '/BAT+')
    r.track('B.Cu', 2.0, ('BT1','P'), (68.60, 46.60), net='/BAT+')
    r.track('F.Cu', 1.5, (68.60, 46.60), ('F1','1'), net='/BAT+')
    # BAT: F1 pad2 -> B.Cu lane -> C22/U3 and R17/R18
    r.via((77.00, 46.60), 'BAT')
    r.track('F.Cu', 1.5, ('F1','2'), (77.00, 46.60), net='BAT')
    r.via((100.00, 49.50), 'BAT')
    r.track('B.Cu', 1.8, (77.00, 46.60), (78.80, 48.65), (99.40, 48.65), net='BAT')
    r.track('B.Cu', 0.8, (99.40, 48.65), (100.00, 49.50), net='BAT')
    r.track('F.Cu', 0.8, (100.00, 49.50), ('C22','1'), net='BAT')
    r.track('F.Cu', 0.25, ('U3','14'), ('U3','13'))
    r.track('F.Cu', 0.8, ('U3','13'), (100.85, 47.20), (100.10, 47.95), ('C22','1'))
    r.via((114.40, 50.40), 'BAT')
    r.track('F.Cu', 0.4, (114.40, 50.40), ('R17','1'), net='BAT')
    r.via((119.80, 55.00), 'BAT')
    r.track('B.Cu', 0.5, (100.00, 49.50), (99.80, 57.00), (119.80, 57.00), (119.80, 55.00), net='BAT')
    r.track('B.Cu', 0.5, (114.40, 57.00), (114.40, 50.40), net='BAT')
    r.track('F.Cu', 0.4, (119.80, 55.00), ('R18','1'), net='BAT')
    # /BAT-: BT1 N -> Q3 pad5 on F.Cu
    r.track('F.Cu', 1.8, ('BT1','N'), (125.90, 48.50), (125.90, 52.60), (118.30, 52.60), net='/BAT-')

    # ================= boost controller peripherals =================
    # VCC
    r.track('F.Cu', 0.3, (86.60, 45.60), (86.44, 46.95), net='Net-(U2-VCC)')
    r.track('F.Cu', 0.3, (86.44, 46.95), ('C9','1'), net='Net-(U2-VCC)')
    r.track('F.Cu', 0.3, (86.44, 46.95), ('C12','1'), net='Net-(U2-VCC)')
    # SS
    r.track('F.Cu', 0.25, (86.60, 40.95), (86.30, 40.40), ('C7','1'), net='Net-(U2-SS)')
    # FSW
    r.track('F.Cu', 0.2, ('U2','3'), (88.00, 44.55), ('R7','1'))
    # ILIM
    r.track('F.Cu', 0.2, ('U2','19'), (84.20, 45.65), (83.55, 46.15), ('R4','1'))
    # COMP
    r.track('F.Cu', 0.2, ('U2','18'), (83.56, 44.55), (83.56, 45.45), (81.70, 45.45), (81.70, 44.30), ('C13','1'), ('R6','1'))
    # BOOT
    r.track('F.Cu', 0.2, ('U2','8'), (88.17, 42.05), (88.17, 42.78), ('C11','1'))
    # SW node
    r.track('F.Cu', 0.25, ('U2','7'), ('U2','4'))
    r.track('F.Cu', 0.4, ('U2','5'), (90.50, 43.55))
    r.track('F.Cu', 0.4, (89.51, 43.55), ('R7','2'))
    r.track('F.Cu', 0.5, (90.50, 43.55), (90.50, 41.50), net='Net-(C11-Pad2)')
    r.track('F.Cu', 0.4, ('C11','2'), ('L1','2'))
    # R6 - C10
    r.track('F.Cu', 0.3, ('R6','2'), ('C10','1'))
    # FB
    r.track('F.Cu', 0.2, ('R8','2'), ('R9','1'))
    r.track('F.Cu', 0.15, (82.90, 44.10), (84.20, 44.10), (84.20, 44.05), net='/FB')
    r.track('F.Cu', 0.15, (82.90, 44.10), ('R9','1'), net='/FB')
    r.via((81.90, 43.00), '/FB')
    r.track('F.Cu', 0.2, ('R8','2'), (82.40, 43.00), (81.90, 43.00))
    r.via((115.85, 36.30), '/FB')
    r.track('B.Cu', 0.2, (81.90, 43.00), (83.20, 43.00), (83.20, 36.20), (115.85, 36.20), (115.85, 36.30), net='/FB')
    r.track('F.Cu', 0.2, (115.85, 36.30), ('JP1','1'), net='/FB')
    # FB_SEL
    r.track('F.Cu', 0.25, ('JP1','2'), (119.55, 38.00))
    r.track('F.Cu', 0.25, ('JP1','2'), (117.15, 39.30), (116.00, 39.30), ('R12','1'))
    # FB_12
    r.track('F.Cu', 0.25, ('JP2','2'), (120.85, 39.20), (118.90, 39.20), ('R13','1'))

    # ================= charger block =================
    # LED1-A
    r.track('F.Cu', 0.3, ('R16','1'), (101.02, 52.30), (103.875, 52.30), ('LED1','2'))
    # LED1-K on B.Cu
    r.via((101.35, 41.55), 'Net-(LED1-K)')
    r.track('F.Cu', 0.25, ('U3','5'), (101.35, 41.55))
    r.via((102.60, 50.57), 'Net-(LED1-K)', size=0.45, drill=0.2)
    r.track('B.Cu', 0.25, (101.35, 41.55), (104.00, 41.55), (104.00, 50.57), (102.60, 50.57), net='Net-(LED1-K)')
    r.track('F.Cu', 0.25, (102.60, 50.57), ('LED1','1'), net='Net-(LED1-K)')
    # /EN: U2.2 -> B.Cu -> EN spine, R1/C2 -> U3.7 -> Q1.1
    r.via((87.50, 45.70), '/EN')
    r.track('F.Cu', 0.25, ('U2','2'), (87.50, 45.70))
    r.via((98.60, 45.70), '/EN')
    r.track('B.Cu', 0.25, (87.50, 45.70), (87.50, 44.90), (98.60, 44.90), (98.60, 45.70), net='/EN')
    r.track('F.Cu', 0.3, ('R1','2'), ('C2','1'))
    r.track('F.Cu', 0.25, ('R1','2'), (100.20, 41.00), (100.20, 43.20), ('U3','7'))
    r.track('F.Cu', 0.25, ('U3','7'), (98.60, 43.25), (98.60, 49.60), ('Q1','1'))
    # U3 ILIM / ICHG via B.Cu
    r.via((99.25, 43.75), 'Net-(U3-ILIM)', size=0.45, drill=0.2)
    r.track('F.Cu', 0.2, ('U3','8'), (99.25, 43.75))
    r.via((99.29, 38.20), 'Net-(U3-ILIM)', size=0.45, drill=0.2)
    r.track('B.Cu', 0.2, (99.25, 43.75), (98.40, 43.75), (98.40, 38.20), (99.29, 38.20), net='Net-(U3-ILIM)')
    r.track('F.Cu', 0.2, (99.29, 38.20), ('R10','1'), net='Net-(U3-ILIM)')
    r.via((99.25, 44.55), 'Net-(U3-ICHG)', size=0.45, drill=0.2)
    r.track('F.Cu', 0.2, ('U3','10'), (99.25, 44.55))
    r.via((101.49, 38.20), 'Net-(U3-ICHG)', size=0.45, drill=0.2)
    r.track('B.Cu', 0.2, (99.25, 44.55), (99.75, 44.75), (99.75, 42.60), (100.40, 42.60), (100.40, 38.20), (101.49, 38.20), net='Net-(U3-ICHG)')
    r.track('F.Cu', 0.2, (101.49, 38.20), ('R11','1'), net='Net-(U3-ICHG)')
    # PMID: direct F.Cu from U3.23 to C16.1
    r.track('F.Cu', 0.25, ('U3','23'), (104.90, 43.75), (104.90, 41.90), ('C16','1'), net='Net-(U3-PMID)')
    # REGN via B.Cu
    r.via((105.40, 44.30), 'Net-(U3-REGN)', size=0.45, drill=0.2)
    r.track('F.Cu', 0.25, ('U3','22'), (105.40, 44.30))
    r.via((104.90, 47.20), 'Net-(U3-REGN)', size=0.6, drill=0.3)
    r.track('B.Cu', 0.3, (105.40, 44.30), (104.90, 47.20), net='Net-(U3-REGN)')
    r.track('F.Cu', 0.25, (104.90, 47.20), ('C20','1'))
    r.track('F.Cu', 0.25, ('C20','1'), ('R14','1'))
    # BTST
    r.track('F.Cu', 0.25, ('U3','21'), ('C19','1'))
    # charger SW node
    r.track('F.Cu', 0.25, ('U3','20'), ('U3','19'))
    r.track('F.Cu', 0.4, ('U3','19'), (105.20, 45.75))
    r.track('F.Cu', 0.6, (105.20, 45.75), (107.18, 45.75), net='Net-(C19-Pad2)')
    r.track('F.Cu', 0.8, (107.18, 45.75), ('C19','2'), net='Net-(C19-Pad2)')
    # charger SW node: direct F.Cu from C19.2 into L2 pad 1 (right of C19.1)
    r.track('F.Cu', 0.8, ('C19','2'), (107.60, 44.90), (107.60, 42.00), ('L2','1'), net='Net-(C19-Pad2)')

    # ================= Q1/Q2 gate loop =================
    r.track('F.Cu', 0.4, ('Q2','1'), (95.00, 55.00), ('R2','2'), ('C1','2'), ('R3','1'))
    r.track('F.Cu', 0.25, ('Q1','3'), (98.40, 52.50), ('R3','2'))

    # ================= protection block =================
    # Q4-D bridge
    r.track('F.Cu', 1.2, ('Q5','5'), ('Q4','5'))
    # U4-VSS
    r.via((111.775, 47.50), 'Net-(U4-VSS)')
    r.track('F.Cu', 0.3, ('U4','6'), (111.775, 47.50))
    r.via((115.10, 48.30), 'Net-(U4-VSS)')
    r.track('B.Cu', 0.3, (111.775, 47.50), (115.10, 48.30), net='Net-(U4-VSS)')
    r.track('F.Cu', 0.3, (115.10, 48.30), ('C23','2'), net='Net-(U4-VSS)')
    r.track('F.Cu', 0.4, (115.10, 48.30), (115.50, 48.80), (115.50, 51.20), ('Q3','1'), net='Net-(U4-VSS)')
    r.track('F.Cu', 0.4, ('Q3','1'), ('Q3','2'), ('Q3','3'))
    r.track('F.Cu', 0.4, ('Q3','3'), (114.40, 52.50), (114.40, 55.00), ('R20','2'))
    r.track('F.Cu', 0.4, (114.40, 54.425), ('Q4','2'), net='Net-(U4-VSS)')
    r.track('F.Cu', 0.4, ('Q4','1'), ('Q4','2'), ('Q4','3'))
    # U4-VDD
    r.track('F.Cu', 0.4, ('U4','5'), ('R17','2'))
    r.track('F.Cu', 0.4, ('R17','2'), ('C23','1'))
    # U4-CS
    r.track('F.Cu', 0.25, ('R19','1'), ('U4','2'))
    # Q4-G via B.Cu
    r.via((108.45, 48.40), 'Net-(Q4-G)')
    r.track('F.Cu', 0.25, ('U4','1'), (108.45, 48.40))
    r.via((113.25, 52.30), 'Net-(Q4-G)')
    r.track('B.Cu', 0.25, (108.45, 48.40), (113.25, 52.30), net='Net-(Q4-G)')
    r.track('F.Cu', 0.25, (113.25, 52.30), ('Q4','4'), net='Net-(Q4-G)')
    # Q5-G via B.Cu
    r.via((109.50, 51.20), 'Net-(Q5-G)')
    r.track('F.Cu', 0.25, ('U4','3'), (109.50, 51.20))
    r.via((106.00, 56.00), 'Net-(Q5-G)')
    r.track('B.Cu', 0.25, (109.50, 51.20), (106.00, 56.00), net='Net-(Q5-G)')
    r.track('F.Cu', 0.25, (106.00, 56.00), ('Q5','4'), net='Net-(Q5-G)')
    # Q3-G
    r.track('F.Cu', 0.25, ('Q3','4'), (115.50, 54.20), ('R20','1'), ('R18','2'))

    # ================= J4 D+ =================
    r.track('F.Cu', 0.3, ('J4','2'), ('J4','3'))

    # ================= U3 TS + TH1 NTC =================
    r.via((99.30, 45.25), 'Net-(U3-TS)', size=0.45, drill=0.2)
    r.track('F.Cu', 0.2, ('U3','11'), (99.30, 45.25), net='Net-(U3-TS)')
    r.track('B.Cu', 0.25, (99.30, 45.25), (99.30, 46.40), net='Net-(U3-TS)')
    r.via((101.40, 50.57), 'Net-(U3-TS)', size=0.45, drill=0.2)
    r.track('F.Cu', 0.25, (101.40, 50.57), ('R15','1'), ('R14','2'), net='Net-(U3-TS)')
    r.track('B.Cu', 0.25, ('TH1','1'), (89.933, 45.375), (95.50, 45.375), (95.50, 46.40), (101.40, 46.40), (101.40, 50.57), net='Net-(U3-TS)')

    # ================= USB-C PD: CC1 / CC2 / CFG1 =================
    # CFG1 U1.9 -> R5.1
    r.track('F.Cu', 0.2, ('U1','9'), (121.30, 42.70), (121.30, 41.50), ('R5','1'))
    # CC2: J1.B5 -> via -> B.Cu -> via -> U1.6
    r.track('F.Cu', 0.2, ('J1','B5'), (121.85, 44.85), (121.60, 45.30))
    r.via((121.60, 45.30), 'Net-(J1-CC2)', size=0.45, drill=0.2)
    r.track('B.Cu', 0.2, (121.60, 45.30), (121.15, 44.70), net='Net-(J1-CC2)')
    r.via((121.15, 44.70), 'Net-(J1-CC2)', size=0.45, drill=0.2)
    r.track('F.Cu', 0.2, (121.15, 44.70), ('U1','6'), net='Net-(J1-CC2)')
    # CC1: J1.A5 -> via -> B.Cu -> via -> U1.7
    r.track('F.Cu', 0.2, ('J1','A5'), (121.40, 47.85))
    r.via((121.40, 47.85), 'Net-(J1-CC1)', size=0.45, drill=0.2)
    r.track('B.Cu', 0.2, (121.40, 47.85), (120.50, 47.85), (120.50, 43.60), (121.32, 43.60), net='Net-(J1-CC1)')
    r.via((121.32, 43.60), 'Net-(J1-CC1)', size=0.45, drill=0.2)
    r.track('F.Cu', 0.15, (121.32, 43.60), ('U1','7'), net='Net-(J1-CC1)')

    # ================= GND stitching vias =================
    r.via((104.40, 39.90), 'GND', size=0.45, drill=0.2)
    r.via((105.45, 38.60), 'GND', size=0.45, drill=0.2)
    r.via((121.05, 48.35), 'GND', size=0.45, drill=0.2)
    r.via((119.90, 47.30), 'GND', size=0.45, drill=0.2)
    # power/decoupling ground stitching
    r.via((104.70, 52.60), 'GND')   # Q5 source / C21
    r.via((104.70, 53.80), 'GND')
    r.via((106.20, 49.20), 'GND')   # C20 REGN return
    r.via((102.30, 49.05), 'GND', size=0.45, drill=0.2)  # C22 BAT return
    r.via((88.78, 46.30), 'GND', size=0.45, drill=0.2)   # C12 VCC return
    r.via((97.90, 44.30), 'GND', size=0.45, drill=0.2)   # C4/C6 boost input return
    r.via((114.30, 44.40), 'GND')   # C5
    r.via((77.30, 36.40), 'GND')    # C17
    r.via((80.60, 36.40), 'GND')    # C18
    r.via((102.50, 38.20), 'GND')   # R11
    r.via((118.90, 44.50), 'GND')   # U1
