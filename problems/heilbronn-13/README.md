# Heilbronn triangles in a unit-area convex region, 13 points

| Objective | AlphaEvolve 2025 lower bound | Certified score |
| --- | ---: | ---: |
| Maximize the smallest triangle area | 0.0309 | 504422057374594636888420448453 / 16304873344104718091327257943260 |

From the repository root, run with Python 3 and its standard library.

    python3 problems/heilbronn-13/verify.py
    python3 -m unittest discover -s problems/heilbronn-13 -v

Each certificate line gives an exact decimal coordinate pair. The checker constructs the convex hull using a monotone chain. It computes twice the hull area by the shoelace formula and all 286 doubled triangle areas by determinants. The smallest triangle divided by the hull area gives the area of that triangle after scaling the hull to unit area. This realizes the claimed lower bound. An optional argument selects a different points file. Tests check affine invariance including an orientation reversal, a zero-area triangle, a collapsed hull and duplicate points.

Data from Novikov et al. (2025), [AlphaEvolve companion notebook, B.10 construction 1](https://github.com/google-deepmind/alphaevolve_results/blob/4226acbf237ff9ad10ba7673a2af127a2d8a5971/mathematical_results.ipynb). Copyright 2025 Google DeepMind Technologies Limited. Decimal pairs have been reformatted as plain text under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The new code uses the project MIT license.

## Search exact coordinate moves

For each power from 1 through the requested limit, the search visits the points in order and tries adding or subtracting 10⁻ᵖ along either coordinate. A move is kept only if it improves the exact smallest triangle area after normalizing by the hull area. The search clears denominators so the determinant calculations use integers.

    python3 problems/heilbronn-13/search.py --finest-power 18 > candidate.txt
    python3 problems/heilbronn-13/check_candidate.py candidate.txt
    python3 problems/heilbronn-13/check_candidate.py problems/heilbronn-13/improved-points.txt

The default run reproduces [improved-points.txt](improved-points.txt) from the B.10 witness. It certifies a normalized area of 630527571738211577814941165842435 / 20381091679155835765820455182920848, strictly above the exact source-witness score. The checker takes rational or decimal planar coordinates and recomputes the hull and every triangle before requiring a strict gain. The derived witness retains the source attribution above.

## Seeded coordinate search

The seeded solver moves a randomly selected point by a floating-point displacement and rounds the proposal to a 10⁻¹² rational grid. It recomputes the exact normalized area using all triangles and the hull before accepting any move. A candidate must strictly improve the current exact score to be kept.

    python3 problems/heilbronn-13/seeded_search.py --seed 1 --budget 128 > candidate.txt
    python3 problems/heilbronn-13/check_candidate.py candidate.txt
    python3 parallel_search.py heilbronn-13 --seeds 1 2 3 --budget 128 --workers 3

## Refine an archived configuration

The refiner validates an explicit parent, makes the requested number of seeded point proposals, then tries exact coordinate moves at up to 18 precision levels. Each retained move improves the normalized area calculated from the full exact hull and triangle list. A budget of zero revalidates and returns the original configuration.

    python3 problems/heilbronn-13/refine.py --parent problems/heilbronn-13/improved-points.txt --seed 1 --budget 32 > candidate.txt
    python3 problems/heilbronn-13/check_candidate.py candidate.txt
    python3 elite_search.py heilbronn-13 --checkpoint local/heilbronn.json --generations 2

## Hybrid triangle and hull search

The hybrid solver computes gradients for the signed determinants and the current hull. It uses the quotient rule to form affine estimates for the normalized area of every triangle. A bounded LP chooses a trial length along a weighted near-active gradient. An exact full area calculation decides whether to keep the quantized motion, including when the hull or limiting triangle has changed.

    python3 problems/heilbronn-13/hybrid.py --parent runs/evolution/heilbronn-13-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/heilbronn-13/check_candidate.py candidate.txt

## Destroy and repair limiting triangles

Perturb two vertices of a smallest-area triangle on a scratch parent, then repair the configuration with positive-curvature steps on the normalized-area gradient model. The solver keeps a full candidate only after exact recomputation of the hull and all triangle areas confirms a strict gain over the original.

    python3 problems/heilbronn-13/repair.py --parent runs/hybrid/heilbronn-13-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/heilbronn-13/check_candidate.py candidate.txt

## Rational KKT basin polishing

The polisher evaluates determinant and hull quotient derivatives in rational arithmetic. It solves the bounded proposal with exact active-set KKT checks, and rounds displacements to a fixed 10⁻²⁴ grid so repeated hops do not multiply denominators. Every final candidate is evaluated with a full exact hull and triangle check.

    python3 basin_hop.py heilbronn-13 --parent runs/repair/heilbronn-13-best.txt --seed 1 --hops 3 --budget 16 > candidate.txt
    python3 problems/heilbronn-13/check_candidate.py candidate.txt

## Affine-seeded covariance and branch refinement

An exact planar shear or axis swap preserves normalized triangle area. Mirrored CMA-ES ranks proposals in a small subspace using a rational first-order objective model. An additional branch-and-bound step refines the active model along the rational gradient. After grid rounding, exact hull and triangle calculations determine the score.

    python3 problems/heilbronn-13/symmetry_search.py --parent runs/novelty/heilbronn-13-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/heilbronn-13/check_candidate.py candidate.txt

### MAP-Elites search with exact active triangle crossings

Run from the repository root.

```sh
python3 problems/heilbronn-13/map_search.py --parent runs/cma/heilbronn-13-best.txt --seed 1 --budget 128 > heilbronn-map.txt
python3 problems/heilbronn-13/verify.py heilbronn-map.txt
```

The search maps hull size, the number of nearly minimal triangles, and the
index band of the limiting triangle. It chooses rational repair rays using
active normalized-area gradients. Interval Newton encloses changes in the
limiting triangle along each ray. The predicted minimum area uses the
current hull's moving area. Exact admission reconstructs the hull and measures
all 286 triangles in the actual trial. The pinned seed strictly improves the
CMA parent, with a normalized-area gain of approximately `8.10e-15`.
The search prints the exact rational gain.

### Mixed-integer triangle models and contact homotopy

Run from the repository root.

```sh
python3 problems/heilbronn-13/milp_search.py --parent runs/map/heilbronn-13-best.txt --seed 1 --budget 128 > heilbronn-milp.txt
python3 problems/heilbronn-13/verify.py heilbronn-milp.txt
```

An exact mixed-integer program compares affine lower envelopes of the
nearly limiting triangles along four rational repair rays. Homotopy
corrects an affine crosspoint using the full quadratic determinant
difference. The final trial uses a fixed dyadic step grid, and the
verifier reconstructs the hull and checks all 286 triangles. The pinned
run increases the MAP-Elites area ratio by approximately `1.38e-15`.
The search prints the exact rational gain.

### Fixed-parent SDP triangle benchmark

```sh
python3 problems/heilbronn-13/sdp_search.py --parent runs/milp/heilbronn-13-best.txt --seed 1 --budget 128 > heilbronn-sdp.txt
python3 problems/heilbronn-13/verify.py heilbronn-sdp.txt
python3 verify_published_margins.py --candidate heilbronn-13 heilbronn-sdp.txt
```

A contact moment model uses near-minimal triangle gradients to round
perturbations of a rational repair direction. The step search uses
exact candidate scores with the reconstructed convex hull and all
286 triangles. The pinned run prints its exact rational difference
from the MILP witness. Its approximate value, `6.11e-18`, is
negligible at the scale of the normalized area. The separate margin
command reports the comparisons to the AlphaEvolve paper and the
exact source witness.

## Multi-resolution triangle repair

From the repository root, run:

```sh
python3 problems/heilbronn-13/multires_search.py --parent runs/sdp/heilbronn-13-best.txt --seed 1 --budget 128 > heilbronn-multires.txt
python3 problems/heilbronn-13/verify.py heilbronn-multires.txt
python3 verify_published_margins.py --candidate heilbronn-13 heilbronn-multires.txt
```

The continuation varies coupled repair directions and individual coordinate
steps at descending rational scales. It uses rational interval roots for
crossings of active quadratic area models. Acceptance recomputes the convex
hull and checks all 286 triangles with exact rational coordinates.

The seed-1 budget-128 run gives a negligible internal gain of about
`2.15297e-18` against the pinned SDP fixture. The objective is the
minimum triangle area divided by the convex hull area, so a larger
value is better. The exact checker prints the full rational margins
against AlphaEvolve's published **0.0309** and its exact companion
witness. They are approximately `3.68890e-5` and `3.38366e-12`,
respectively. [AlphaEvolve, Appendix B.10](https://arxiv.org/html/2506.13131v1#A2.SS10)

## Batched point repairs and exact active-area elimination

Run from the repository root with the optional SymPy 1.14.0 proposal
dependency.

```sh
python3 problems/heilbronn-13/lns_search.py --parent runs/multires/heilbronn-13-best.txt --seed 1 --budget 128 > heilbronn-lns.txt
python3 problems/heilbronn-13/verify.py heilbronn-lns.txt
python3 verify_published_margins.py --candidate heilbronn-13 heilbronn-lns.txt
```

The search varies coupled point groups along two exact rational
directions. Signed area determinants are quadratic in the repair
parameters. Exact Gröbner elimination brackets solutions of the
active equalities. The neighborhoods also include bounded rational
steps. Every retained candidate passes a fresh convex hull and all
286 triangle checks. The fixed benchmark improves its parent by
approximately `1.91599e-16`, a negligible internal change. The commands
print the exact difference and compare it separately with the paper's
**0.0309** and its exact companion witness.
[AlphaEvolve 2025, Appendix B.10](https://arxiv.org/html/2506.13131v1#A2.SS10)

### Recheck a stronger external integer witness

Sonny's integer-lattice witness has 10 hull vertices and three interior
points. Its exact ratio is
`720521051430937727064259/23289789216265858322978277`
(approximately **0.03093720792147**). Its margin over AlphaEvolve's
printed **0.0309** is
`8665646483227048842302407/232897892162658583229782770000`.
The external result also exceeds our fixed benchmark. The coordinates
in `sonny-exact-13.txt` are unchanged integers extracted from the
`points_int` field for `n13` in the published archive. The archive is
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[Sonny's paper and integer witness](https://gocheckyourself.org/reports/paper-17/)
[Published certificate archive](https://zenodo.org/records/24571208)

```sh
python3 problems/heilbronn-13/verify.py problems/heilbronn-13/sonny-exact-13.txt
```
