# Verify the 1,200-bin signed third autocorrelation bound

## Problem and comparison

This certificate concerns **Problem 6.4(a)**, the signed third
autocorrelation inequality. For a real function supported on
$[-1/4,1/4]$ with nonzero integral, the objective is
$\max_t |(f*f)(t)| / (\int f)^2$.
The best constant $C_3$ is the infimum of this ratio over such
functions. Every valid witness supplies an upper bound, so **lower is
better**.

The paper gives the prior human upper bound as **1.4993** and
AlphaEvolve's own improved upper bound as **1.4688** for this objective.
The same section assigns **1.4557** to Problem 6.4(b), which takes the
absolute value after maximizing the convolution. The comparison on
this branch uses Problem 6.4(a). [AlphaEvolve, Problem 6.4](https://arxiv.org/html/2511.02864v3#S6)

The 150-bin data come from the pinned [AlphaEvolve companion notebook](https://github.com/google-deepmind/alphaevolve_results/blob/4226acbf237ff9ad10ba7673a2af127a2d8a5971/mathematical_results.ipynb).

## Fresh-clone verification

```sh
git clone --single-branch --branch swarmland/finer-grid-signed-convolution https://github.com/swarmland/crowd-versus-alphaevolve-beat-its-published-reco.git verify-signed-c3
cd verify-signed-c3
git rev-parse HEAD
python3 problems/autoconvolution/verify_fine_certificate.py problems/autoconvolution/fine-heights-1200.txt --companion problems/autoconvolution/heights.txt
```

The checker is a standalone Python 3.9+ script. It imports only the
standard library. It parses all input heights as exact fractions and
clears their denominators into integers. A bin has width $w=1/(2n)$.
The continuous autoconvolution is piecewise affine with knot values
$w a_k$, where $a_k$ are the signed discrete convolution coefficients.
The support endpoints have value zero. The maximum absolute value
therefore occurs at a knot. The checker evaluates all 2,399 interior
knot coefficients exactly and divides the peak by the squared integral.
Equivalently, for the cleared heights $h_i$, it computes
$2n\max_k |\sum_{i+j=k} h_i h_j| / (\sum_i h_i)^2$.
It exits nonzero for malformed data, zero integral, a mismatched supplied
companion, or a candidate that fails to beat 1.4688.

| Item | Exact value |
| --- | --- |
| [1,200-bin certificate](problems/autoconvolution/fine-heights-1200.txt) SHA-256 | `9ba898c10498378359819630073d81ac5c5fb792f1bc9775f2a22ddaaada13d6` |
| Certified C3 upper bound | `131237751150858926327003944389054300/90000000000000118200000000000038809` |
| Margin below AlphaEvolve's published 1.4688 | `596405530713279553222534756876689162/56250000000000073875000000000024255625` |
| [150-bin AlphaEvolve companion](problems/autoconvolution/heights.txt) exact upper bound | `3715322969584991087200/2529560809151404739283` |
| Margin below that exact companion | `2405195270272232777484479889070152153460526908673077900/227660472823626725529557641696138352976042356866526833947` |

The certified bound is approximately **1.45819723501**. The exact
published-margin fraction above is approximately **0.010602765**.
These results establish the historical comparison to AlphaEvolve.

## 2,400-bin continuation

A fourth grid doubling creates new sub-bin degrees of freedom for the
same signed objective. The new witness certifies the following historical
comparison for Problem 6.4(a). Lower is better. The printed 1.4688 is
AlphaEvolve's own upper bound and 1.4993 is the cited prior human result.
[AlphaEvolve, Problem 6.4](https://arxiv.org/html/2511.02864v3#S6.Thmtheorem4)

Fresh clone and standalone check:

~~~sh
git clone --single-branch --branch swarmland/continue-signed-grid-2400 https://github.com/swarmland/crowd-versus-alphaevolve-beat-its-published-reco.git verify-signed-c3-2400
cd verify-signed-c3-2400
git rev-parse HEAD
python3 -I problems/autoconvolution/verify_fine_certificate.py problems/autoconvolution/fine-heights-2400.txt --bins 2400 --companion problems/autoconvolution/heights.txt
~~~

The checker evaluates the 4,799 signed knot coefficients with exact
integers after clearing rational denominators. The independent
direct and signed-radix checker is also available through
[the finer-grid command](problems/autoconvolution/finer_grid.py).

| Item | Exact value |
| --- | --- |
| [2,400-bin certificate](problems/autoconvolution/fine-heights-2400.txt) SHA-256 | 2aca948265785c1f6ea3f63737b7f65c44a9c2f92bf628a7dc9fe8dfa24b9563 |
| Certified upper bound | 233261334368330338404937103953124000/160000000000000045600000000000003249 |
| Margin below AlphaEvolve's published 1.4688 | 1091666019793580357714310029300482582/100000000000000028500000000000002030625 |
| Margin below the exact AlphaEvolve companion | 4402945425108677061049200427605539582976373762672220800/404729729464224873633252897304064329847868932913997930467 |
| Margin below the 1,200-bin result | 4520090987676168828021888979942800142165490167759231748003248104700/14400000000000023016000000000011891770000000002153722200000000126090441 |

The upper bound is approximately **1.45788333980**. The exact margin below
AlphaEvolve's published result is approximately **0.01091666020**.

## 4,800-bin and 9,600-bin continuation

These are exact historical comparisons for the same signed maximum-absolute
objective in Problem 6.4(a). A valid function supplies an upper bound,
so a smaller value is stronger. AlphaEvolve published 1.4688 after the
prior human bound of 1.4993. [AlphaEvolve, Problem 6.4](https://arxiv.org/html/2511.02864v3#S6.Thmtheorem4)

~~~sh
git clone --single-branch --branch swarmland/fft-signed-grid-9600 https://github.com/swarmland/crowd-versus-alphaevolve-beat-its-published-reco.git verify-signed-c3-9600
cd verify-signed-c3-9600
git rev-parse HEAD
python3 -I problems/autoconvolution/verify_fine_certificate.py problems/autoconvolution/fine-heights-4800.txt --bins 4800 --companion problems/autoconvolution/heights.txt
python3 -I problems/autoconvolution/verify_fine_certificate.py problems/autoconvolution/fine-heights-9600.txt --bins 9600 --companion problems/autoconvolution/heights.txt
~~~

The floating-point FFT is used during the optional proposal search.
The standalone checker reads every height as an exact rational number
and evaluates every coefficient after clearing denominators.
For the larger witness that is 19,199 signed knot coefficients.
The direct and signed-radix checks in the repository independently
recover the same exact objective.

| Item | Exact value |
| --- | --- |
| [4,800-bin certificate](problems/autoconvolution/fine-heights-4800.txt) SHA-256 | befa2f0cb12c28f7b0c06562ec4ef68d47f9bce4f18944dbf520e81f54e03ddb |
| 4,800-bin upper bound | 8396681801413492587968882601336268800/5759999999999998939200000000000048841 |
| 4,800-bin margin below AlphaEvolve's published 1.4688 | 39753874116566158705048374164876836038/3599999999999999337000000000000030525625 |
| 4,800-bin margin below AlphaEvolve's exact companion | 160343093039155647734002898219557958787545695473682664800/14570270260712088614911973652189976114873079763758871321003 |
| [9,600-bin certificate](problems/autoconvolution/fine-heights-9600.txt) SHA-256 | 30c8fb856589abaa1b7f3f20a313d85d7e103a5ae9642a5646e9077b7780ef93 |
| 9,600-bin upper bound | 134346029884442956555889671243641676800/92160000000000160492800000000069872881 |
| 9,600-bin margin below AlphaEvolve's published 1.4688 | 636611322223299484959355472788095304758/57600000000000100308000000000043670550625 |
| 9,600-bin margin below AlphaEvolve's exact companion | 2567712816183047550709950049476712726809697054245036488800/233124324171393866748618310974747288500062499814330757084323 |

The 9,600-bin bound is approximately **1.45774772010**. The exact margin
below AlphaEvolve's printed bound is approximately **0.01105227990**.

## 19,200-bin continuation

The 19,200-bin certificate concerns AlphaEvolve's signed third
autocorrelation **Problem 6.4(a)**. It minimizes
$\max_t\lvert(f*f)(t)\rvert/(\int f)^2$ for real functions supported on
$[-1/4,1/4]$ with nonzero integral. Each valid function gives an upper
bound on $C_3$, so lower is better. AlphaEvolve reported **1.4688** after
the prior human upper bound of **1.4993**.
[AlphaEvolve, Problem 6.4](https://arxiv.org/html/2511.02864v3#S6.Thmtheorem4)

### Fresh-clone check

```sh
git clone --single-branch --branch swarmland/byte-packed-signed-convolution-19200 https://github.com/swarmland/crowd-versus-alphaevolve-beat-its-published-reco.git verify-signed-c3-19200
cd verify-signed-c3-19200
git rev-parse HEAD
python3 -I problems/autoconvolution/verify_fine_certificate.py problems/autoconvolution/fine-heights-19200.txt --bins 19200 --companion problems/autoconvolution/heights.txt
python3 -I problems/autoconvolution/verify_fine_certificate.py problems/autoconvolution/fine-heights-19200.txt --bins 19200 --companion problems/autoconvolution/heights.txt --packed
```

Both standard-library methods clear all denominators and compute every
one of the 38,399 interior knot coefficients using integers. The direct
method accumulates symmetric index pairs. The packed method chooses
a byte-aligned radix $B>2\lVert h\rVert_1^2$ for the cleared heights
$h_i$. The coefficients of $\big(\sum_i h_iB^i\big)^2$ have magnitude
at most $\lVert h\rVert_1^2$ before carries. Removing the preceding
borrow from each byte-aligned digit and taking the unique centered
representative recovers the exact signed coefficient. The checks
agree on the peak index, exact score, and both comparison margins.

| Item | Exact value |
| --- | --- |
| [19,200-bin certificate](problems/autoconvolution/fine-heights-19200.txt) SHA-256 | `218fbeadf1b1941075d20e3872a7b48a8eb641b955fb790cfc97167e2897c51b` |
| Certified $C_3$ upper bound | `2388271924696662743360448746757817344/1638400000000000806400000000000099225` |
| Margin below AlphaEvolve's published 1.4688 | `455249882583461026996781331058209942/40960000000000020160000000000002480625` |
| Margin below the exact 150-bin companion | `45906091058779416514299731366772521442034348230171895648/4144432429713663564679103699693032753482488048135255355675` |
| Margin below the preceding 9,600-bin bound | `9394782626626629260823722474360960507580195021044374040342238283431936/150994944000000337269227520000253045698150400072270389318400006933136617225` |

The bound is approximately **1.45768550091**. The published comparison is
approximately **0.01111449909**. The reduction from the previous grid
is approximately **0.00006221919**.

The optional proposal search uses NumPy 2.5.5 and SciPy 1.18.1 on the
tested system. It uses FFTs for proposals and exact integers for
acceptance:

```sh
OPENBLAS_NUM_THREADS=1 python3 problems/autoconvolution/finer_grid.py --parent problems/autoconvolution/fine-heights-9600.txt --search --fft --seed 3 --factor 2 --restarts 1 --iterations 500 --powers 1024 4096 16384 65536 262144 1048576 > signed-19200-rerun.txt
cmp signed-19200-rerun.txt problems/autoconvolution/fine-heights-19200.txt
```

## Compact signed witnesses initialized from Weill's construction

These witnesses address the same Problem 6.4(a),
$\max_t\lvert(f*f)(t)\rvert/(\int f)^2$, on $[-1/4,1/4]$.
Lower is better. The comparison uses **1.4688**, AlphaEvolve's own upper
bound for this objective after the human bound of **1.4993**.
[AlphaEvolve, Problem 6.4](https://arxiv.org/html/2511.02864v3#S6.Thmtheorem4)

The starting point is Charles Weill's 102,400-bin construction.
The source's decimal literals specify binary64 values. The linked
verifier rounds the literals to those values using rational
round-to-nearest, ties-to-even. It then checks all 204,799 integer knots.
The source is pinned by commit and SHA-256
`391cc726acbab3a7f4216dedab2ec5dd74cb797dc12189966dac11a0dee31e2d`.
[Weill's pinned certificate](https://github.com/cweill/c1d-upper-bound/tree/7889e938c7ceff997bddf643f018c06719b867b2)

For the compact witnesses, successive groups of equal size are
replaced by their exact cell averages. The optional vectorized FFT
search reoptimizes all remaining heights. The exact byte-packed scorer
decides acceptance. The full-resolution source achieves
`513655524515252183593642627316297728000/353926313748615382700541734286037793169`
and gives the stronger bound at approximately **1.45130640069**.
Our compact 6,400-bin witness yields **1.45162770481**. It uses one
third as many cells as the earlier project witness and lowers its
bound by exactly
`406531814996815969541586418286487361989794532894083429784707127600994304/67108864000000105822289920000059630823014400014123826662400001195447023225`.

### Fresh-clone verification

```sh
git clone --single-branch --branch swarmland/compact-weill-seeded-signed-certificates https://github.com/swarmland/crowd-versus-alphaevolve-beat-its-published-reco.git verify-compact-c3
cd verify-compact-c3
git rev-parse HEAD
folder=problems/autoconvolution
for bins in 400 800 1600 3200 6400; do
    python3 -I "$folder/verify_fine_certificate.py" "$folder/weill-seeded-$bins.txt" --bins "$bins" --companion "$folder/heights.txt"
    python3 -I "$folder/verify_fine_certificate.py" "$folder/weill-seeded-$bins.txt" --bins "$bins" --companion "$folder/heights.txt" --packed
done
```

| Bins | Exact upper bound | Exact margin below AlphaEvolve's 1.4688 |
| ---: | --- | --- |
| [400](problems/autoconvolution/weill-seeded-400.txt) | `2326016353663508023317244467939344/1600000000000002000000000000000625` | `24063646336494914282755532061574/1600000000000002000000000000000625` |
| [800](problems/autoconvolution/weill-seeded-800.txt) | `2323531669488609985616860975907968/1600000000000000400000000000000025` | `663708262784765047578475602301718/40000000000000010000000000000000625` |
| [1,600](problems/autoconvolution/weill-seeded-1600.txt) | `3716865332206886191144854387106220800/2560000000000000137600000000000001849` | `27039167370696256851266008058613697382/1600000000000000086000000000000001155625` |
| [3,200](problems/autoconvolution/weill-seeded-3200.txt) | `929122127198000803974334151601943200/639999999999999902400000000000003721` | `6818670501249407919241155248788915878/399999999999999939000000000000002325625` |
| [6,400](problems/autoconvolution/weill-seeded-6400.txt) | `59458670788927336522879613049940249600/40960000000000044428800000000012047841` | `439610756920455458838641843798403918038/25600000000000027768000000000007529900625` |

### Source reproduction and optional proposal replay

The source check uses the standard library. Repeating the optional
search uses NumPy 2.5.5 and SciPy 1.18.1 on the tested system.

```sh
scratch=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/cweill/c1d-upper-bound/7889e938c7ceff997bddf643f018c06719b867b2/c1d_n102400_1.4513064007.json -o "$scratch/weill.json"
python3 "$folder/verify_external_signed.py" "$scratch/weill.json"
for bins in 400 800 1600 3200 6400; do
    OPENBLAS_NUM_THREADS=1 python3 "$folder/compact_external_seed.py" "$scratch/weill.json" --bins "$bins" --optimize > "$scratch/replay-$bins.txt"
    cmp "$scratch/replay-$bins.txt" "$folder/weill-seeded-$bins.txt"
done
```

## Inverse-spectrum refinement of the compact signed witnesses

These certificates address the signed maximum-absolute objective in
Problem 6.4(a). Their upper bounds are better when smaller. AlphaEvolve's
own published bound is **1.4688**, following the human bound of **1.4993**.
[AlphaEvolve, Problem 6.4](https://arxiv.org/html/2511.02864v3#S6.Thmtheorem4)

The start is the project's 6,400-bin compact result initialized from
Charles Weill's attributed 102,400-bin witness. In each proposal,
a clipped inverse spectrum rescales Fourier modes for the FFT
optimizer. The zero-frequency weight is fixed at one. All retained
changes are decided by exact integer coefficients. One run keeps the
same grid, and a second exactly lifts the refined witness to twice as
many bins before further search. Weill's stronger full-resolution
certificate remains approximately **1.45130640069**.
[Weill's pinned certificate](https://github.com/cweill/c1d-upper-bound/tree/7889e938c7ceff997bddf643f018c06719b867b2)

### Fresh-clone exact verification

```sh
git clone --single-branch --branch swarmland/spectral-signed-grid-refinement https://github.com/swarmland/crowd-versus-alphaevolve-beat-its-published-reco.git verify-spectral-c3
cd verify-spectral-c3
git rev-parse HEAD
folder=problems/autoconvolution
for bins in 6400 12800; do
    python3 -I "$folder/verify_fine_certificate.py" "$folder/spectral-heights-$bins.txt" --bins "$bins" --companion "$folder/heights.txt"
    python3 -I "$folder/verify_fine_certificate.py" "$folder/spectral-heights-$bins.txt" --bins "$bins" --companion "$folder/heights.txt" --packed
done
```

| Bins | Exact upper bound | Exact margin below AlphaEvolve's 1.4688 |
| ---: | --- | --- |
| [6,400](problems/autoconvolution/spectral-heights-6400.txt) | `59453117088313674003681116800151334400/40960000000000116774400000000083229129` | `443081819804060946598501999981820340422/25600000000000072984000000000052018205625` |
| [12,800](problems/autoconvolution/spectral-heights-12800.txt) | `2378035339582571502131427015548317184/1638399999999988856320000000018948609` | `17779112760882581269618115299696583062/1023999999999993035200000000011842880625` |

| Comparison | Exact difference |
| --- | --- |
| Gain of spectral 6,400 over the prior compact 6,400 | `227479577139918606328087641392860877109827339644074776092908423461568000/1677721600000006602883072000009090691153920005104649730585601002731312760489` |
| Gain of spectral 12,800 over spectral 6,400 | `3659528190054540166097959077166646514449672514299847298242879733796864/67108863999999734878044159999611201083801601285233666554881577076222831561` |
| Remaining gap from spectral 12,800 to Weill's stronger 102,400 | `76070336612873038238441157401094185256587565163542198836308827540164096/579872872445727498974983583290682839289209908544542947889248024301982251921` |

The fixed-resolution gain is approximately **0.00013558839**. The
12,800-bin bound is approximately **1.45143758519**, a margin of
approximately **0.01736241481** below AlphaEvolve.

The optional proposal replay uses NumPy 2.5.5 and SciPy 1.18.1 on the
tested system. The standalone checks use only the standard library.

```sh
scratch=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 "$folder/spectral_search.py" --parent "$folder/weill-seeded-6400.txt" --factor 1 --iterations 500 > "$scratch/6400.txt"
cmp "$scratch/6400.txt" "$folder/spectral-heights-6400.txt"
OPENBLAS_NUM_THREADS=1 python3 "$folder/spectral_search.py" --parent "$scratch/6400.txt" --factor 2 --iterations 500 > "$scratch/12800.txt"
cmp "$scratch/12800.txt" "$folder/spectral-heights-12800.txt"
```
