# Mining Barcelona's passing networks: Guardiola vs Luis Enrique

Do Barcelona's two treble-winning sides, Guardiola's (2008/09–2011/12) and Luis Enrique's (2014/15–2016/17), actually pass differently? I turned 246 La Liga matches of StatsBomb event data into pass networks, compared the eras with pre-registered permutation tests, discovered player roles with PCA + k-means, and tracked who inherited whose role.

**The finding ran against my hypothesis.** I expected Luis Enrique's side to concentrate play around its front three. Instead, **Guardiola's Barcelona was the more hub-centred team, built around Xavi**, in the main analysis and in all seven robustness variants. Under Luis Enrique the network flattened: the deep-lying playmaker role's share of minutes halved (32% → 16%), the advanced playmaker role's more than doubled (10% → 24%), and no later player closely resembles Xavi's passing profile.

![Pass networks: Guardiola vs Luis Enrique against Real Madrid](report/figures/fig1_pass_networks.png)

## Results

**Era comparison** (Luis Enrique minus Guardiola, opponent-stratified permutation tests, Benjamini–Hochberg adjusted; decision rules committed to this repo before any comparison was run):

| Metric | Difference (95% CI) | p (BH) | Matches the hypothesis? |
|---|---|---|---|
| PageRank Gini (concentration on one player) | −0.035 (−0.051, −0.019) | < 0.001 | **No, opposite direction** |
| Betweenness centralization (one bridge player) | −0.080 (−0.113, −0.048) | < 0.001 | **No, opposite direction** |
| Midfield triangle share | −0.079 (−0.147, −0.012) | 0.030 | Yes on average, but not in every season |
| Front-line reception share | +0.037 (+0.008, +0.067) | 0.030 | Yes on average, but not in every season |
| Progressive pass share | +0.009 (−0.006, +0.024) | 0.28 | No difference |

**Player roles:** six roles from 25 passing features (silhouette 0.40; median bootstrap ARI 0.84 over 200 resamples), and they line up with recognizable tactical roles (ARI 0.45 against listed positions). The era shift in role mix is significant at the smallest p the design allows (p = 1/35).

**Succession:** Xavi's closest successor by cosine similarity is Busquets at 0.42; for every other reference player the closest match scores 0.83 or above. His job was spread across the team, not inherited.

The full write-up, with methods, robustness checks and discussion, is in [`report/SI671_Report_apanthri.pdf`](report/SI671_Report_apanthri.pdf) (Markdown source: [`report/report.md`](report/report.md)).

## How it works

- **Pass networks:** one directed, weighted network per match window, scored with PageRank and betweenness centrality (NetworkX).
- **Statistics:** stratified permutation tests (opponent as stratum), bootstrap CIs, BH correction, and a season-level consistency condition; OLS with era as a covariate as a cross-check.
- **Roles:** player-season passing profiles → PCA (4 components) → k-means, with silhouette, bootstrap stability and k-selection gates fixed in advance.
- **Succession:** cosine drift for players who stayed; nearest-profile search for players who left.
- **Dashboard:** a Streamlit app for exploring networks, roles and successors match by match.

Every methodological choice, including the one change made after a first run, is logged with its reason in [`docs/DECISIONS.md`](docs/DECISIONS.md).

## Quickstart

```bash
pip install -r requirements.txt          # Python 3.12+
./scripts/download.sh                    # ~800 MB of StatsBomb JSON into data/raw/ (not committed)
python run_all.py                        # raw → processed → every table and figure, ~2 minutes
pytest                                   # pipeline, metrics, statistics, roles, succession, robustness, app (7 raw-data tests skip until download.sh has run)
streamlit run app/streamlit_app.py       # dashboard; runs from the committed data/processed, no download needed
```

`run_all.py` regenerates every report table byte-identically from the raw data.

## Limitations

- **Observational.** An era bundles the coach, the squad and players' ageing (Xavi aged and left; Suárez and Neymar arrived), so these are differences, not causal effects.
- **It's Barcelona with Messi.** Outside 2015/16, the open data mostly covers matches Messi played.
- **Matches aren't independent.** Matches in one season share a squad and form, so match-level p-values may be optimistic. That's why every metric also has to pass the season condition, and none does.
- **Seven seasons.** The role-mix test has 35 possible labelings, so p can't go below 1/35.
- **Role names are my interpretation.** The clusters come from the data; the tactical labels were attached afterwards, and silhouette was still rising at the largest allowed k.

## Layout

- `src/barca/`: pipeline (parsing, match windows, networks, metrics, statistics, roles, succession)
- `scripts/`: download and build scripts
- `notebooks/`: validation plus one notebook per objective
- `app/`: Streamlit dashboard
- `data/processed/`: derived tables (parquet); `data/external/`: league standings and their sources
- `report/`: technical report, figures and tables
- `docs/DECISIONS.md`: decision log

## Data, contributions and AI use

Event data from [StatsBomb Open Data](https://github.com/statsbomb/open-data), used under StatsBomb's open-data terms; data courtesy of StatsBomb. League tables are computed from football-data.co.uk results (see `data/external/SOURCES.md`).

Aniket Panthri is the only author. Generative AI assisted this project, as the course permits with citation. Aniket Panthri chose the question and scope, set the hypotheses and decision rules, directed the analysis, authored the analysis, dashboard and test code using Claude's skeletons, and is responsible for the work. Anthropic Claude (through Claude Code) designed the repository architecture and produced the code skeletons, helped with background research, wrote the report build scripts, helped write and edit the report, designed the video slides and revised the narration, and re-verified the pipeline and headline figures. Some checks recomputed results with separate code (e.g. `scripts/verify_o2_independent.py`), but they are not human peer review. Details are in Section 9 of the report.

Built as the course project for SI 671 Data Mining (University of Michigan, Fall 2026).

## License

Code: MIT. Data remains under StatsBomb's and football-data.co.uk's terms.
