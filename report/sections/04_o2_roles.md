# 4. O2: Player Roles from How Players Actually Pass

<!-- Draft W3, 2026-12-03. Numbers from notebooks/03_O2_roles.py. Decision IDs refer to docs/DECISIONS.md. Edit into your own voice. -->

## 4.1 Method

**Unit.** Each Barcelona player-season with at least 900 La Liga minutes is one row. Goalkeepers are excluded, because their passing is so different that they would form a trivial cluster of their own (D34). That leaves **101 outfield player-seasons** across the seven seasons.

**Profile.** Each player-season becomes a vector of 25 features describing *how* the player passes, not where the team sheet lists them (D33, D35):

| Group | Features |
|---|---|
| Centrality (2) | PageRank (rescaled by network size) and betweenness in full-match pass networks, minutes-weighted over the season |
| Volume (2) | Completed passes made and received per 90 minutes |
| Space (18) | Share of passes *made* from, and *received* in, each cell of a 3 × 3 grid over the pitch |
| Style (3) | Progressive-pass share, mean pass length, forward-pass share |

**Mining.** The features are standardized (z-scores). PCA then keeps the fewest components that explain at least 80% of the variance, and k-means groups the player-seasons for k = 3–6. The k with the highest silhouette is chosen, a rule fixed in advance (D36). The official clustering for that k is the lowest-inertia solution over 1,000 random starts (D41; see 4.4).

**Checks** (all fixed before clustering):
- **Separation:** silhouette ≥ 0.25.
- **Stability:** across 200 bootstrap resamples of each player's matches, with every step refitted, the median adjusted Rand index (ARI) against the original roles must be ≥ 0.7 (D37).
- **Validity:** the roles must broadly agree with listed positions (ARI > 0.3), yet split at least one position group (D38).
- **Era comparison:** the minutes-weighted role mix is compared between eras with an exact permutation test over all 35 ways to assign the seven seasons to two eras (D12, D39).

## 4.2 Results

PCA keeps four components (85.0% of variance). The first two read almost like a map of the pitch:
- **PC1 (34%)** runs from deep build-up (passing from the defensive third, longer and more forward passes, higher betweenness) to final-third play.
- **PC2 (26%)** runs from the left lane to the right lane.

Silhouette rises steadily with k: 0.328, 0.355, 0.384 and 0.396 for k = 3, 4, 5, 6. So **k = 6** is chosen.

| Criterion | Target | Result |
|---|---|---|
| Number of roles | 3–6 | 6 ✓ |
| Silhouette | ≥ 0.25 | 0.396 ✓ |
| Stability (median ARI over 200 bootstraps) | ≥ 0.7 | 0.839 (5th–95th percentile 0.674–0.932) ✓ |
| Agreement with listed positions (ARI) | > 0.3 | 0.450 ✓ |
| Position groups split | ≥ 1 | 3: central midfield, full-back, winger ✓ |

**All five success criteria are met.**

The clusters were named afterwards, using established tactical terms that match each cluster's defining features (D45):

| Role | n | Defining passing pattern | Typical members |
|---|---|---|---|
| Deep-lying playmaker | 26 | Passes and receives in central midfield; highest volume and PageRank | Busquets, Xavi, Iniesta (2010/11) |
| Advanced forward | 21 | Receives in the final third, left and centre; low volume; few forward passes (lays the ball off) | Suárez, Neymar, Villa, Eto'o |
| Ball-playing centre-back | 17 | Builds from the centre of defence | Piqué, Mascherano, Puyol |
| Left-sided full-back/defender | 16 | Works the left lane from defence into midfield | Alba, Abidal, Maxwell, Umtiti, Keita |
| Advanced playmaker | 14 | Creates from the right half of the attacking third | all six Messi seasons, Rakitić (2015/16) |
| Attacking full-back | 7 | Owns the right flank, high up the pitch | Alves (six seasons), Sergi Roberto (2016/17) |

The left-sided cluster has no single standard name, so it carries a descriptive label. It combines left-backs and left-sided centre-backs, and is defined by the lane they share rather than by their nominal position.

**Roles cut across positions.** Of the listed central midfielders, 15 fall in the deep-lying playmaker role and 6 in the advanced playmaker role. Full-backs divide by side, left-lane versus attacking right flank. Messi, listed as a winger or a centre-forward depending on the season, falls in the same role in every season, alongside a central midfielder (Rakitić). This is exactly what position labels miss.

<!-- Figure: report/figures/o2_pca_roles.png (PC1 × PC2, coloured by role, marker by era). Figures: o2_scree.png, o2_silhouette_k.png, o2_loadings.png. -->

## 4.3 Did the role mix change between eras?

| Role | Guardiola share of minutes | Luis Enrique share | Change |
|---|---|---|---|
| Deep-lying playmaker | 32.1% | 16.3% | **−15.8** |
| Advanced forward | 18.3% | 20.5% | +2.2 |
| Ball-playing centre-back | 18.2% | 16.3% | −1.9 |
| Left-sided full-back/defender | 12.2% | 15.9% | +3.6 |
| Advanced playmaker | 10.3% | 23.7% | **+13.4** |
| Attacking full-back | 8.9% | 7.5% | −1.5 |

The total variation distance between the two eras' role mixes is 0.192. Of the 35 ways to split the seven seasons into a four-season and a three-season group, the actual Guardiola/Luis Enrique split gives the largest distance, so **p = 1/35 = 0.029**. That is the smallest p-value this exact test can produce with seven seasons.

Two shifts carry almost all of the change. **The deep-lying playmaker role's share of minutes halved, and the advanced playmaker role's more than doubled.** This matches O1 from the player side: Guardiola's network revolved around a central organizer, while Luis Enrique's gave more of the ball to creators in the right half of the attacking third, around Messi.

## 4.4 Caveats

- **Near-equal k-means solutions.** For k = 6 there are at least five clusterings within 0.12% of the best inertia, and they agree at ARI 0.76–0.92. Every one of them passes all five criteria, so the conclusions don't depend on which is reported. Individual borderline players are less certain, however: Mascherano 2014/15, Umtiti 2016/17, Keita, and some Iniesta seasons sit between the left-lane and central roles. We report the lowest-inertia solution over 1,000 starts (D41). That choice was made after the first run, and it is disclosed in the decision log together with the first-run figures (silhouette 0.400, stability 0.735, ARI vs positions 0.378).
- **k at the edge of the range.** Silhouette was still rising at k = 6, the largest value the pre-set rule allowed. A finer split might also fit the data.
- **Seven seasons.** The era role-mix test is honest about the unit of comparison, but with seven seasons it cannot produce a p-value below 0.029.
- **Names are interpretive.** The clusters come from the data. The tactical names are labels attached afterwards.
