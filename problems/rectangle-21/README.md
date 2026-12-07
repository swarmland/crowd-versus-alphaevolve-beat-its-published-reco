# Packing 21 circles in a rectangle of perimeter four

| Objective | Published lower bound (2025) | Certified radius sum |
| --- | ---: | ---: |
| Maximize the sum of 21 radii | 2.365 | 236583213341676313 / 100000000000000000 |

From the repository root, run the following with Python 3 (standard library only).

    python3 problems/rectangle-21/verify.py
    python3 -m unittest discover -s problems/rectangle-21 -v

Each line gives the exact decimal x, y and radius of a disk. The verifier calculates four extrema of the closed disks to obtain an axis-aligned bounding rectangle. Its width plus height is 24999999600440313 / 12500000000000000, so one can enlarge it to perimeter four. Each radius is positive, and the squared distance between every pair of centers is at least the squared sum of their radii. Thus the exact radius sum is achievable. The verifier accepts an optional certificate path. Tests check a duplicate disk, a radius of zero, a perimeter violation, and a feasible packing with insufficient radius sum.

Data from Novikov et al. (2025), [AlphaEvolve companion notebook, B.13](https://github.com/google-deepmind/alphaevolve_results/blob/4226acbf237ff9ad10ba7673a2af127a2d8a5971/mathematical_results.ipynb). Copyright 2025 Google DeepMind Technologies Limited. The certificate is distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), preserving the decimal literals and row order in whitespace-separated text. The new code uses the project MIT license.
