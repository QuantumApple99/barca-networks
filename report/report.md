# Mining Barcelona's Passing Networks and Player Roles: Guardiola vs. Luis Enrique

::center Aniket Panthri (apanthri) · SI 671 Data Mining · University of Michigan · December 2026

::center Code: https://github.com/QuantumApple99/barca-networks

# Abstract

Playing style in football is widely discussed but rarely measured. Using StatsBomb open event data for 246 La Liga matches, I compare Barcelona's treble-winning sides under Guardiola (2008/09–2011/12) and Luis Enrique (2014/15–2016/17). Each match is represented as a directed pass network and summarized with PageRank- and betweenness-based metrics; player roles are discovered with PCA and k-means on season-level passing profiles; and role succession is traced with cosine similarity. Era differences are evaluated with stratified permutation tests under decision rules fixed before any comparison was run. Neither hypothesis is supported. The expected concentration of play on the front three under Luis Enrique is reversed: Guardiola's Barcelona was the more hub-centred team, with Xavi as the hub, in the main analysis and in all seven robustness variants. Passing profiles separate into six roles that correspond to established tactical archetypes. The deep-lying playmaker's share of minutes halved (32% to 16%) while the advanced playmaker's more than doubled (10% to 24%; exact p = 1/35), and no later player closely reproduces Xavi's profile. The pipeline regenerates every table byte-identically from the raw data in about two minutes.

# 1. Introduction

Descriptions of football style are a staple of commentary, yet they are rarely operationalized. Labels such as "tiki-taka" or "vertical play" are used freely but seldom tied to quantities that can be checked, compared across seasons or used in practice. Quantitative definitions of style matter to analysts preparing for opponents, and role-based comparisons matter to scouts asking which player in one squad resembles which player in another.

Barcelona provides a natural comparison. Its 2008/09 side under Pep Guardiola and its 2014/15 side under Luis Enrique each won the league, the domestic cup and the European Cup in a single season, yet they are usually described as stylistically distinct: the former through a positional game built on midfield triangles, the latter as faster and routed through the front three of Messi, Suárez and Neymar. I ask whether this difference is measurable in event data, and how player roles persisted or were handed on between the two eras. The data are StatsBomb's open data [1], covering 246 of Barcelona's 266 La Liga matches across seven seasons (Section 2).

The project proposal stated two hypotheses, which I retain unchanged:
- **H1:** Guardiola's passing ran through midfield triangles shared by several players.
- **H2:** Luis Enrique's passing was more concentrated and vertical, funnelled to the front three.

The project has three objectives:
- **O1:** test whether the two styles differ, using five per-match network metrics, permutation tests and confidence intervals (Section 3).
- **O2:** discover player roles from passing behaviour rather than listed positions (Section 4).
- **O3:** trace how roles changed hands between the eras (Section 5).

Section 6 assesses the sensitivity of these results to analysis choices.

**Contributions.** (1) A pre-registered between-era comparison: every metric, statistic and decision rule was fixed in writing before any era comparison was run. (2) Player roles derived from passing profiles, evaluated for separation, stability and agreement with listed positions, and named with established tactical terms only after clustering. (3) A role-succession analysis that identifies which players changed and who took over departing players' roles.

**Preview of findings.** The central hypothesis is reversed, and neither H1 nor H2 is supported under the frozen rule. The strongest effects run against H2: relative to its opponents, Guardiola's Barcelona was the *more* unequal and *more* hub-centred team, with Xavi as the hub. Six roles emerge from the passing data; the deep-lying playmaker's share of minutes halved, while that of the advanced playmaker, the role occupied by Messi, more than doubled. No single player inherited Xavi's profile. Taken together, the results describe a transition from a hub-and-spoke network to a flatter one.

## 1.1 Related work

