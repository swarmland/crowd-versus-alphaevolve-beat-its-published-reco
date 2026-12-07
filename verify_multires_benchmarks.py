"""Verify multi-resolution searches against the exact SDP witnesses."""
from pathlib import Path

from verify_hybrid_benchmarks import Benchmark, run_cli
from verify_scoreboard import PROBLEMS

MULTIRES = Benchmark(
    "multires", "multires_search.py", Path("runs/sdp"), "sdp", "sdp", Path("runs/multires"),
    strict_problems=frozenset(problem.folder for problem in PROBLEMS),
    exact_replay=True,
)


if __name__ == "__main__":
    run_cli(MULTIRES)
