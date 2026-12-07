# Signed step-function upper bound for C3

| Objective | Published upper bound (2025) | Certified upper bound |
| --- | ---: | ---: |
| Minimize the maximum absolute autoconvolution divided by squared integral | 1.4688 | 3715322969584991087200 / 2529560809151404739283 |

Run from the repository root with Python 3 (standard library only).

    python3 problems/autoconvolution/verify.py
    python3 -m unittest discover -s problems/autoconvolution -v

The certificate gives 150 exact decimal heights of a real step function on equal bins in the interval from −1/4 to 1/4, extended by zero elsewhere. For n bins, the bin width is w = 1/(2n). The convolution of two bin indicators is a triangular hat with peak w. Summing the hats gives a piecewise linear function whose interior knot values are w times the discrete autoconvolution coefficients. The endpoints are zero. Thus the maximum absolute value is w times the largest coefficient magnitude. The squared integral is w² times the squared sum of the heights. Dividing yields the ratio computed by the checker. Each witness with a nonzero integral gives an upper bound on the best universal constant.

The notation follows [AlphaEvolve, Problem 6.4(a)](https://arxiv.org/html/2511.02864v3#S6.Thmtheorem4). Its own upper bound is 1.4688 for the maximum absolute autoconvolution. The same paper reports 1.4557 for the objective in Problem 6.4(b). See [VERIFY.md](../../VERIFY.md) for the exact standalone verification of the 1,200-bin witness.

The checker accepts an optional certificate path. Tests cover a one-bin function, a dominating negative convolution coefficient, reversal, rescaling and zero mass.

Data from Novikov et al. (2025), [AlphaEvolve companion notebook, signed construction in B.3](https://github.com/google-deepmind/alphaevolve_results/blob/4226acbf237ff9ad10ba7673a2af127a2d8a5971/mathematical_results.ipynb). Copyright 2025 Google DeepMind Technologies Limited. The decimals are reformatted as one height per line under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The new code uses the project MIT license.

## A stronger 150-bin witness

The new integer heights in improved-heights.txt certify an upper bound of 48740133509840790428977600 / 33333333333326666666666667, below 1.462205. The comparison is against the exact published B.3 witness above. This search started from the attributed 2025 construction, normalized its heights to sum to one, and used bounded linear programming steps on the linearized convolution coefficients. Each accepted update improved the exact objective after rounding the heights to multiples of 10⁻¹³. Scale invariance allows those final heights to be stored as integers.

    python3 problems/autoconvolution/compare.py
    python3 -m unittest discover -s problems/autoconvolution -v

The comparison requires Python 3.9 or later and uses only the standard library. In addition to the direct convolution, it clears denominators and encodes the signed integer heights as a polynomial evaluated at an odd radix larger than twice the squared sum of their absolute values. Squaring this integer and decoding its centered digits recovers all convolution coefficients. This audit checks both witnesses and rejects a tie, a wrong reference score, or a candidate above the stated target. The target refers specifically to the Novikov et al. 2025 benchmark.

### Rerun the optional search

The search uses NumPy and SciPy. The verifier and comparison command above need only the standard library. From the repository root, with NumPy 2.5.5 and SciPy 1.18.1 installed in a separate environment, run:

    OPENBLAS_NUM_THREADS=1 python3 problems/autoconvolution/search.py > candidate-heights.txt
    python3 problems/autoconvolution/compare.py --candidate candidate-heights.txt

The search writes integer heights to standard output and the exact score to standard error. It accepts a proposed step only after integer arithmetic confirms a strict improvement over the previous best. Floating-point optimizer choices can vary by platform. The comparison command checks the resulting certificate directly.

### Run a short search in CI

The exact search is a deterministic standard-library alternative. At each iteration it proposes a mass-preserving transfer between two bins using the signed gradient of the largest convolution coefficient. It checks the full objective exactly and halves the trial step after a failed move.

    python3 problems/autoconvolution/search.py --method exact --iterations 24 > candidate.txt
    python3 problems/autoconvolution/compare.py --any-improvement --candidate candidate.txt

The short run exercises the search and the strict acceptance gate. The stronger bundled witness remains the comparison command's default. Without `--any-improvement`, the command also requires a certificate below 1.462205. Both acceptance modes require two exact scoring methods to agree. Heights are written to stdout and the search's score appears on stderr. The optional LP search also accepts `--iterations`. The regression suite runs the short standard-library search and checks valid, tied, inferior, and malformed candidates.

### Seeded mass-transfer search

Starting from the bundled strong witness, each seeded run proposes a floating-point transfer between two bins. The rounded integer transfer preserves the sum of the heights and is retained only if it reduces the exact maximum-convolution ratio. The final score has to agree with the independent signed-radix result.

    python3 problems/autoconvolution/seeded_search.py --seed 1 --budget 128 > candidate.txt
    python3 problems/autoconvolution/compare.py --candidate candidate.txt
    python3 parallel_search.py autoconvolution --seeds 1 2 3 --budget 128 --workers 3

The parallel runner compares every feasible result to the stronger bundled score before selecting a seed. Its digest covers the raw integer heights.

### Refine an archived signed witness

The refiner clears denominators in an explicit parent, keeping the ratio unchanged. It makes the requested number of seeded transfer proposals and up to 24 additional exact transfer attempts. The final integer witness must have matching direct and signed-radix scores. Both stages retain only strict improvements.

    python3 problems/autoconvolution/refine.py --parent runs/autoconvolution-winner.txt --seed 1 --budget 32 > candidate.txt
    python3 problems/autoconvolution/compare.py --candidate candidate.txt
    python3 elite_search.py autoconvolution --checkpoint local/autoconvolution.json --generations 2

### Hybrid signed-peak refinement

This solver estimates the gradients of the largest signed convolution coefficients. It projects their weighted gradient into mass-preserving directions. A bounded LP minimizes the predicted maximum absolute coefficient along a direction. The solver first scales the parent heights by 1000 to allow finer integer moves without changing the objective. Rounded transfers preserve the rescaled mass, and exact direct and radix computations certify the result.

    python3 problems/autoconvolution/hybrid.py --parent runs/evolution/autoconvolution-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/autoconvolution/compare.py --candidate candidate.txt

### Destroy and repair a signed block

Transfer a small integer amount between two bins in a seeded eight-bin block on a scratch copy. Repair the signed peaks with positive-curvature QP steps. The reported parent changes only after a strict improvement passes both direct and signed-radix certificate checks.

    python3 problems/autoconvolution/repair.py --parent runs/hybrid/autoconvolution-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/autoconvolution/compare.py --candidate candidate.txt

### Rational peak KKT polishing

The polisher forms the normalized coefficient values and derivatives from exact integer convolutions. It uses a finer integer mass grid and an exact KKT-certified proposal along a mass-preserving direction. The signed-radix computation independently confirms each accepted exact score. A seeded basin hop can start from a small balanced transfer.

    python3 basin_hop.py autoconvolution --parent runs/repair/autoconvolution-best.txt --seed 1 --hops 3 --budget 16 > candidate.txt
    python3 problems/autoconvolution/compare.py --candidate candidate.txt

### Reversal-seeded covariance and active refinement

A signed reversal seeds an equivalent convolution witness without changing its exact score. Mirrored CMA-ES ranks two mass-preserving directions in a signed-peak model, and rational branch-and-bound supplies a local active-set proposal. Quantization keeps the fine-grid mass fixed. A strict gain requires agreement between the direct and radix checkers.

    python3 problems/autoconvolution/symmetry_search.py --parent runs/novelty/autoconvolution-best.txt --seed 1 --budget 128 > candidate.txt
    python3 problems/autoconvolution/compare.py --candidate candidate.txt

### MAP-Elites search with mass-preserving peak crossings

Run from the repository root.

```sh
python3 problems/autoconvolution/map_search.py --parent runs/cma/autoconvolution-best.txt --seed 1 --budget 128 > convolution-map.txt
python3 problems/autoconvolution/compare.py --candidate convolution-map.txt
```

The search partitions proposals by estimated peak location and the sign
pattern of each height profile. A global sign flip orients the initial mass
positively. A mass-preserving integer direction makes
each active convolution coefficient quadratic in the line parameter.
Interval Newton locates sign-bracketed peak crossings. The proposal model
compares these crossings with endpoints and stationary points.
The direct and signed radix methods independently certify archive scores.
The pinned run reduces the CMA score by the exact amount
`697375610657314159522227299498429814648653/3333340000002666665333332700000066666700000000000000000000`.

### Mixed-integer signed peak models and contact homotopy

Run from the repository root.

```sh
python3 problems/autoconvolution/milp_search.py --parent runs/map/autoconvolution-best.txt --seed 1 --budget 128 > convolution-milp.txt
python3 problems/autoconvolution/compare.py --candidate convolution-milp.txt
```

The mixed-integer model selects one of four integer directions of zero mass
using affine models of the dominant signed coefficients. Homotopy uses
the full quadratic peak equations. The accepted profile has positive
signed mass and matches the direct and radix scores.
The pinned run reduces the exact MAP-Elites score by
`674717714626944458484535383356042266804508228199167/333334000000266666533333270000006666670000000000000000000000000000`.

## Finer-grid signed constructions

The refined search doubles the number of bins from 150 to 300, 600,
and 1,200. Repeating each height in its two sub-bins preserves the
underlying step function. At each subsequent search stage, the optimizer
can redistribute mass between the two halves independently.
The new witnesses use the maximum absolute continuous autoconvolution
of the extended step function. The direct and signed-radix checks agree
on every witness.

| Bins | Exact upper bound |
| ---: | ---: |
| 300 | [32850221452443545344364150550360900/22500000000000018300000000000003721](fine-heights-300.txt) |
| 600 | [175054808134503881437849459352087200/120000000000000147600000000000045387](fine-heights-600.txt) |
| 1,200 | [131237751150858926327003944389054300/90000000000000118200000000000038809](fine-heights-1200.txt) |

The 1,200-bin bound is approximately 1.45819723501. The exact margin
below AlphaEvolve's published 1.4688 bound is
`596405530713279553222534756876689162/56250000000000073875000000000024255625`,
about 0.010602765. The exact margin below its companion witness is
`2405195270272232777484479889070152153460526908673077900/227660472823626725529557641696138352976042356866526833947`,
about 0.010564835. These comparisons use the maximum-absolute objective
defined in [AlphaEvolve, Problem 6.4(a)](https://arxiv.org/html/2511.02864v3#S6).

The certificate checker uses the Python standard library.

```sh
python3 problems/autoconvolution/finer_grid.py --parent problems/autoconvolution/fine-heights-600.txt --candidate problems/autoconvolution/fine-heights-1200.txt
python3 -m unittest discover -s problems/autoconvolution -p 'test_finer_grid.py' -v
```

The optional search uses smooth signed peak objectives with increasing
powers as proposal models. The exact scorer retains the best integer
witness from those proposals. The 300-bin command below was run with
NumPy 2.5.5 and SciPy 1.18.1. Supply the 300-bin and then the 600-bin
witness as `--parent` to replay the subsequent grid doublings.

```sh
OPENBLAS_NUM_THREADS=1 python3 problems/autoconvolution/finer_grid.py --search --seed 3 --restarts 3 --iterations 500 > fine-heights-300.txt
```

### Continue the search at 2,400 bins

Starting with the 1,200-bin witness, two seeded restarts on another doubled
grid yielded the [2,400-bin certificate](fine-heights-2400.txt).
The exact standalone check and historical margins are in
[VERIFY.md](../../VERIFY.md#2400-bin-continuation).

~~~sh
OPENBLAS_NUM_THREADS=1 python3 problems/autoconvolution/finer_grid.py --parent problems/autoconvolution/fine-heights-1200.txt --search --seed 3 --restarts 2 --iterations 500 > fine-heights-2400.txt
python3 problems/autoconvolution/finer_grid.py --parent problems/autoconvolution/fine-heights-1200.txt --candidate problems/autoconvolution/fine-heights-2400.txt
~~~

### Fixed-parent SDP signed-peak benchmark

```sh
python3 problems/autoconvolution/sdp_search.py --parent runs/milp/autoconvolution-best.txt --seed 1 --budget 128 > convolution-sdp.txt
python3 problems/autoconvolution/compare.py --candidate convolution-sdp.txt
python3 verify_published_margins.py --candidate autoconvolution convolution-sdp.txt
```

The model rounds contact gradients for groups of heights and projects
every trial direction to zero net mass. The rational step search
scores the full signed profile by exact radix arithmetic and
independently verifies accepted outcomes by direct convolution.
The 150-bin internal difference from the MILP parent is
`390483933322789914640568697555323765382296160826609534880219/1111113333334222221777777566666688888900000000000000000000000000000000000`
and is negligible at the scale of the objective. The larger-grid
historical comparison is checked independently in
[VERIFY.md](../../VERIFY.md#2400-bin-continuation).

### Continue to 4,800 and 9,600 bins

The next two doublings produce the
[4,800-bin witness](fine-heights-4800.txt) and the
[9,600-bin witness](fine-heights-9600.txt). The larger search uses FFTs
to form floating-point proposal coefficients and gradients.
[VERIFY.md](../../VERIFY.md#4800-bin-and-9600-bin-continuation) records the
standalone checker, exact source margins, and fresh-clone commands.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 problems/autoconvolution/finer_grid.py --parent problems/autoconvolution/fine-heights-2400.txt --search --seed 3 --restarts 1 --iterations 500 > fine-heights-4800.txt
OPENBLAS_NUM_THREADS=1 python3 problems/autoconvolution/finer_grid.py --parent fine-heights-4800.txt --search --fft --seed 3 --restarts 1 --iterations 350 > fine-heights-9600.txt
~~~

### 19,200-bin signed certificate

The [19,200-bin witness](fine-heights-19200.txt) gives an exact upper
bound of approximately **1.45768550091** for the signed maximum-absolute
objective of Problem 6.4(a), where lower is better.
[VERIFY.md](../../VERIFY.md#19200-bin-continuation) gives the exact
published and companion margins, the optional FFT proposal command,
and the standalone direct and byte-packed verification commands.

## Multi-resolution continuation at 150 bins

From the repository root, run:

```sh
python3 problems/autoconvolution/multires_search.py --parent runs/sdp/autoconvolution-best.txt --seed 1 --budget 128 > signed-multires.txt
python3 verify_published_margins.py --candidate autoconvolution signed-multires.txt
```

The search holds the number of bins at 150 and uses exact rational
enclosures for crossings of the active quadratic peak models. Each
accepted candidate has positive signed mass, and the direct and radix
integer convolution scores must agree. Lower absolute peak divided
by squared mass is better for Problem 6.4(a).

The fixed run reduces the SDP fixture's bound by
`146982111130071455287750252462790092224720522170949619485492676711801/10482201257870020960167712893081970650000000000000000000000000000000000000000000000`,
a negligible internal change of about `1.40221e-17`. The exact margin
to AlphaEvolve's published **1.4688** is
`10993346500003279005769109778072617792633999821882158108945260930291818521835597176359/1666670000001333332666666350000033333350000000000000000000000000000000000000000000000000000`.
The command also prints the margin to the exact 150-bin companion.
The finer-grid construction establishes the stronger historical
upper bound of about **1.45768550091**, with exact margins and a standalone
checker in [VERIFY.md](../../VERIFY.md#19200-bin-continuation).
[AlphaEvolve, Problem 6.4(a)](https://arxiv.org/html/2511.02864v3#S6.Thmtheorem4)

EinsteinArena Appendix A.5 uses the absolute value of the maximum of the
convolution, which is Problem 6.4(b). The maximum of the absolute
convolution in Problem 6.4(a) supplies the historical comparison here.
[EinsteinArena, Appendix A.5](https://arxiv.org/html/2606.10402v2#A1.SS5)

### Compact witnesses initialized from Weill's certificate

The 6,400-bin witness certifies an upper bound of approximately
**1.45162770481** for Problem 6.4(a), where lower is better. The 400-bin
witness gives approximately **1.45376022104**. Both start from exact
averages of Charles Weill's stronger 102,400-bin construction, followed
by full-grid reoptimization. The pinned source, the standalone exact
checks, and the exact historical margins are in
[VERIFY.md](../../VERIFY.md#compact-signed-witnesses-initialized-from-weills-construction).

## Two-parameter signed peak repairs at 150 bins

Run from the repository root with the optional SymPy 1.14.0 proposal
dependency.

```sh
python3 problems/autoconvolution/lns_search.py --parent runs/multires/autoconvolution-best.txt --seed 1 --budget 128 > signed-lns.txt
python3 verify_published_margins.py --candidate autoconvolution signed-lns.txt
```

The two repair directions each have zero signed mass. Every active
signed convolution coefficient is quadratic in the two perturbation
parameters. Exact Gröbner elimination proposes crossing intervals
where three such peaks agree. After rational rounding, the total
signed mass is restored and both integer scorers certify the full
objective.

The fixed 150-bin replay lowers its parent by exactly
`6546875499308956723398557673111946142606115362400904484259005074266979/555556666667111110888888783333344444450000000000000000000000000000000000000000000000000`,
a negligible internal change of approximately `1.17844e-17`. The
exact margin below AlphaEvolve's printed **1.4688** is
`687084156250206165399725481558924249269188697357536620455709258312829456178176248581/104166875000083333291666646875002083334375000000000000000000000000000000000000000000000`.
The standalone 6,400-bin certificate remains the stronger project
comparison for this objective. [AlphaEvolve, Problem 6.4(a)](https://arxiv.org/html/2511.02864v3#S6.Thmtheorem4)
[Compact signed witness verification](../../VERIFY.md#compact-signed-witnesses-initialized-from-weills-construction)

### Inverse-spectrum refinement

The same-grid FFT proposal search lowers the 6,400-bin compact
bound to about **1.45149211641**. Refining a doubled grid gives about
**1.45143758519** with 12,800 bins. See
[VERIFY.md](../../VERIFY.md#inverse-spectrum-refinement-of-the-compact-signed-witnesses)
for exact margins, source ancestry and standalone reproduction.