Modelling a team's passing as a network, with players as nodes and passes as weighted edges, is well established. Peña and Touchette [2] proposed characterizing football strategies with network measures. Duch, Waitzman and Amaral [3] used single-tournament pass networks to quantify individual contributions, and Clemente et al. [5] related network measures for the 32 national teams at the 2014 World Cup to goals scored. Gyarmati, Kwak and Rodriguez [4] searched for distinctive team styles in passing sequences, and Buldú et al. [6] survey network-science approaches to passing networks, including their spatial, temporal and multilayer structure. The closest prior work is Buldú et al. [7], who compare Guardiola's Barcelona with its opponents over the 2009/10 league season and find that its networks stand out on several measures. These studies typically examine a single team, season or tournament.

For roles, PlayeRank [8] assigns each player a role from their average position in a match and rates performance within that role, and Aalbers and Van Haaren [9] propose a taxonomy of player roles identified from event data. Both start from positions or a predefined role set; I instead cluster passing profiles without labels and name the clusters afterwards.

Relative to this literature, the project contributes a between-era comparison of Barcelona's two treble-winning sides under frozen decision rules and a season-level consistency condition; roles discovered from passing behaviour and tested for stability under resampling; and a similarity-based analysis of role succession. The graph and statistical tools are standard: PageRank [10], Freeman's betweenness centralization [11], the Benjamini–Hochberg procedure [12], the silhouette coefficient [13] and the adjusted Rand index [14].

# 2. Data and Network Construction

## 2.1 Source and scope

StatsBomb Open Data [1] records every on-ball event in a match (passes, carries, receptions, shots and others) with coordinates on a 120 × 80 pitch, oriented so that each team attacks towards x = 120. I use Barcelona's La Liga matches from two eras:

| Era | Seasons | Matches (of 38) |
|---|---|---|
| Guardiola | 2008/09–2011/12 | 31, 35, 33, 37 = 136 |
| Luis Enrique | 2014/15–2016/17 | 38, 38, 34 = 110 |

These 246 matches are a subset of the 266 league matches played. StatsBomb's Barcelona releases were collected around Lionel Messi's career, so outside the complete 2015/16 season they largely cover matches in which Messi played; both 2008/09 matches against Mallorca are absent. The comparison is therefore best interpreted as one of "Barcelona with Messi", a description that fits nearly every match in both eras.

For each match I also record venue and the opponent's final league position. Final tables are computed from match results published by football-data.co.uk [15] using La Liga's head-to-head tiebreak; the 2015/16 table computed this way is identical to one derived from StatsBomb's own complete 2015/16 results. Opponents are grouped into three tiers (positions 1–4, 5–10 and 11–20), giving six venue × tier strata. The smallest stratum contains 9 matches per era.

## 2.2 Passes

The 246 matches contain 255,199 pass events across both teams. A pass is **completed** when StatsBomb records no failed outcome. Barcelona completed 86.3% of its passes and its opponents 71.5%; this asymmetry is one reason every team-level metric is analysed as a within-match difference, *Barcelona minus opponent*. All pass types are included, including set pieces (corners, free kicks, throw-ins, goal kicks and kick-offs). Set pieces account for 16% of completed passes and are flagged so that a robustness check can exclude them.

## 2.3 Pass networks

For each match and team I construct a **directed, weighted pass network** in which nodes are players and the weight of edge *i → j* is the number of completed passes from *i* to *j*.

- **Team-style networks (O1)** contain the **starting XI only**, from kick-off until that team's first substitution or red card. Truncating at this point fixes the network at 11 nodes and avoids combining players who never shared the pitch.
  - Barcelona's windows average 60.0 minutes (median 61.8); opponents' average 56.6.
  - Of Barcelona's 246 windows, 236 end on a substitution, 8 on a red card, and 2 run the full match.
  - The windows contain 133,950 completed passes: 98,289 by Barcelona and 35,661 by opponents.
  - In 27 matches one team's window is shorter than 30 minutes, usually because of an early substitution or dismissal. These matches remain in the main analysis and are removed in a robustness check, which also tests two alternative cut-offs: the first substitution by *either* team, and the full match.
- **Player-profile networks (O2, O3)** cover the **full match** and include every player who appeared, so that substitutes contribute to their season profiles.

