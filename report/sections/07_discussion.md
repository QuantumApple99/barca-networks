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
