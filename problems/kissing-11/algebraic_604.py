"""Rebuild and verify the published 604 algebraic kissing configuration."""

import argparse
from itertools import combinations, product
from pathlib import Path
import sys

PAIRS = ((0, 6), (1, 4), (2, 5), (3, 7))
FRAME = ((2, 1, 2), (2, -2, -1), (1, 2, -2))
DIMENSION = 11


def support_layers():
    """Find three disjoint pair covers for the eight integral coordinates."""
    triples = [tuple(sorted(row)) for subset in combinations(PAIRS, 3)
               for row in product(*subset)]
    edges = sorted({edge for triple in triples for edge in combinations(triple, 2)})
    edge_bits = {edge: 1 << i for i, edge in enumerate(edges)}
    masks = [sum(edge_bits[edge] for edge in combinations(triple, 2)) for triple in triples]
    full = (1 << len(edges)) - 1

    def covers(available, used=0, path=()):
        if used == full:
            yield path
            return
        remaining = full ^ used
        edge = remaining & -remaining
        for index in available:
            mask = masks[index]
            if mask & edge and not mask & used:
                yield from covers(available, used | mask, path + (index,))

    indices = tuple(range(len(triples)))
    for first in covers(indices):
        left = tuple(i for i in indices if i not in first)
        for second in covers(left):
            third = next(covers(tuple(i for i in left if i not in second)), None)
            if third is not None:
                return tuple(tuple(triples[i] for i in layer) for layer in (first, second, third))
    raise ValueError("no compatible three-layer support design")


def integral(support, signs):
    entries = dict(zip(support, signs, strict=True))
    return tuple((3 * entries.get(i, 0), 0) for i in range(DIMENSION))


def extension(pair, signs, frame, orientation):
    entries = dict(zip(pair, signs, strict=True))
    return tuple((3 * entries.get(i, 0), orientation * frame[i-8] if i >= 8 else 0)
                 for i in range(DIMENSION))


def construct():
    supports = [tuple(sorted(left + right)) for left, right in combinations(PAIRS, 2)]
    for axis, triples in enumerate(support_layers(), start=8):
        supports.extend(triple + (axis,) for triple in triples)

    axes = [integral((axis,), (sign,)) for axis in range(8) for sign in (-2, 2)]
    backbone = [integral(support, signs) for support in supports
                for signs in product((-1, 1), repeat=4)]
    type_one = [extension(pair, signs, frame, orientation)
                for pair in PAIRS for signs in product((-1, 1), repeat=2)
                for frame in FRAME for orientation in (-1, 1)]
    type_two = [tuple((0, 0) for _ in range(8)) +
                tuple((0, first * x + second * y) for x, y in zip(u, v, strict=True))
                for u, v in combinations(FRAME, 2) for first, second in product((-1, 1), repeat=2)]
    return axes + backbone + type_one + type_two


def product_in_ring(left, right):
    """Numerator of the inner product over Q(sqrt(2)), scaled by nine."""
    rational = radical = 0
    for (a, b), (c, d) in zip(left, right, strict=True):
        rational += a*c + 2*b*d
        radical += a*d + b*c
    return rational, radical


def positive(a, b):
    """Determine the sign of a+b*sqrt(2) by exact integers."""
    if not b:
        return a > 0
    if not a:
        return b > 0
    if a > 0:
        return b > 0 or a*a > 2*b*b
    return b > 0 and 2*b*b > a*a


def compatible(left, right):
    real, radical = product_in_ring(left, right)
    return not positive(real - 18, radical)


def verify(vectors):
    if not vectors or len(set(vectors)) != len(vectors):
        raise ValueError("expected a nonempty set of distinct directions")
    if any(len(row) != DIMENSION or product_in_ring(row, row) != (36, 0)
           for row in vectors):
        raise ValueError("expected eleven coordinates and squared norm four")
    for i, j in combinations(range(len(vectors)), 2):
        if not compatible(vectors[i], vectors[j]):
            raise ValueError(f"angle below 60 degrees at rows {i+1} and {j+1}")
    return len(vectors)


def read(path):
    result = []
    for line in path.read_text().splitlines():
        entries = tuple(map(int, line.split()))
        if len(entries) != 2 * DIMENSION:
            raise ValueError("expected eleven pairs of numerator coefficients")
        result.append(tuple(zip(entries[::2], entries[1::2], strict=True)))
    return result


def additions(vectors):
    """Test the remaining integral norm-four and mixed frame-supported rays."""
    pool = [integral((i,), (sign,)) for i in range(DIMENSION) for sign in (-2, 2)]
    pool.extend(integral(support, signs) for support in combinations(range(DIMENSION), 4)
                for signs in product((-1, 1), repeat=4))
    pool.extend(extension(pair, signs, frame, orientation)
                for pair in combinations(range(8), 2)
                for signs in product((-1, 1), repeat=2)
                for frame in FRAME for orientation in (-1, 1))
    result = list(vectors)
    seen = set(vectors)
    trials = 0
    for candidate in pool:
        if candidate in seen:
            continue
        trials += 1
        if all(compatible(candidate, old) for old in result):
            result.append(candidate)
            seen.add(candidate)
    return result, trials


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", type=Path, help="Verify a saved algebraic certificate.")
    parser.add_argument("--extend", action="store_true", help="Test the structural candidate pool.")
    args = parser.parse_args()
    try:
        vectors = read(args.verify) if args.verify else construct()
        if args.extend:
            vectors, trials = additions(vectors)
            print(f"Structural extension trials: {trials}", file=sys.stderr)
        count = verify(vectors)
    except (OSError, ValueError) as error:
        parser.exit(1, f"invalid algebraic certificate: {error}\n")
    print(f"K(11) >= {count}; {count*(count-1)//2} exact algebraic pair checks",
          file=sys.stdout if args.verify else sys.stderr)
    if not args.verify:
        for vector in vectors:
            print(*(value for coordinate in vector for value in coordinate))


if __name__ == "__main__":
    main()
