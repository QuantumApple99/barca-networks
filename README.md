# Mining Barcelona's Passing Networks and Player Roles: Guardiola vs. Luis Enrique

SI 671 Data Mining (University of Michigan, Fall 2026) course project by Aniket Panthri.

Do Barcelona's two treble-winning sides, Guardiola (2008/09–2011/12) and Luis Enrique (2014/15–2016/17), differ measurably in how they pass? And how did player roles persist or pass on between the eras? The project mines 246 La Liga matches with classic data-mining methods:
- **graph mining:** PageRank and betweenness on per-match pass networks;
- **PCA + k-means:** to discover player roles;
- **cosine similarity:** to track role succession.

## Objectives
- **O1:** Test whether the two styles really differ: five network metrics, stratified permutation tests, bootstrap CIs, Benjamini–Hochberg.
- **O2:** Find player roles from passing behaviour: PCA + k-means on player-season profiles, with silhouette and stability checks.
- **O3:** Track how roles changed hands: cosine drift for core players, successor search for departed ones.

## Reproduce
```bash
pip install -r requirements.txt    # Python ≥ 3.12 (author: /opt/anaconda3/bin/python3, 3.13)
./scripts/download.sh          # ~800 MB of StatsBomb JSON into data/raw/ (not committed)
python run_all.py              # raw → processed parquet → results and figures
pytest                         # tests
streamlit run app/streamlit_app.py   # interactive dashboard (runs from the committed data/processed; no raw data needed)
```

## Layout
- `src/barca/`: the pipeline (parsing, match windows, networks, metrics, statistics, roles, succession)
- `scripts/`: download and build scripts
- `data/processed/`: derived tables (parquet)
- `data/external/`: league standings, with their sources
- `notebooks/`: validation and one notebook per objective
- `app/`: Streamlit dashboard
- `docs/DECISIONS.md`: log of every methodological decision, with rationale
- `report/`: technical report and figures

## Data and attribution
Event data: **StatsBomb Open Data** (https://github.com/statsbomb/open-data), used under StatsBomb's open-data terms; data courtesy of StatsBomb. League tables are computed from football-data.co.uk results (see `data/external/SOURCES.md`).

## AI use
Aniket Panthri is the only author. Generative AI assisted this project, as the course permits with citation. Aniket Panthri chose the question and scope, set the hypotheses and decision rules, directed the analysis, authored the analysis, dashboard and test code using Claude's skeletons, and is responsible for the work. Anthropic Claude (through Claude Code) designed the repository architecture and produced the code skeletons, helped with background research, wrote the report build scripts, helped write and edit the report, designed the video slides and revised the narration, and re-verified the pipeline and headline figures. Some checks recomputed results with separate code (e.g. `scripts/verify_o2_independent.py`), but they are not human peer review. Details are in Section 9 of the report.
