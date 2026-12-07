# Kissing number in dimension 11

| Metric | AlphaEvolve 2025 | Reproduced |
| --- | ---: | ---: |
| Number of unit spheres touching a central unit sphere with disjoint interiors | 593 | 593 |

The certificate establishes the lower bound K(11) ≥ 593. Each of the 593 lines in centers.txt gives 11 integer coordinates of a nonzero vector. The actual unit spheres have centers at twice the normalized vectors.

From the repository root, using Python 3 and its standard library:

    python3 problems/kissing-11/verify.py
    python3 problems/kissing-11/audit.py
    python3 -m unittest discover -s problems/kissing-11 -v

The integer checker compares the smallest squared distance between two vectors (100000000000048393639962590) to the largest squared norm (100000000000016749244727635). For any pair u,v, the distance inequality implies twice their dot product is at most the smaller squared norm, hence at most the product of the lengths. The normalized vectors therefore meet at an angle of at least 60 degrees. Scaling to radius two gives pairwise center distances of at least two.

The independent decimal audit checks this angle directly for all 175,528 pairs. It accepts nonpositive dot products and squares the inequality for positive ones. Decimal traps turn any rounding into an error. Tests cover contact at exactly 60 degrees, antipodal directions, duplicates, a missing row, malformed rows, fractional coordinates, and a zero vector. To check an alternate certificate in the same format, pass its path to verify.py.

## Certificate attribution

