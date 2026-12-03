# 6. Robustness

<!-- Draft W4, 2026-12-03. Numbers from notebooks/05_robustness.py (report/tables/robust_o1*.csv, robust_o2.csv). Variant (b) independently re-run by the manager. Decision IDs refer to docs/DECISIONS.md. -->

All checks below were listed before they were run (D46). They are descriptive: they show how much the main results depend on our analysis choices, and they cannot overturn the pre-registered verdicts.

## 6.1 O1: team style in the main analysis and seven variants

Every variant reruns the full O1 procedure: the stratified estimate, 10,000 permutations, bootstrap CIs, Benjamini–Hochberg, the season condition and the decision rule.

| Variant | n | M1 | M2 | M3 | M4 | M5 | H1 / H2 |
|---|---|---|---|---|---|---|---|
| Main analysis | 246 | − | − | + | + | 0 | not supported / not supported |
| (a) Window ends at *either* team's first sub or red card | 246 | − | − | 0 | + | 0 | not / not |
| (b) Drop matches with a window under 30 min | 219 | − | − | 0 | + | 0 | not / not |
| (c) Exclude set pieces | 246 | − | − | 0 | + | 0 | not / not |
| (d) 2015/16 restricted to Messi's matches | 241 | − | − | + | + | 0 | not / not |
| (e) M3 triangle edge threshold 2 | 246 | − | − | + | + | 0 | not / not |
| (e) M3 triangle edge threshold 5 | 246 | − | − | 0 | + | 0 | not / not |
| (f) Opponent tiers 1–6 / 7–14 / 15–20 | 246 | − | − | + | + | 0 | not / not |

Key: **−** significant (BH p < 0.05) *opposite* to the prediction; **+** significant in the predicted direction; **0** not significant. No metric passes the season condition in any variant.

What holds, and what doesn't:
- **The headline reversal is the most robust result in the study.** M1 and M2 are significant opposite to the prediction in the main analysis and all seven variants (BH p ≤ 0.009 throughout). Guardiola's Barcelona was the more hub-centred team however the networks are built.
- **M4, front-line reception, is stable.** It shows a higher share under Luis Enrique in every variant (T between +0.036 and +0.043; BH p 0.012–0.034).
- **M5, progressive passing, shows no difference in any variant.** The closest is (c), without set pieces, at BH p = 0.099.
- **M3, midfield triangle share, is fragile.** It keeps its predicted sign everywhere, but loses significance in four variants: the either-team window (p_BH 0.066), dropping short windows (0.109), dropping set pieces (0.109), and the stricter edge threshold of 5 (0.064). It strengthens with the looser threshold of 2 (0.002). The triangle result therefore depends on how a "triangle" and a "window" are defined, and we don't treat it as a finding.
- **The verdicts never change.** H1 and H2 are not supported under every variant.

<!-- Figure: report/figures/robust_o1.png (T and 95% CI per metric under each variant). -->

## 6.2 O2: player roles under five variants

| Variant | n | k | Silhouette | Stability (median ARI) | ARI vs positions | Positions split | Agreement with main roles (ARI) |
|---|---|---|---|---|---|---|---|
| Main (≥ 900 min, 25 features) | 101 | 6 | 0.396 | 0.839 | 0.450 | CM, FB, W | — |
| ≥ 600 min | 113 | 6 | 0.384 | 0.819 | 0.412 | CB, CM, FB | 1.00 (on the 101 shared) |
| ≥ 1,200 min | 92 | 6 | 0.406 | **0.690** | 0.389 | CM, FB, W | 0.71 |
| Forced k = 5 | 101 | 5 | 0.384 | 0.863 | 0.421 | CM, FB, W | 0.88 |
| Forced k = 7 | 101 | 7 | 0.410 | 0.815 | 0.395 | CM, FB, W | 0.74 |
| Spatial features only | 101 | 6 | 0.458 | 0.863 | 0.351 | CM, FB, W | 0.53 |

- **Every variant passes every O2 criterion except one.** At ≥ 1,200 minutes, stability falls just below the 0.7 target (0.690). That variant has the smallest sample, at 92 player-seasons.
- **The core structure survives.** Busquets and Xavi always share a role. Busquets, Messi and Alves land in three distinct roles in every variant except k = 5, where Messi and Alves merge. All six named roles stay distinct at 600 and 1,200 minutes and at k = 7.
- **Location alone is not enough.** The spatial-only features give the best separation (0.458), but they agree least with the main roles (0.53) and with positions (0.351). Without the volume and centrality features, Messi groups with the advanced forwards. That is the clearest sign that *how much* a player is involved, not just *where*, is what distinguishes the advanced playmaker role.
- **The era shift in roles is present in every variant.** In all six, the actual Guardiola/Luis Enrique split of seasons is the most extreme of the 35 possible splits (exact p = 1/35).

## 6.3 Summary

| Finding | Robust? |
|---|---|
| Guardiola's network more hub-centred (M1, M2 reversed) | **Yes**: main + all 7 variants |
| More passes to the forward line under Luis Enrique (M4) | **Yes**: significant in main + all 7, but fails the season condition |
| Fewer central triangles under Luis Enrique (M3) | **No**: sign stable, significance depends on definitions |
| Progressive passing unchanged (M5) | **Yes**: null in main + all 7 |
| Six roles; positions split | **Yes**: all variants pass, except stability at ≥ 1,200 min (0.690) |
| Role mix changed between eras | **Yes**: p = 1/35 in all variants |
| Messi changed most of the core five (O3) | **Fragile**: holds in only 52.5% of bootstrap resamples |
| Busquets among the least changed (O3) | **Yes**: 98.5% of resamples |
