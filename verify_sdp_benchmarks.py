"""Verify SDP and rational polishing comparisons against exact MILP witnesses."""
from pathlib import Path

from verify_hybrid_benchmarks import Benchmark, run_cli

SDP = Benchmark(
    "sdp", "sdp_search.py", Path("runs/milp"), "milp", "milp", Path("runs/sdp"),
    strict_problems=frozenset({"square-26", "rectangle-21", "heilbronn-13", "autoconvolution"}),
)


if __name__ == "__main__":
    run_cli(SDP)
