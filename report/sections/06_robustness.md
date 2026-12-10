# 6. Robustness

All checks below were specified before they were run. They are descriptive: they show how sensitive the main results are to analysis choices and cannot overturn the pre-registered verdicts.

## 6.1 O1 under seven variants

Each variant reruns the full O1 procedure: stratified estimate, 10,000 permutations, bootstrap CIs, Benjamini–Hochberg adjustment, season condition and decision rule.

| Variant | n | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|---|
| Main analysis | 246 | − | − | + | + | 0 |
| (a) Either team's first sub/red card | 246 | − | − | 0 | + | 0 |
| (b) Drop windows < 30 min | 219 | − | − | 0 | + | 0 |
| (c) Exclude set pieces | 246 | − | − | 0 | + | 0 |
| (d) 2015/16: Messi's matches only | 241 | − | − | + | + | 0 |
| (e) Triangle edge threshold 2 | 246 | − | − | + | + | 0 |
| (e) Triangle edge threshold 5 | 246 | − | − | 0 | + | 0 |
| (f) Tiers 1–6 / 7–14 / 15–20 | 246 | − | − | + | + | 0 |

**−** significant (BH p < 0.05) *opposite* to the prediction; **+** significant in the predicted direction; **0** not significant. No metric satisfies the season condition in any variant, so H1 and H2 are unsupported throughout.

- **The headline reversal is the most robust result in the study.** M1 and M2 are significant in the direction opposite to the prediction in the main analysis and all seven variants (BH p ≤ 0.009 throughout). Guardiola's Barcelona was the more hub-centred team regardless of how the networks are constructed.
- **M4 (front-line reception) is stable.** Its share is higher under Luis Enrique in every variant (T between +0.036 and +0.043; BH p 0.012–0.034).
- **M5 (progressive passing) shows no difference in any variant.** The closest is (c), without set pieces, at BH p = 0.099.
- **M3 (midfield triangle share) is fragile.** It retains the predicted sign throughout but loses significance in four variants: the either-team window (p_BH 0.066), dropping short windows (0.109), excluding set pieces (0.109) and the stricter edge threshold of 5 (0.064). It strengthens under the looser threshold of 2 (0.002). Because the result depends on how a "triangle" and a "window" are defined, I do not treat it as a finding.
- **The verdicts never change.** Appendix Figure A3 shows T and its interval for every metric and variant.

## 6.2 O2 under five variants

| Variant | n | k | Sil. | Stab. | ARI pos. | Split | ARI main |
|---|---|---|---|---|---|---|---|
| Main | 101 | 6 | 0.396 | 0.839 | 0.450 | CM, FB, W | — |
| ≥ 600 min | 113 | 6 | 0.384 | 0.819 | 0.412 | CB, CM, FB | 1.00† |
| ≥ 1,200 min | 92 | 6 | 0.406 | **0.690** | 0.389 | CM, FB, W | 0.71 |
| k = 5 | 101 | 5 | 0.384 | 0.863 | 0.421 | CM, FB, W | 0.88 |
| k = 7 | 101 | 7 | 0.410 | 0.815 | 0.395 | CM, FB, W | 0.74 |
| Spatial only | 101 | 6 | 0.458 | 0.863 | 0.351 | CM, FB, W | 0.53 |

Main = ≥ 900 minutes, 25 features. Stab. = median bootstrap ARI; ARI main = agreement with the main roles. † On the 101 shared player-seasons.

- **Every variant passes every O2 criterion with one exception.** At ≥ 1,200 minutes, stability falls just below the 0.7 target (0.690); this variant has the smallest sample, 92 player-seasons.
- **The core structure persists.** Busquets and Xavi always share a role. Busquets, Messi and Alves occupy three distinct roles in every variant except k = 5, where Messi and Alves merge. All six named roles remain distinct at 600 and 1,200 minutes and at k = 7.
- **Location alone is insufficient.** The spatial-only features give the best separation (0.458) but agree least with the main roles (0.53) and with positions (0.351). Without volume and centrality features, Messi groups with the advanced forwards, which indicates that *how much* a player is involved, not only *where*, distinguishes the advanced playmaker role.
- **The era shift in roles appears in every variant.** In all six, the actual Guardiola/Luis Enrique split of seasons is the most extreme of the 35 possible splits (exact p = 1/35).

## 6.3 Summary

| Finding | Robust? |
|---|---|
| Guardiola's network more hub-centred (M1, M2 reversed) | **Yes**: main + all 7 variants |
| More passes to the forward line under LE (M4) | **Yes**: significant throughout, but fails the season condition |
| Fewer central triangles under LE (M3) | **No**: sign stable, significance definition-dependent |
| Progressive passing unchanged (M5) | **Yes**: null throughout |
| Six roles; positions split | **Yes**: except stability at ≥ 1,200 min (0.690) |
| Role mix changed between eras | **Yes**: p = 1/35 in all variants |
| Messi drifted most of the core five (O3) | **Fragile**: 52.5% of resamples |
| Busquets among the least changed (O3) | **Yes**: 98.5% of resamples |
