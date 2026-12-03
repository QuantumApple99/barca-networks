# 5. O3: How Roles Changed Hands

<!-- Draft W4, 2026-12-03. Numbers from notebooks/04_O3_succession.py; independently re-computed by the manager. Decision IDs refer to docs/DECISIONS.md. Edit into your own voice. -->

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

**The sanity check passes on the data:** Messi drifts most of the core five (0.092), and Busquets (0.034) is below the median (0.074). **But only the Busquets half is robust.** Busquets stays below the median in 98.5% of bootstrap resamples. Messi ranks first of the five in only 52.5%, because his lead over Iniesta and Piqué is small and their intervals overlap. So the honest reading is this: the core of both teams kept its roles, with Busquets and Alves the most stable. Messi changed *within* his role rather than leaving it: he was an advanced playmaker in every season, but his pattern shifted more than most.

**Xavi changed most.** He was not an exception to the role system, however. His Luis Enrique-era profile is a single reduced season (2014/15, 1,852 minutes, his last), so his very wide interval mostly reflects a veteran's shrinking part in the team. Mascherano is the clearest *role* change in the data: he moved from the deep-lying playmaker role into central defence.

Drift values are not on a perfectly common footing. Players contribute different numbers of seasons and minutes to each era, and a one-season era profile is noisier.

<!-- Figure: report/figures/o3_drift.png (drift with CIs, core five highlighted, median line). -->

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

Bootstrap support for each successor: Busquets and Messi stay in Xavi's top 3 in 99.5% and 97% of resamples, and Bartra stays in Puyol's in 98.5%. Several third-placed candidates are less certain: Iniesta for Xavi 47%, André Gomes for Pedro 49.5%, Arda Turan for Villa 62.5%.

<!-- Figure: report/figures/o3_successors.png. -->

## 5.4 Caveats

- **Small population.** Only nine players qualify in both eras, so the "median player" is the fifth value.
- **Similarity is not causation.** A successor is the player whose passing profile most resembles the departed player's. The club may never have intended that player as a replacement.
- **Uneven support.** One-season era profiles (Xavi, Adriano, Pedro and Bartra in the Luis Enrique era) are noisier than multi-season ones.
