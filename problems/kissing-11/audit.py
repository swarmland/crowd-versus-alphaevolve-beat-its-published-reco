"""Independently check the normalized sphere configuration using exact decimals."""
from decimal import Decimal, localcontext
from itertools import combinations
from pathlib import Path


def check_angles(points):
    # For this certificate each coordinate has at most 13 digits. Each dot
    # product has at most 28 digits, so squared products fit in 60 digits.
    with localcontext() as ctx:
        ctx.prec = 60
        from decimal import Inexact, Rounded
        ctx.traps[Inexact] = ctx.traps[Rounded] = True
        norms = [sum(x*x for x in p) for p in points]
        if min(norms) <= 0:
            raise ValueError("zero vector")
        count = 0
        for i, j in combinations(range(len(points)), 2):
            dot = sum(x*y for x, y in zip(points[i], points[j]))
            if dot > 0 and 4*dot*dot > norms[i]*norms[j]:
                raise ValueError(f"angle below 60 degrees at rows {i+1} and {j+1}")
            count += 1
        return count


if __name__ == "__main__":
    rows = Path(__file__).with_name("centers.txt").read_text().splitlines()
    coords = [row.split() for row in rows]
    if len(coords) != 593 or any(len(row) != 11 for row in coords):
        raise SystemExit("invalid certificate shape")
    points = [tuple(Decimal(int(x)) for x in row) for row in coords]
    print(f"normalized angle audit passed for {check_angles(points)} pairs")
