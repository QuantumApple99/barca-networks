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

![Figure 1. Barça starting-XI pass networks up to the first substitution against Real Madrid on 29 Nov 2010 (Guardiola era, 5–0) and 22 Mar 2015 (Luis Enrique era, 2–1). Node size is proportional to PageRank; edges with at least 3 passes are shown. Single matches, for illustration only.](../figures/fig1_pass_networks.png)

## 2.4 Validation

Each pipeline stage was validated against the raw files. For match 69276 (Barcelona 3–0 Atlético Madrid, 2011) the pipeline reproduces the raw totals of 1,196 passes, 1,138 with a recipient and 1,022 completed. Independently recomputed window cut-offs agree with the pipeline for 24 team-matches, and network edge weights sum to independently counted completed passes for 60 team-matches. Substitution times from lineups agree with substitution events to within 0.15 minutes. One source error was found: in match 70220 StatsBomb's lineup places 12 Barcelona players on the pitch for about five minutes. Because this affects only minutes played, it is left as recorded.