Each node also carries the player's starting position, mapped to seven groups (GK, CB, FB, DM, CM, W, CF), and the player's mean touch location within the window, which the midfield-triangle metric uses. Across the seven seasons, 69 Barcelona players appear, and **108 player-seasons reach the 900-minute threshold** used for role discovery (14, 16, 14 and 18 in Guardiola's seasons; 17, 13 and 16 in Luis Enrique's). The table below traces the raw data to the analysis sets, and Figure 1 shows one starting-XI network from each era.

| Stage | Count |
|---|---|
| Barcelona league matches, seven seasons | 266 |
| Matches in StatsBomb Open Data | 246 (136 + 110) |
| Pass events, both teams | 255,199 |
| Completed passes in O1 windows | 133,950 |
| … by Barcelona / by opponents | 98,289 / 35,661 |
| Barcelona players who appear | 69 |
| Player-seasons ≥ 900 minutes | 108 |
| Outfield player-seasons (O2, O3) | 101 |

![Figure 1. Barça starting-XI pass networks up to the first substitution against Real Madrid on 29 Nov 2010 (Guardiola era, 5–0) and 22 Mar 2015 (Luis Enrique era, 2–1). Node size is proportional to PageRank; edges with at least 3 passes are shown. Single matches, for illustration only.](figures/fig1_pass_networks.png =6.0)

## 2.4 Validation

Each pipeline stage was validated against the raw files. For match 69276 (Barcelona 3–0 Atlético Madrid, 2011) the pipeline reproduces the raw totals of 1,196 passes, 1,138 with a recipient and 1,022 completed. Independently recomputed window cut-offs agree with the pipeline for 24 team-matches, and network edge weights sum to independently counted completed passes for 60 team-matches. Substitution times from lineups agree with substitution events to within 0.15 minutes. One source error was found: in match 70220 StatsBomb's lineup places 12 Barcelona players on the pitch for about five minutes. Because this affects only minutes played, it is left as recorded.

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

![Figure 2. Era effect T (Luis Enrique minus Guardiola, Barça minus opponent) for each metric with 95% bootstrap confidence intervals; the predicted sign is indicated for each metric.](figures/o1_forest.png =4.4)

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

![Figure 3. Outfield player-seasons on PC1 (build-up to final third) and PC2 (left to right lane), coloured by role, with marker shape indicating era.](figures/o2_pca_roles.png =4.3)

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

# 5. O3: Role Succession

## 5.1 Method

O3 uses the same 25-feature passing profiles as O2, z-scored over all 101 player-seasons. For each player and era, the **era profile** is the minutes-weighted mean of that player's qualifying season profiles. Two quantities are derived from it:

- **Drift:** for players qualifying (≥ 900 minutes) in both eras, the cosine distance between their Guardiola-era and Luis Enrique-era profiles. Cosine distance compares the *shape* of a profile rather than its magnitude: 0 indicates an identical pattern, 1 an unrelated one and 2 an opposite one.
- **Successors:** for departing players whose Guardiola-era role was handed on (Xavi, Puyol, Villa, Pedro), the three Luis Enrique-era profiles of *other* players most similar to the departing player's Guardiola-era profile.

Uncertainty is estimated from 200 bootstrap resamples of each player's matches, recomputing features and z-scores each time.

**Pre-specified sanity check.** Messi, who moved from a central striking role to the right side, should show the largest drift among the five core players present in both eras (Messi, Iniesta, Busquets, Piqué, Alves); Busquets, whose role barely changed, should drift less than the median player.

## 5.2 Drift

Nine outfield players qualify in both eras (median drift 0.074).

