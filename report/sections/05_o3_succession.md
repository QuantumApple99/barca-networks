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

![Figure 4. Role drift (cosine distance between a player's Guardiola-era and Luis Enrique-era profiles) with 95% bootstrap intervals; the core five are highlighted and the median of the nine players is shown as a line.](../figures/o3_drift.png)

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
