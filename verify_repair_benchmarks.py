"""Verify archived and fresh SQP repair comparisons against the hybrid witnesses."""
from pathlib import Path

from verify_hybrid_benchmarks import Benchmark, run_cli

REPAIR = Benchmark("repair", "repair.py", Path("runs/hybrid"), "hybrid",
                   "hybrid", Path("runs/repair"))


if __name__ == "__main__":
    run_cli(REPAIR)
