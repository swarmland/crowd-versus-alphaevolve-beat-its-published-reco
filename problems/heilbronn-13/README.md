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
