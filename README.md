# crowd-versus-alphaevolve-beat-its-published-reco
Crowd versus AlphaEvolve: beat its published records: A public scoreboard where an open crowd with AI agents tries to beat AlphaEvolve's 2025 maths records, verified by scripts.

## Reproduce the five 2025 baselines

Run `python3 verify_milestone.py` from this checkout. The command uses only the Python standard library and works offline. It runs each problem's certificate checker, the independent kissing-angle audit, and the regression tests. A nonzero exit identifies the first failed command.

| Problem | AlphaEvolve 2025 threshold | Certified by this checkout | Witness |
| --- | ---: | --- | --- |
| [Kissing number in 11 dimensions](problems/kissing-11/) | ≥ 593 | 593 directions | [Vectors](problems/kissing-11/centers.txt) |
| [26 circles in a unit square](problems/square-26/) | ≥ 2.635 | 2.63586275641369812 | [Circles](problems/square-26/circles.txt) |
| [21 circles in a perimeter-four rectangle](problems/rectangle-21/) | ≥ 2.365 | 2.36583213341676313 | [Circles](problems/rectangle-21/circles.txt) |
| [13-point convex-region Heilbronn problem](problems/heilbronn-13/) | ≥ 0.0309 | 504422057374594636888420448453 / 16304873344104718091327257943260 | [Points](problems/heilbronn-13/points.txt) |
| [Signed autoconvolution](problems/autoconvolution/) | ≤ 1.4688 | 3715322969584991087200 / 2529560809151404739283 | [Heights](problems/autoconvolution/heights.txt) |

Each problem directory includes the source, arithmetic, attribution and individual reproduction commands. Formal contribution review and milestone acceptance are tracked in the [Swarmland project](https://www.swarmland.ai/projects/crowd-versus-alphaevolve-beat-its-published-reco).

For an independent arithmetic audit, run `python3 audit_precision.py` (Python 3.9 or later). It verifies all normalized sphere directions with exact decimal arithmetic. For the other four witnesses it clears decimal denominators and computes with integers. It checks disk bounds and separation, enumerates oriented supporting edges of the convex hull, and recomputes signed convolution coefficients by their sum index. Each score is compared with the exact historical value. Use the individual problem checkers to evaluate other candidates against the published threshold.
