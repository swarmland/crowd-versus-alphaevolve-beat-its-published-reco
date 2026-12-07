"""Verify mixed-integer and homotopy comparisons against exact MAP-Elites witnesses."""
from pathlib import Path

from verify_hybrid_benchmarks import Benchmark, run_cli

MILP = Benchmark(
    "milp", "milp_search.py", Path("runs/map"), "map", "map", Path("runs/milp"),
    strict_problems=frozenset({"square-26", "rectangle-21", "heilbronn-13", "autoconvolution"}),
)


if __name__ == "__main__":
    run_cli(MILP)
