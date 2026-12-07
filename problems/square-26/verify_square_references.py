"""Read pinned circle coordinates as data and compare strict square witnesses."""

import argparse
import ast
from csv import DictReader
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path

from verify import check

DEEP_MIND_DIGEST = "17c22f7da7e7d32fd92689fcc294931d24a1fdb3f9a8fa3333b9acf4b3165ebb"
GOTHER_DIGEST = "a9005c0502870c08e8be5d3da5c4c2ed7af8ead7800d3fa39270a670470b224c"


def pinned_bytes(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"source digest mismatch for {path.name}")
    return raw


def newest_deepmind(path):
    raw = pinned_bytes(path, DEEP_MIND_DIGEST)
    code = "".join(json.loads(raw)["cells"][6]["source"])

    def read_number(node):
        if isinstance(node, ast.List):
            return [read_number(value) for value in node.elts]
        return Fraction(ast.get_source_segment(code, node))

    values = {assignment.targets[0].id: read_number(assignment.value.args[0])
              for assignment in ast.parse(code).body}
    return [(*point, radius) for point, radius in
            zip(values["centers_26"], values["radii_26"], strict=True)]


def gother_labs(path):
    raw = pinned_bytes(path, GOTHER_DIGEST)
    return [tuple(Fraction(row[field]) for field in ("x", "y", "radius"))
            for row in DictReader(StringIO(raw.decode("ascii")))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deepmind_notebook", type=Path)
    parser.add_argument("gother_csv", type=Path)
    args = parser.parse_args()
    try:
        deepmind = check(newest_deepmind(args.deepmind_notebook))
        gother = check(gother_labs(args.gother_csv))
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f"verification failed: {error}\n")
    print(f"Current public DeepMind notebook (strict radius sum) = {deepmind}")
    print(f"Göther Labs exact reference (strict radius sum) = {gother}")
    print(f"Exact Göther Labs margin over that notebook = {gother-deepmind}")


if __name__ == "__main__":
    main()
