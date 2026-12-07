# Signed step-function upper bound for C3′

| Objective | Published upper bound (2025) | Certified upper bound |
| --- | ---: | ---: |
| Minimize the maximum absolute autoconvolution divided by squared integral | 1.4688 | 3715322969584991087200 / 2529560809151404739283 |

Run from the repository root with Python 3 (standard library only).

    python3 problems/autoconvolution/verify.py
    python3 -m unittest discover -s problems/autoconvolution -v

The certificate gives 150 exact decimal heights of a real step function on equal bins in the interval from −1/4 to 1/4, extended by zero elsewhere. For n bins, the bin width is w = 1/(2n). The convolution of two bin indicators is a triangular hat with peak w. Summing the hats gives a piecewise linear function whose interior knot values are w times the discrete autoconvolution coefficients. The endpoints are zero. Thus the maximum absolute value is w times the largest coefficient magnitude. The squared integral is w² times the squared sum of the heights. Dividing yields the ratio computed by the checker. Each witness with a nonzero integral gives an upper bound on the best universal constant.

The checker accepts an optional certificate path. Tests cover a one-bin function, a dominating negative convolution coefficient, reversal, rescaling and zero mass.

Data from Novikov et al. (2025), [AlphaEvolve companion notebook, signed construction in B.3](https://github.com/google-deepmind/alphaevolve_results/blob/4226acbf237ff9ad10ba7673a2af127a2d8a5971/mathematical_results.ipynb). Copyright 2025 Google DeepMind Technologies Limited. The decimals are reformatted as one height per line under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The new code uses the project MIT license.
