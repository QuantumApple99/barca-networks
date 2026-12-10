# 9. Deliverables, Contributions and AI Use

**Deliverables.**
- **Code repository** (public): https://github.com/QuantumApple99/barca-networks. `python run_all.py` regenerates every report table byte-identically from the raw data in about two minutes, and 56 tests cover the pipeline, metrics, statistics, roles, succession, robustness and the app.
- **Dashboard** (Streamlit, three views: network viewer for O1, role map on the PCA plane for O2, similar-player search for O3). It reads the committed processed data, so no raw data are needed.
- **This report**, and a **video** walkthrough (about 5 minutes) submitted with it.
- **Decision log**, `docs/DECISIONS.md`: every methodological decision with its date, rationale, alternatives and status, which serves as an audit trail from the frozen rules to the reported results.

**How to run.** With Python 3.12 or later:

```
git clone https://github.com/QuantumApple99/barca-networks.git
cd barca-networks
pip install -r requirements.txt
streamlit run app/streamlit_app.py    # dashboard, opens in the browser
pytest                                # tests; 7 need the raw data below
./scripts/download.sh                 # optional: raw StatsBomb files, 800 MB
python run_all.py                     # optional: rebuild all tables/figures
```

**Data credit.** Data courtesy of StatsBomb. The event data are StatsBomb Open Data [1], used under StatsBomb's open-data terms, which ask that work based on the data credit StatsBomb as the source. League tables were computed from match results published by football-data.co.uk [15].

**Contributions and AI use.** Aniket Panthri is the only author. Generative AI assisted this project, as the course permits with citation. Aniket Panthri chose the question and scope, set the hypotheses and decision rules, directed the analysis, reviewed the generated results and text, and authored the analysis, dashboard and test code, using Claude's skeletons as the starting structure, and is responsible for the submitted work.

Anthropic Claude (through Claude Code) designed the repository architecture and produced the code skeletons. It also helped with background research for the proposal, wrote the report build scripts (`report/tools/`), helped write and edit this report, designed the video slides, revised the narration, and re-verified the pipeline and headline figures.

Some of these checks recomputed results with separate code rather than the production pipeline (for example `scripts/verify_o2_independent.py`), but they are not human peer review.