The integer coordinates come from Novikov et al., *AlphaEvolve: A coding agent for scientific and algorithmic discovery* (2025), section B.11 of the [companion notebook](https://github.com/google-deepmind/alphaevolve_results/blob/4226acbf237ff9ad10ba7673a2af127a2d8a5971/mathematical_results.ipynb). Copyright 2025 Google DeepMind Technologies Limited. The data are distributed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). The NumPy array has been reformatted as whitespace-separated text, preserving every integer and the row order. The new verifier, audit and tests use the project MIT license.

## Search for additional directions

The search tries signed coordinate directions, seeded sums and differences of witness rows, and random integer directions. It checks the normalized angle against every previously accepted direction before adding a trial. The seed controls proposal order and the trial budget counts all proposals, including zero or duplicate directions.

    python3 problems/kissing-11/search.py --trials 512 --seed 0 > candidate.txt
    python3 problems/kissing-11/check_candidate.py candidate.txt

Search writes the candidate to stdout and reports additions or budget exhaustion on stderr. The default run finds no new directions and emits the 593-vector witness. The candidate checker reports a new lower bound only after it validates every pair and confirms the count is strictly above the exact 2025 reference of 593. Both commands use only the standard library.

## Seeded angle search

The seeded search starts from random floating-point directions and repels each near miss from its closest existing direction. It rounds each proposal to an integer vector. Exact integer angle checks against all retained directions determine whether it can extend the certificate.

    python3 problems/kissing-11/seeded_search.py --seed 1 --budget 128 > candidate.txt
    python3 problems/kissing-11/check_candidate.py candidate.txt
    python3 parallel_search.py kissing-11 --seeds 1 2 3 --budget 128 --workers 3

Use the checker's `--score-only` mode to certify a feasible direction count independently of strict improvement. The parallel report uses that mode and still requires a count above 593 to select a winner. Fixed seeds and a fixed proposal budget make the candidate generation repeatable on the same runtime.

## Refine a parent from the elite archive

The refiner spends half its proposal budget perturbing a single coordinate of an existing direction by one integer unit. It retains a change only when the direction actually changes and all of its normalized angles remain valid. The remaining budget tries to extend the new configuration. Distinct equal-count configurations can both be kept in the archive. Only an added direction improves the count.

    python3 problems/kissing-11/refine.py --parent problems/kissing-11/centers.txt --seed 1 --budget 32 > candidate.txt
    python3 problems/kissing-11/check_candidate.py --score-only candidate.txt
    python3 elite_search.py kissing-11 --checkpoint local/kissing.json --generations 2

## Hybrid angular search

The hybrid solver follows the tangent-space gradients of the closest angular constraints. A bounded LP chooses a proposal step by maximizing predicted minimum slack. Rounded integer vectors enter the configuration only after all relevant exact angles pass.

    python3 problems/kissing-11/hybrid.py --parent runs/evolution/kissing-11-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/kissing-11/check_candidate.py --score-only candidate.txt
    python3 problems/kissing-11/check_candidate.py candidate.txt

The solver reports the exact count compared with the supplied archive. Only a count above 593 passes the final strict gate.

## Destroy and repair angular neighborhoods

The repair solver removes up to three directions closest to a seeded probe and searches the vacant neighborhood using positive-curvature angular QP steps. It tries to restore removed directions after the extension search. Every new or restored direction passes the exact angle predicate, and an incomplete repair cannot replace the parent.

    python3 problems/kissing-11/repair.py --parent runs/evolution/kissing-11-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/kissing-11/check_candidate.py --score-only candidate.txt

## High-precision KKT polishing

The polisher forms angular models at 70-digit Decimal precision and solves each bounded step in rational arithmetic with an exact KKT check. A polished direction must still pass every relevant exact integer angle test. The basin runner can start with certified integer direction replacements to explore distinct equal-count configurations.

    python3 basin_hop.py kissing-11 --parent runs/evolution/kissing-11-best.txt --seed 1 --hops 3 --budget 16 > candidate.txt
    python3 problems/kissing-11/check_candidate.py --score-only candidate.txt

## Symmetry-seeded covariance and active-branch search

A signed coordinate permutation produces an exactly equivalent configuration. Mirrored diagonal CMA-ES ranks candidate directions by their largest normalized inner product. Rational branch-and-bound then refines the active angular model. An exact integer angle check decides whether the candidate adds a new direction.

    python3 problems/kissing-11/symmetry_search.py --parent runs/evolution/kissing-11-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/kissing-11/check_candidate.py --score-only candidate.txt

### MAP-Elites search with exact angular contact roots

Run from the repository root.

```sh
python3 problems/kissing-11/map_search.py --parent runs/evolution/kissing-11-best.txt --seed 1 --budget 128 > kissing-map.txt
python3 problems/kissing-11/check_candidate.py --score-only kissing-map.txt
```

The CMA milestone tied at 593 and uses the same archived integer witness.
The MAP-Elites run above ties at 593 and returns the parent byte for byte.
Angular slack and the number of substantial ray coordinates define the
behavior cells. The integer direction count dominates the exact archive
score, with exact fractional angular slack breaking ties between proposals.
The search encloses polynomial contact roots along rays toward an orthogonal
plane. It checks the signs of dot products, verifies proposed integer
additions against every incumbent, and verifies all pairs in the final witness.

### Mixed-integer angular ray selection and homotopy correction

Run from the repository root.

```sh
python3 problems/kissing-11/milp_search.py --parent runs/evolution/kissing-11-best.txt --seed 1 --budget 128 > kissing-milp.txt
python3 problems/kissing-11/check_candidate.py --score-only kissing-milp.txt
```

Each candidate ray moves away from a near angular blocker. An exact
mixed-integer affine model selects a ray among the most restrictive
positive-dot contacts. Homotopy continues binding affine roots to the
squared contact polynomial. The integer checker tests each rounded ray
against all existing directions, and the final witness is verified over
every pair. The pinned run ties the MAP-Elites parent at 593 and returns
the same raw witness.

## Structural reproduction of the published 604 construction

AlphaEvolve published 593 directions. EinsteinArena later published a
604-direction construction. This reproduction certifies an exact margin of
**604 − 593 = 11** over AlphaEvolve using the later published family.
The structural extension trials below retain 604.
See [AlphaEvolve, Appendix B.11](https://arxiv.org/html/2506.13131v1#A2.SS11)
and [EinsteinArena, Appendix B](https://arxiv.org/html/2606.10402v2#A2).

The generator finds three disjoint pair covers for the integral
496-vector backbone. It adds 108 vectors using the orthonormal frame
from EinsteinArena. Each coordinate is represented as two integers
`a b` with value `(a + b sqrt(2)) / 3`. All squared norms equal four,
so the checker compares every algebraic inner product with two using
integer arithmetic. It checks every one of the 182,106 pairs.

```sh
python3 problems/kissing-11/algebraic_604.py --verify problems/kissing-11/algebraic-604.txt
python3 problems/kissing-11/algebraic_604.py --extend > structural-candidate.txt
cmp structural-candidate.txt problems/kissing-11/algebraic-604.txt
```

The extension pass checks 5,382 further candidates in the integral
norm-four and mixed frame orbits. Its scope is those two finite families.

### Fixed-parent SDP angular insertion benchmark

Run from the repository root.

```sh
python3 problems/kissing-11/sdp_search.py --parent runs/evolution/kissing-11-best.txt --seed 1 --budget 128 > kissing-sdp.txt
python3 problems/kissing-11/check_candidate.py --score-only kissing-sdp.txt
```

The moment objective favors tangent directions with higher mean angular
slack across nearby contacts. Seeded hyperplane rounding supplies the
direction signs. Rational polishing evaluates a shortlist of angular
constraints exactly and the integer admission gate checks each rounded
direction against every existing direction. The fixed-parent run ties
the MILP witness at 593 and returns it byte for byte. The structural
604-direction reproduction has its own algebraic checker above.

## Multi-resolution search and structural obstructions

AlphaEvolve's original dimension-11 kissing bound is **593**, where a
larger count is better. The fixed SDP benchmark also has **593**. The
multi-resolution run reproduces **604**, an exact margin of **11** over
each. The 604-direction template comes from
[EinsteinArena, Appendix B](https://arxiv.org/html/2606.10402v2#A2).
AlphaEvolve's result appears in
[AlphaEvolve, Appendix B.11](https://arxiv.org/html/2506.13131v1#A2.SS11).

From the repository root, with the Python standard library:

```sh
python3 problems/kissing-11/multires_search.py --parent runs/evolution/kissing-11-best.txt --seed 1 --budget 128 --audit-pool > kissing-multires.txt
python3 problems/kissing-11/multires_search.py --verify kissing-multires.txt
cmp kissing-multires.txt problems/kissing-11/algebraic-604.txt
python3 problems/kissing-11/multires_search.py --check-replacements
python3 -I problems/kissing-11/verify_polar.py
```

The general checker accepts packed integer pairs `a b` encoding
coordinates proportional to $a+b\sqrt{2}$. It checks each squared norm
and every pair. When the dot product is positive it compares four times
its square against the product of the squared norms in $\mathbb Q(\sqrt{2})$.
The bounded search samples support-pool directions and sparse rational
perturbations at three scales. The separate audit of all 394 unmodified
pool directions finds zero additions. The fixed run retains the exact
604 template.

The replacement test considers 5,776 encodings from the signed integral
norm-four shell, mixed frame shell and support pool. Of these, 212 have
at most four conflicting incumbent directions. The assignment certifies
one actual conflicting incumbent per eligible encoding. Any two with the
same assigned incumbent conflict with each other. A compatible collection
of replacement directions therefore needs at least as many incumbent
removals as it adds. This proves that replacing at most four incumbents
with directions from the enumerated pool cannot increase the count.

### Exact obstruction to adding one arbitrary direction

The rational polar certificate covers every real direction while all
604 incumbents are fixed. Work at the packed numerator scale, where
each incumbent has norm 6. A new direction $x$ can also be normalized
to norm 6. Its dot product with every incumbent must be at most 18.
Independent sign symmetry in the first eight coordinates lets us take
those coordinates nonnegative. Put
$y_j=(\sqrt{2}/3)F_j\cdot(x_8,x_9,x_{10})$ for the three mutually
orthogonal frame rows of squared length 9. Then
$\|x\|^2=\sum_{i<8}x_i^2+\tfrac12\sum_j y_j^2$.

The axis directions imply $x_i\le3$. An integral backbone direction
formed from two of the four pairs gives a coordinate sum at most 6.
For a backbone triple of sum $A$ in layer $l$, the exact constraint is
$A+|x_{8+l}|\le6$. Since
$x_{8+l}=(F^{\mathsf T}y)_l/(3\sqrt{2})$, the rational relaxation uses
$70|(F^{\mathsf T}y)_l|+297A\le1782$, which follows from
$\sqrt{2}<99/70$ and $A\le6$. The mixed directions give
$x_i+x_j+|y_k|\le6$ for each designated pair and frame row and imply
$|y_k|\le6$. The pure frame directions give $|y_i\pm y_j|\le6$.

The certificate divides this enclosing box along rational midpoints.
The checker confirms that the 642 leaves cover the entire box. Within
each leaf it verifies a nonnegative rational combination of the linear
constraints and bounds the remaining linear term directly on the box.
The quadratic bound uses $t^2\le(l+h)t-lh$ on each interval $[l,h]$.
The largest certified squared norm across feasible leaves is at most
**179406873/5000000**, strictly below the required **36**. Thus the
fixed 604-direction configuration admits no single addition, even
outside the enumerated replacement pool. The certificate makes no
claim about configurations obtained by moving incumbents.

## Exact rotations of the relative frame

The 604-sphere construction has an integral backbone and two families
using a three-dimensional orthogonal frame. Rotate the radical parts of
the mixed and pure frame directions together while holding the integral
backbone fixed. An integer quaternion gives a rational rotation matrix,
so each rotated ray still has packed coefficients in $\mathbb Q(\sqrt2)$.

The first eight entries of any mixed ray lie in one of the four base
pairs. It overlaps a backbone triple in at most one of those coordinates.
At the packed numerator scale their cross dot product is at most
$9+3\sqrt2\max\lvert F_{ij}\rvert$. The pure frame rays have rotated
coordinates proportional to the signed sum of two frame rows, so their
cross dot product with a backbone triple is at most
$6\sqrt2\max\lvert F_{ij}\rvert$. Both are at most 18 when
$\max\lvert F_{ij}\rvert^2\le 9/2$. Contacts with all-integral rays
supported only in the first eight coordinates are unchanged. The
rotation preserves all pairwise angles among the frame rays.

From the repository root, with the Python standard library:

```sh
python3 problems/kissing-11/frame_search.py --orientation 128 1 -1 2 > rotated-604.txt
python3 problems/kissing-11/multires_search.py --verify rotated-604.txt
python3 problems/kissing-11/frame_search.py --audit
```

The bounded audit uses the identity and three nontrivial rational
quaternions. Each has 604 verified directions, exactly 11 above
AlphaEvolve's 593 and equal to the original published 604 construction.
It removes incumbent duplicates after quotienting the enumerated ray
pool by positive scaling in $\mathbb Q(\sqrt2)$. It then checks every
compatible candidate set with at most four combined incumbent blockers.

| Quaternion | Distinct non-incumbent rays tested | Rays with at most four blockers | Changed eligible ray/blocker entries against identity |
| --- | ---: | ---: | ---: |
| `(1, 0, 0, 0)` | 5524 | 104 | 0 |
| `(128, 1, -1, 2)` | 5626 | 104 | 192 |
| `(12, -1, -1, 0)` | 5624 | 166 | 194 |
| `(48, -2, -1, 0)` | 5626 | 104 | 192 |

None of these four finite replacement searches increases the count.
The audit covers these orientations and the stated pool and removal
limit. [AlphaEvolve, Appendix B.11](https://arxiv.org/html/2506.13131v1#A2.SS11)
[EinsteinArena, Appendix B](https://arxiv.org/html/2606.10402v2#A2)

## Exact replacement of whole sign orbits

The 604-packing permits independent sign flips in the first eight
coordinates. Each orbit has one representative with nonnegative entries
there. If a representative has $k$ nonzero entries on those axes, it
stands for $2^k$ distinct directions. The published configuration has
98 orbit representatives with total weight 604.

For two orbits, the largest dot product occurs when all the first-eight
coordinate signs align. Within an orbit, the largest dot product between
distinct directions comes from flipping one coordinate of least nonzero
magnitude. Both checks are exact over $\mathbb Q(\sqrt2)$. They let the
search work with weighted representatives and expand a returned packing
for an ordinary all-pairs angle check.

```sh
python3 -m unittest discover -s problems/kissing-11 -p test_orbit_search.py
python3 problems/kissing-11/orbit_search.py --max-removed 8
```

The finite pool has 1,152 distinct representatives from the integral,
mixed, and support shells and the four audited frame orientations.
There are 1,022 eligible representatives after excluding incumbents,
rejecting incompatible sign copies, and limiting individual blocker
sets to eight orbits. The audit visited 58,290 search nodes and found
no strict gain with up to eight whole incumbent orbits removed.
The search prunes any union of blockers exceeding the removal budget.
It also stops a branch if the total weight of its remaining candidates
cannot cover the weight of the already blocked incumbents.

The verified incumbent remains 604, an exact difference of 11 above
AlphaEvolve's published 593. It reproduces EinsteinArena's construction.
[AlphaEvolve, Appendix B.11](https://arxiv.org/html/2506.13131v1#A2.SS11)
[EinsteinArena, Appendix B](https://arxiv.org/html/2606.10402v2#A2)

The fixed LNS benchmark uses all eight removal slots and retains the
parent byte for byte when no strict improvement is found. Orbit
enumeration is deterministic for every seed.

```sh
python3 problems/kissing-11/lns_search.py --parent runs/multires/kissing-11-best.txt --seed 1 --budget 128 > kissing-lns.txt
cmp kissing-lns.txt runs/multires/kissing-11-best.txt
```

## Bounded CP-SAT topology search

The model assigns each sign orbit a Boolean variable and its exact
number of directions as an integer weight. Every incompatible pair is
excluded by an exact dot-product test in `Q(sqrt(6))`. The fixed run
uses all 98 incumbent orbits and 122 internally compatible alternatives,
each blocked by at most four incumbent orbits. This screening limits
the candidate pool. The solver can replace any number of incumbents
within the resulting finite graph.

With OR-Tools 9.15.6755, seed 1, and budget 128, CP-SAT reports
`OPTIMAL` on 220 orbits and 776 conflicts. The selected orbits expand
to 604 directions. An independent pairwise certificate check verifies
all 182,106 pairs. The result ties the existing SIMD-LNS witness, so the
command emits the incumbent byte for byte. The exact difference from
AlphaEvolve's [593](https://arxiv.org/html/2506.13131v1#A2.SS11) remains
11, attributable to the published [EinsteinArena construction](https://arxiv.org/html/2606.10402v2#A2).
The optimality report applies to the finite graph.

```sh
python3 -m pip install ortools==9.15.6755
python3 problems/kissing-11/topology_search.py --parent runs/multires/kissing-11-best.txt --seed 1 --budget 128 > kissing-topology.txt
cmp kissing-topology.txt runs/multires/kissing-11-best.txt
python3 -I problems/kissing-11/algebraic_604.py --verify kissing-topology.txt
```
