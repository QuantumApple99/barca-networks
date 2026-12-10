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
