# Packing 21 circles in a rectangle of perimeter four

| Objective | Published lower bound (2025) | Certified radius sum |
| --- | ---: | ---: |
| Maximize the sum of 21 radii | 2.3658 | 236583213341676313 / 100000000000000000 |

From the repository root, run the following with Python 3 (standard library only).

    python3 problems/rectangle-21/verify.py
    python3 -m unittest discover -s problems/rectangle-21 -v

Each line gives the exact decimal x, y and radius of a disk. The verifier calculates four extrema of the closed disks to obtain an axis-aligned bounding rectangle. Its width plus height is 24999999600440313 / 12500000000000000, so one can enlarge it to perimeter four. Each radius is positive, and the squared distance between every pair of centers is at least the squared sum of their radii. Thus the exact radius sum is achievable. The verifier accepts an optional certificate path. Tests check a duplicate disk, a radius of zero, a perimeter violation, and a feasible packing with insufficient radius sum.

Data from Novikov et al. (2025), [AlphaEvolve companion notebook, B.13](https://github.com/google-deepmind/alphaevolve_results/blob/4226acbf237ff9ad10ba7673a2af127a2d8a5971/mathematical_results.ipynb). Copyright 2025 Google DeepMind Technologies Limited. The certificate is distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), preserving the decimal literals and row order in whitespace-separated text. The new code uses the project MIT license.

## Search for larger radii

The search keeps the centers fixed. It visits disks in certificate order at each power from 1 through the requested limit, trying a radius increase of 10⁻ᵖ. Each accepted move keeps the full bounding rectangle within perimeter four and preserves disjoint interiors.

    python3 problems/rectangle-21/search.py --finest-power 18 > candidate.txt
    python3 problems/rectangle-21/check_candidate.py candidate.txt
    python3 problems/rectangle-21/check_candidate.py problems/rectangle-21/grown-circles.txt

The default run reproduces [grown-circles.txt](grown-circles.txt). Its exact radius sum is 2365832271650096461 / 1000000000000000000 (2.365832271650096461), improving the exact B.13 witness by 138233333331 / 1000000000000000000. The strict checker takes rational or decimal triples and independently checks the full bounding rectangle, all pairs and the exact gain. The derived witness retains the source attribution above.

## Seeded center and radius search

The seeded solver starts from the exact grown certificate. Each trial displaces a center and proposes a radius using a floating-point clearance and envelope calculation. The rounded rational disk is retained only if it increases its radius, leaves the exact perimeter at most four, and has a disjoint interior from every other disk.

    python3 problems/rectangle-21/seeded_search.py --seed 1 --budget 128 > candidate.txt
    python3 problems/rectangle-21/check_candidate.py candidate.txt
    python3 parallel_search.py rectangle-21 --seeds 1 2 3 --budget 128 --workers 3

## Refine an archived packing

The local refiner starts from an explicit parent certificate. It makes the requested number of seeded center proposals, then tries exact rational radius increases at up to 18 precision levels. All accepted changes preserve the exact perimeter budget and disjoint interiors. A budget of zero revalidates and returns the parent.

    python3 problems/rectangle-21/refine.py --parent runs/rectangle-21-winner.txt --seed 1 --budget 32 > candidate.txt
    python3 problems/rectangle-21/check_candidate.py candidate.txt
    python3 elite_search.py rectangle-21 --checkpoint local/rectangle-21.json --generations 2

## Hybrid gradient and LP search

The refiner builds a perimeter-four frame around the parent using exact disk extents. It uses the wall and neighbor gradients inside that frame to solve a bounded one-direction LP for each proposed improvement. The rounded disk must still pass exact perimeter and disjointness checks before its radius can increase.

    python3 problems/rectangle-21/hybrid.py --parent runs/evolution/rectangle-21-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/rectangle-21/check_candidate.py candidate.txt

## Destroy and repair rectangle neighborhoods

Shrink two nearby disks temporarily and repair their neighborhood using a quadratic clearance model inside an exact perimeter-four frame. Preserve the original until a full exact check confirms a feasible packing with a higher radius sum.

    python3 problems/rectangle-21/repair.py --parent runs/hybrid/rectangle-21-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/rectangle-21/check_candidate.py candidate.txt

## High-precision KKT basin polishing

The polisher uses an exact perimeter-four frame and 70-digit clearance gradients. A rational KKT step supplies the proposal, and exact rational certification checks perimeter and disjointness after rounding. The basin archive retains the best exact witness across all local starts.

    python3 basin_hop.py rectangle-21 --parent runs/repair/rectangle-21-best.txt --seed 1 --hops 3 --budget 16 > candidate.txt
    python3 problems/rectangle-21/check_candidate.py candidate.txt

## Symmetry-seeded covariance and active refinement

Exact axis swaps and sign reflections supply equivalent starting configurations. Mirrored CMA-ES ranks local disk centers inside the parent-derived frame. Rational branch-and-bound over the active clearance model proposes a step, which is checked against the exact perimeter and every pair after quantization.

    python3 problems/rectangle-21/symmetry_search.py --parent runs/novelty/rectangle-21-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/rectangle-21/check_candidate.py candidate.txt

### MAP-Elites search with exact rectangular contact clearances

Run from the repository root.

```sh
python3 problems/rectangle-21/map_search.py --parent runs/cma/rectangle-21-best.txt --seed 1 --budget 128 > rectangle-map.txt
python3 problems/rectangle-21/verify.py rectangle-map.txt
```

Behavior cells use the exact frame aspect and counts of near disk and wall
contacts. Each trial fits a rational frame with perimeter four and refines
limiting squared-distance contacts using interval Newton. The verifier checks
all pairs and the exact perimeter of the resulting footprint.
The pinned run increases the radius sum over CMA by
`934280699820413971/1000000000000000000000000000000`.

### Mixed-integer aspect and center choices with contact homotopy

Run from the repository root.

```sh
python3 problems/rectangle-21/milp_search.py --parent runs/map/rectangle-21-best.txt --seed 1 --budget 128 > rectangle-milp.txt
python3 problems/rectangle-21/verify.py rectangle-milp.txt
```

The mixed-integer model compares center rays within up to three exact
perimeter-four frames. The alternative widths and heights fit the other
disks while the targeted center can move. A contact homotopy corrects near
pair clearances and the verifier checks the exact footprint and all 210
pairs. The pinned run increases the MAP-Elites radius sum by
`542121825439632615568077/12500000000000000000000000000000000`.

### Fixed-parent SDP aspect benchmark

The seeded contact model rounds center directions and selects an exact
narrower or wider frame of perimeter four. The step search raises a radius
only after exact rational clearance and footprint checks. The seed-1
budget-128 internal difference over the MILP witness is exactly
`593628933121070487428751/400000000000000000000000000000000000000`.
This difference is negligible at the scale of the radius sum.

The short seed-1 budget-16 fixture gives the following exact comparisons.

| Reference | Candidate's exact margin above it |
| --- | ---: |
| Internal MILP witness | 2296949757749911340641/5000000000000000000000000000000000000000 |
| AlphaEvolve's published 2.3658 | 161752447926695696994873832142140641/5000000000000000000000000000000000000000 |
| AlphaEvolve's exact companion witness | 1085364111045696994873832142140641/5000000000000000000000000000000000000000 |

The internal difference is approximately $4.59\times 10^{-19}$ and is
negligible. The printed gap includes the rounding in the paper's
decimal. The exact companion gap measures the difference from the
published construction itself. [AlphaEvolve, Appendix B.13](https://arxiv.org/html/2506.13131v1#A2.SS13)

~~~sh
python3 problems/rectangle-21/sdp_search.py --parent runs/milp/rectangle-21-best.txt --seed 1 --budget 16 > rectangle-sdp.txt
python3 verify_published_margins.py --candidate rectangle-21 rectangle-sdp.txt
~~~

## Multi-resolution cluster and aspect continuation

From the repository root, run:

```sh
python3 problems/rectangle-21/multires_search.py --parent runs/sdp/rectangle-21-best.txt --seed 1 --budget 128 > rectangle-multires.txt
python3 problems/rectangle-21/verify.py rectangle-multires.txt
python3 verify_published_margins.py --candidate rectangle-21 rectangle-multires.txt
```

The search moves one to three disks together and proposes nearby aspect
ratios without changing the frame perimeter. It uses algebraic
clearance bounds rounded down to a rational grid. The exact checker
reconstructs the true enclosing rectangle and verifies its perimeter
and all 210 circle pairs.

The seed-1 budget-128 run improves the archived SDP radius sum by
`3764786039396994786522258081840498297/1000000000000000000000000000000000000000000000000`,
a negligible internal improvement of about `3.76479e-12`. A larger
radius sum is better. The exact margin to AlphaEvolve's published
**2.3658** is
`32350493351608791738820679186989959340498297/1000000000000000000000000000000000000000000000000`.
The margin to the exact companion witness is
`217076588478791738820679186989959340498297/1000000000000000000000000000000000000000000000000`.
[AlphaEvolve, Appendix B.13](https://arxiv.org/html/2506.13131v1#A2.SS13)

## Batched cluster repairs with exact wall and pair contacts

From the repository root, run:

```sh
python3 problems/rectangle-21/lns_search.py --parent runs/multires/rectangle-21-best.txt --seed 1 --budget 128 > rectangle-lns.txt
python3 problems/rectangle-21/verify.py rectangle-lns.txt
python3 verify_published_margins.py --candidate rectangle-21 rectangle-lns.txt
```

The search loosens groups of two to five disks and proposes nearby
perimeter-four frames. Contact equations suggest centers where
neighbor clearances and frame walls meet. The rational checker
reconstructs the actual enclosing rectangle and tests its perimeter
and every one of the 210 circle pairs. The optional `--vectorized`
switch uses NumPy to rank the shortlist and keeps exact admission.

The fixed replay increases the multiresolution fixture's radius sum by
`6906646967123682535220886597761546293981/1000000000000000000000000000000000000000000000000`,
a negligible internal increase of about `6.90665e-9`.
The exact margins above the 2025 paper's **2.3658** and its companion
witness are
`16178699999287957710677950036793860443396139/500000000000000000000000000000000000000000000000`
and
`111991617722957710677950036793860443396139/500000000000000000000000000000000000000000000000`,
respectively. DeepMind's newer public notebook at commit `c426949`
gives a separately checked strict decimal sum of **2.36583067591083213**.
The exact margin to that notebook is
`840744583222957710677950036793860443396139/500000000000000000000000000000000000000000000000`.
[AlphaEvolve 2025, Appendix B.13](https://arxiv.org/html/2506.13131v1#A2.SS13)
[DeepMind's pinned notebook](https://github.com/google-deepmind/alphaevolve/blob/c42694909d50f92cb01c2d50916f022b1c7e74d1/maths/circle_packing/verification.ipynb)

## CP-SAT contacts across exact perimeter-four frames

For each disk cluster, the search tries the parent frame and bounded
narrower and wider frames of exact semiperimeter two. Each frame starts
from rationally isolated contact roots and contributes a separate
integer model with one choice per moving disk. All fixed and moving
disks are checked against the complete packing.

Seed 1 and budget 128 produce 14 shortlisted proposals and 12 accepted
moves. The enclosed footprint has exact perimeter
`499999999999999999999999999999999999999999999553/125000000000000000000000000000000000000000000000`.
Its width matches the SIMD-LNS footprint and its bounding height is
smaller by exactly `1647/1000000000000000000000000000000000000000000000000`.
The exact radius sum is
`1182916178701594422168528867248864839229830996177/500000000000000000000000000000000000000000000000`.
The gain over the fixed SIMD-LNS witness is
`797567105409094649414022684693800019/250000000000000000000000000000000000000000000000`,
about 3.19e-12 and negligible.

The historical [2025 printed threshold is 2.3658](https://arxiv.org/html/2506.13131v1#A2.SS13).
The exact margins over that printed threshold and the exact B.13
companion, respectively, are
`16178701594422168528867248864839229830996177/500000000000000000000000000000000000000000000000` and
`111993212857168528867248864839229830996177/500000000000000000000000000000000000000000000000`.

```sh
python3 -m pip install ortools==9.15.6755
python3 problems/rectangle-21/topology_search.py --parent runs/lns/rectangle-21-best.txt --seed 1 --budget 128 > rectangle-topology.txt
cmp rectangle-topology.txt runs/topology/rectangle-21-best.txt
python3 -I problems/rectangle-21/verify.py rectangle-topology.txt
python3 verify_published_margins.py --candidate rectangle-21 rectangle-topology.txt
```
