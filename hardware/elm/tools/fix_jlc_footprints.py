#!/usr/bin/env python3

import argparse
import sys
from pathlib import Path


SKILLS = Path(__file__).resolve().parents[3] / ".github" / "skills" / "kicad-pcb-workflow" / "scripts"
sys.path.insert(0, str(SKILLS))

from kicad_sexpr import Board, Schematic


def replace_footprint(
    board: Board,
    project: Path,
    ref: str,
    library_name: str,
    at: tuple[float, float],
    angle: float,
) -> None:
    old = board.footprint(ref)
    old_properties = [node.deepcopy() for node in old.node.nodes("property")]
    old_path = str(old.node.need("path")[1])
    old_sheetname = str(old.node.need("sheetname")[1])
    old_sheetfile = str(old.node.need("sheetfile")[1])
    old_units = old.node.find("units")
    old_units = old_units.deepcopy() if old_units is not None else None
    old_duplicate_pad_numbers = old.node.find("duplicate_pad_numbers_are_jumpers")
    old_duplicate_pad_numbers = (
        old_duplicate_pad_numbers.deepcopy()
        if old_duplicate_pad_numbers is not None
        else None
    )
    pad_data = {}
    for pad in old.pads():
        number = str(pad[1])
        net = pad.find("net")
        pinfunction = pad.find("pinfunction")
        pintype = pad.find("pintype")
        if net is not None:
            pad_data[number] = (
                str(net[1]),
                str(pinfunction[1]) if pinfunction is not None else None,
                str(pintype[1]) if pintype is not None else None,
            )

    expected = len(old.node.nodes("pad"))
    if not expected:
        raise RuntimeError(f"{ref}: existing footprint has no pads")

    board.tree.remove_node(old.node)
    replacement = board.add_footprint(
        str(project / "JLCImport.pretty" / f"{library_name}.kicad_mod"),
        f"JLCImport:{library_name}",
        ref,
        old.value,
        at,
        angle,
        pad_nets={number: data[0] for number, data in pad_data.items()},
        path=old_path,
        sheetname=old_sheetname,
        sheetfile=old_sheetfile,
    )

    for prop in replacement.node.nodes("property"):
        replacement.node.remove_node(prop)
    insertion = replacement.node.index(replacement.node.need("at")) + 1
    for offset, prop in enumerate(old_properties):
        replacement.node.insert(insertion + offset, prop)

    for number, (_, pinfunction, pintype) in pad_data.items():
        changed = replacement.set_pad_net(
            number,
            pad_data[number][0],
            pinfunction=pinfunction,
            pintype=pintype,
        )
        if changed != 1:
            raise RuntimeError(
                f"{ref}: expected one pad {number} in JLC footprint, found {changed}"
            )

    anchor = replacement.node.find("attr")
    insertion = replacement.node.index(anchor) if anchor is not None else len(replacement.node)
    if old_units is not None:
        replacement.node.insert(insertion, old_units)
        insertion += 1
    if old_duplicate_pad_numbers is not None:
        replacement.node.insert(insertion, old_duplicate_pad_numbers)
    return replacement


def move_point(
    board: Board,
    net: str,
    old: tuple[float, float],
    new: tuple[float, float],
) -> None:
    changed = 0
    for item in (*board.tree.nodes("segment"), *board.tree.nodes("via")):
        if str(item.get("net", "")) != net:
            continue
        for name in ("start", "end", "at"):
            point = item.find(name)
            if point is None:
                continue
            if (point.number(1), point.number(2)) == old:
                point[1], point[2] = new
                changed += 1
    if changed != 3:
        raise RuntimeError(
            f"{net}: expected to move 3 route points at {old}, found {changed}"
        )


def remove_obsolete_drain_track(board: Board) -> None:
    matches = []
    for segment in board.tree.nodes("segment"):
        start = segment.need("start")
        end = segment.need("end")
        if (
            str(segment.get("net", "")) == "/BOOST_VIN"
            and (start.number(1), start.number(2)) == (87.44, 52.4)
            and (end.number(1), end.number(2)) == (93.74, 52.4)
        ):
            matches.append(segment)
    if len(matches) != 1:
        raise RuntimeError(
            "expected one obsolete Q2 drain track, found %d" % len(matches)
        )
    board.tree.remove_node(matches[0])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    project = args.project.resolve()

    board_path = project / "elm.kicad_pcb"
    schematic_path = project / "elm.kicad_sch"
    board = Board.load(board_path)
    schematic = Schematic.load(schematic_path)

    replace_footprint(
        board,
        project,
        "D1",
        "SMF12A-C123800",
        (120.2, 46.95),
        -90,
    )
    q2 = replace_footprint(
        board,
        project,
        "Q2",
        "AP50P20K",
        (90.15, 52.4),
        0,
    )
    q2.set_field("Reference", "Q2", at=(-0.5, 4.6))
    board.footprint("R2").set_field("Reference", "R2", at=(2.1, -0.2))

    move_point(
        board,
        "Net-(J1-CC2)",
        (121.15, 44.7),
        (121.45, 44.7),
    )
    remove_obsolete_drain_track(board)

    for ref, footprint in (
        ("D1", "JLCImport:SMF12A-C123800"),
        ("Q2", "JLCImport:AP50P20K"),
    ):
        symbol = schematic.symbol(ref)
        symbol.set_field("Footprint", footprint)

    schematic.save(schematic_path)
    board.save(board_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
