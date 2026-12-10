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
