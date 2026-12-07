"""Check a rational obstruction to adding a ray to the fixed 604 configuration."""

from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from algebraic_604 import DIMENSION, FRAME, PAIRS, support_layers

GRID = 10**7
INITIAL_BOX = ((0, 3),) * 8 + ((-6, 6),) * 3
WEIGHTS = (Fraction(1),) * 8 + (Fraction(1, 2),) * 3
CERTIFICATE = Path(__file__).with_name("polar-604.json")


def inequalities():
    """Build the rational outer relaxation in positive coordinates and frame axes."""
    def dense(entries, bound):
        terms = dict(entries)
        return tuple(terms.get(i, 0) for i in range(DIMENSION)), bound

    for p, q in combinations(PAIRS, 2):
        yield dense(((i, 1) for i in p + q), 6)
    for column, layer in enumerate(support_layers()):
        for triple in layer:
            for sign in (-1, 1):
                terms = [(i, 297) for i in triple]
                terms += [(8 + k, sign * 70 * FRAME[k][column]) for k in range(3)]
                yield dense(terms, 1782)
    for pair in PAIRS:
        for k in range(3):
            for sign in (-1, 1):
                yield dense([(i, 1) for i in pair] + [(8 + k, sign)], 6)
    for i, j in combinations(range(8, DIMENSION), 2):
        for sign, other in product((-1, 1), repeat=2):
            yield dense(((i, sign), (j, other)), 6)


def box_tree(leaves):
    """Validate the prefix cover and yield each leaf's derived exact box."""
    children = {}
    for name in leaves:
        for end, char in enumerate(name):
            branch = ord(char) - ord("A")
            if not 0 <= branch < 2 * DIMENSION:
                raise ValueError("invalid coordinate split")
            children.setdefault(name[:end], set()).add(branch)
    pending = [("", tuple((Fraction(lo), Fraction(hi)) for lo, hi in INITIAL_BOX))]
    while pending:
        name, bounds = pending.pop()
        if name in leaves:
            if name in children:
                raise ValueError("overlapping certificate leaves")
            yield leaves[name], bounds
            continue
        branches = sorted(children.get(name, ()))
        if len(branches) != 2 or branches[0] % 2 or branches[1] != branches[0] + 1:
            raise ValueError("certificate does not cover both halves of a box")
        axis = branches[0] // 2
        lo, hi = bounds[axis]
        mid = (lo + hi) / 2
        for branch, interval in zip(branches, ((lo, mid), (mid, hi)), strict=True):
            pending.append((name + chr(ord("A") + branch),
                            bounds[:axis] + (interval,) + bounds[axis + 1:]))


def verify(path=CERTIFICATE):
    leaves = {}
    for name, multipliers, use_chord in json.loads(path.read_text()):
        if name in leaves or use_chord not in (0, 1):
            raise ValueError("duplicate leaf or invalid leaf type")
        leaves[name] = multipliers, use_chord

    rows = tuple(inequalities())
    worst = Fraction(0)
    for (multipliers, use_chord), bounds in box_tree(leaves):
        # On [lo, hi], x**2 <= (lo+hi)*x - lo*hi.
        coeffs = [use_chord * GRID * w * (lo + hi)
                  for w, (lo, hi) in zip(WEIGHTS, bounds, strict=True)]
        constant = -use_chord * GRID * sum(w * lo * hi
                                           for w, (lo, hi) in zip(WEIGHTS, bounds, strict=True))
        for row, multiplier in multipliers:
            if not 0 <= row < len(rows) or type(multiplier) is not int or multiplier <= 0:
                raise ValueError("invalid nonnegative multiplier")
            normal, rhs = rows[row]
            for i, coefficient in enumerate(normal):
                coeffs[i] -= multiplier * coefficient
            constant += multiplier * rhs
        upper = (constant + sum(max(a * lo, a * hi)
                                for a, (lo, hi) in zip(coeffs, bounds, strict=True))) / GRID
        if upper >= (36 if use_chord else 0):
            raise ValueError("leaf does not prove the required strict inequality")
        if use_chord:
            worst = max(worst, upper)
    return worst, len(leaves)


if __name__ == "__main__":
    try:
        upper, count = verify(Path(sys.argv[1]) if len(sys.argv) > 1 else CERTIFICATE)
    except (TypeError, OSError, ValueError) as error:
        sys.exit(f"invalid polar certificate: {error}")
    print(f"Verified {count} rational leaves; maximum squared numerator norm <= {upper} < 36.")
