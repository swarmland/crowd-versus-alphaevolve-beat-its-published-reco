"""Merge compatible exact elite archives into a new resumable checkpoint."""
import argparse
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import sys

from elite_search import initial_witness, load_checkpoint, lock_checkpoint, ranked, save_checkpoint
from parallel_search import certify_result
from verify_scoreboard import PROBLEMS

PROBLEM_BY_NAME = {problem.folder: problem for problem in PROBLEMS}
COMPATIBILITY = ("problem", "trials", "budget", "minimize", "initial_sha256")


def read_archive(path):
    settings = json.loads(path.read_text())["settings"]
    problem = PROBLEM_BY_NAME[settings["problem"]]
    if settings["minimize"] is not problem.threshold.startswith("≤"):
        raise ValueError(f"{path}: objective direction differs from {problem.folder}")
    start = initial_witness(problem).read_bytes()
    if settings["initial_sha256"] != sha256(start).hexdigest():
        raise ValueError(f"{path}: source witness differs from {problem.folder}")

    integers = ("seed", "trials", "budget", "capacity")
    if any(type(settings[field]) is not int for field in integers):
        raise ValueError(f"{path}: invalid archive settings")
    if min(settings["trials"], settings["capacity"]) < 1 or settings["budget"] < 0:
        raise ValueError(f"{path}: invalid archive settings")

    generation, elites = load_checkpoint(path, settings, partial(certify_result, problem))
    return settings, generation, elites


def merge(paths, seed=None, capacity=None):
    checkpoints = [read_archive(path) for path in paths]
    first = checkpoints[0][0]
    for path, (settings, _, _) in zip(paths, checkpoints):
        if any(settings[field] != first[field] for field in COMPATIBILITY):
            raise ValueError(f"{path}: incompatible archive settings")

    settings = {
        "problem": first["problem"],
        "seed": seed if seed is not None else min(config["seed"] for config, _, _ in checkpoints),
        "trials": first["trials"],
        "budget": first["budget"],
        "capacity": capacity if capacity is not None else max(config["capacity"] for config, _, _ in checkpoints),
        "minimize": first["minimize"],
        "initial_sha256": first["initial_sha256"],
    }
    generation = max(generation for _, generation, _ in checkpoints)
    elites = ranked(
        [elite for _, _, candidates in checkpoints for elite in candidates],
        settings["capacity"], settings["minimize"],
    )
    return settings, generation, elites


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, help="Set the continuation seed. Defaults to the smallest input seed.")
    parser.add_argument("--capacity", type=int, help="Set archive capacity. Defaults to the largest input capacity.")
    parser.add_argument("inputs", type=Path, nargs="+")
    args = parser.parse_args()
    if len(args.inputs) < 2 or (args.capacity is not None and args.capacity < 1):
        parser.error("merge requires at least two inputs and positive capacity")

    settings, generation, elites = merge(args.inputs, args.seed, args.capacity)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with lock_checkpoint(args.output):
        if args.output.exists():
            raise ValueError(f"output already exists: {args.output}")
        save_checkpoint(args.output, settings, generation, elites)
    print(f"Merged {settings['problem']} archives at generation {generation}; "
          f"kept {len(elites)} exact elites; continuation seed {settings['seed']}.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, AttributeError, KeyError, TypeError, ValueError) as error:
        sys.exit(f"archive merge failed: {error}")
