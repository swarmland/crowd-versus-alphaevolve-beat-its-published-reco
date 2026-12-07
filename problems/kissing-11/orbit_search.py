"""Search bounded replacements of whole sign orbits around the 604 construction."""

import argparse
from functools import cache
from itertools import product
import sys

from algebraic_604 import construct, product_in_ring
from frame_search import ORIENTATIONS, primitive_ray, rotate_backbone_frame, write_vectors
from multires_search import compatible, read_pool, replacement_rays, surd_sign, verify

SIGN_AXES = 8
MAX_ORBITS = 8


def representative(ray):
    """Choose the direction with nonnegative first-eight coordinates."""
    oriented = tuple((-a, -b) if i < SIGN_AXES and surd_sign(a, b) < 0 else (a, b)
                     for i, (a, b) in enumerate(ray))
    return primitive_ray(oriented)


def axes(ray):
    return tuple(i for i, pair in enumerate(ray[:SIGN_AXES]) if any(pair))


def weight(ray):
    return 1 << len(axes(ray))


def flip(ray, index):
    a, b = ray[index]
    return ray[:index] + ((-a, -b),) + ray[index+1:]


def self_compatible(ray, norm):
    # Among nonempty sets of flipped coordinates, a single flip maximizes
    # the dot product when it flips a least-magnitude active coordinate.
    return all(compatible(ray, flip(ray, i), norm, norm) for i in axes(ray))


def expand(ray):
    active = axes(ray)
    for signs in product((-1, 1), repeat=len(active)):
        expanded = ray
        for index, sign in zip(active, signs, strict=True):
            if sign < 0:
                expanded = flip(expanded, index)
        yield expanded


def orbit_pool():
    choices = set(map(representative, replacement_rays(read_pool())))
    for quaternion in ORIENTATIONS:
        vectors, _ = rotate_backbone_frame(quaternion)
        choices.update(map(representative, vectors))
    return choices


def eligible_orbits(incumbents, options, limit):
    known = tuple(product_in_ring(ray, ray) for ray in incumbents)
    eligible = []
    for ray in sorted(options - set(incumbents)):
        norm = product_in_ring(ray, ray)
        if not self_compatible(ray, norm):
            continue
        blockers = 0
        for i, (old, old_norm) in enumerate(zip(incumbents, known, strict=True)):
            # Sign alignment maximizes the dot product across both orbits.
            if not compatible(ray, old, norm, old_norm):
                blockers |= 1 << i
                if blockers.bit_count() > limit:
                    break
        if blockers.bit_count() <= limit:
            eligible.append((ray, norm, blockers, weight(ray)))
    return eligible


def improve_orbits(eligible, incumbent_weights, limit):
    @cache
    def cost(mask):
        return sum(weight for i, weight in enumerate(incumbent_weights) if mask >> i & 1)

    visited = 0

    def search(added, remaining, removed, benefit):
        nonlocal visited
        visited += 1
        if benefit > cost(removed):
            return added, removed
        if benefit + sum(entry[3] for entry in remaining) <= cost(removed):
            return None
        for j, (ray, norm, blockers, gain) in enumerate(remaining):
            union = removed | blockers
            if union.bit_count() > limit:
                continue
            following = [entry for entry in remaining[j+1:]
                         if (entry[2] | union).bit_count() <= limit
                         and compatible(ray, entry[0], norm, entry[1])]
            result = search(added + (ray,), following, union, benefit+gain)
            if result is not None:
                return result
        return None

    ordered = sorted(eligible, key=lambda entry: (entry[3]-cost(entry[2]), entry[3]),
                     reverse=True)
    result = search((), ordered, 0, 0)
    return result, visited


def bounded_replacement(limit):
    incumbent = tuple(sorted(set(map(representative, construct()))))
    weights = tuple(map(weight, incumbent))
    original = verify(tuple(ray for orbit in incumbent for ray in expand(orbit)))
    if original != sum(weights):
        raise AssertionError("the reconstructed incumbent orbit count is invalid")
    options = orbit_pool()
    eligible = eligible_orbits(incumbent, options, limit)
    replacement, visited = improve_orbits(eligible, weights, limit)
    print(f"{len(incumbent)} incumbent orbits and {original} verified directions. "
          f"{len(options)} candidate representatives, {len(eligible)} eligible, "
          f"{visited} visited subsets.", file=sys.stderr)
    if replacement is None:
        print(f"No exact gain from removing up to {limit} complete orbits "
              "in this finite pool.", file=sys.stderr)
        return None
    added, removed = replacement
    selected = [ray for i, ray in enumerate(incumbent) if not (removed >> i) & 1]
    packed = tuple(ray for orbit in (*selected, *added) for ray in expand(orbit))
    print(f"Exact improvement: K(11) >= {verify(packed)}; prior {original}.", file=sys.stderr)
    return packed



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-removed", type=int, default=MAX_ORBITS)
    args = parser.parse_args()
    if not 0 <= args.max_removed <= MAX_ORBITS:
        parser.error(f"--max-removed must be between zero and {MAX_ORBITS}")
    result = bounded_replacement(args.max_removed)
    if result is not None:
        write_vectors(result)


if __name__ == "__main__":
    main()
