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
