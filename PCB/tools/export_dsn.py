"""Export a working PCB to Specctra DSN with KiCad's pcbnew module."""

import argparse
from pathlib import Path

import pcbnew


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=("TA6586", "DRV8874"))
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    name = f"MiniSumo_{args.variant}"
    source = root / "boards" / args.variant / f"{name}.kicad_pcb"
    output = root / ".work" / args.variant / f"{name}.dsn"
    output.parent.mkdir(parents=True, exist_ok=True)

    board = pcbnew.LoadBoard(str(source))
    if not pcbnew.ExportSpecctraDSN(board, str(output)):
        parser.exit(1, f"Could not export {source}\n")
    print(output)


if __name__ == "__main__":
    main()
