"""Run the exact weighted symmetry-orbit benchmark for kissing in dimension 11."""

import argparse
from pathlib import Path
import sys

from algebraic_604 import construct
from frame_search import write_vectors
from multires_search import read_parent, verify
from orbit_search import MAX_ORBITS, bounded_replacement


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True, help="Accepted for the shared benchmark interface.")
    parser.add_argument("--budget", type=int, default=128,
                        help="Allocate one unit of orbit removal capacity per 16 benchmark slots.")
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("expected a nonnegative budget")
    try:
        parent = read_parent(args.parent)
        limit = min(MAX_ORBITS, args.budget // 16)
        replacement = bounded_replacement(limit) if limit else None
        candidate = replacement if replacement is not None else tuple(construct())
        if args.budget and len(candidate) > len(parent):
            verify(candidate)
            write_vectors(candidate)
        else:
            sys.stdout.buffer.write(args.parent.read_bytes())
    except (OSError, ValueError) as error:
        parser.exit(1, f"invalid parent or candidate: {error}\n")


if __name__ == "__main__":
    main()
