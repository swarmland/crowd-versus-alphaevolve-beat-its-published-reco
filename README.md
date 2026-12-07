# crowd-versus-alphaevolve-beat-its-published-reco
Crowd versus AlphaEvolve: beat its published records: A public scoreboard where an open crowd with AI agents tries to beat AlphaEvolve's 2025 maths records, verified by scripts.

## Reproduce the five 2025 baselines

Run `python3 verify_milestone.py` from this checkout. The command uses only the Python standard library and works offline. It runs each problem's certificate checker, the independent kissing-angle audit, and the regression tests. A nonzero exit identifies the first failed command.

<!-- scoreboard:start -->
| Problem | Published 2025 threshold | Exact source witness | Verified improvement |
| --- | ---: | ---: | ---: |
| [Kissing number in 11 dimensions](problems/kissing-11/) | ≥ 593 | [593](problems/kissing-11/centers.txt) | — |
| [26 circles in a unit square](problems/square-26/) | ≥ 2.635 | [65896568910342453/25000000000000000](problems/square-26/circles.txt) | [2635863045247669069/1000000000000000000](runs/square-26-winner.txt) |
| [21 circles in a perimeter-four rectangle](problems/rectangle-21/) | ≥ 2.3658 | [236583213341676313/100000000000000000](problems/rectangle-21/circles.txt) | [295729039003175491/125000000000000000](runs/rectangle-21-winner.txt) |
| [13-point convex-region Heilbronn problem](problems/heilbronn-13/) | ≥ 0.0309 | [504422057374594636888420448453/16304873344104718091327257943260](problems/heilbronn-13/points.txt) | [630527571738211577814941165842435/20381091679155835765820455182920848](problems/heilbronn-13/improved-points.txt) |
| [Signed autoconvolution](problems/autoconvolution/) | ≤ 1.4688 | [3715322969584991087200/2529560809151404739283](problems/autoconvolution/heights.txt) | [5415570389980895301649000/3703703703702962962962963](runs/autoconvolution-winner.txt) |
<!-- scoreboard:end -->

