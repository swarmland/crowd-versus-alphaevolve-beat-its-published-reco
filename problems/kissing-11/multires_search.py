"""Search structural directions and verify general exact quadratic-field angles."""

import argparse
from fractions import Fraction
from itertools import combinations, product
from math import gcd, lcm
from pathlib import Path
from random import Random
import sys

from algebraic_604 import (DIMENSION, FRAME, PAIRS, construct, extension, integral,
                           product_in_ring, read, support_layers)
from check_candidate import read_vectors, validate_angles

sys.path.append(str(Path(__file__).resolve().parents[2]))
from algebraic_bounds import surd_sign
from resolution_search import run_levels

POOL_FILE = Path(__file__).with_name("support-vertices.txt")
REPLACEMENT_FILE = Path(__file__).with_name("replacement-assignment.txt")
SCALES = (Fraction(1), Fraction(1, 2), Fraction(1, 4))


def compatible(left, right, left_norm, right_norm):
    a, b = product_in_ring(left, right)
    if surd_sign(a, b) <= 0:
        return True
    c, d = left_norm
    e, f = right_norm
    return surd_sign(c*e + 2*d*f - 4*(a*a + 2*b*b), c*f + d*e - 8*a*b) >= 0


def verify(vectors):
    if not vectors or any(len(row) != DIMENSION for row in vectors):
        raise ValueError("expected nonempty eleven-dimensional directions")
    norms = tuple(product_in_ring(v, v) for v in vectors)
    if any(surd_sign(*norm) <= 0 for norm in norms):
        raise ValueError("each direction must have strictly positive squared norm")
    for i, j in combinations(range(len(vectors)), 2):
        if not compatible(vectors[i], vectors[j], norms[i], norms[j]):
            raise ValueError(f"angle below 60 degrees at rows {i+1} and {j+1}")
    return len(vectors)


def integer_ray(row):
    divisor = gcd(*row)
    if not divisor:
        raise ValueError("zero integer ray")
    return tuple((value // divisor, 0) for value in row)


def read_pool(path=POOL_FILE):
    supports = [a + b for a, b in combinations(PAIRS, 2)]
    for axis, layer in enumerate(support_layers(), start=8):
        supports.extend(triple + (axis,) for triple in layer)
    rays = {}
    for line in path.read_text().splitlines():
        magnitudes = tuple(map(Fraction, line.split()))
        if (len(magnitudes) != DIMENSION or min(magnitudes) < 0
                or max(magnitudes[:8]) > 1
                or sum(value**2 for value in magnitudes) < 4
                or any(sum(magnitudes[i] for i in support) > 2 for support in supports)):
            raise ValueError("invalid magnitude vertex in the support pool")
        unit = lcm(*(value.denominator for value in magnitudes))
        values = tuple(int(value * unit) for value in magnitudes)
        axes = [i for i, value in enumerate(values) if value]
        for signs in product((-1, 1), repeat=len(axes)):
            signed = list(values)
            for index, sign in zip(axes, signs, strict=True):
                signed[index] *= sign
            rays[integer_ray(signed)] = None
    return tuple(rays)


def append_if_compatible(vectors, candidate):
    norm = product_in_ring(candidate, candidate)
    if all(compatible(candidate, old, norm, product_in_ring(old, old)) for old in vectors):
        return vectors + (candidate,)
    return None


def audit_pool(vectors, pool):
    return sum(append_if_compatible(vectors, candidate) is not None for candidate in pool)


def replacement_rays(pool):
    """Build the shared finite integral, mixed, and support replacement pool."""
    shell = {integral((i,), (sign,)) for i in range(DIMENSION) for sign in (-2, 2)}
    shell.update(integral(support, signs) for support in combinations(range(DIMENSION), 4)
                 for signs in product((-1, 1), repeat=4))
    shell.update(extension(pair, signs, frame, side)
                 for pair in combinations(range(8), 2)
                 for signs in product((-1, 1), repeat=2)
                 for frame in FRAME for side in (-1, 1))

    return shell | set(pool)


def check_replacements(base, pool, assignment):
    """Certify that the bounded replacement pool cannot increase the count."""
    known_norms = tuple(product_in_ring(v, v) for v in base)
    tested = sorted(replacement_rays(pool) - set(base))
    groups = {}
    eligible = 0
    for candidate in tested:
        norm = product_in_ring(candidate, candidate)
        blockers = []
        for index, (old, old_norm) in enumerate(zip(base, known_norms, strict=True)):
            if not compatible(candidate, old, norm, old_norm):
                blockers.append(index)
                if len(blockers) == 5:
                    break
        if len(blockers) == 5:
            continue

        if eligible == len(assignment) or assignment[eligible] not in blockers:
            raise ValueError("each eligible ray must be assigned an actual incumbent blocker")
        blocker = assignment[eligible]
        same_blocker = groups.setdefault(blocker, [])
        if any(compatible(candidate, other, norm, other_norm)
               for other, other_norm in same_blocker):
            raise ValueError("compatible candidate rays share an assigned blocker")
        same_blocker.append((candidate, norm))
        eligible += 1

    if eligible != len(assignment):
        raise ValueError("the certificate must assign exactly one blocker to every eligible ray")
    return len(tested), eligible


def read_parent(source):
    with source.open() as stream:
        width = len(stream.readline().split())
    if width == 2 * DIMENSION:
        vectors = tuple(read(source))
        verify(vectors)
        return vectors
    vectors = read_vectors(source)
    validate_angles(vectors)
    return tuple(integer_ray(row) for row in vectors)


def search(parent, pool, seed, budget):
    if not budget:
        return parent
    rng = Random(seed)
    known = tuple(construct())
    incumbent = known if len(known) > len(parent) else parent

    def propose(current, scale):
        original = rng.choice(pool)
        if scale == 1:
            return append_if_compatible(current, original)
        values = [real * 20 for real, _ in original]
        index = rng.choice([i for i, value in enumerate(values) if value])
        values[index] += rng.choice((-1, 1)) * int(4 * scale)
        return append_if_compatible(current, integer_ray(values))

    result = run_levels(incumbent, SCALES, budget=budget, propose=propose,
                        certify=len, maximize=True)
    return result.witness


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--parent", type=Path)
    mode.add_argument("--verify", type=Path)
    mode.add_argument("--check-replacements", action="store_true")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--budget", type=int, default=128)
    parser.add_argument("--audit-pool", action="store_true",
                        help="Audit every unmodified structural candidate against the known seed.")
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        if args.check_replacements:
            base = tuple(construct())
            count = verify(base)
            assignment = tuple(map(int, REPLACEMENT_FILE.read_text().split()))
            total, eligible = check_replacements(base, read_pool(), assignment)
            print(f"Checked {total} candidate encodings. Exact replacement bound for "
                  f"{eligible} eligible encodings: {count}.")
            return
        if args.verify:
            vectors = read(args.verify)
        else:
            parent = read_parent(args.parent)
            pool = read_pool()
            if args.audit_pool:
                print(f"Exact structural pool: {len(pool)} rays; "
                      f"{audit_pool(tuple(construct()), pool)} compatible additions",
                      file=sys.stderr)
            vectors = search(parent, pool, args.seed, args.budget)
        count = verify(vectors)
    except (OSError, ValueError) as error:
        parser.exit(1, f"invalid algebraic witness: {error}\n")
    print(f"K(11) >= {count}; {count*(count-1)//2} exact algebraic pair checks",
          file=sys.stdout if args.verify else sys.stderr)
    if not args.verify:
        for vector in vectors:
            print(*(value for coordinate in vector for value in coordinate))


if __name__ == "__main__":
    main()
