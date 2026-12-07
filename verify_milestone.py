"""Run each original 2025 baseline checker and its tests from one checkout."""
import subprocess
import sys
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    for problem in ("kissing-11", "square-26", "rectangle-21", "heilbronn-13", "autoconvolution"):
        path = Path("problems") / problem
        checks = [[str(path / "verify.py")]]
        if problem == "kissing-11":
            checks.append([str(path / "audit.py")])
        if not (root / path / "test_checks.py").is_file():
            print(f"Missing regression tests for {problem}", file=sys.stderr)
            return 1
        checks.append(["-m", "unittest", "discover", "-s", str(path), "-v"])
        for args in checks:
            print(f"[{problem}] python3 {' '.join(args)}", flush=True)
            result = subprocess.run([sys.executable, "-B", *args], cwd=root)
            if result.returncode:
                print(f"Failed check for {problem} (exit {result.returncode})", file=sys.stderr)
                return 1
    print("All five historical baselines reproduced.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
