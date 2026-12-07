# Packing 26 circles in the unit square

| Objective | Published lower bound (2025) | Certified radius sum |
| --- | ---: | ---: |
| Maximize the sum of 26 radii | 2.635 | 65896568910342453 / 25000000000000000 |

From the repository root, run the following with Python 3 (standard library only).

    python3 problems/square-26/verify.py
    python3 -m unittest discover -s problems/square-26 -v

Each row gives x, y, radius. The verifier treats the decimal literals as exact rationals. A disk lies in the unit square when its positive radius is at most the distance from its center to each wall. For every unordered pair the squared center distance must be at least the squared sum of the radii. Exact tangencies are admissible. A feasible packing establishes a lower bound on the maximum. Supply an alternate file as the verifier's first argument to test another candidate.

The certificate comes from Novikov et al. (2025), [AlphaEvolve companion notebook, B.12 construction 1](https://github.com/google-deepmind/alphaevolve_results/blob/4226acbf237ff9ad10ba7673a2af127a2d8a5971/mathematical_results.ipynb). Copyright 2025 Google DeepMind Technologies Limited. Coordinates and radii are reproduced under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), reformatted into whitespace-separated triples. The new code uses the project MIT license.

## Search for larger radii

The search visits the disks in certificate order and tries increasing each radius by 10⁻ᵖ at each integer power from 1 through the requested limit. A trial is kept only when the enlarged disk stays inside the square and has disjoint interiors with every other disk. The centers stay fixed.

    python3 problems/square-26/search.py --finest-power 18 > candidate.txt
    python3 problems/square-26/check_candidate.py candidate.txt
    python3 problems/square-26/check_candidate.py problems/square-26/grown-circles.txt

The default run reproduces [grown-circles.txt](grown-circles.txt), derived from the B.12 witness above. Its exact radius sum is 1317931470551293503 / 500000000000000000 (2.635862941102587006), an increase of 92344444443 / 500000000000000000 over that exact historical witness. The checker evaluates all pair and wall inequalities before requiring strict improvement. Each output triple may use either exact decimal or rational coordinates. The derived witness retains the source attribution above.

## Seeded center and radius search

The seeded solver starts from `grown-circles.txt`. Each trial selects a disk and perturbs its center, using floating-point distances to propose a new radius. After rounding to a rational grid of step 10⁻¹², the moved disk must satisfy exact wall and pair checks and strictly increase its radius.

    python3 problems/square-26/seeded_search.py --seed 1 --budget 128 > candidate.txt
    python3 problems/square-26/check_candidate.py candidate.txt
    python3 parallel_search.py square-26 --seeds 1 2 3 --budget 128 --workers 3

## Refine an archived packing

The local refiner starts from an explicit parent certificate. It makes the requested number of seeded center proposals, then tries exact rational radius increases at up to 18 precision levels. All accepted changes preserve unit-square containment and disjoint interiors. A budget of zero revalidates and returns the parent.

    python3 problems/square-26/refine.py --parent runs/square-26-winner.txt --seed 1 --budget 32 > candidate.txt
    python3 problems/square-26/check_candidate.py candidate.txt
    python3 elite_search.py square-26 --checkpoint local/square-26.json --generations 2

## Hybrid clearance search

For one selected disk, the hybrid solver combines the gradients of nearby walls and neighbors. It chooses a center step and radius using a bounded LP over affine clearance estimates. It rounds the result to rational coordinates and requires exact containment, disjoint interiors, and a strictly larger radius.

    python3 problems/square-26/hybrid.py --parent runs/evolution/square-26-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/square-26/check_candidate.py candidate.txt

## Destroy and repair local disk clusters

Shrink two nearby disks on a scratch copy and repair their neighborhood with quadratic-regularized clearance steps. The fully repaired packing must improve the exact radius sum of the original witness and pass the full wall and pair checks.

    python3 problems/square-26/repair.py --parent runs/hybrid/square-26-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/square-26/check_candidate.py candidate.txt

## High-precision KKT basin polishing

The polisher evaluates disk-to-wall and disk-to-disk clearances at 70-digit Decimal precision. It rationalizes the directional model, solves an exact KKT-checked subproblem and rounds to a 10⁻²⁴ grid. Exact containment and disjointness determine whether a proposal may be kept. A basin hop can temporarily loosen a local pair of disks while the archive preserves the best certified packing.

    python3 basin_hop.py square-26 --parent runs/repair/square-26-best.txt --seed 1 --hops 3 --budget 16 > candidate.txt
    python3 problems/square-26/check_candidate.py candidate.txt

## Dihedral-seeded covariance search

Seed an equivalent packing with exact square rotations and reflections. Mirrored CMA-ES ranks nearby disk centers by wall and neighbor clearance. The high-precision active-set model uses rational branch and bound to propose a revised radius and position. The exact square and disjointness checks gate each replacement.

    python3 problems/square-26/symmetry_search.py --parent runs/novelty/square-26-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/square-26/check_candidate.py candidate.txt

### MAP-Elites search with certified disk clearances

Run from the repository root.

```sh
python3 problems/square-26/map_search.py --parent runs/cma/square-26-best.txt --seed 1 --budget 128 > square-map.txt
python3 problems/square-26/verify.py square-map.txt
```

The proposal model moves one center at a time. Close disk and wall counts
define the behavior cells. An exact lower enclosure of each potentially
limiting pair's contact distance supplies the trial radius. The search rounds
the radius downward and checks every wall and pair before archive admission.
The pinned run increases the radius sum by
`9800347758019943641/500000000000000000000000000000` over the CMA parent.

### Mixed-integer center rays and rational contact homotopy

Run from the repository root.

```sh
python3 problems/square-26/milp_search.py --parent runs/map/square-26-best.txt --seed 1 --budget 128 > square-milp.txt
python3 problems/square-26/verify.py square-milp.txt
```

An exact mixed-integer model compares eight bounded center rays using
the local affine wall and disk clearances. Homotopy tracks the affine
contact roots of possibly limiting pairs to their squared-distance
equations. The search rounds contact distances downward and checks the
squared inequalities and four walls before saving a move.
The pinned run increases the MAP-Elites radius sum by
`381985629952794666810229/25000000000000000000000000000000000`.

### Fixed-parent SDP contact benchmark

```sh
python3 problems/square-26/sdp_search.py --parent runs/milp/square-26-best.txt --seed 1 --budget 128 > square-sdp.txt
python3 problems/square-26/verify.py square-sdp.txt
python3 verify_published_margins.py --candidate square-26 square-sdp.txt
```

Near-contact wall and disk gradients set the SDP moment objective.
Rounded signs propose center moves. A rational grid evaluates each
trial using downward-rounded exact pair clearances, and the
certificate checker verifies every pair and all walls. The pinned
internal radius-sum difference is exactly
`25114249178048617244417543407/10000000000000000000000000000000000000000`
over the MILP witness. This difference is negligible for the radius sum.
The last command reports the separate exact AlphaEvolve margins.

## Multi-resolution cluster continuation

Run from the repository root using the standard library.

```sh
python3 problems/square-26/multires_search.py --parent runs/sdp/square-26-best.txt --seed 1 --budget 128 > square-multires.txt
python3 problems/square-26/verify.py square-multires.txt
python3 verify_published_margins.py --candidate square-26 square-multires.txt
```

The search translates one to three disks together, then recomputes a
conservative radius from each wall and every surrounding disk. The distance
bound rounds a square root down on a rational grid. Exact acceptance
checks every wall and all 325 pairs for every retained packing.

The seed-1 budget-128 run raises the sum of radii by the exact fraction
`1034612553857159128931821797582542074727/200000000000000000000000000000000000000000000000`
against the pinned SDP fixture, a negligible improvement of about
`5.17306e-9`. Larger sums are better. The margin to AlphaEvolve's
published **2.635** is
`172644022410359649412836067591980450682074727/200000000000000000000000000000000000000000000000`. The margin to the exact companion witness is
`92739670735649412836067591980450682074727/200000000000000000000000000000000000000000000000`.
[AlphaEvolve, Appendix B.12](https://arxiv.org/html/2506.13131v1#A2.SS12)

## Cluster repairs with exact tangencies

```sh
python3 problems/square-26/lns_search.py --parent runs/multires/square-26-best.txt --seed 1 --budget 128 > square-lns.txt
python3 problems/square-26/verify.py square-lns.txt
python3 verify_published_margins.py --candidate square-26 square-lns.txt
```

The bounded search loosens groups of two to five disks. Rational
elimination gives the possible centers of selected pair and wall
contacts. Each proposed center is rounded to a fixed rational grid.
Its radius is rounded down from the exact wall and pair clearance,
and the full packing is tested. With `--vectorized`, NumPy ranks each
batch's shortlist. Acceptance uses the same exact geometry checker.

The fixed scalar replay gives a negligible gain over the project
multiresolution parent of
`81842839164211911616190260130596879669299/200000000000000000000000000000000000000000000000`
(about `4.09214e-7`). The exact margins to AlphaEvolve's printed 2.635
and the 2025 companion witness are
`86362932624761930662226128926055523780872013/100000000000000000000000000000000000000000000000`
and
`87291254949930662226128926055523780872013/100000000000000000000000000000000000000000000000`,
respectively. The replay's total radius, approximately
**2.63586362933**, is below the newer exact references that follow.

### Recheck the stronger public square reference

Göther Labs' strict 26-circle witness has exact radius sum
`26359830849176077831865694854434817303966767982744748577457711298607038493344723396767997365079/10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000`.
It credits Juan José Fernández Morales and is reproduced under the
zero-tolerance contract. The repository's fixed-benchmark replays
use the earlier multi-resolution project fixture. These tiny local
gains and the stronger external reproduction are reported separately.
[Göther Labs' result and exact contract](https://www.gotherlabs.com/results/circle-packing-26-unit-square/)
[Immutable certificate archive](https://zenodo.org/records/22060172)

The 2025 paper prints **2.635**, and its companion coordinates give
**2.63586275641369812** as exact decimals. DeepMind's newer public
verification notebook, pinned at `c426949`, gives
**2.63598113491760831** as an exact decimal sum and its geometry passes
the same strict checker. The external Göther witness exceeds that
newer strict witness by approximately **0.00000195**. The exact margin is
`19499999994731865694854434817303966767982744748577457711298607038493344723396767997365079/10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000`.
[AlphaEvolve 2025, Appendix B.12](https://arxiv.org/html/2506.13131v1#A2.SS12)
[DeepMind's pinned verification notebook](https://github.com/google-deepmind/alphaevolve/blob/c42694909d50f92cb01c2d50916f022b1c7e74d1/maths/circle_packing/verification.ipynb)

To check the external references without running their code, fetch
their pinned sources and run our strict checker on the coordinates:

```sh
scratch=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/google-deepmind/alphaevolve/c42694909d50f92cb01c2d50916f022b1c7e74d1/maths/circle_packing/verification.ipynb -o "$scratch/deepmind.ipynb"
curl -fsSL https://zenodo.org/api/records/22060172/files/juan-fernandez-gotherlabs/circle-packing-tolerance-audit-v1.2.1.zip/content -o "$scratch/gother.zip"
unzip -p "$scratch/gother.zip" '*/data/certificates/exact.csv' > "$scratch/gother.csv"
python3 problems/square-26/verify_square_references.py "$scratch/deepmind.ipynb" "$scratch/gother.csv"
```

## CP-SAT disk choices with exact radius roots

For clusters of two to five disks, the search isolates positive radius
roots for three-disk, two-disk-and-wall, and disk-and-two-wall contacts.
Rational centers and conservative clearances generate a finite set of
choices. CP-SAT chooses one option for each moving disk and excludes
overlaps using exact squared distances. The existing checker rechecks
every wall and all 325 pairs in the full packing.

Seed 1 and budget 128 produce 10 shortlisted proposals and 8 accepted
moves. The exact radius sum is
`2635863629332018586162930510493892997669779249187/1000000000000000000000000000000000000000000000000`.
The fixed SIMD-LNS gain is
`5770966856308249204632442431970529057/1000000000000000000000000000000000000000000000000`,
about 5.77e-12 and negligible.

The exact margins over AlphaEvolve's [printed 2.635](https://arxiv.org/html/2506.13131v1#A2.SS12)
and its original companion, respectively, are
`863629332018586162930510493892997669779249187/1000000000000000000000000000000000000000000000000` and
`872918320466162930510493892997669779249187/1000000000000000000000000000000000000000000000000`.
The pinned newer DeepMind result and Göther Labs result above both give
larger exact radius sums.

```sh
python3 -m pip install ortools==9.15.6755
python3 problems/square-26/topology_search.py --parent runs/lns/square-26-best.txt --seed 1 --budget 128 > square-topology.txt
cmp square-topology.txt runs/topology/square-26-best.txt
python3 -I problems/square-26/verify.py square-topology.txt
python3 verify_published_margins.py --candidate square-26 square-topology.txt
```
