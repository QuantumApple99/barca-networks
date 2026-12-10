# Mining Barcelona's Passing Networks and Player Roles: Guardiola vs. Luis Enrique

::center Aniket Panthri (apanthri) · SI 671 Data Mining · University of Michigan · December 2026

::center Code and decision log: https://github.com/QuantumApple99/barca-networks

# Abstract

Football style is often described but rarely measured. Using StatsBomb open event data for 246 La Liga matches, I compare Barcelona's treble-winning sides under Guardiola (2008/09–2011/12) and Luis Enrique (2014/15–2016/17). I turn each match into a pass network and score it with PageRank and betweenness centrality, discover player roles with PCA and k-means on passing profiles, and track role succession with cosine similarity. The comparison between eras uses stratified permutation tests whose decision rules were committed to a public repository before any result was computed. Neither hypothesis was supported. The expected concentration of play around the front three under Luis Enrique was reversed: Guardiola's Barcelona was the more hub-centred team, with Xavi as the hub, in the main analysis and in all seven robustness variants. Players' passing profiles fall into six roles that match established tactical names. The deep-lying playmaker's share of minutes halved (32% to 16%) and the advanced playmaker's more than doubled (10% to 24%; exact p = 1/35). No later player closely resembles Xavi's profile. The code regenerates every table byte-identically from the raw data in about two minutes.

# 1. Introduction

Football style is a staple of commentary and a rare object of measurement. Phrases such as "tiki-taka" or "vertical play" are used freely, yet they are seldom tied to numbers that could be checked, compared across seasons or used by an analyst. Quantitative definitions of style matter to analysts who prepare for opponents, and role-based comparisons matter to scouts who ask which player in one squad resembles which in another.

Barcelona offers a clean case. Its 2008/09 side under Pep Guardiola and its 2014/15 side under Luis Enrique both won the league, the domestic cup and the European Cup in a single season. They are usually described as playing differently: the first through a positional game built on midfield triangles, the second faster and routed through the front three of Messi, Suárez and Neymar. I ask whether that difference can be measured from event data, and how player roles persisted or passed on between the two eras. The event data are StatsBomb's open data [1], covering 246 of Barcelona's 266 La Liga matches in seven seasons (Section 2).

I stated two hypotheses in the project proposal and keep them unchanged:
- **H1:** Guardiola's passing ran through midfield triangles shared by several players.
- **H2:** Luis Enrique's was more concentrated and vertical, funnelled to the front three.

The project has three objectives:
- **O1:** test whether the two styles differ, using five per-match network metrics, permutation tests and confidence intervals (Section 3).
- **O2:** discover player roles from how players pass rather than from their listed positions (Section 4).
- **O3:** track how roles changed hands between the eras (Section 5).

Section 6 checks how far the results depend on my analysis choices.

**Contributions.** (1) A between-era comparison with a pre-registered test: every metric, decision rule and statistic was frozen and committed to a public repository before any comparison between eras was run. (2) Player roles discovered from passing profiles, checked for separation, stability and agreement with listed positions, and given established tactical names only after clustering. (3) A role-succession analysis that asks who changed and who took over.

**Preview of findings.** The main hypothesis was reversed. H1 and H2 are both not supported under the frozen rule. The clearest effects run opposite to H2: Guardiola's Barcelona was the *more* unequal and *more* hub-centred team, relative to its opponents, with Xavi as the hub. Six roles emerge from the passing data. The deep-lying playmaker's share of minutes halved and the advanced playmaker's, around Messi, more than doubled. Nobody took over Xavi's profile as a whole. Read together, the results describe a shift from a hub-and-spoke network to a flatter one.

Throughout the report, decision IDs in parentheses such as (D15) refer to entries in the public decision log, `docs/DECISIONS.md`, which records each design choice with its date and rationale. Numbers in square brackets, such as [1], are literature references.

## 1.1 Related work

