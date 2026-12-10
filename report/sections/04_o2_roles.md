# 4. O2: Player Roles from Passing Behaviour

## 4.1 Method

**Unit of analysis.** Each Barcelona player-season with at least 900 La Liga minutes forms one observation. Goalkeepers are excluded because their passing is distinct enough to form a trivial cluster, leaving **101 outfield player-seasons** across the seven seasons.

**Profile.** Each player-season is represented by 25 features describing *how* the player passes, independent of the listed position:

| Group | Features |
|---|---|
| Centrality (2) | PageRank (× network size) and betweenness in full-match networks, minutes-weighted |
| Volume (2) | Completed passes made and received per 90 minutes |
| Space (18) | Share of passes *made* from and *received* in each cell of a 3 × 3 pitch grid |
| Style (3) | Progressive-pass share, mean pass length, forward-pass share |

**Mining.** Features are standardized (z-scores). PCA retains the fewest components explaining at least 80% of the variance, and k-means is fitted for k = 3–6. The k with the highest silhouette is selected, a rule fixed in advance; the official clustering for that k is the lowest-inertia solution over 1,000 random initializations.

**Evaluation criteria** (all fixed before clustering):
- **Separation:** silhouette ≥ 0.25 [13].
- **Stability:** across 200 bootstrap resamples of each player's matches, with the full pipeline refitted, the median adjusted Rand index (ARI) [14] against the original assignment must be ≥ 0.7.
- **Validity:** roles must broadly agree with listed positions (ARI > 0.3) while splitting at least one position group.
- **Era comparison:** the minutes-weighted role mix is compared between eras with an exact permutation test over all 35 assignments of the seven seasons to two eras.

## 4.2 Results

PCA retains four components (85.0% of variance). The first two have a clear spatial interpretation:
- **PC1 (34%)** runs from deep build-up (passes from the defensive third, longer and more forward passes, higher betweenness) to final-third play.
- **PC2 (26%)** runs from the left lane to the right lane.

The silhouette increases monotonically with k (0.328, 0.355, 0.384 and 0.396 for k = 3, 4, 5, 6), so **k = 6** is selected.

| Criterion | Target | Result |
|---|---|---|
| Number of roles | 3–6 | 6 ✓ |
| Silhouette | ≥ 0.25 | 0.396 ✓ |
| Stability (median ARI) | ≥ 0.7 | 0.839 ✓ (5th–95th pct. 0.674–0.932) |
| ARI vs. positions | > 0.3 | 0.450 ✓ |
| Position groups split | ≥ 1 | 3 ✓ (CM, FB, W) |

**All five success criteria are met.** The clusters were named afterwards with established tactical terms matching each cluster's defining features:

| Role | n | Defining pattern | Typical members |
|---|---|---|---|
| Deep-lying playmaker | 26 | Central-midfield passing; highest volume and PageRank | Busquets, Xavi, Iniesta (all 7 seasons) |
| Advanced forward | 21 | Receives in final third (left, centre); low volume; lays the ball off | Suárez, Neymar, Villa, Eto'o |
| Ball-playing centre-back | 17 | Builds play from central defence | Piqué, Mascherano, Puyol |
| Left-sided full-back/defender | 16 | Left lane, defence into midfield | Alba, Abidal, Maxwell, Umtiti, Keita |
| Advanced playmaker | 14 | Creates from the right half of the attacking third | Messi (all 7 seasons), Rakitić (2015/16) |
| Attacking full-back | 7 | High on the right flank | Alves (6 seasons), Sergi Roberto (2016/17) |

The left-sided cluster has no single standard name and therefore carries a descriptive label; it combines left-backs and left-sided centre-backs, defined by the lane they share rather than their nominal position.

**Roles cut across positions.** Of the listed central midfielders, 15 fall in the deep-lying playmaker role and 6 in the advanced playmaker role. Full-backs divide by side, into a left-lane and an attacking right-flank role. Messi, listed as a winger or centre-forward depending on the season, occupies the same role in every season alongside a central midfielder (Rakitić). Position labels cannot capture these distinctions. Figure 3 shows the player-seasons on the first two principal components.

![Figure 3. Outfield player-seasons on PC1 (build-up to final third) and PC2 (left to right lane), coloured by role, with marker shape indicating era.](../figures/o2_pca_roles.png)

## 4.3 Change in the role mix between eras

| Role | G share | LE share | Change |
|---|---|---|---|
| Deep-lying playmaker | 32.1% | 16.3% | **−15.8** |
| Advanced forward | 18.3% | 20.5% | +2.2 |
| Ball-playing centre-back | 18.2% | 16.3% | −1.9 |
| Left-sided FB/defender | 12.2% | 15.9% | +3.6 |
| Advanced playmaker | 10.3% | 23.7% | **+13.4** |
| Attacking full-back | 8.9% | 7.5% | −1.5 |

Shares are of minutes played in each era (G = Guardiola, LE = Luis Enrique). The total variation distance between the two eras' role mixes is 0.192. Of the 35 ways to split the seven seasons into groups of four and three, the actual Guardiola/Luis Enrique split produces the largest distance, so **p = 1/35 = 0.029**, the smallest p-value attainable by this exact test with seven seasons.

Two roles account for almost all of the change: **the deep-lying playmaker's share of minutes halved, while the advanced playmaker's more than doubled.** This mirrors the O1 result from the player side. Guardiola's network revolved around a central organizer, whereas Luis Enrique's allocated more of the ball to creators in the right half of the attacking third, around Messi.

## 4.4 Near-equivalent solutions

For k = 6 there are at least five clusterings within 0.12% of the best inertia, which agree with one another at ARI 0.76–0.92. All five satisfy every criterion, so the conclusions do not depend on which is reported. Individual assignments are less certain: across 200 refits from different random starts, the least stable are Fàbregas 2011/12, Keita (2008/09 and 2010/11), Mascherano 2014/15 and most of Iniesta's seasons. In roughly half of the refits those Iniesta seasons move to the left-sided role, consistent with his position on the left of the midfield three. I report the lowest-inertia solution over 1,000 starts. This choice was made after the first run, whose figures were: silhouette 0.400, stability 0.735, ARI vs. positions 0.378.
