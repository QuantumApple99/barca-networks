# 9. Deliverables, Contributions and AI Use

**Deliverables.**
- **Code repository** (public): https://github.com/QuantumApple99/barca-networks. `python run_all.py` regenerates every table in this report byte-identically from the raw data in about two minutes; 56 tests cover the pipeline, metrics, statistics, roles, succession, robustness and the dashboard.
- **Dashboard** (Streamlit) with three views: a network viewer (O1), a role map on the PCA plane (O2) and a similar-player search (O3). It runs from the committed processed data, so the raw data are not required.
- **This report** and an accompanying **video** walkthrough (about 5 minutes).

**How to run.** With Python 3.12 or later:

```
git clone https://github.com/QuantumApple99/barca-networks
cd barca-networks
pip install -r requirements.txt
streamlit run app/streamlit_app.py  # dashboard
pytest                # 7 tests need the raw data
./scripts/download.sh # optional: raw data, 800 MB
python run_all.py     # optional: rebuild outputs
```

**Data credit.** Data courtesy of StatsBomb. The event data are StatsBomb Open Data [1], used under StatsBomb's open-data terms, which require work based on the data to credit StatsBomb as the source. League tables were computed from match results published by football-data.co.uk [15].

**Contributions and AI use.** Aniket Panthri is the only author. Generative AI assisted this project, as the course permits with citation. Aniket Panthri chose the question and scope, set the hypotheses and decision rules, directed the analysis, reviewed the AI-assisted text and checks, and authored the analysis, dashboard and test code, using Claude's skeletons as the starting structure, and is responsible for the submitted work.

Anthropic Claude (through Claude Code) designed the repository architecture and produced the code skeletons. It also helped with background research for the proposal, wrote the report build scripts (`report/tools/`), helped write and edit this report, designed the video slides, revised the narration, and re-verified the pipeline and headline figures.

Some of these checks recomputed results with separate code rather than the production pipeline (for example `scripts/verify_o2_independent.py`), but they are not human peer review.