Treating a team's passing as a network, with players as nodes and passes as weighted edges, is an established approach. Peña and Touchette [2] proposed describing football strategies with network measures. Duch, Waitzman and Amaral [3] used pass networks from a single tournament to quantify individual players' contributions, and Clemente et al. [5] related network measures of the 32 national teams at the 2014 World Cup to goals scored. Gyarmati, Kwak and Rodriguez [4] looked for a distinctive style in teams' passing sequences. Buldú et al. [6] review what network science can offer for football passing networks, including space, time and multilayer structure. The closest earlier study is Buldú et al. [7], who compare Guardiola's Barcelona with its opponents over the 2009/10 league season and find that its networks stand out on several measures. These studies describe one team, one season or one tournament.

For roles, PlayeRank [8] assigns players a role from their average position in a match and rates them within that role, and Aalbers and Van Haaren [9] propose a set of player roles identified from event data. Both start from positions or from a predefined set of roles. I instead cluster passing profiles without labels, and name the clusters afterwards.

This project adds three things: a between-era comparison of Barcelona's two treble sides with frozen decision rules and a season-level consistency condition; roles that are discovered from passing behaviour and checked for stability under resampling; and a role-succession analysis based on similarity of profiles. The graph and statistical tools are standard: PageRank [10], Freeman's centralization of betweenness [11], the Benjamini–Hochberg adjustment [12], the silhouette [13] and the adjusted Rand index [14].

# 2. Data and Network Construction

## 2.1 Source and scope

I use StatsBomb Open Data [1], which records every on-ball event in a match (passes, carries, receptions, shots and more) with pitch coordinates on a 120 × 80 grid, oriented so that each team attacks towards x = 120. I take Barcelona's La Liga matches in two eras:

| Era | Seasons | Matches (of 38 per season) |
|---|---|---|
| Guardiola | 2008/09, 2009/10, 2010/11, 2011/12 | 31, 35, 33, 37 = 136 |
| Luis Enrique | 2014/15, 2015/16, 2016/17 | 38, 38, 34 = 110 |

That is 246 of the 266 league matches played. StatsBomb's Barcelona files were collected around Lionel Messi's career, so outside 2015/16 (a complete season) they mostly cover matches Messi played. Both 2008/09 matches against Mallorca are absent. The comparison is therefore best read as "Barcelona with Messi", which describes nearly every match in both eras.

For each match I also record home/away and the opponent's final league position. I compute the final tables from the match results on football-data.co.uk [15], using La Liga's head-to-head tiebreak (D22). The 2015/16 table computed this way is identical to one built from StatsBomb's own complete 2015/16 results. Opponents are grouped into three tiers (finished 1–4, 5–10 or 11–20), giving six home/away × tier strata (D10). The smallest stratum holds 9 matches per era.

## 2.2 Passes

The 246 matches contain 255,199 pass events across both teams. A pass is **completed** when StatsBomb records no failed outcome for it (D20). Barcelona completed 86.3% of its passes and its opponents 71.5%, which is one reason every team-level metric is analysed as *Barcelona minus opponent* within the same match. All pass types count, including set pieces (corners, free kicks, throw-ins, goal kicks and kick-offs). Set pieces make up 16% of completed passes and are tagged so that a robustness check can remove them.

## 2.3 Pass networks

For each match and each team I build a **directed, weighted pass network**. Nodes are players, and an edge *i → j* carries the number of completed passes from *i* to *j*.

- **Team-style networks (O1)** use the **starting XI only**, from kick-off until that team's first substitution or red card (D08, D21). Cutting the network there keeps exactly 11 nodes and avoids mixing players who were never on the pitch together.
  - Barcelona's networks cover 60.0 minutes on average (median 61.8); opponents' cover 56.6.
  - 236 of Barcelona's 246 windows end on a substitution, 8 on a red card, and 2 run the full match.
  - Together they hold 133,950 completed passes: 98,289 by Barcelona and 35,661 by opponents.
  - In 27 matches one team's window lasts under 30 minutes, usually because of an early substitution or a red card. These matches stay in the main analysis, and a robustness check removes them (D25). Two alternative cut-offs are also tested: the first substitution by *either* team, and the full match.
- **Player-profile networks (O2, O3)** use the **full match** with every player who appeared, so that substitutes contribute to their season profiles (D13).

Each node also carries the player's starting position, mapped to seven groups (GK, CB, FB, DM, CM, W, CF; D24), and the player's mean touch location within the window. That location is used by the midfield-triangle metric (D09). Over the seven seasons, 69 Barcelona players appear. **108 player-seasons reach the 900-minute threshold** used for role discovery: 14, 16, 14 and 18 in Guardiola's seasons, and 17, 13 and 16 in Luis Enrique's. The table below traces the raw data to the analysis sets. Figure 1 shows one starting-XI network from each era.

