"""Select exact feasible disk arrangements using bounded contact topologies."""

import argparse
from fractions import Fraction
from functools import cache
from itertools import combinations
from pathlib import Path
import sys

from contact_packing_search import CENTER_GRID, propose_centers
from contact_topology import select_topology, valid_selection
from neighborhood_search import search_batches
from packing_levels import clearance, cluster_indices

RADIUS_RANK_SCALE = 10**16
AMOUNTS = (8, 11, 15, 21, 31)
MAX_CENTERS = 6


def separated(left, right):
    x, y, r = left
    u, v, s = right
    return (x - u) ** 2 + (y - v) ** 2 >= (r + s) ** 2


def available_disks(current, fixed, others, frame, shrink):
    left, right, bottom, top = frame
    x, y, radius = current
    original = (x, y, min(radius, clearance(x, y, fixed, frame)))
    centers = {}
    for u, v in propose_centers(current, fixed + others, frame, isolate=True):
        xx, yy = (Fraction(round(c * CENTER_GRID), CENTER_GRID) for c in (u, v))
        if left <= xx <= right and bottom <= yy <= top:
            centers[xx, yy] = clearance(xx, yy, fixed, frame)
    ranked = sorted(centers.items(), key=lambda row: row[1], reverse=True)[:MAX_CENTERS]
    choices = [original]
    for (u, v), cap in ranked:
        choices.append((u, v, cap))
        choices.append((u, v, min(cap, clearance(u, v, fixed + others, frame))))
    if original[2] > shrink:
        choices.append((x, y, original[2] - shrink))
    return tuple(dict.fromkeys(circle for circle in choices if circle[2] > 0))


def topology(disks, cluster, fixed, frame, shrink, seed):
    all_options = []
    groups = []
    original = []
    for i in cluster:
        neighbors = [disks[j] for j in cluster if j != i]
        options = available_disks(disks[i], fixed, neighbors, frame, shrink)
        if not options:
            return None
        first = len(all_options)
        all_options.extend(options)
        groups.append((tuple(range(first, len(all_options))), 1, 1))
        original.append(first)
    choices = tuple(all_options)
    conflicts = []
    for left, right in combinations(groups, 2):
        for i in left[0]:
            for j in right[0]:
                if not separated(choices[i], choices[j]):
                    conflicts.append((i, j))
    hint = (
        tuple(original)
        if valid_selection(len(choices), original, conflicts, groups)
        else None
    )
    weights = tuple(int(r * RADIUS_RANK_SCALE) for x, y, r in choices)
    result = select_topology(
        weights,
        conflicts=conflicts,
        groups=groups,
        incumbent=hint,
        seed=seed,
        budget=Fraction(1, 100),
    )
    if result is None:
        return None
    trial = list(disks)
    for index, i in zip(result.selected, cluster, strict=True):
        trial[i] = choices[index]
    return tuple(trial)


def run(parent, seed, budget, *, frames, check):
    @cache
    def certify(disks):
        try:
            return check(disks)
        except ValueError:
            return None

    def propose(disks, rng):
        cluster = cluster_indices(disks, rng.randrange(len(disks)), rng.randrange(2, 6))
        fixed = [row for i, row in enumerate(disks) if i not in cluster]
        shrink = Fraction(rng.randrange(1, 9), 10 ** rng.choice(AMOUNTS))
        chosen = None
        best = certify(disks)
        for frame in frames(disks, fixed, shrink):
            trial = topology(disks, cluster, fixed, frame, shrink, rng.randrange(2**31))
            if trial is None:
                continue
            score = certify(trial)
            if score is not None and score > best:
                chosen, best = trial, score
        return chosen

    return search_batches(
        tuple(parent),
        seed=seed,
        budget=budget,
        batch_size=4,
        shortlist=3,
        propose=propose,
        estimate=lambda batch: [certify(x) for x in batch],
        certify=certify,
        maximize=True,
    )


def main(description, *, frames, check, read_circles):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--budget", type=int, default=128)
    args = parser.parse_args()
    if args.budget < 0 or not 0 <= args.seed < 2**31:
        parser.error("expected a nonnegative budget and a seed below 2**31")
    try:
        parent = read_circles(args.parent)
        result = run(parent, args.seed, args.budget, frames=frames, check=check)
        gain = result.score - check(parent)
        if gain:
            for disk in result.witness:
                print(*disk)
        else:
            sys.stdout.buffer.write(args.parent.read_bytes())
    except (ImportError, OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"invalid packing or proposal setup: {error}\n")
    print(
        f"{result.proposals} proposals, {result.shortlisted} checked, "
        f"{result.accepted} accepted. Exact radius gain: {gain}",
        file=sys.stderr,
    )
