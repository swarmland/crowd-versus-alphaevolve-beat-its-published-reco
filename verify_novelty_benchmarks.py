"""Verify novelty-assisted KKT comparisons against the exact SQP-repair witnesses."""
from pathlib import Path

from verify_hybrid_benchmarks import Benchmark, run_cli

NOVELTY = Benchmark(
    "novelty", "basin_hop.py", Path("runs/repair"), "repair", "repair",
    Path("runs/novelty"), budget=16, hops=3, capacity=4,
)


if __name__ == "__main__":
    run_cli(NOVELTY)