| Player | Drift | 95% CI | O2 role(s) |
|---|---|---|---|
| Xavi | 0.235 | 0.123–0.454 | Deep-lying playmaker (LE: 2014/15 only) |
| Adriano | 0.131 | 0.052–0.707 | Left-sided FB/defender |
| **Messi** | **0.092** | 0.066–0.126 | Advanced playmaker, all 7 |
| Mascherano | 0.091 | 0.052–0.184 | Deep-lying playmaker (2010/11) → ball-playing CB |
| **Iniesta** | **0.074** | 0.055–0.132 | Deep-lying playmaker, all 7 |
| **Piqué** | **0.071** | 0.046–0.125 | Ball-playing CB, all 7 |
| Pedro | 0.040 | 0.027–0.146 | Advanced forward |
| **Busquets** | **0.034** | 0.023–0.077 | Deep-lying playmaker, all 7 |
| **Alves** | **0.015** | 0.012–0.032 | Attacking full-back throughout |

**The sanity check passes on the point estimates:** Messi has the largest drift among the core five (0.092), and Busquets (0.034) falls below the median (0.074). **Only the Busquets half is robust, however.** Busquets remains below the median in 98.5% of bootstrap resamples, whereas Messi ranks first of the five in only 52.5%, because his margin over Iniesta and Piqué is small and their intervals overlap. The more defensible reading is that the core of both teams retained its roles, with Busquets and Alves the most stable. Messi changed *within* his role rather than leaving it: he was an advanced playmaker in every season, but his pattern shifted more than most. Figure 4 shows the drift estimates with bootstrap intervals.

