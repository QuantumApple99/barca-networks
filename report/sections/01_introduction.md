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
