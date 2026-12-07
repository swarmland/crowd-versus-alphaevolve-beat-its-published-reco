"""Verify symmetry-seeded CMA-ES comparisons against the novelty-KKT witnesses."""
from pathlib import Path

from verify_hybrid_benchmarks import Benchmark, run_cli

CMA = Benchmark("cma", "symmetry_search.py", Path("runs/novelty"),
                "novelty", "novelty", Path("runs/cma"))


if __name__ == "__main__":
    run_cli(CMA)