![Figure 4. Role drift (cosine distance between a player's Guardiola-era and Luis Enrique-era profiles) with 95% bootstrap intervals; the core five are highlighted and the median of the nine players is shown as a line.](figures/o3_drift.png =3.9)

**Xavi drifted most**, but this does not make him an exception to the role structure. His Luis Enrique-era profile rests on a single reduced season (2014/15, 1,852 minutes, his last), so the very wide interval largely reflects a veteran's diminishing role. Mascherano shows the clearest *role* change in the data, moving from the deep-lying playmaker role into central defence.

Two caveats apply. With only nine players, the "median player" is simply the fifth value. Drift estimates are also not strictly comparable, because players contribute different numbers of seasons and minutes to each era and a one-season era profile is noisier.

## 5.3 Successors

| Departing (role) | 1st | 2nd | 3rd |
|---|---|---|---|
| **Xavi** (deep-lying playmaker) | Busquets 0.42 | Messi 0.36 | Iniesta 0.32 |
| **Puyol** (ball-playing CB) | Bartra 0.86 | Piqué 0.68 | Mascherano 0.67 |
| **Villa** (advanced forward) | Pedro 0.83 | Suárez 0.81 | Arda Turan 0.79 |
| **Pedro** (advanced forward) | D. Suárez 0.87 | A. Gomes 0.68 | Suárez 0.67 |

Values are cosine similarities between the departing player's Guardiola-era profile and each candidate's Luis Enrique-era profile.

**No one replaced Xavi.** His closest match, Busquets at 0.42, is weak, whereas every other departing player has a top successor above 0.83. The overlap with Busquets lies in central-zone passing volume; that with Messi lies in network importance (PageRank and passes received). Xavi's function was thus *redistributed* rather than inherited. This is the player-level counterpart of O1's reversal, in which the network lost its single dominant hub, and of O2's role mix, in which the deep-lying playmaker share of minutes halved.

**Puyol and Villa had clear successors.** Puyol's central-defensive profile reappears in Bartra (0.86, from a single 1,068-minute season), and then in Piqué and in Mascherano after his move to defence. Villa's role passed to Pedro and Suárez, consistent with how the front line was rebuilt.

**Pedro's matches require caution.** His closest profiles (Denis Suárez, André Gomes) share his network position, i.e. his betweenness and PageRank, more than his wide attacking play; they are similar *profiles*, not tactical replacements.

Bootstrap support varies by successor. Busquets and Messi remain in Xavi's top three in 99.5% and 97% of resamples, and Bartra remains in Puyol's in 98.5%. Several third-ranked candidates are less certain: Iniesta for Xavi (47%), André Gomes for Pedro (49.5%) and Arda Turan for Villa (62.5%). Appendix Figure A2 shows the candidates for each departing player.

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

# 7. Discussion

## 7.1 A consistent picture across objectives

The three objectives address different questions but converge. O1 shows that, relative to its opponents, Guardiola's Barcelona had the more unequal PageRank distribution (M1) and the more bridge-dependent network (M2), and that the change originated with Barcelona itself. The exploratory hub analysis identifies the bridge: Xavi was the top-PageRank player in 62% of Guardiola-era matches, whereas under Luis Enrique the top position rotated and Messi's count rose from 3 matches to 19. O2 recovers the same change from the player side: the deep-lying playmaker role (Busquets, Xavi, Iniesta) fell from 32% to 16% of minutes, while the advanced playmaker role (Messi) rose from 10% to 24%. O3 adds the individual view: Xavi's profile has no close successor (best match Busquets, 0.42, against 0.83 or more for every other departing player), so his function was redistributed rather than inherited.

Taken together, the evidence describes a shift from a hub-and-spoke network organized around one central player to a flatter network in which more of the ball reaches right-sided creators around Messi and, to a lesser extent, the forward line (M4 is higher under Luis Enrique in every variant in Section 6, although not in every season). This contradicts the proposal's expectation of a more concentrated Luis Enrique side.

## 7.2 Is "tiki-taka" an evenly shared ball?

The popular image of Guardiola's side is of possession shared evenly among interchangeable midfielders. These data do not support that image: the network was more concentrated on a single player than Luis Enrique's, and "circulation" meant circulation through a central organizer. The claim applies to 136 matches with Messi rather than to every interpretation of tiki-taka. M3, the metric closest to the triangle idea behind H1, moved in the predicted direction on average but is the study's most fragile result (Section 6.1), so the data neither confirm nor refute the midfield-triangle component of H1.

## 7.3 Fragile results

Three results should not be relied upon (Section 6.3). The midfield-triangle difference (M3) depends on how triangles and windows are defined. Messi ranks first in O3 drift in only about half of the resamples. And the season means overlap: 2014/15 still resembles a Guardiola side on M3 and M4, suggesting a gradual transition rather than a clean break at the coaching change.

## 7.4 Pre-registration and the one disclosed change

Fixing the O1 and O2 rules before running them removed the latitude to reinterpret the results post hoc. The main finding illustrates this: M1 and M2 came out opposite to H2, and the frozen two-sided rule offered no way to read that as partial support. One change was made after a first O2 run: an independent re-run revealed at least five near-equivalent k-means solutions, so I defined the official clustering as the lowest-inertia solution over 1,000 starts. All five solutions satisfy every O2 criterion, and Section 4.4 reports the first-run figures. The pre-registration is self-imposed: the rules were written down before the runs but not lodged with an external registry.

## 7.5 Limitations

- **Observational design.** An era bundles the coach, the squad and player aging; Xavi aged and departed while Suárez and Neymar arrived. I therefore describe differences and make no causal claims.
- **Coverage.** Outside 2015/16 the data mostly cover matches Messi played, and 2008/09 lacks both Mallorca matches; the results concern Barcelona with Messi.
- **Non-independence.** Matches within a season share a squad and form, so match-level p-values may be optimistic. The season condition and the season-level role-mix test partly address this, and the season condition is precisely where M3 and M4 fail.
- **Seven seasons.** The role-mix test has only 35 possible labelings and cannot produce p below 0.029; era-level conclusions rest on two groups of seasons.
- **Interpretive labels.** The clusters are data-driven, but the tactical names, and the descriptive label for the left-sided cluster, were assigned afterwards. The silhouette was still increasing at k = 6, the largest k permitted, so a finer partition may also fit.

## 7.6 Future work

1. **Bridge the gap between eras.** StatsBomb Open Data also covers Barcelona's 2012/13 and 2013/14 seasons (Vilanova and Martino), and 2004/05 to 2020/21 overall. Applying the frozen pipeline to all 17 seasons, with change-point detection on season-level M1 and M2, would show whether the shift coincided with a coaching change or tracked Xavi's decline, as the season overlap in Section 3 suggests.
2. **League context.** The 2015/16 La Liga release is a complete season (380 matches). Computing M1–M5 for all 20 teams would show whether Barcelona's concentration is unusual for the league or typical of possession-oriented sides.
3. **Stronger opponent control.** A mixed-effects model with an opponent random effect would replace the six opponent strata and exploit each opponent's repeated meetings with Barcelona.
4. **Soft role assignment.** A Gaussian mixture model in place of k-means would assign each player-season a probability per role, so that borderline players such as Iniesta (Section 4.4) are described as mixed rather than forced into one role.

# 8. Conclusion

| Obj. | Success criterion (proposal) | Result | Met? |
|---|---|---|---|
| O1 | H1: M2 and M3 significant (BH p < 0.05) in the predicted direction and in all season means. H2: 3 of 4 of M1, M2, M4, M5 | M1, M2 significant but reversed; M3, M4 predicted but fail season condition; M5 null; same in all 7 variants | Tested; H1, H2 rejected |
| O2 | 3–6 roles; silhouette ≥ 0.25; stability ≥ 0.7; ARI vs. positions > 0.3; ≥ 1 position split; era test | 6 roles; 0.396; 0.839; 0.450; 3 split; p = 1/35 | Yes (≥ 1,200-min variant: stability 0.690) |
| O3 | Drift ranking and successors; Messi first of core five, Busquets below median | Messi 0.092 (first), Busquets 0.034 (median 0.074); successors for Xavi, Puyol, Villa, Pedro | Yes; Messi first in only 52.5% of resamples |

**Key findings.**
1. **The concentration hypothesis is reversed (O1).** Relative to opponents, Barcelona's passing was more concentrated on one player under Guardiola than under Luis Enrique, under every network construction tested. Xavi was the top-PageRank player in 62% of Guardiola-era matches; no Luis Enrique-era player exceeded 18%.
2. **The triangle and front-line predictions do not hold (O1).** Both shift in the predicted direction on average but fail the season-level condition, and the triangle result is definition-dependent. Neither hypothesis is supported.
3. **Six passing roles cut across positions, and their mix shifted (O2).** The deep-lying playmaker's share of minutes halved (32% to 16%) and the advanced playmaker's more than doubled (10% to 24%), the most extreme of all 35 possible era splits.
4. **No one replaced Xavi (O3).** His closest successor profile (Busquets, 0.42) is weak, whereas Puyol, Villa and Pedro each have a successor above 0.83.

These results characterize two squads and two coaches jointly rather than the effect of a coach. They also illustrate the value of fixing decision rules in advance: the main hypothesis was not supported, and the study can state this unambiguously.

# 9. Deliverables, Contributions and AI Use

**Deliverables.**
- **Code repository** (public): https://github.com/QuantumApple99/barca-networks. `python run_all.py` regenerates every table in this report byte-identically from the raw data in about two minutes; 56 tests cover the pipeline, metrics, statistics, roles, succession, robustness and the dashboard.
- **Dashboard** (Streamlit) with three views: a network viewer (O1), a role map on the PCA plane (O2) and a similar-player search (O3). It runs from the committed processed data, so the raw data are not required.
- **This report** and an accompanying **video** walkthrough (about 5 minutes).

**How to run.** With Python 3.12 or later:

```
git clone https://github.com/QuantumApple99/barca-networks
cd barca-networks
pip install -r requirements.txt
streamlit run app/streamlit_app.py  # dashboard
pytest                # 7 tests need the raw data
./scripts/download.sh # optional: raw data, 800 MB
python run_all.py     # optional: rebuild outputs
```

**Data credit.** Data courtesy of StatsBomb. The event data are StatsBomb Open Data [1], used under StatsBomb's open-data terms, which require work based on the data to credit StatsBomb as the source. League tables were computed from match results published by football-data.co.uk [15].

**Contributions and AI use.** Aniket Panthri is the only author. Generative AI assisted this project, as the course permits with citation. Aniket Panthri chose the question and scope, set the hypotheses and decision rules, directed the analysis, reviewed the AI-assisted text and checks, and authored the analysis, dashboard and test code, using Claude's skeletons as the starting structure, and is responsible for the submitted work.

Anthropic Claude (through Claude Code) designed the repository architecture and produced the code skeletons. It also helped with background research for the proposal, wrote the report build scripts (`report/tools/`), helped write and edit this report, designed the video slides, revised the narration, and re-verified the pipeline and headline figures.

Some of these checks recomputed results with separate code rather than the production pipeline (for example `scripts/verify_o2_independent.py`), but they are not human peer review.

# References

1. StatsBomb Open Data. https://github.com/statsbomb/open-data (accessed 2026).
2. Peña, J. L., and Touchette, H. (2012). A network theory analysis of football strategies. arXiv:1206.6904. In *Sports Physics: Proceedings of the 2012 Euromech Physics of Sports Conference*, pp. 517–528.
3. Duch, J., Waitzman, J. S., and Amaral, L. A. N. (2010). Quantifying the performance of individual players in a team activity. *PLoS ONE* 5(6), e10937.
4. Gyarmati, L., Kwak, H., and Rodriguez, P. (2014). Searching for a unique style in soccer. *KDD Workshop on Large-Scale Sports Analytics*. arXiv:1409.0308.
5. Clemente, F. M., Martins, F. M. L., Kalamaras, D., Wong, P. D., and Mendes, R. S. (2015). General network analysis of national soccer teams in FIFA World Cup 2014. *International Journal of Performance Analysis in Sport* 15(1), 80–96.
6. Buldú, J. M., Busquets, J., Martínez, J. H., Herrera-Diestra, J. L., Echegoyen, I., Galeano, J., and Luque, J. (2018). Using network science to analyse football passing networks: dynamics, space, time, and the multilayer nature of the game. *Frontiers in Psychology* 9, 1900.
7. Buldú, J. M., Busquets, J., Echegoyen, I., and Seirul.lo, F. (2019). Defining a historic football team: using network science to analyze Guardiola's F.C. Barcelona. *Scientific Reports* 9, 13602.
8. Pappalardo, L., Cintia, P., Ferragina, P., Massucco, E., Pedreschi, D., and Giannotti, F. (2019). PlayeRank: data-driven performance evaluation and player ranking in soccer via a machine learning approach. *ACM Transactions on Intelligent Systems and Technology* 10(5), article 59.
9. Aalbers, B., and Van Haaren, J. (2018). Distinguishing between roles of football players in play-by-play match event data. *Machine Learning and Data Mining for Sports Analytics (MLSA 2018)*, LNCS 11330, pp. 31–41. Springer. arXiv:1809.05173.
10. Page, L., Brin, S., Motwani, R., and Winograd, T. (1999). The PageRank citation ranking: bringing order to the web. Stanford InfoLab technical report 1999-66.
11. Freeman, L. C. (1978/79). Centrality in social networks: conceptual clarification. *Social Networks* 1(3), 215–239.
12. Benjamini, Y., and Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society: Series B* 57(1), 289–300.
13. Rousseeuw, P. J. (1987). Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics* 20, 53–65.
14. Hubert, L., and Arabie, P. (1985). Comparing partitions. *Journal of Classification* 2(1), 193–218.
15. football-data.co.uk. Spanish La Liga historical match results. https://www.football-data.co.uk/spainm.php (accessed 2026).

# Appendix: Supplementary Figures

![Figure A1. Season means of each metric (Barça minus opponent) with the midpoint between the two era means; the season condition requires every season to lie on its era's side of the midpoint.](figures/o1_season_means.png =6.0)

![Figure A2. Most similar Luis Enrique-era profiles (cosine similarity) for each departing Guardiola-era player.](figures/o3_successors.png =5.0)

![Figure A3. Era effect T with 95% confidence intervals for each metric under the main analysis and the seven O1 variants.](figures/robust_o1.png =6.0)
