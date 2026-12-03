# 9. Deliverables, Data Credit and AI Use

**Deliverables.**
- **Code repository** (public): https://github.com/QuantumApple99/barca-networks. `python run_all.py` regenerates every report table byte-identically from the raw data in about two minutes, and 56 tests cover the pipeline, metrics, statistics, roles, succession, robustness and the app.
- **Dashboard** (Streamlit, three views: network viewer for O1, role map on the PCA plane for O2, similar-player search for O3). Run it with `streamlit run app/streamlit_app.py`; it reads the committed processed data, so no raw data are needed.
- **This report**, and a **video** walkthrough (about 5 minutes) submitted with it.
- **Decision log**, `docs/DECISIONS.md`: every methodological decision with its date, rationale, alternatives and status, which serves as an audit trail from the frozen rules to the reported results.

**Data credit.** Data courtesy of StatsBomb. The event data are StatsBomb Open Data [1], used under StatsBomb's open-data terms, which ask that work based on the data credit StatsBomb as the source. League tables were computed from match results published by football-data.co.uk [15].

**AI use.** AI assistants (Anthropic's Claude) were used to help plan, write and review code and text, to generate theory notes, and to re-verify results independently. All design decisions were made or approved by me and are logged with dates in `docs/DECISIONS.md`.
