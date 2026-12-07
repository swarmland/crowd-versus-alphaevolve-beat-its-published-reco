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
