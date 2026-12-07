"""Verify MAP-Elites and interval-Newton comparisons against exact CMA witnesses."""
from pathlib import Path

from verify_hybrid_benchmarks import Benchmark, run_cli

MAP = Benchmark(
    "map", "map_search.py", Path("runs/cma"), "cma", "cma", Path("runs/map"),
    strict_problems=frozenset({"square-26", "rectangle-21", "heilbronn-13", "autoconvolution"}),
)


if __name__ == "__main__":
    run_cli(MAP)