| Stage | Count |
|---|---|
| Barcelona La Liga matches in the seven seasons | 266 |
| Matches in StatsBomb Open Data (Guardiola + Luis Enrique) | 246 (136 + 110) |
| Pass events, both teams | 255,199 |
| Completed passes inside the starting-XI windows used by O1 | 133,950 (98,289 Barcelona, 35,661 opponents) |
| Barcelona players who appear | 69 |
| Player-seasons with at least 900 minutes | 108 |
| Outfield player-seasons used by O2 and O3 (goalkeepers removed) | 101 |

![Figure 1. Barça starting-XI pass networks up to the first substitution, from the proposal's first pipeline output: vs Real Madrid on 29 Nov 2010 (Guardiola era, 5–0) and on 22 Mar 2015 (Luis Enrique era, 2–1). Node size = PageRank; edges with at least 3 passes. Two single matches, illustrative, not results.](figures/fig1_pass_networks.png =6.0)

## 2.4 Validation

Every stage was checked against the raw files. For match 69276 (Barcelona 3–0 Atlético Madrid, 2011) the pipeline reproduces the raw totals of 1,196 passes, 1,138 with a recipient and 1,022 completed. Independently recomputed window cut-offs match the pipeline for 24 team-matches, and network edge weights sum to independently counted completed passes for 60 team-matches. Substitution times from lineups agree with substitution events to within 0.15 minutes. One source error was found: in match 70220 StatsBomb's lineup places 12 Barcelona players on the pitch for about five minutes, which affects minutes played only and is left as recorded (D26).

# 3. O1: Did the Two Styles Really Differ?

## 3.1 Method

For every match I compute five metrics on each team's starting-XI pass network (Section 2.3). I then take **Barcelona's value minus the opponent's** in the same match, which removes anything shared by both teams on the day: pitch, weather, referee, game state.

| Metric | Plain meaning | Hypothesis | Predicted change, Luis Enrique − Guardiola |
|---|---|---|---|
| M1 Gini of PageRank | How unequal the players' importance is in the passing | H2 | higher |
| M2 Betweenness centralization | How much play has to go through one bridge player | H1, H2 | higher |
| M3 Central-midfield triangle share | Share of closed passing triangles formed by central players (D09) | H1 | lower |
| M4 Front-line reception share | Share of passes received by the forward line (D24) | H2 | higher |
| M5 Progressive pass share | Share of passes, from outside the team's own defensive 40%, that end ≥ 25% closer to goal (D28) | H2 | higher |

**The era effect T** is the Luis Enrique minus Guardiola difference in these per-match values. It is estimated *within* six strata (home/away × opponent's final league position 1–4, 5–10, 11–20) and then averaged, so it compares like with like (D10, D31).

- **Significance:** a stratified permutation test (10,000 shuffles of the era labels within strata, two-sided; D27).
- **Uncertainty:** a stratified bootstrap 95% confidence interval (10,000 resamples).
- **Multiple testing:** Benjamini–Hochberg [12] across the five metrics.

All of these rules, and the decision rule below, were fixed and committed to the public repository before any comparison between eras was run (D15, D27–D32).

**Decision rule.** A metric *supports* its hypothesis if its BH-adjusted p < 0.05 with the predicted sign, and all seven season averages fall on their era's predicted side of the midpoint between the two era means (D32). H1 needs both of its metrics to support it (M2, M3). H2 needs at least three of its four (M1, M2, M4, M5).

## 3.2 Results

| Metric | T (95% CI) | p | p (BH) | Predicted sign? | Season condition |
|---|---|---|---|---|---|
| M1 PageRank Gini | −0.035 (−0.051, −0.019) | < 0.001 | < 0.001 | **no, opposite** | fails |
| M2 Betweenness centralization | −0.080 (−0.113, −0.048) | < 0.001 | < 0.001 | **no, opposite** | fails |
| M3 Midfield triangle share* | −0.079 (−0.147, −0.012) | 0.024 | 0.030 | yes | fails |
| M4 Front-line reception share | +0.037 (+0.008, +0.067) | 0.019 | 0.030 | yes | fails |
| M5 Progressive pass share | +0.009 (−0.006, +0.024) | 0.28 | 0.28 | — | fails |

\* n = 236 matches; 10 team windows with no qualifying triangle, all short, are excluded from M3 only (D29). All other metrics use n = 246.

The two smallest p-values sit at the permutation floor of 1/10,001: not one of the 10,000 shuffles produced a difference as large. An ordinary regression of each metric on era, home/away and opponent position (HC3 standard errors) gives era coefficients within 0.001 of T for every metric.

**Verdict under the pre-registered rule: H1 is not supported; H2 is not supported.** Figure 2 plots T with its confidence interval for each metric, and Appendix Figure A1 shows the seven season means that the season condition uses.

![Figure 2. Era effect T (Luis Enrique minus Guardiola, Barça minus opponent) per metric with 95% bootstrap confidence intervals. The predicted sign is shown for each metric.](figures/o1_forest.png =4.4)

## 3.3 What the results say

**The concentration hypothesis is reversed.** H2 expected Luis Enrique's Barcelona to channel its passing through fewer players. The data shows the opposite, with the two clearest effects in the study:
- Guardiola's Barcelona was *more* unequal in passing importance (M1) and *more* dependent on a single bridge player (M2), relative to its opponents.
- The change comes from Barcelona itself, not the opponents. Barcelona's own PageRank Gini fell from 0.209 to 0.174, and its betweenness centralization from 0.279 to 0.213. Opponents stayed flat: 0.225 → 0.225 and 0.218 → 0.234.

**Two predicted shifts appear on average but not season by season.** Under Luis Enrique, a smaller share of Barcelona's passing triangles was central (M3), and more passes reached the forward line (M4), both as predicted. But neither holds in every season:
- 2014/15, Luis Enrique's first and treble-winning season, still looks like a Guardiola side on both M3 (0.116, above the 0.080 midpoint) and M4 (−0.054, below the −0.040 midpoint).
- On the Guardiola side, 2009/10 already falls on the Luis Enrique side of the midpoint for M3 (0.053), as does 2008/09 for M4 (+0.002).

The eras overlap, and the change looks gradual rather than a clean break at the coaching change. Under my rule this means the shift isn't consistent enough to count as support.

**Progressive passing (M5) did not change.** Relative to opponents, both sides moved the ball forward at similar rates.

## 3.4 Exploratory: who were the hubs?

*This analysis was not pre-registered. It describes the result above and does not test anything.*

To see where Guardiola-era concentration came from, I recorded which Barcelona starter had the highest PageRank and the highest betweenness in each match.

| | Guardiola (136 matches) | Luis Enrique (110 matches) |
|---|---|---|
| Most frequent top-PageRank player | Xavi: 62% of matches (Iniesta 11%) | Iniesta 18%, Messi 17%, Neymar 10% |
| Most frequent top-betweenness player | Xavi: 46% (Iniesta 8%) | Mascherano 21%, Alba 16%, Piqué 13% |
| Mean of each match's highest PageRank | 0.153 | 0.136 |

Under Guardiola, the passing network had one dominant hub, Xavi. Under Luis Enrique, the hub role rotated among several players, and Messi became the top PageRank player in 19 matches, up from 3. So "tiki-taka", in these data, means *circulation through a central organizer*, not an evenly shared ball. That is a sharper description than the popular one, and it is consistent with the single-match illustration in my proposal (Figure 1: Gini 0.230 in 2010 vs 0.170 in 2015, with Xavi as the hub).

# 4. O2: Player Roles from How Players Actually Pass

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
- **Separation:** silhouette ≥ 0.25 [13].
- **Stability:** across 200 bootstrap resamples of each player's matches, with every step refitted, the median adjusted Rand index (ARI) [14] against the original roles must be ≥ 0.7 (D37).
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
| Deep-lying playmaker | 26 | Passes and receives in central midfield; highest volume and PageRank | Busquets, Xavi, Iniesta (all seven seasons) |
| Advanced forward | 21 | Receives in the final third, left and centre; low volume; few forward passes (lays the ball off) | Suárez, Neymar, Villa, Eto'o |
| Ball-playing centre-back | 17 | Builds from the centre of defence | Piqué, Mascherano, Puyol |
| Left-sided full-back/defender | 16 | Works the left lane from defence into midfield | Alba, Abidal, Maxwell, Umtiti, Keita |
| Advanced playmaker | 14 | Creates from the right half of the attacking third | all seven Messi seasons, Rakitić (2015/16) |
| Attacking full-back | 7 | Owns the right flank, high up the pitch | Alves (six seasons), Sergi Roberto (2016/17) |

The left-sided cluster has no single standard name, so it carries a descriptive label. It combines left-backs and left-sided centre-backs, and is defined by the lane they share rather than by their nominal position.

**Roles cut across positions.** Of the listed central midfielders, 15 fall in the deep-lying playmaker role and 6 in the advanced playmaker role. Full-backs divide by side, left-lane versus attacking right flank. Messi, listed as a winger or a centre-forward depending on the season, falls in the same role in every season, alongside a central midfielder (Rakitić). This is exactly what position labels miss. Figure 3 shows the player-seasons on the first two principal components.

![Figure 3. Outfield player-seasons on PC1 (build-up to final third) and PC2 (left lane to right lane), coloured by role, with marker shape by era.](figures/o2_pca_roles.png =4.3)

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

## 4.4 A note on near-equal solutions

For k = 6 there are at least five clusterings within 0.12% of the best inertia, and they agree at ARI 0.76–0.92. Every one of them passes all five criteria, so the conclusions don't depend on which is reported. Individual players are less certain, however. Across 200 refits from different random starts, the least stable assignments are Fàbregas 2011/12, Keita (2008/09 and 2010/11), Mascherano 2014/15 and most of Iniesta's seasons. In roughly half of the refits those Iniesta seasons move to the left-sided role, because he played on the left of the midfield three. I report the lowest-inertia solution over 1,000 starts (D41). That choice was made after the first run, and it is disclosed in the decision log together with the first-run figures (silhouette 0.400, stability 0.735, ARI vs positions 0.378).

# 5. O3: How Roles Changed Hands

## 5.1 Method

O3 uses the same 25-feature passing profiles as O2, z-scored over all 101 player-seasons (D33). For each player and era, the **era profile** is the minutes-weighted average of his qualifying season profiles (D14, D42). Two quantities follow from it:

- **Drift:** for players who qualified (≥ 900 minutes) in both eras, the cosine distance between their Guardiola and Luis Enrique profiles. Cosine distance compares the *shape* of the passing profile, not its size: 0 means an identical pattern, 1 means unrelated, 2 means opposite.
- **Successors:** for players whose Guardiola-era role was handed on (Xavi, Puyol, Villa, Pedro; D44), the three Luis Enrique-era profiles of *other* players that are most similar to the departing player's Guardiola profile (D43).

Uncertainty comes from 200 bootstrap resamples of each player's matches, with the features and z-scores recomputed each time.

**Sanity check, fixed in advance:** Messi, who moved from a central striking role to the right side, should show the most drift of the five core players who played in both eras (Messi, Iniesta, Busquets, Piqué, Alves). Busquets, whose job hardly changed, should drift less than the median player.

## 5.2 Who changed?

Nine outfield players qualify in both eras.

| Player | Drift | 95% CI | Role in each qualifying season (O2) |
|---|---|---|---|
| Xavi | 0.235 | 0.123–0.454 | Deep-lying playmaker throughout (LE era: 2014/15 only) |
| Adriano | 0.131 | 0.052–0.707 | Left-sided full-back/defender |
| **Messi** | **0.092** | 0.066–0.126 | Advanced playmaker in all 7 seasons |
| Mascherano | 0.091 | 0.052–0.184 | Deep-lying playmaker (2010/11) → Ball-playing centre-back |
| **Iniesta** | **0.074** | 0.055–0.132 | Deep-lying playmaker in all 7 |
| **Piqué** | **0.071** | 0.046–0.125 | Ball-playing centre-back in all 7 |
| Pedro | 0.040 | 0.027–0.146 | Advanced forward |
| **Busquets** | **0.034** | 0.023–0.077 | Deep-lying playmaker in all 7 |
| **Alves** | **0.015** | 0.012–0.032 | Attacking full-back throughout |

Median of the nine: 0.074.

**The sanity check passes on the data:** Messi drifts most of the core five (0.092), and Busquets (0.034) is below the median (0.074). **But only the Busquets half is robust.** Busquets stays below the median in 98.5% of bootstrap resamples. Messi ranks first of the five in only 52.5%, because his lead over Iniesta and Piqué is small and their intervals overlap. So the honest reading is this: the core of both teams kept its roles, with Busquets and Alves the most stable. Messi changed *within* his role rather than leaving it: he was an advanced playmaker in every season, but his pattern shifted more than most. Figure 4 shows the drift values with their bootstrap intervals.

![Figure 4. Role drift (cosine distance between a player's Guardiola-era and Luis Enrique-era profiles) with 95% bootstrap intervals; core five highlighted, median of the nine players as a line.](figures/o3_drift.png =3.9)

**Xavi changed most.** He was not an exception to the role system, however. His Luis Enrique-era profile is a single reduced season (2014/15, 1,852 minutes, his last), so his very wide interval mostly reflects a veteran's shrinking part in the team. Mascherano is the clearest *role* change in the data: he moved from the deep-lying playmaker role into central defence.

Only nine players qualify in both eras, so the "median player" is the fifth value. Drift values are also not on a perfectly common footing. Players contribute different numbers of seasons and minutes to each era, and a one-season era profile is noisier.

## 5.3 Who took over?

| Departing role | Successor 1 | Successor 2 | Successor 3 |
|---|---|---|---|
| **Xavi** (deep-lying playmaker) | Busquets 0.42 | Messi 0.36 | Iniesta 0.32 |
| **Puyol** (ball-playing centre-back) | Bartra 0.86 | Piqué 0.68 | Mascherano 0.67 |
| **Villa** (advanced forward) | Pedro 0.83 | Suárez 0.81 | Arda Turan 0.79 |
| **Pedro** (advanced forward) | Denis Suárez 0.87 | André Gomes 0.68 | Suárez 0.67 |

The values are cosine similarities between the departing player's Guardiola-era profile and each candidate's Luis Enrique-era profile.

**Nobody replaced Xavi.** His best match, Busquets at 0.42, is weak: every other reference has a top successor above 0.83. The overlap with Busquets is central-zone passing volume. With Messi it is network importance (PageRank and passes received). Xavi's job was *redistributed* rather than inherited. This is the player-level view of O1's reversal, where the passing network lost its single dominant hub, and of O2's role mix, where the deep-lying playmaker share of minutes halved.

**Puyol and Villa had clear heirs.** Puyol's central-defensive profile reappears in Bartra (0.86, from one 1,068-minute season), then in Piqué and in Mascherano after his move to defence. Villa's role passed to Pedro and Suárez, which matches how the front line was rebuilt.

**Pedro's matches need care.** His closest profiles (Denis Suárez, André Gomes) share his network position, meaning his betweenness and PageRank, more than his wide forward play. These are similar *profiles*, not tactical replacements.

Bootstrap support for each successor: Busquets and Messi stay in Xavi's top 3 in 99.5% and 97% of resamples, and Bartra stays in Puyol's in 98.5%. Several third-placed candidates are less certain: Iniesta for Xavi 47%, André Gomes for Pedro 49.5%, Arda Turan for Villa 62.5%. Appendix Figure A2 shows the successor candidates for each departing player.

# 6. Robustness

All checks below were listed before they were run (D46). They are descriptive: they show how much the main results depend on my analysis choices, and they cannot overturn the pre-registered verdicts.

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
- **M3, midfield triangle share, is fragile.** It keeps its predicted sign everywhere, but loses significance in four variants: the either-team window (p_BH 0.066), dropping short windows (0.109), dropping set pieces (0.109), and the stricter edge threshold of 5 (0.064). It strengthens with the looser threshold of 2 (0.002). The triangle result therefore depends on how a "triangle" and a "window" are defined, and I don't treat it as a finding.
- **The verdicts never change.** H1 and H2 are not supported under every variant. Appendix Figure A3 shows T and its interval for every metric and variant.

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

# 7. Discussion

## 7.1 One story from three analyses

The three objectives answer different questions, and they agree. O1 shows that, relative to its opponents, Guardiola's Barcelona had the more unequal PageRank (M1) and the more bridge-dependent network (M2), and that the change came from Barcelona itself. The exploratory hub count names the bridge: Xavi was the top-PageRank player in 62% of Guardiola-era matches, whereas under Luis Enrique the top spot rotated and Messi's count rose from 3 matches to 19. O2 sees the same change from the player side. The deep-lying playmaker role, which holds Busquets, Xavi and Iniesta, fell from 32% to 16% of minutes, while the advanced playmaker role, which holds Messi, rose from 10% to 24%. O3 adds the player-level view: Xavi's profile has no close successor (best match Busquets, 0.42, against 0.83 or more for every other reference player), so his job was redistributed rather than inherited.

Taken together, the data describe a move from a hub-and-spoke network around one central organizer to a flatter network. In it, more of the ball goes to right-sided creators around Messi and, to a smaller extent, to the forward line (M4 is higher under Luis Enrique in every variant of Section 6, although it does not hold in every season). This runs against the proposal's picture of a more concentrated Luis Enrique side.

## 7.2 Is "tiki-taka" an evenly shared ball?

The popular picture of the Guardiola side is of the ball shared evenly among interchangeable midfielders. In these data it was not. The network was more concentrated on one player than the Luis Enrique network, and "circulation" meant circulation through a central organizer. This is a description of 136 matches with Messi, not a claim about every possible reading of tiki-taka. M3, the metric closest to the triangle idea behind H1, did move in the predicted direction on average, but it is the fragile result of the study (below), so the data neither confirm nor refute the midfield-triangle part of H1.

## 7.3 What was fragile

Three results should not be leaned on (Section 6.3). The midfield-triangle difference (M3) depends on how a triangle and a window are defined. Messi ranks first in O3 drift in only half of the resamples. And the season means overlap: 2014/15 still looks like a Guardiola side on M3 and M4, so the change looks gradual rather than a clean break at the coaching change.

## 7.4 Pre-registration and the one disclosed change

Freezing the O1 and O2 rules before running them (D15) removed my freedom to reinterpret the result. The clearest case is the main finding: M1 and M2 came out opposite to H2, and the frozen two-sided rule (D27) left no way to read that as partial support. The one change after a first run is D41: after a first O2 run, an independent re-run found at least five near-equal k-means solutions, so I fixed the official clustering as the lowest-inertia solution over 1,000 starts. All five solutions pass every O2 criterion, and the first-run figures are in the decision log. The registration is self-imposed, with git history as the timestamp, and not an external registry.

## 7.5 Limitations

- **Observational.** An era bundles the coach, the squad and aging. Xavi aged and left, and Suárez and Neymar arrived, so I describe differences and make no causal claims.
- **Coverage.** Outside 2015/16 the data mostly cover matches Messi played, and 2008/09 lacks both Mallorca matches. The results are about Barcelona with Messi.
- **Non-independent matches.** Matches in a season share a squad and form, so match-level p-values may be optimistic. The season condition and the season-level role-mix test partly guard against this; the season condition is exactly where M3 and M4 fail.
- **Seven seasons.** The role-mix test has only 35 possible labelings and cannot give a p-value below 0.029. Era-level conclusions rest on two groups of seasons.
- **Names are interpretive.** The clusters come from the data; the tactical names, and the descriptive label for the left-sided cluster, were attached afterwards. Silhouette was still rising at k = 6, the largest k allowed, so a finer split might also fit.

## 7.6 Follow-up studies

1. **Fill the gap between the eras.** StatsBomb Open Data also covers Barcelona's 2012/13 and 2013/14 seasons (Vilanova and Martino) and 2004/05 to 2020/21 overall. Running the frozen pipeline on all 17 seasons, with change-point detection on the season-level M1 and M2, would show whether the hub-to-flatter shift happened at a coaching change or gradually with Xavi's decline, which the season overlap in Section 3 suggests.
2. **Place Barcelona among its peers.** The 2015/16 La Liga file is a complete season (380 matches). Computing M1–M5 for all 20 teams would show whether Barcelona's concentration is unusual for the league or typical of possession sides.
3. **A stronger opponent control.** A mixed-effects model with a random effect per opponent would replace the six opponent strata, and would use every opponent's repeated meetings with Barcelona.
4. **Soft roles for borderline players.** A Gaussian mixture model in place of k-means would give each player-season a probability per role, so players such as Iniesta, who sit between two roles (Section 4.4), are described as mixed rather than forced into one.

# 8. Conclusion

| Objective | Proposal's success criterion | Result | Met? |
|---|---|---|---|
| O1 | H1 supported if M2 and M3 differ clearly (BH p < 0.05) in the predicted direction and in the seven season averages; H2 if at least 3 of 4 (M1, M2, M4, M5) do; otherwise rejected | M1 and M2 significant in the opposite direction; M3 and M4 in the predicted direction but fail the season condition; M5 null. Same in all 7 variants | Test completed; H1 and H2 both rejected |
| O2 | 3–6 roles; silhouette ≥ 0.25; stability ARI ≥ 0.7; ARI vs positions > 0.3 and ≥ 1 position split; role mix tested between eras | 6 roles; silhouette 0.396; stability 0.839; ARI vs positions 0.450; 3 positions split; role mix p = 1/35 | Yes (one variant at ≥ 1,200 min has stability 0.690) |
| O3 | Drift ranking and successor table; Messi first of the core five and Busquets below the median | Messi 0.092 (first), Busquets 0.034 (median 0.074); successors for Xavi, Puyol, Villa, Pedro | Yes on the data; Messi's lead holds in only 52.5% of resamples |

**Key findings.**
1. **The concentration hypothesis is reversed (O1).** Barcelona's passing was more concentrated around one player under Guardiola than under Luis Enrique, relative to opponents, and this holds under every way I built the networks. Xavi was the top-PageRank player in 62% of Guardiola-era matches; no Luis Enrique-era player exceeded 18%.
2. **The triangle and front-line stories do not hold up (O1).** Both move in the predicted direction on average but fail the season-level condition, and the triangle result depends on its definition. Neither hypothesis is supported.
3. **Six passing roles cut across positions, and their mix shifted (O2).** The deep-lying playmaker's share of minutes halved (32% to 16%) and the advanced playmaker's more than doubled (10% to 24%), the most extreme of all 35 possible era splits.
4. **Nobody replaced Xavi (O3).** His closest successor profile (Busquets, 0.42) is weak, while Puyol, Villa and Pedro each have an heir above 0.83.

The results describe two squads and two coaches together, not the effect of a coach. They also show the value of fixing the rules first: the main hypothesis was not supported, and the study can say so plainly.

# 9. Deliverables, Contributions and AI Use

**Deliverables.**
- **Code repository** (public): https://github.com/QuantumApple99/barca-networks. `python run_all.py` regenerates every report table byte-identically from the raw data in about two minutes, and 56 tests cover the pipeline, metrics, statistics, roles, succession, robustness and the app.
- **Dashboard** (Streamlit, three views: network viewer for O1, role map on the PCA plane for O2, similar-player search for O3). It reads the committed processed data, so no raw data are needed.
- **This report**, and a **video** walkthrough (about 5 minutes) submitted with it.
- **Decision log**, `docs/DECISIONS.md`: every methodological decision with its date, rationale, alternatives and status, which serves as an audit trail from the frozen rules to the reported results.

**How to run.** With Python 3.12 or later:

```
git clone https://github.com/QuantumApple99/barca-networks.git
cd barca-networks
pip install -r requirements.txt
streamlit run app/streamlit_app.py    # dashboard, opens in the browser
pytest                                # tests; 7 need the raw data below
./scripts/download.sh                 # optional: raw StatsBomb files, 800 MB
python run_all.py                     # optional: rebuild all tables/figures
```

**Data credit.** Data courtesy of StatsBomb. The event data are StatsBomb Open Data [1], used under StatsBomb's open-data terms, which ask that work based on the data credit StatsBomb as the source. League tables were computed from match results published by football-data.co.uk [15].

**Contributions and AI use.** Aniket Panthri is the only author. Generative AI assisted this project, as the course permits with citation. Aniket Panthri chose the question and scope, set the hypotheses and decision rules, directed the analysis, reviewed the generated results and text, and authored the analysis, dashboard and test code, using Claude's skeletons as the starting structure, and is responsible for the submitted work.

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
