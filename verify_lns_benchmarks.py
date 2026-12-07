"""Verify five large-neighborhood searches against exact multiresolution witnesses."""
from pathlib import Path

from verify_hybrid_benchmarks import Benchmark, run_cli

LNS = Benchmark(
    "lns", "lns_search.py", Path("runs/multires"), "multires", "multires", Path("runs/lns"),
    strict_problems=frozenset({"square-26", "rectangle-21", "heilbronn-13", "autoconvolution"}),
    exact_replay=True,
)


if __name__ == "__main__":
    run_cli(LNS)
