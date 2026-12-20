#!/usr/bin/env python3
"""Validate an exported STL/OBJ mesh. Requires trimesh; exits 2 if it is missing."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mesh", type=Path)
    parser.add_argument("--expect-volume", type=float, default=None, help="Expected volume in mm^3")
    parser.add_argument("--volume-tol", type=float, default=0.05, help="Relative volume tolerance")
    args = parser.parse_args()

    try:
        import trimesh
    except ImportError:
        print("trimesh is not installed. Ask before installing Python packages.", file=sys.stderr)
        return 2

    mesh = trimesh.load_mesh(args.mesh, force="mesh")
    if mesh.is_empty:
        print(f"FAIL: empty mesh {args.mesh}")
        return 1

    watertight = bool(mesh.is_watertight)
    volume = float(mesh.volume) if watertight else float("nan")
    extents = mesh.extents.tolist()
    print(f"file={args.mesh}")
    print(f"watertight={watertight}")
    print(f"volume_mm3={volume}")
    print(f"bbox_mm={extents}")
    print(f"faces={len(mesh.faces)} vertices={len(mesh.vertices)}")

    if not watertight:
        print("FAIL: mesh is not watertight")
        return 1

    if args.expect_volume is not None:
        rel = abs(volume - args.expect_volume) / max(abs(args.expect_volume), 1e-9)
        print(f"volume_rel_error={rel}")
        if rel > args.volume_tol:
            print("FAIL: volume differs from the expected value")
            return 1

    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
