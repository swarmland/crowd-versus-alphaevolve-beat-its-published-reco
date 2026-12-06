# Heilbronn triangles in a unit-area convex region, 13 points

| Objective | AlphaEvolve 2025 lower bound | Certified score |
| --- | ---: | ---: |
| Maximize the smallest triangle area | 0.0309 | 504422057374594636888420448453 / 16304873344104718091327257943260 |

From the repository root, run with Python 3 and its standard library.

    python3 problems/heilbronn-13/verify.py
    python3 -m unittest discover -s problems/heilbronn-13 -v

Each certificate line gives an exact decimal coordinate pair. The checker constructs the convex hull using a monotone chain. It computes twice the hull area by the shoelace formula and all 286 doubled triangle areas by determinants. The smallest triangle divided by the hull area gives the area of that triangle after scaling the hull to unit area. This realizes the claimed lower bound. An optional argument selects a different points file. Tests check affine invariance including an orientation reversal, a zero-area triangle, a collapsed hull and duplicate points.

Data from Novikov et al. (2025), [AlphaEvolve companion notebook, B.10 construction 1](https://github.com/google-deepmind/alphaevolve_results/blob/4226acbf237ff9ad10ba7673a2af127a2d8a5971/mathematical_results.ipynb). Copyright 2025 Google DeepMind Technologies Limited. Decimal pairs have been reformatted as plain text under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The new code uses the project MIT license.
