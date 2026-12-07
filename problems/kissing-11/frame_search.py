"""Rotate the mixed frame of the 604 kissing construction and test small replacements."""

import argparse
from fractions import Fraction
from itertools import combinations, product
from math import gcd, lcm
import sys

from algebraic_604 import DIMENSION, FRAME, construct, product_in_ring
from multires_search import compatible, read_pool, replacement_rays, surd_sign, verify

ORIENTATIONS = (
    (1, 0, 0, 0),
    (128, 1, -1, 2),
    (12, -1, -1, 0),
    (48, -2, -1, 0),
)
REMOVAL_LIMIT = 4


def rotation(quaternion):
    """Return the exact rotation matrix of a nonzero rational quaternion."""
    w, x, y, z = quaternion
    norm = w*w + x*x + y*y + z*z
    if norm == 0:
        raise ValueError("the quaternion must be nonzero")
    rows = (
        (w*w+x*x-y*y-z*z, 2*(x*y-w*z), 2*(x*z+w*y)),
        (2*(x*y+w*z), w*w-x*x+y*y-z*z, 2*(y*z-w*x)),
        (2*(x*z-w*y), 2*(y*z+w*x), w*w-x*x-y*y+z*z),
    )
    return tuple(tuple(Fraction(entry, norm) for entry in row) for row in rows)


def apply_rotation(matrix, values):
    return tuple(sum(a*b for a, b in zip(row, values, strict=True)) for row in matrix)


def rotate_backbone_frame(quaternion):
    """Keep the integral backbone fixed and rotate the radical frame directions."""
    matrix = rotation(quaternion)
    largest = max(abs(value) for frame in FRAME for value in apply_rotation(matrix, frame))
    if 2 * largest**2 > 9:
        raise ValueError("rotated frame exceeds the sufficient cross-contact cap")

    directions = []
    for vector in construct():
        radical = tuple(b for _, b in vector[8:])
        if any(radical):
            rotated = apply_rotation(matrix, radical)
            scale = lcm(*(entry.denominator for entry in rotated))
            vector = tuple((a*scale, b*scale) for a, b in vector[:8])
            vector += tuple((0, int(entry*scale)) for entry in rotated)
        directions.append(vector)
    return tuple(directions), largest


def primitive_ray(vector):
    """Choose one encoding modulo multiplication by a positive field element."""
    a, b = next((a, b) for a, b in vector if a or b)
    conjugate_norm = a*a - 2*b*b
    orientation = surd_sign(a, b) * (1 if conjugate_norm > 0 else -1)
    numerators = tuple((x*a-2*y*b, y*a-x*b) for x, y in vector)
    divisor = gcd(*(entry for pair in numerators for entry in pair))
    return tuple((orientation*x//divisor, orientation*y//divisor)
                 for x, y in numerators)


def eligible_rays(incumbent, pool, limit):
    candidates = pool - set(map(primitive_ray, incumbent))
    known_norms = tuple(product_in_ring(ray, ray) for ray in incumbent)
    eligible = []
    for ray in sorted(candidates):
        norm = product_in_ring(ray, ray)
        blockers = 0
        for i, (old, old_norm) in enumerate(zip(incumbent, known_norms, strict=True)):
            if not compatible(ray, old, norm, old_norm):
                blockers |= 1 << i
                if blockers.bit_count() > limit:
                    break
        if blockers.bit_count() <= limit:
            eligible.append((ray, norm, blockers))
    return len(candidates), eligible


def improving_subset(eligible, limit):
    """Enumerate compatible subsets whose combined incumbent blockers fit the limit."""
    def explore(selected, remaining, removed):
        if len(selected) > removed.bit_count():
            return selected, removed
        for position, (ray, norm, blockers) in enumerate(remaining):
            union = removed | blockers
            if union.bit_count() > limit:
                continue
            following = [entry for entry in remaining[position+1:]
                         if (entry[2] | union).bit_count() <= limit
                         and compatible(ray, entry[0], norm, entry[1])]
            result = explore(selected + (ray,), following, union)
            if result is not None:
                return result
        return None

    return explore((), eligible, 0)


def audit(orientations=ORIENTATIONS):
    pool = set(map(primitive_ray, replacement_rays(read_pool())))
    initial = None
    for quaternion in orientations:
        directions, largest = rotate_backbone_frame(quaternion)
        count = verify(directions)
        tested, eligible = eligible_rays(directions, pool, REMOVAL_LIMIT)
        incidence = {(ray, blockers) for ray, _, blockers in eligible}
        if initial is None:
            initial = incidence
        print(f"{quaternion}: frame maximum {largest}, {count} verified directions, "
              f"{tested} tested, {len(eligible)} eligible, "
              f"{len(incidence ^ initial)} changed ray/blocker pairs", file=sys.stderr)
        gain = improving_subset(eligible, REMOVAL_LIMIT)
        if gain is not None:
            added, removed = gain
            witness = tuple(ray for i, ray in enumerate(directions) if not (removed >> i) & 1) + added
            return witness, verify(witness)
    return None, 604


def write_vectors(vectors):
    for ray in vectors:
        print(*(entry for pair in ray for entry in pair))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--orientation", nargs=4, type=int, metavar=("W", "X", "Y", "Z"))
    mode.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    try:
        if args.audit:
            vectors, count = audit()
            if vectors is None:
                print(f"Exact finite audit found no gain with up to {REMOVAL_LIMIT} incumbent removals.",
                      file=sys.stderr)
                return
        else:
            vectors, largest = rotate_backbone_frame(args.orientation)
            count = verify(vectors)
            print(f"Maximum absolute frame entry = {largest}", file=sys.stderr)
    except (OSError, ValueError) as error:
        parser.exit(1, f"invalid relative frame or witness: {error}\n")
    print(f"K(11) >= {count}; {count*(count-1)//2} exact pair checks", file=sys.stderr)
    write_vectors(vectors)


if __name__ == "__main__":
    main()
