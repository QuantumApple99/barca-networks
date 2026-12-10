# 3. O1: Did the Two Styles Differ?

## 3.1 Method

For every match I compute five metrics on each team's starting-XI network (Section 2.3) and take **Barcelona's value minus the opponent's**. Differencing within a match removes factors shared by both teams on the day, such as pitch, weather, referee and game state.

| Metric | Measures | Hyp. | Predicted (LE − G) |
|---|---|---|---|
| M1 PageRank Gini | Inequality of players' passing importance | H2 | higher |
| M2 Betweenness centralization | Dependence on one bridge player | H1, H2 | higher |
| M3 Midfield triangle share | Share of closed passing triangles formed by central players | H1 | lower |
| M4 Front-line reception share | Share of passes received by the forward line | H2 | higher |
| M5 Progressive pass share | Passes from outside the own defensive 40% that end ≥ 25% closer to goal | H2 | higher |

**The era effect T** is the Luis Enrique (LE) minus Guardiola (G) difference in these per-match values. It is estimated *within* the six strata (venue × opponent's final position 1–4, 5–10, 11–20) and then averaged, so that like is compared with like.

- **Significance:** stratified permutation test (10,000 within-stratum shuffles of era labels, two-sided).
- **Uncertainty:** stratified bootstrap 95% confidence interval (10,000 resamples).
- **Multiple testing:** Benjamini–Hochberg (BH) [12] across the five metrics.

These choices, and the decision rule below, were fixed in writing before any era comparison was run.

**Decision rule.** A metric *supports* its hypothesis if its BH-adjusted p < 0.05 with the predicted sign and all seven season averages fall on their era's predicted side of the midpoint between the two era means. H1 requires support from both of its metrics (M2, M3); H2 requires at least three of its four (M1, M2, M4, M5).

## 3.2 Results

| Metric | T (95% CI) | p (BH) | Sign | Seasons |
|---|---|---|---|---|
| M1 | −0.035 (−0.051, −0.019) | < 0.001 | **opposite** | fail |
| M2 | −0.080 (−0.113, −0.048) | < 0.001 | **opposite** | fail |
| M3* | −0.079 (−0.147, −0.012) | 0.030 | predicted | fail |
| M4 | +0.037 (+0.008, +0.067) | 0.030 | predicted | fail |
| M5 | +0.009 (−0.006, +0.024) | 0.28 | — | fail |

\* n = 236 matches; 10 team windows without a qualifying triangle, all short, are excluded from M3 only. All other metrics use n = 246. Unadjusted p-values are < 0.001, < 0.001, 0.024, 0.019 and 0.28.

The two smallest p-values lie at the permutation floor of 1/10,001: none of the 10,000 shuffles produced a difference as large as the observed one. An ordinary least-squares regression of each metric on era, venue and opponent position (HC3 standard errors) yields era coefficients within 0.001 of T for every metric.

**Verdict under the pre-registered rule: neither H1 nor H2 is supported.** Figure 2 plots T and its confidence interval for each metric; Appendix Figure A1 shows the season means used by the season condition.

![Figure 2. Era effect T (Luis Enrique minus Guardiola, Barça minus opponent) for each metric with 95% bootstrap confidence intervals; the predicted sign is indicated for each metric.](../figures/o1_forest.png)

## 3.3 Interpretation

**The concentration hypothesis is reversed.** H2 predicted that Luis Enrique's Barcelona would channel its passing through fewer players. The data show the opposite, and these are the two largest effects in the study:
- Relative to its opponents, Guardiola's Barcelona was *more* unequal in passing importance (M1) and *more* dependent on a single bridge player (M2).
- The change originates with Barcelona rather than its opponents. Barcelona's own PageRank Gini fell from 0.209 to 0.174 and its betweenness centralization from 0.279 to 0.213, whereas the opponents' values were stable (0.225 → 0.225 and 0.218 → 0.234).

**Two predicted shifts appear on average but not season by season.** Under Luis Enrique a smaller share of Barcelona's passing triangles was central (M3) and more passes reached the forward line (M4), both as predicted, but neither holds in every season:
- 2014/15, Luis Enrique's first and treble-winning season, still resembles a Guardiola side on both M3 (0.116, above the 0.080 midpoint) and M4 (−0.054, below the −0.040 midpoint).
- Within the Guardiola era, 2009/10 already falls on the Luis Enrique side of the midpoint for M3 (0.053), as does 2008/09 for M4 (+0.002).

The eras therefore overlap, and the change appears gradual rather than a discrete break at the coaching transition; under the decision rule, the shift is not consistent enough to count as support.

**Progressive passing (M5) did not change.** Relative to their opponents, both sides advanced the ball at similar rates.

## 3.4 Exploratory analysis: identifying the hubs

*This analysis was not pre-registered; it describes the result above rather than testing a hypothesis.*

To locate the source of the Guardiola-era concentration, I recorded the Barcelona starter with the highest PageRank and the highest betweenness in each match.

| | Guardiola (136) | Luis Enrique (110) |
|---|---|---|
| Top PageRank, most often | Xavi 62% (Iniesta 11%) | Iniesta 18%, Messi 17%, Neymar 10% |
| Top betweenness, most often | Xavi 46% (Iniesta 8%) | Mascherano 21%, Alba 16%, Piqué 13% |
| Mean of match-max PageRank | 0.153 | 0.136 |

Under Guardiola the network had a single dominant hub, Xavi. Under Luis Enrique the hub role rotated among several players, and Messi was the top-PageRank player in 19 matches, up from 3. In these data, then, "tiki-taka" denotes *circulation through a central organizer* rather than an evenly shared ball. This is a sharper characterization than the popular one, and it is consistent with the single-match illustration in the proposal (Figure 1: Gini 0.230 in 2010 vs. 0.170 in 2015, with Xavi as the hub).
