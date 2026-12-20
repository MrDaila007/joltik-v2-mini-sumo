#!/usr/bin/env python3
"""Place and route the LED smoke board without crossing nets. Run with KiCad Python."""

from __future__ import annotations

import sys

import pcbnew


def mm(value: float) -> int:
    return pcbnew.FromMM(value)


def add_track(board, start, end, net, width_mm, layer):
    track = pcbnew.PCB_TRACK(board)
    track.SetStart(pcbnew.VECTOR2I(mm(start[0]), mm(start[1])))
    track.SetEnd(pcbnew.VECTOR2I(mm(end[0]), mm(end[1])))
    track.SetWidth(mm(width_mm))
    track.SetLayer(layer)
    track.SetNet(net)
    board.Add(track)


def main() -> int:
    path = sys.argv[1]
    board = pcbnew.LoadBoard(path)
    for track in list(board.GetTracks()):
        board.Delete(track)

    placements = {
        "J1": (6.0, 8.0),
        "C1": (12.0, 8.0),
        "R1": (18.0, 8.0),
        "D1": (24.0, 8.0),
    }
    for ref, (x, y) in placements.items():
        fp = board.FindFootprintByReference(ref)
        if fp is None:
            raise SystemExit(f"missing footprint {ref}")
        fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        fp.SetOrientationDegrees(0)

    pads = {}
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            pads[(fp.GetReference(), pad.GetNumber())] = (
                pcbnew.ToMM(pad.GetPosition().x),
                pcbnew.ToMM(pad.GetPosition().y),
                pad.GetNet(),
            )

    def p(ref, num):
        x, y, net = pads[(ref, num)]
        return (x, y), net

    # +3V3 reaches C1 pad 1, then goes above C1 so it does not cross C1 pad 2.
    a, net = p("J1", "1")
    b, _ = p("C1", "1")
    c, _ = p("R1", "1")
    top_y = 5.0
    add_track(board, a, b, net, 0.4, pcbnew.F_Cu)
    add_track(board, b, (b[0], top_y), net, 0.4, pcbnew.F_Cu)
    add_track(board, (b[0], top_y), (c[0], top_y), net, 0.4, pcbnew.F_Cu)
    add_track(board, (c[0], top_y), c, net, 0.4, pcbnew.F_Cu)

    # LED anode goes above D1 so it does not cross the cathode pad.
    a, net = p("R1", "2")
    b, _ = p("D1", "2")
    add_track(board, a, (a[0], top_y), net, 0.25, pcbnew.F_Cu)
    add_track(board, (a[0], top_y), (b[0], top_y), net, 0.25, pcbnew.F_Cu)
    add_track(board, (b[0], top_y), b, net, 0.25, pcbnew.F_Cu)

    # GND below the parts so it does not cross +3V3 or LED_A.
    j2, net = p("J1", "2")
    c2, _ = p("C1", "2")
    d1, _ = p("D1", "1")
    rail_y = 14.0
    add_track(board, j2, (j2[0], rail_y), net, 0.4, pcbnew.F_Cu)
    add_track(board, (j2[0], rail_y), (d1[0], rail_y), net, 0.4, pcbnew.F_Cu)
    add_track(board, (c2[0], rail_y), c2, net, 0.4, pcbnew.F_Cu)
    add_track(board, (d1[0], rail_y), d1, net, 0.4, pcbnew.F_Cu)

    board.Save(path)
    print(f"rerouted {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