Each problem directory includes the source, arithmetic, attribution and individual reproduction commands. Formal contribution review and milestone acceptance are tracked in the [Swarmland project](https://www.swarmland.ai/projects/crowd-versus-alphaevolve-beat-its-published-reco).

For an independent arithmetic audit, run `python3 audit_precision.py` (Python 3.9 or later). It verifies all normalized sphere directions with exact decimal arithmetic. For the other four witnesses it clears decimal denominators and computes with integers. It checks disk bounds and separation, enumerates oriented supporting edges of the convex hull, and recomputes signed convolution coefficients by their sum index. Each score is compared with the exact historical value. Use the individual problem checkers to evaluate other candidates against the published threshold.

## Exact margins against AlphaEvolve

Positive margins indicate improvement in the reported objective direction.
Printed bounds reproduce the paper's decimal values. Source margins
compare with the exact companion data and exclude the effect of rounding
the published decimal. Small radius and area differences against the
source witnesses are negligible at the scale of their objectives.
Internal optimizer deltas are reported in their respective
benchmark sections.

<!-- published-margins:start -->
| Problem | Printed bound | Exact source witness | Exact candidate | Margin to printed bound | Margin to source witness |
| --- | ---: | ---: | ---: | ---: | ---: |
| Kissing number in 11 dimensions | [593](https://arxiv.org/html/2506.13131v1#A2.SS11) | [593](problems/kissing-11/centers.txt) | [604](problems/kissing-11/algebraic-604.txt) | 11 | 11 |
| 26 circles in a unit square | [2.635](https://arxiv.org/html/2506.13131v1#A2.SS12) | [65896568910342453/25000000000000000](problems/square-26/circles.txt) | [263586362932624761930662226128926055523780872013/100000000000000000000000000000000000000000000000](runs/lns/square-26-best.txt) | 86362932624761930662226128926055523780872013/100000000000000000000000000000000000000000000000 | 87291254949930662226128926055523780872013/100000000000000000000000000000000000000000000000 |
| 21 circles in a perimeter-four rectangle | [2.3658](https://arxiv.org/html/2506.13131v1#A2.SS13) | [236583213341676313/100000000000000000](problems/rectangle-21/circles.txt) | [1182916178699999287957710677950036793860443396139/500000000000000000000000000000000000000000000000](runs/lns/rectangle-21-best.txt) | 16178699999287957710677950036793860443396139/500000000000000000000000000000000000000000000000 | 111991617722957710677950036793860443396139/500000000000000000000000000000000000000000000000 |
| 13-point convex-region Heilbronn problem | [0.0309](https://arxiv.org/html/2506.13131v1#A2.SS10) | [504422057374594636888420448453/16304873344104718091327257943260](problems/heilbronn-13/points.txt) | [11688150146331314060984279021770343838829213508374126374739428538376940826299469971600926/377806253623921380886660136239205021616229708317995881450711802233495495830594989495549449](runs/lns/heilbronn-13-best.txt) | 139369093521433915864808119789086708877155213480536379124338493619300051340847961884480259/3778062536239213808866601362392050216162297083179958814507118022334954958305949894955494490000 | 20844779056348285644063918447377957653238554206000488502823635331649577025049795479401351890680085924054406363/6160083113948742273741574917006287734179084509512525059391633439094358270642103297928364194574120868939756676603366263740 |
| Signed autoconvolution | [1.4688](https://arxiv.org/html/2511.02864v3#S6.Thmtheorem4) | [3715322969584991087200/2529560809151404739283](problems/autoconvolution/heights.txt) | [2378035339582571502131427015548317184/1638399999999988856320000000018948609](problems/autoconvolution/spectral-heights-12800.txt) | 17779112760882581269618115299696583062/1023999999999993035200000000011842880625 | 71800155582882883071032941091150412725907281846928965728/4144432429713633336225069475721966605532893590205420507347 |
<!-- published-margins:end -->

The rectangle comparison uses the 2.3658 value in the paper's main text.
The 604-direction kissing certificate reproduces the independent
[EinsteinArena construction](https://arxiv.org/html/2606.10402v2#A2).
For signed autoconvolution, [VERIFY.md](VERIFY.md) explains the matching
1.4688 maximum-absolute bound and checks the fine-grid witnesses from a
fresh clone.

Run `python3 verify_published_margins.py` to rebuild and check this table.

## Run a search and check its candidate

Run these commands from the repository root with Python 3.9 or later. The table links each exact score to its raw certificate. The improvement column records certificates that strictly beat the corresponding published 2025 witness.

```sh
python3 problems/kissing-11/search.py --trials 512 --seed 0 > kissing-candidate.txt
python3 problems/kissing-11/check_candidate.py kissing-candidate.txt

python3 problems/square-26/search.py --finest-power 18 > square-candidate.txt
python3 problems/square-26/check_candidate.py square-candidate.txt

python3 problems/rectangle-21/search.py --finest-power 18 > rectangle-candidate.txt
python3 problems/rectangle-21/check_candidate.py rectangle-candidate.txt

python3 problems/heilbronn-13/search.py --finest-power 18 > heilbronn-candidate.txt
python3 problems/heilbronn-13/check_candidate.py heilbronn-candidate.txt

python3 problems/autoconvolution/search.py --method exact --iterations 24 > convolution-candidate.txt
python3 problems/autoconvolution/compare.py --any-improvement --candidate convolution-candidate.txt
```

The default kissing search returns the 593-vector witness, which the strict gate rejects as a tie. The short convolution search exercises the strict gate. See the [signed-autoconvolution notes](problems/autoconvolution/) for the optional solver that generated the stronger linked certificate.

Run `python3 verify_scoreboard.py` to recompute the linked scores and check the published table. GitHub Actions runs this check and the candidate acceptance regressions.

### Run fixed seeds in parallel

The runner starts one bounded search subprocess per seed. Sort order and ranking use the seed and exact certified scores, so the report is independent of the number of workers.

    python3 parallel_search.py kissing-11 --seeds 1 2 3 --budget 128 --workers 2

The JSON report lists the budget per seed, the exact reference, and eligible scores and certificate digests. A worker failure or a certificate rejected by the exact gate cannot win. A feasible candidate that passes the historical gate only wins if it also beats the current bundled reference. Supply `--winner path/to/new.txt` to save the winning raw certificate when one exists. An empty `best` means none of those seeds yielded a certified gain.

## Recorded parallel runs

These reports use seeds 1, 2 and 3 and 128 proposals per seed. Each report contains the exact reference, per-seed results, and SHA-256 digests. The best verified witnesses also appear in the main table.

<!-- seed-runs:start -->
| Problem | Seed report and certificate digests | Proposals per seed | Best certified gain |
| --- | --- | ---: | --- |
| Kissing number in 11 dimensions | [Seeds 1, 2, 3](runs/kissing-11.json) | 128 | No certified gain |
| 26 circles in a unit square | [Seeds 1, 2, 3](runs/square-26.json) | 128 | [2635863045247669069/1000000000000000000](runs/square-26-winner.txt) from seed 3 |
| 21 circles in a perimeter-four rectangle | [Seeds 1, 2, 3](runs/rectangle-21.json) | 128 | [295729039003175491/125000000000000000](runs/rectangle-21-winner.txt) from seed 2 |
| 13-point convex-region Heilbronn problem | [Seeds 1, 2, 3](runs/heilbronn-13.json) | 128 | No certified gain |
| Signed autoconvolution | [Seeds 1, 2, 3](runs/autoconvolution.json) | 128 | [5415570389980895301649000/3703703703702962962962963](runs/autoconvolution-winner.txt) from seed 3 |
<!-- seed-runs:end -->

Run `python3 verify_seed_runs.py` to reproduce the archived reports and verify the winning certificates and exact scores. Set `--workers 1` to reproduce the same reports serially. GitHub Actions checks both the seed reports and the exact scoreboard.

## Resume an evolutionary search

The elite runner chooses a parent from the exact-certified archive for each bounded refinement trial. It saves a checkpoint after each complete generation. The archive ranks exact scores, keeps at most the requested capacity, and uses certificate digests to deduplicate results and break ties.

    python3 elite_search.py kissing-11 --checkpoint local/kissing.json --generations 1
    python3 elite_search.py kissing-11 --checkpoint local/kissing.json --generations 2 --export-best local/kissing.txt

The second command resumes the first and stops at generation two. The seed, trial budget and archive capacity must match the checkpoint. Worker count and the total number of generations may change. The runner checks stored raw data, exact scores and digests before resuming. Use this command on a POSIX system such as Linux or macOS.

## Exact gaps to the 2025 witnesses

These two-generation runs used seed 1, two trials per generation, a budget of 32 per trial, and up to four elites. Each linked report contains the exact witness scores and raw certificate digests. Improvement is the archive score minus the 2025 witness for maximization, and the 2025 witness minus the archive score for minimization. Zero is an exact tie. Each derived winner retains the original witness attribution in its problem directory.

<!-- evolution-gaps:start -->
| Problem | Objective | Exact 2025 witness | Archive best | Exact improvement |
| --- | --- | ---: | ---: | ---: |
| Kissing number in 11 dimensions | maximize | [593](problems/kissing-11/centers.txt) | [593](runs/evolution/kissing-11-best.txt) | [0](runs/evolution/kissing-11.json) |
| 26 circles in a unit square | maximize | [65896568910342453/25000000000000000](problems/square-26/circles.txt) | [329482883437553199/125000000000000000](runs/evolution/square-26-best.txt) | [19442920467/62500000000000000](runs/evolution/square-26.json) |
| 21 circles in a perimeter-four rectangle | maximize | [236583213341676313/100000000000000000](problems/rectangle-21/circles.txt) | [1182916159914023387/500000000000000000](runs/evolution/rectangle-21-best.txt) | [46602820911/250000000000000000](runs/evolution/rectangle-21.json) |
| 13-point convex-region Heilbronn problem | maximize | [504422057374594636888420448453/16304873344104718091327257943260](problems/heilbronn-13/points.txt) | [1261055143483013861309773910963859/40762183357716236190204254923539131](runs/evolution/heilbronn-13-best.txt) | [2042657356712606158388599857303194810770123871618725997/664622236876736414213221232680170453964809055387697065571187707060](runs/evolution/heilbronn-13.json) |
| Signed autoconvolution | minimize | [3715322969584991087200/2529560809151404739283](problems/autoconvolution/heights.txt) | [16246711169941300217070200/11111111111108888888888889](runs/evolution/autoconvolution-best.txt) | [61440825209328663116743303905069079667151400/9368743737595921581930258312399079598200175529](runs/evolution/autoconvolution.json) |
<!-- evolution-gaps:end -->

Run `python3 verify_evolution_gaps.py` to recreate each uninterrupted and resumed search, compare their full checkpoints, and verify the raw winners and exact differences. CI runs the same check.

### Merge evolutionary checkpoints

Merge compatible checkpoints from different seeds to retain the best exact-certified witnesses. The inputs must share the problem, initial witness, proposal budget and number of trials per generation.

    python3 merge_archives.py --output local/merged.json local/search-a.json local/search-b.json
    python3 elite_search.py kissing-11 --checkpoint local/merged.json --generations 3

Resume at the largest input generation. The output uses the smallest input seed and largest input capacity unless `--seed` or `--capacity` is supplied. To resume an explicitly overridden run, pass the chosen settings to `elite_search.py`. The merge revalidates each certificate and digest, and saves to a new checkpoint path.

### Bounded gradient and LP proposals

`hybrid_lp.py` optimizes affine approximations along a bounded direction. Each affine line caps the objective level, and their lower envelope is concave. The solver returns a floating-point step and predicted level. Problem-specific refiners must still quantize the candidate and run their exact certificate checks before accepting it.

A positive `curvature` adds a quadratic penalty to the bounded proposal model. Sequential quadratic programming refiners can use this subproblem for a step along a gradient direction. Zero curvature retains the LP model. Both modes return numerical proposals for the exact domain checker.

## Hybrid benchmarks against the evolutionary archives

Each benchmark starts from the pinned two-generation evolutionary result, uses seed 1, and tries 128 proposals. The linked certificates produce the exact scores below. Improvements are directional, with positive values better in either objective direction. The kissing run ties at 593.

<!-- hybrid-benchmarks:start -->
| Problem | Exact evolutionary score | Exact hybrid score | Exact improvement |
| --- | ---: | ---: | ---: |
| Kissing number in 11 dimensions | [593](runs/evolution/kissing-11-best.txt) | [593](runs/evolution/kissing-11-best.txt) | [0](runs/hybrid/kissing-11.json) |
| 26 circles in a unit square | [329482883437553199/125000000000000000](runs/evolution/square-26-best.txt) | [2635863213684611/1000000000000000](runs/hybrid/square-26-best.txt) | [2284127897/15625000000000000](runs/hybrid/square-26.json) |
| 21 circles in a perimeter-four rectangle | [1182916159914023387/500000000000000000](runs/evolution/rectangle-21-best.txt) | [2365832347419617121/1000000000000000000](runs/hybrid/rectangle-21-best.txt) | [27591570347/1000000000000000000](runs/hybrid/rectangle-21.json) |
| 13-point convex-region Heilbronn problem | [1261055143483013861309773910963859/40762183357716236190204254923539131](runs/evolution/heilbronn-13-best.txt) | [38484348861488560950272426205874758330778586726616080803229084194/1243963115165043676850447763959975404309958818310182962187030956729](runs/hybrid/heilbronn-13-best.txt) | [12283750729428905999672177707027965973961747720350481618371978640940778686319075140738203/50706652590593389075051835717351664952694231762242626992689271274930533897844444992762154413599262499](runs/hybrid/heilbronn-13.json) |
| Signed autoconvolution | [16246711169941300217070200/11111111111108888888888889](runs/evolution/autoconvolution-best.txt) | [40616777924778746947096163321/27777777777772222222222222500](runs/hybrid/autoconvolution-best.txt) | [24834531859778893/9259259259257407407407407500](runs/hybrid/autoconvolution.json) |
<!-- hybrid-benchmarks:end -->

Run `python3 verify_hybrid_benchmarks.py` to recheck the published raw certificates and rerun all five hybrid searches. CI rejects any regression and requires a strict exact rerun gain for every recorded improvement. Rerun certificates can differ across floating-point runtimes. Both the published and rerun witnesses must independently pass exact verification.

## SQP repair benchmarks against the hybrid witnesses

The recorded repair runs use seed 1 and a budget of 128 proposals. Each report pins the raw hybrid parent and the raw repaired candidate. Positive exact differences indicate an improvement for either objective direction. The kissing result is a tie at 593.

<!-- repair-benchmarks:start -->
| Problem | Exact hybrid score | Exact repair score | Exact improvement |
| --- | ---: | ---: | ---: |
| Kissing number in 11 dimensions | [593](runs/evolution/kissing-11-best.txt) | [593](runs/evolution/kissing-11-best.txt) | [0](runs/repair/kissing-11.json) |
| 26 circles in a unit square | [2635863213684611/1000000000000000](runs/hybrid/square-26-best.txt) | [2635863214141551/1000000000000000](runs/repair/square-26-best.txt) | [22847/50000000000000](runs/repair/square-26.json) |
| 21 circles in a perimeter-four rectangle | [2365832347419617121/1000000000000000000](runs/hybrid/rectangle-21-best.txt) | [2365832350369316899/1000000000000000000](runs/repair/rectangle-21-best.txt) | [1474849889/500000000000000000](runs/repair/rectangle-21.json) |
| 13-point convex-region Heilbronn problem | [38484348861488560950272426205874758330778586726616080803229084194/1243963115165043676850447763959975404309958818310182962187030956729](runs/hybrid/heilbronn-13-best.txt) | [96210872153899248026303310358179185701936476149516795466867040093732487109892915650103186189231045/3109907787912538471060711653472391578352002614287517344072013893992789995923480551465389264759234126](runs/repair/heilbronn-13-best.txt) | [24883898191067770335318101480159623759359879118306657393750777317585425820477709112564120121672140002317014152484711505552286724299967152631894596271929/429845619969745702222327562519725337022744072273397912684874614288169571598393845744083841343162259996347604984888524058826058535619403146937867019165183824787348206](runs/repair/heilbronn-13.json) |
| Signed autoconvolution | [40616777924778746947096163321/27777777777772222222222222500](runs/hybrid/autoconvolution-best.txt) | [81233555849539300847585012806773299/55555555555544444444444445000000000](runs/repair/autoconvolution-best.txt) | [18193046607313835226701/55555555555544444444444445000000000](runs/repair/autoconvolution.json) |
<!-- repair-benchmarks:end -->

Run `python3 verify_repair_benchmarks.py` to check the exact published witnesses, rerun all five repairs, and verify their comparisons. CI requires a strict exact rerun gain for each recorded improvement and rejects any regression. Raw rerun certificates can vary across floating-point runtimes and must pass the same exact checks.

The rational polisher in `kkt_polish.py` solves this same bounded model without numerical rounding. It checks the active derivative interval at an interior solution and the feasible one-sided derivative at each boundary. A certified proposal step still needs the problem's exact witness check.

## Search distinct basins

The basin runner preserves the exact champion and also keeps certified alternatives that differ in normalized coordinates or coefficients. Its bounded archive selects the alternatives farthest from those already kept. The raw champion is written to stdout and the ordered archive, scores and digests go to stderr.

    python3 basin_hop.py square-26 --seed 1 --hops 3 --budget 16 --capacity 4 > candidate.txt

With `--parent` omitted, the run starts from the available repair or evolutionary witness. Each hop uses a bounded domain refiner, followed by the exact certificate gate.

## Novelty and KKT benchmarks against the SQP-repair witnesses

Each benchmark uses seed 1, three novelty hops, 16 local polishing proposals per hop, and capacity for four certified basins. The linked reports pin the exact SQP-repair parent and the exact champion. Positive differences represent a strict gain in either objective direction.

<!-- novelty-benchmarks:start -->
| Problem | Exact repair score | Exact novelty score | Exact improvement |
| --- | ---: | ---: | ---: |
| Kissing number in 11 dimensions | [593](runs/evolution/kissing-11-best.txt) | [593](runs/evolution/kissing-11-best.txt) | [0](runs/novelty/kissing-11.json) |
| 26 circles in a unit square | [2635863214141551/1000000000000000](runs/repair/square-26-best.txt) | [2635863214144242606998123/1000000000000000000000000](runs/novelty/square-26-best.txt) | [2691606998123/1000000000000000000000000](runs/novelty/square-26.json) |
| 21 circles in a perimeter-four rectangle | [2365832350369316899/1000000000000000000](runs/repair/rectangle-21-best.txt) | [94633294016943076500037/40000000000000000000000](runs/novelty/rectangle-21-best.txt) | [2170400540037/40000000000000000000000](runs/novelty/rectangle-21.json) |
| 13-point convex-region Heilbronn problem | [96210872153899248026303310358179185701936476149516795466867040093732487109892915650103186189231045/3109907787912538471060711653472391578352002614287517344072013893992789995923480551465389264759234126](runs/repair/heilbronn-13-best.txt) | [96210872153899477473215398320719167845182026581125345822184644668142808984892915650103186189231045/3109907787912538490073908600568828799388586090526372123808309022149751826782855551465389264759234126](runs/novelty/heilbronn-13-best.txt) | [177932365638531065898813410378042316832132580857214178694540869172496488978259036960917760365489540208489235609104540174285152775694031234334531688986690381738281250000000000000000000/2417881612329764605784894590461701105916238405716050654774618133173456194430967037737491488502489712383513668728985101148897712625257768464826644476583386596165720010972035204339342695520746520745969](runs/novelty/heilbronn-13.json) |
| Signed autoconvolution | [81233555849539300847585012806773299/55555555555544444444444445000000000](runs/repair/autoconvolution-best.txt) | [243701154950196008245220054549652051718113159533/166667000000133333266666635000003333335000000000](runs/novelty/autoconvolution-best.txt) | [173050222171820821860240025290091/41666750000033333316666658750000833333750000000](runs/novelty/autoconvolution.json) |
<!-- novelty-benchmarks:end -->

Run `python3 verify_novelty_benchmarks.py` to reproduce the five benchmark runs and recertify both raw witnesses and exact comparisons. CI requires a strict improvement for each reported gain and rejects regressions. The kissing comparison is a tie at 593.

## Symmetry-mirrored covariance proposals

The standard-library diagonal CMA-ES proposer mirrors Gaussian samples about the current mean, ranks proposals, and updates the mean, evolution paths, per-axis variances and step size. This is a separable search model for bounded proposal generation. Each problem still certifies the geometry or exact objective independently.

The adaptation follows the CMA-ES tutorial and the diagonal covariance variant. [Hansen’s tutorial](https://arxiv.org/abs/1604.00772), [Ros and Hansen’s separable CMA-ES paper](https://hal.inria.fr/inria-00287367).

`active_branch.py` splits bounded rational proposal intervals at active-line crossings or stationary points. Each interval upper bound is the minimum of the separate line-quadratic maxima. The solver returns a feasible proposal and an enclosing model bound even when the node budget ends early. The bound concerns the local proposal model. The problem's exact verifier still decides whether a raw candidate is valid.

### Symmetry-seeded CMA-ES and active refinement

The five comparisons use seed 1 and 128 proposals per problem. They recertify
the exact novelty-KKT parent and the archived CMA-ES witness. Positive
differences indicate a gain in the problem's objective direction.

<!-- cma-benchmarks:start -->
| Problem | Exact novelty score | Exact cma score | Exact improvement |
| --- | ---: | ---: | ---: |
| Kissing number in 11 dimensions | [593](runs/evolution/kissing-11-best.txt) | [593](runs/evolution/kissing-11-best.txt) | [0](runs/cma/kissing-11.json) |
| 26 circles in a unit square | [2635863214144242606998123/1000000000000000000000000](runs/novelty/square-26-best.txt) | [82370725465674921354041/31250000000000000000000](runs/cma/square-26-best.txt) | [757354876331189/1000000000000000000000000](runs/cma/square-26.json) |
| 21 circles in a perimeter-four rectangle | [94633294016943076500037/40000000000000000000000](runs/novelty/rectangle-21-best.txt) | [1182916175222640655972509/500000000000000000000000](runs/cma/rectangle-21-best.txt) | [21704399444093/1000000000000000000000000](runs/cma/rectangle-21.json) |
| 13-point convex-region Heilbronn problem | [96210872153899477473215398320719167845182026581125345822184644668142808984892915650103186189231045/3109907787912538490073908600568828799388586090526372123808309022149751826782855551465389264759234126](runs/novelty/heilbronn-13-best.txt) | [16035145358983523210820194406669323075298033920587367364836755588598418406263027541059173132885143/518317964652089677096250340899585292562385971373708410832202215990796265271100925244231544126539021](runs/cma/heilbronn-13-best.txt) | [868191461629011155580594867476328299879819153035060582841255922205270785776720896864420555184261221880142430196518926841840330647883547032535822371930057489252259139302683988226883073/1611921074886509525465743928364144377800149823517853643214250922681202127323897326284082528916583218659106091728965856340954741863305461515342636939908918999280797080065267610184561797013831013830646](runs/cma/heilbronn-13.json) |
| Signed autoconvolution | [243701154950196008245220054549652051718113159533/166667000000133333266666635000003333335000000000](runs/novelty/autoconvolution-best.txt) | [1624674366334639634258309694898387918418499336115754617289/1111113333334222221777777566666688888900000000000000000000](runs/cma/autoconvolution-best.txt) | [1262129472006297877279106765182312736148133/3333340000002666665333332700000066666700000000000000000000](runs/cma/autoconvolution.json) |
<!-- cma-benchmarks:end -->

Run `python3 verify_cma_benchmarks.py` to recertify both sets of witnesses and
rerun the search budget. CI requires a strict gain for the two circle packings,
Heilbronn, and signed autoconvolution. The kissing comparison ties at 593.


### Surrogate-assisted MAP-Elites

`map_elites.search` stores one certified elite per integer behavior cell. The
caller supplies the descriptor, seeded proposal, and exact scoring functions.
A fixed-size pool is generated from occupied cells for each exact evaluation.
An inverse-distance estimate from up to three certified neighbors ranks most
pools. Periodic exploration prioritizes an untried cell. The exact scorer
controls cell admission and replacement, and the budget counts the initial
certificate. Run `python3 -m unittest -v test_map_elites` to exercise the
evaluation budget, order, and archive behavior.

The method draws on [MAP-Elites](https://arxiv.org/abs/1504.04909) and
[surrogate-assisted illumination](https://arxiv.org/abs/1806.05865).

`interval_newton.enclose_root` takes ascending rational polynomial
coefficients and endpoints with opposite signs or an exact endpoint root.
It encloses a contact parameter using an interval Horner bound on the
derivative and a rational interval Newton contraction. The contraction uses
outward-rounded dyadic endpoints. Exact bisection handles intervals where
the derivative bound includes zero or the Newton step gives little progress.
The returned interval encloses a root even when the step budget is exhausted.
Run `python3 -m unittest -v test_interval_newton` for enclosure and fallback
checks. See [Interval Newton Methods](https://epubs.siam.org/doi/10.1137/1.9780898717716.ch8).

### MAP-Elites and interval-Newton benchmark

The five comparisons use seed 1 and a budget of 128 exact archive
evaluations per problem. The search finds four strict gains over the CMA
witnesses. The 11-dimensional kissing comparison ties at 593.
Positive differences indicate gains in the problem's objective direction.

<!-- map-benchmarks:start -->
| Problem | Exact cma score | Exact map score | Exact improvement |
| --- | ---: | ---: | ---: |
| Kissing number in 11 dimensions | [593](runs/evolution/kissing-11-best.txt) | [593](runs/evolution/kissing-11-best.txt) | [0](runs/map/kissing-11.json) |
| 26 circles in a unit square | [82370725465674921354041/31250000000000000000000](runs/cma/square-26-best.txt) | [1317931607460599089422675943641/500000000000000000000000000000](runs/map/square-26-best.txt) | [9800347758019943641/500000000000000000000000000000](runs/map/square-26.json) |
| 21 circles in a perimeter-four rectangle | [1182916175222640655972509/500000000000000000000000](runs/cma/rectangle-21-best.txt) | [2365832350446215592644838413971/1000000000000000000000000000000](runs/map/rectangle-21-best.txt) | [934280699820413971/1000000000000000000000000000000](runs/map/rectangle-21.json) |
| 13-point convex-region Heilbronn problem | [16035145358983523210820194406669323075298033920587367364836755588598418406263027541059173132885143/518317964652089677096250340899585292562385971373708410832202215990796265271100925244231544126539021](runs/cma/heilbronn-13-best.txt) | [238206581707824295217625749556363564309543689468369817408050685368947734858707453249622778899669258479955174492208607895789846866234238298072500878795023629463113337937443393524725348162/7699758738284707423146999474546248436269266712559002136907732093000397322740900401304583193162327608358422138736605704098083987021800696994991938465825749061341766115088481652072740653973](runs/map/heilbronn-13-best.txt) | [32329959509058394678050946868226079991958305123131010687729521529283952855865163506631351830861442335215922780828297699892288902737476690873331707291238176354241617063968211762075730889495220104192595062031603431194132322187209022948414472236440186077725406374444188006263/3990923277539871593268346041359774347719361915759739932535208819123890403515567938810752078648668469821299809773472190441540181501810988776052324319891690577075983094301878803750493244639650322527144256751412676060165478242163547369802151181606423976351570537851271886142747452643180433](runs/map/heilbronn-13.json) |
| Signed autoconvolution | [1624674366334639634258309694898387918418499336115754617289/1111113333334222221777777566666688888900000000000000000000](runs/cma/autoconvolution-best.txt) | [2437011549501959102699659213690502116514099254958724601607/1666670000001333332666666350000033333350000000000000000000](runs/map/autoconvolution-best.txt) | [697375610657314159522227299498429814648653/3333340000002666665333332700000066666700000000000000000000](runs/map/autoconvolution.json) |
<!-- map-benchmarks:end -->

Run `python3 verify_map_benchmarks.py` to recertify archived witnesses,
replay the fixed budget, and check each displayed score. CI requires strict
gains for both circle packings, Heilbronn, and signed autoconvolution.

### Bounded mixed-integer active contact models

`active_milp.select` chooses exactly one candidate repair ray. The binary
choice gates its continuous step and its affine contact inequalities.
Fixing a binary choice leaves a one-dimensional linear program. The solver
builds each exact lower envelope, compares its breakpoints with the step
endpoints, and picks the largest minimum margin. It returns the binding rows
for downstream polishing. Case and row limits bound the work. Each problem's
own checker certifies any proposed witness.

Run `python3 -m unittest -v test_active_milp` to compare the solver with
exhaustive rational endpoint and intersection enumeration. For historical
context on mixed-integer methods, see [Land and Doig](https://www.jstor.org/stable/1910129).

### Rational homotopy and Newton contact correction

`contact_homotopy.track_contact` starts from the affine root inside a caller
supplied interval. It introduces the higher powers of the contact polynomial
through a parameter from zero to one. A tangent step predicts the next root.
Damped Newton corrections use exact rational evaluation on a fixed dyadic
grid and stay within the interval. Failed corrections reduce the parameter
step. The output records the last parameter, final residual, attempts and
corrections. A parameter below one records an incomplete path. Problem
checkers still certify each witness with their original exact inequalities.

Run `python3 -m unittest -v test_contact_homotopy` for irrational, affine,
invalid, and incomplete cases. See [Allgower and Georg on Newton correction](https://epubs.siam.org/doi/10.1137/1.9780898719154.ch3).

### Mixed-integer and homotopy benchmark

The five comparisons use seed 1 and a budget of 128 repair iterations
per problem. The pinned runs improve four exact MAP-Elites scores and tie
the eleven-dimensional kissing witness at 593.
Positive differences indicate gains in the problem's objective direction.

<!-- milp-benchmarks:start -->
| Problem | Exact map score | Exact milp score | Exact improvement |
| --- | ---: | ---: | ---: |
| Kissing number in 11 dimensions | [593](runs/evolution/kissing-11-best.txt) | [593](runs/evolution/kissing-11-best.txt) | [0](runs/milp/kissing-11.json) |
| 26 circles in a unit square | [1317931607460599089422675943641/500000000000000000000000000000](runs/map/square-26-best.txt) | [65896580373411940101086591848860229/25000000000000000000000000000000000](runs/milp/square-26-best.txt) | [381985629952794666810229/25000000000000000000000000000000000](runs/milp/square-26.json) |
| 21 circles in a perimeter-four rectangle | [2365832350446215592644838413971/1000000000000000000000000000000](runs/map/rectangle-21-best.txt) | [29572904381119816733500112790205577/12500000000000000000000000000000000](runs/milp/rectangle-21-best.txt) | [542121825439632615568077/12500000000000000000000000000000000](runs/milp/rectangle-21.json) |
| 13-point convex-region Heilbronn problem | [238206581707824295217625749556363564309543689468369817408050685368947734858707453249622778899669258479955174492208607895789846866234238298072500878795023629463113337937443393524725348162/7699758738284707423146999474546248436269266712559002136907732093000397322740900401304583193162327608358422138736605704098083987021800696994991938465825749061341766115088481652072740653973](runs/map/heilbronn-13-best.txt) | [1196197557935023920337210953342421707732374012121299497324343207726132976071042215979190406415002564830041225774777022187459464322199338843769670301512520704012904235125440690561155548120379059994664641406498841927936023112930253103839109306789756907976157022031775812593085200728454824718218694195970760607570025/38665735150516559319308498142149173583750561691975355602414016103095002409269676438066554639974342634698010017806305840150696268985956665513000654896641471168066772188533942315187855999701276903917916904580258528118426735618346151941284516588424080461099137571837519515277148619252523307964536686187958783428854541](runs/milp/heilbronn-13-best.txt) | [137093275981170613238719863633528764146989131032850252499927458697809720477966585512295247383419617499212820415286654560577384853811221658009154474144843771424558821741552020466500069171207059531065621503218715617171242891512062690323583783345148142921727179722896937083958262892097073734816213335560213370620184412221068921551330974335885443993992940537313931990426452766837288625452107624722925579434641043403071418505765405423751224461685509359662866398159865635280184300749937418561/99238944032464014883776290053455721486804392958786883645394547062709249889449823219533771366313817630431832429606068814686394133728014399931173294382906188339656945231869275090391036171087435830150088207084693829646345829140058790619604176870096894421454614361574128609939792840024705611943680906679346100387759845276667101636482110959861745039881852663751689179684025910282275561399096271755125904417472085997148375296293191114738106376453537103258027469560294329741283362878629186655362210210247131](runs/milp/heilbronn-13.json) |
| Signed autoconvolution | [2437011549501959102699659213690502116514099254958724601607/1666670000001333332666666350000033333350000000000000000000](runs/map/autoconvolution-best.txt) | [487402309900391145822217215793641938767436494949478115813171800833/333334000000266666533333270000006666670000000000000000000000000000](runs/milp/autoconvolution-best.txt) | [674717714626944458484535383356042266804508228199167/333334000000266666533333270000006666670000000000000000000000000000](runs/milp/autoconvolution.json) |
<!-- milp-benchmarks:end -->

Run `python3 verify_milp_benchmarks.py` to check both certificates and run the
same search budget again. CI requires strict gains for both circle packings,
Heilbronn, and signed autoconvolution.

### Bounded SDP moment rounding

`sdp_moments.fit` models binary repair directions with a diagonal-one
semidefinite relaxation. Unit vectors form a low-rank Gram factor. Each
coordinate update aligns a row with its weighted field, increasing the
normalized off-diagonal objective up to floating-point tolerance.
`rounded_signs` samples seeded hyperplanes in that factor space to propose
binary directions. Independent exact problem checkers certify witnesses
made from these proposals.

Run `python3 -m unittest -v test_sdp_moments` for factor and objective
checks and deterministic rounding. The solver uses
[low-rank factorization](https://sburer.github.io/papers/007-lowrank.pdf)
and [hyperplane rounding](https://www-math.mit.edu/~goemans/PAPERS/maxcut-jacm.pdf).

### Exact rational step polishing

`rational_polish.polish` tries supplied seeds and then nested dyadic steps
around the current incumbent. Its callback certifies each step and returns
an exact fraction or rejects it. Distinct trials count toward the budget,
including rejected trials. Exact ties preserve the current incumbent.
Run `python3 -m unittest -v test_rational_polish` to check the step bounds,
known optima, exact ties, and score differences below floating-point
precision.

### SDP and rational polishing benchmark

The five comparisons use seed 1 and a budget of 128 search iterations
per problem. The four continuous differences are exact and negligible at
the scale of their objectives. The fixed-parent kissing comparison ties
at 593. The table describes solver behavior within the pinned benchmark.
See [Exact margins against AlphaEvolve](#exact-margins-against-alphaevolve)
for the sourced historical comparisons and structural constructions.

<!-- sdp-benchmarks:start -->
| Problem | Exact milp score | Exact sdp score | Exact improvement |
| --- | ---: | ---: | ---: |
| Kissing number in 11 dimensions | [593](runs/evolution/kissing-11-best.txt) | [593](runs/evolution/kissing-11-best.txt) | [0](runs/sdp/kissing-11.json) |
| 26 circles in a unit square | [65896580373411940101086591848860229/25000000000000000000000000000000000](runs/milp/square-26-best.txt) | [26358632149389890289612685356788509143407/10000000000000000000000000000000000000000](runs/sdp/square-26-best.txt) | [25114249178048617244417543407/10000000000000000000000000000000000000000](runs/sdp/square-26.json) |
| 21 circles in a perimeter-four rectangle | [29572904381119816733500112790205577/12500000000000000000000000000000000](runs/milp/rectangle-21-best.txt) | [946332940195834729100936730357065892751/400000000000000000000000000000000000000](runs/sdp/rectangle-21-best.txt) | [593628933121070487428751/400000000000000000000000000000000000000](runs/sdp/rectangle-21.json) |
| 13-point convex-region Heilbronn problem | [1196197557935023920337210953342421707732374012121299497324343207726132976071042215979190406415002564830041225774777022187459464322199338843769670301512520704012904235125440690561155548120379059994664641406498841927936023112930253103839109306789756907976157022031775812593085200728454824718218694195970760607570025/38665735150516559319308498142149173583750561691975355602414016103095002409269676438066554639974342634698010017806305840150696268985956665513000654896641471168066772188533942315187855999701276903917916904580258528118426735618346151941284516588424080461099137571837519515277148619252523307964536686187958783428854541](runs/milp/heilbronn-13-best.txt) | [119619755793502415046887327056251522415330943935547301718781898156469569770387428863517789390572595609522657025869448758106319909186622834478532706284141817456511900308898225603586257732941221701482263778801288066255581407441103596489561848568941369182230421710516287721358733169763382432465816784988860188542647072352382454938998426124293435883009323016386354983781948966363211515307727/3866573515051655912680862236352957329938718988667614234776944509285686713197888518083865753374555723308012221350775519295129039265879244926682798240706839104970392792613911775242914698465658350095837791753488834033143059267515329068132065913348794423939191755711895208618240210338145170802077803118961300288144993177928437841812149450673499979569773528851761072881710715262946573575490654](runs/sdp/heilbronn-13-best.txt) | [33809176985981201119294457100108581348610465279673516831106640236456806953235469756215046093770669532722275302032069271515320211039384544489712881231056277507915324136549371268200736696513361708562917308917261705688778756189856611264573628912655077396429329752935237235289134203931179961687861103530703572453720002897977215347268814367641973574112613400675669407522054673458634231446067274862031881324239370201245248264006975979793029015223709357202519438772874562256183846261083339730212311769761196404103515184825959558562822902978026598385962987160868690811052440497275984401589791634174567692623682731844558935238505959519521619065873108678098496627185352150727393811007951788591/5537181758258858543394114669570871674480207295153403217733870016461932000407856170481472997655660492683483650171308957489117996018965862683438438366606964694004348165540149712795265233580692831774171989252349503707771768314463832617746331719370186640538015758101387583124095191927816862140541397752635260754220601499004990345245947573429269247809610985412736440707648471437050464182654718560134148578703604557028830020152569598445371585888784366821194498666345653232526117711285700317994507356845872077803188374806073501987611517535011003174733845450165341291492577414902277485266089805240152213663913728719282530585597770347625854188971889809338443314937277511612878461787529084239743405698343368882](runs/sdp/heilbronn-13.json) |
| Signed autoconvolution | [487402309900391145822217215793641938767436494949478115813171800833/333334000000266666533333270000006666670000000000000000000000000000](runs/milp/autoconvolution-best.txt) | [4874023099003910286770372189566675465968272283523485011243235528501395359343/3333340000002666665333332700000066666700000000000000000000000000000000000000](runs/sdp/autoconvolution-best.txt) | [390483933322789914640568697555323765382296160826609534880219/1111113333334222221777777566666688888900000000000000000000000000000000000000](runs/sdp/autoconvolution.json) |
<!-- sdp-benchmarks:end -->

Run `python3 verify_sdp_benchmarks.py` to recertify both sets of exact
witnesses and repeat the bounded search. CI requires the four reported
internal gains and rejects regressions.

### Coarse-to-fine continuation

`resolution_search.run_levels` carries a certified incumbent through a
strictly decreasing sequence of rational scales. Every proposal starts
from the current incumbent and consumes budget, including rejected or
infeasible proposals. The finer levels receive any remaining proposals
after equal allocation. Each level reports its exact ending score and
its allocation and acceptance counts.

Run `python3 -m unittest -v test_resolution_search` for fixed-budget
checks, strict ties, minimization, and a finer-level improvement fixture.

### Exact quadratic comparisons

`algebraic_bounds.surd_sign` compares rational expressions of the form
`a + b*sqrt(d)` by sign and exact squaring. `sqrt_enclosure` brackets a
nonnegative square root on a rational grid, and the disk-clearance routines
use its lower-endpoint helper for outward rounding. Run
`python3 -m unittest -v test_algebraic_bounds` to exercise strict signs,
cancellation, and the adjacent grid endpoints.

### Multi-resolution and exact algebraic continuation

Run `python3 verify_multires_benchmarks.py` to recertify the raw parent
and result witnesses, repeat the five bounded searches at seed 1 and
budget 128, and compare the replay bytes, exact scores, and SHA-256
digests. The fixed SDP kissing count is 593. The 604 result reproduces
the published EinsteinArena construction, a difference of exactly 11
from AlphaEvolve's 593. The other four changes are negligible on these
fixtures. Their exact rational values appear below.

The signed-convolution replay holds the grid at 150 bins. The stronger
19,200-bin historical witness is verified separately with its standalone
exact checker. [Historical verification](VERIFY.md#19200-bin-continuation)

<!-- multires-benchmarks:start -->
| Problem | Exact sdp score | Exact multires score | Exact improvement |
| --- | ---: | ---: | ---: |
| Kissing number in 11 dimensions | [593](runs/evolution/kissing-11-best.txt) | [604](runs/multires/kissing-11-best.txt) | [11](runs/multires/kissing-11.json) |
| 26 circles in a unit square | [26358632149389890289612685356788509143407/10000000000000000000000000000000000000000](runs/sdp/square-26-best.txt) | [527172644022410359649412836067591980450682074727/200000000000000000000000000000000000000000000000](runs/multires/square-26-best.txt) | [1034612553857159128931821797582542074727/200000000000000000000000000000000000000000000000](runs/multires/square-26.json) |
| 21 circles in a perimeter-four rectangle | [946332940195834729100936730357065892751/400000000000000000000000000000000000000](runs/sdp/rectangle-21-best.txt) | [2365832350493351608791738820679186989959340498297/1000000000000000000000000000000000000000000000000](runs/multires/rectangle-21-best.txt) | [3764786039396994786522258081840498297/1000000000000000000000000000000000000000000000000](runs/multires/rectangle-21.json) |
| 13-point convex-region Heilbronn problem | [119619755793502415046887327056251522415330943935547301718781898156469569770387428863517789390572595609522657025869448758106319909186622834478532706284141817456511900308898225603586257732941221701482263778801288066255581407441103596489561848568941369182230421710516287721358733169763382432465816784988860188542647072352382454938998426124293435883009323016386354983781948966363211515307727/3866573515051655912680862236352957329938718988667614234776944509285686713197888518083865753374555723308012221350775519295129039265879244926682798240706839104970392792613911775242914698465658350095837791753488834033143059267515329068132065913348794423939191755711895208618240210338145170802077803118961300288144993177928437841812149450673499979569773528851761072881710715262946573575490654](runs/sdp/heilbronn-13-best.txt) | [126363379358989639932192286315972700203391671565243465439924102033189381203043634124895547948272357900200800522764265467062164407796856382319934121059294541752228520609660411134160664475025406346890165904064087972800204646038367981744659389239805732702646499351177947438077844036865999215089093323202579765989644271336704919154445787177107176192933660279971483618613431038758050652020162052405900050575813133592476607297766891410389648569875707065129896073413254655239154820832618540460280745238627847854/4084553530984838661341971237671191029301866642830977172827665355271633248745445811036434775198217831149912094577422889521914738529488969292828068366266593170940686861784888585732408785710428661523102995763294355812920006010297795509231388423610231257882320714657364533336164307857701673054972534890138466840140590555539596239062856269999486348022609594361316856763467050197559600607875907324374139555614510408538871438291300797856395848880790732285794554636397612476448434247445596804856580380460278914737](runs/multires/heilbronn-13-best.txt) | [3778045839372868412489647061113959474213548475223289714626467225079890438834356397394605364294480377582288817569559652696282645286686843405414553459748751821093250055969563525463527025316906631145406196506078202489415172942235909532579934985509510136313840041774833294283283578839258435470119283451247176317986173047527281012859086350983521461850390051233760309849065888153347158413923778181257345206246943472294645249165099509879636969140288505965878318680177316484903008409534354150441346574844058516664881392810646900095514912103035149829961652194681975335574394297577686841946888894865219555377888183381842588763748453765263165622368153556377819221921820074515750780457195890272573639790636661065247113758177314645013227574281448092379802557072840645996992012769240528374084642814206963612419445529268776419852563819755384168298237440629599436340187555770660968884520413/1754802944857411152781086744033931313545841920074837817212424316276907265452375963869957701695863987980346300533711245240044649414798740229978626336101600242866428727285946177132317592185880951654514887671613871959284199824847675319430354019260625731197325206317873335936692396626329819813105937832531541962555636778837881009049518308321166426221001312250443560300694882578068639501589533104300427998370076014304640986529912717134525216876444816938616442174683321026962994038211503191798979123255678447451917816602161773090366770602620498496985287307322796651685441535366197167840038246902014840944071740289337666109853061661104406943102311902087005596297396866889619064268171328688416054540167124860041250705212930301672831160937919279095221648210993115599476258764054325005030670517454629502645044509371156984960643542209400700955942442606741095006707755248907918274958840434231107267374222](runs/multires/heilbronn-13.json) |
| Signed autoconvolution | [4874023099003910286770372189566675465968272283523485011243235528501395359343/3333340000002666665333332700000066666700000000000000000000000000000000000000](runs/sdp/autoconvolution-best.txt) | [2437011549501955120015030425101976342231846000178117841891054739069708181478164402823641/1666670000001333332666666350000033333350000000000000000000000000000000000000000000000000](runs/multires/autoconvolution-best.txt) | [146982111130071455287750252462790092224720522170949619485492676711801/10482201257870020960167712893081970650000000000000000000000000000000000000000000000000](runs/multires/autoconvolution.json) |
<!-- multires-benchmarks:end -->

### Batched neighborhood proposals

`neighborhood_search.search_batches` gives each proposal the current
certified incumbent and a seeded random generator. A batch consumes its
entire allocation even if some proposals fail. Scores rank proposals for
a fixed shortlist and ties retain proposal order. Only full integer or
rational certification can replace the incumbent, and a tie keeps it.

The disk proposal scorer has a scalar reference and an optional NumPy
path that evaluates the residuals in vectorized arrays. These approximate
scores control proposal order. Run
`python3 -m unittest -v test_neighborhood_search` to exercise budget
accounting, invalid witnesses and deterministic ties. With NumPy installed,
the test also compares the vectorized and scalar paths.

### Exact contact elimination

`contact_elimination.inspect_contacts` gives bounded rational root
intervals for small polynomial contact systems using the optional
SymPy 1.14.0 Gröbner backend over the rationals. It handles
zero-dimensional triangular systems and returns an explicit status for
inconsistent, positive-dimensional and non-triangular cases. A
rational interval back-substitution guard rejects denominators whose
interval contains zero.

`disk_contacts` handles the standard-library specialization. Subtract
squared tangencies or use wall incidences to eliminate the center
coordinates, then bound the remaining linear or quadratic equation for
the radius. The specialized triangular equations form a lexicographic
basis when their radius polynomial is nonconstant. The root intervals
supply proposals for subsequent full feasibility checks.

Run `python3 -m unittest -v test_disk_contacts` with the standard
library and `python3 -m unittest -v test_contact_elimination` with the
optional SymPy dependency.

### Batched neighborhood and exact contact-polishing benchmarks

Run `python3 verify_lns_benchmarks.py` with SymPy 1.14.0 available to
replay the five fixed seed-1 budget-128 fixtures. The verifier certifies
each parent and candidate, compares replay bytes and hashes, and
requires the four recorded exact improvements. Those four improvements
are negligible. The kissing replay ties the attributed 604-direction
parent and supplies the same raw bytes. The earlier +11 comparison
against AlphaEvolve's 593 remains a historical reproduction.

The published comparisons table reports the exact source values and
margins. The stronger 6,400-bin signed proof and the stronger external
references for square packing and convex-region Heilbronn have their
own certificate checks.

<!-- lns-benchmarks:start -->
| Problem | Exact multires score | Exact lns score | Exact improvement |
| --- | ---: | ---: | ---: |
| Kissing number in 11 dimensions | [604](runs/multires/kissing-11-best.txt) | [604](runs/multires/kissing-11-best.txt) | [0](runs/lns/kissing-11.json) |
| 26 circles in a unit square | [527172644022410359649412836067591980450682074727/200000000000000000000000000000000000000000000000](runs/multires/square-26-best.txt) | [263586362932624761930662226128926055523780872013/100000000000000000000000000000000000000000000000](runs/lns/square-26-best.txt) | [81842839164211911616190260130596879669299/200000000000000000000000000000000000000000000000](runs/lns/square-26.json) |
| 21 circles in a perimeter-four rectangle | [2365832350493351608791738820679186989959340498297/1000000000000000000000000000000000000000000000000](runs/multires/rectangle-21-best.txt) | [1182916178699999287957710677950036793860443396139/500000000000000000000000000000000000000000000000](runs/lns/rectangle-21-best.txt) | [6906646967123682535220886597761546293981/1000000000000000000000000000000000000000000000000](runs/lns/rectangle-21.json) |
| 13-point convex-region Heilbronn problem | [126363379358989639932192286315972700203391671565243465439924102033189381203043634124895547948272357900200800522764265467062164407796856382319934121059294541752228520609660411134160664475025406346890165904064087972800204646038367981744659389239805732702646499351177947438077844036865999215089093323202579765989644271336704919154445787177107176192933660279971483618613431038758050652020162052405900050575813133592476607297766891410389648569875707065129896073413254655239154820832618540460280745238627847854/4084553530984838661341971237671191029301866642830977172827665355271633248745445811036434775198217831149912094577422889521914738529488969292828068366266593170940686861784888585732408785710428661523102995763294355812920006010297795509231388423610231257882320714657364533336164307857701673054972534890138466840140590555539596239062856269999486348022609594361316856763467050197559600607875907324374139555614510408538871438291300797856395848880790732285794554636397612476448434247445596804856580380460278914737](runs/multires/heilbronn-13-best.txt) | [11688150146331314060984279021770343838829213508374126374739428538376940826299469971600926/377806253623921380886660136239205021616229708317995881450711802233495495830594989495549449](runs/lns/heilbronn-13-best.txt) | [295669242424247869427004987332013217048579268075021128294319400819199009504491839100654056459148693420057575828941184957533835076479634674862081215949534999439134152435576703304036389036020822528900406913335771814680875858913732505191115508662865190294459152072485930780194892420346206274249768891922428261856326805860566855669999275806619371160096045107349704492240424106455408909839576191380271836338530595810389409386265344690322291874528733050093026682478537077757643103166747987999490008915518956350976804245237955867727338200726947979216367629005947555386020467303638714016/1543169867267741573808690191859503452431274809256873830900945225837949049943297724137072726088223671369992188658849073870564984851078703975381202114803976086966699491034405311597889940060282391091788480268233407688169705224940513444074534531943849137447083282351990725620105117546064006553130528759750307026075593843756190269269873665989386595626661268367035062514077767782939511314753994793295604787548878179990462650400074980520532605157133578824919214504198857837527247401129416037484684654319094157316324166156805042496916831720039073669516002592865561786260460917438721499212035477238329913](runs/lns/heilbronn-13.json) |
| Signed autoconvolution | [2437011549501955120015030425101976342231846000178117841891054739069708181478164402823641/1666670000001333332666666350000033333350000000000000000000000000000000000000000000000000](runs/multires/autoconvolution-best.txt) | [152313221843872193773400245448444135752260811302642463379544290741687170543821823751419/104166875000083333291666646875002083334375000000000000000000000000000000000000000000000](runs/lns/autoconvolution-best.txt) | [6546875499308956723398557673111946142606115362400904484259005074266979/555556666667111110888888783333344444450000000000000000000000000000000000000000000000000](runs/lns/autoconvolution.json) |
<!-- lns-benchmarks:end -->

### Integer contact topology proposals

`contact_topology.select_topology` chooses weighted Boolean contacts with
pairwise exclusions and group cardinality bounds. The optional OR-Tools
9.15.6755 solver runs with a pinned seed, one worker and a fixed
deterministic work budget. An independent integer check verifies the
returned contact subset, and the original feasible incumbent remains
available if the solver times out or offers a lower weight. The caller
still checks the full mathematical witness.

Run `python3 -m unittest -v test_contact_topology` to exercise the
independent subset check, the exhaustive reference fixture, and a
limited-work fallback.

### Exact isolation of bounded contact roots

`root_isolation.isolate_roots` counts real roots of a rational
polynomial via Sturm variations, then subdivides a closed rational
interval. The square-free part gives distinct roots, and successive
polynomial greatest common divisors recover multiplicities. Exact
rational endpoint roots are included. The enclosures are ordered and
have disjoint interiors. If the work budget ends first, the function
reports failure so a caller can retain its independently certified
incumbent.

Run `python3 -m unittest -v test_root_isolation` to exercise endpoint
and even-multiplicity roots, closely spaced roots and the work limit.
