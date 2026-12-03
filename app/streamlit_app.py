"""Barça pass-network dashboard: network viewer (O1), role map (O2), similar-player search (O3).

Run:  streamlit run app/streamlit_app.py
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import components as C  # noqa: E402

st.set_page_config(page_title="Barça Pass Networks", page_icon="⚽", layout="wide")

VIEWS = ["Pass networks (O1)", "Role map (O2)", "Similar players (O3)", "About"]

with st.sidebar:
    st.title("Barça pass networks")
    st.caption("Guardiola vs Luis Enrique, La Liga")
    _qp = {"networks": 0, "roles": 1, "similar": 2, "about": 3}.get(st.query_params.get("view", ""), 0)
    view = st.radio("View", VIEWS, index=_qp, key="view")
    st.caption("2008/09–2011/12 (Guardiola, 136 matches) vs 2014/15–2016/17 (Luis Enrique, 110 matches).")


# =================================================================== O1
def view_networks():
    st.header("Pass networks: how did Barça pass in a given match?")
    st.caption("Each dot is a starter, placed where he touched the ball on average. Bigger dot = more central to the "
               "passing (PageRank). Lines join players who exchanged at least 3 passes; thicker = more passes.")
    with st.expander("How to read this view", expanded=False):
        st.markdown(
            "- **Pitch:** both teams attack upward, so the left of the picture is each team's left side.\n"
            "- **Dot** = a starter at his average touch position. **Bigger dot** = higher PageRank: the ball tends "
            "to end up with him (a hub).\n"
            "- **Line** = at least 3 passes between two players; thicker = more. Hover for the count each way.\n"
            "- The network covers only the time before the team's first substitution (shown below the pitches).\n"
            "- **Coordinates:** pitches are drawn vertically, attacking upwards, so the left back appears on the "
            "left and the right back on the right (StatsBomb coordinates: low y = left touchline when attacking; "
            "checked with Alba/Abidal at low y and Alves at high y).\n"
            "- **Look for:** one dominant dot or several equal ones? A dense midfield web, or play funnelled to the "
            "forwards? Compare the 2010 Clásico (Xavi as hub) with the March 2015 Clásico.\n"
            "- **Metrics table:** M1–M5 for both teams and *Barça minus opponent*, which cancels whatever both "
            "teams shared that day. **Box plots:** each era's spread of that difference; the star is this match.\n"
            "- **Single matches only illustrate.** The tested finding is in *Era-level result* at the bottom.")
    M = C.load_matches()
    c1, c2, c3 = st.columns([1, 1, 3])
    era = c1.selectbox("Era", ["Guardiola", "Luis Enrique"], key="o1_era")
    seasons = sorted(M[M.era == era].season.unique())
    d_season = "2010/2011" if era == "Guardiola" else seasons[0]
    season = c2.selectbox("Season", seasons, index=seasons.index(d_season), key="o1_season")
    ms = M[(M.era == era) & (M.season == season)]
    labels = ms.label.tolist()
    idx = next((i for i, o in enumerate(ms.opponent) if o == "Real Madrid" and ms.date.iloc[i] == pd.Timestamp("2010-11-29")), 0)
    label = c3.selectbox("Match", labels, index=idx, key=f"o1_match_{era}_{season}")
    m = ms[ms.label == label].iloc[0]
    mid = int(m.match_id)

    xi, ed, tc, mt = C.load_match_data(mid)
    bn, be = C.team_network(xi, ed, tc, C.BARCA)
    opp_id = int(m.opponent_id)
    on, oe = C.team_network(xi, ed, tc, opp_id)
    wmax = max(be.weight.max(), oe.weight.max())
    prmax = max(bn.pagerank.max(), on.pagerank.max())
    wm = mt.set_index("is_barca")
    left, right = st.columns(2)
    left.plotly_chart(C.network_figure(bn, be, C.BARCA_COL, wmax, prmax, "Barcelona"), width="stretch")
    right.plotly_chart(C.network_figure(on, oe, C.OPP_COL, wmax, prmax, m.opponent), width="stretch")
    st.caption(f"Window: Barça's first {wm.loc[True, 'window_minutes']:.0f} min and {m.opponent}'s first "
               f"{wm.loc[False, 'window_minutes']:.0f} min, up to each team's first substitution or red card.")

    st.divider()
    st.subheader("The five style metrics for this match")
    rows = []
    for i in range(1, 6):
        k = f"M{i}"
        name, plain = C.METRIC_INFO[k]
        b, o = wm.loc[True, k], wm.loc[False, k]
        rows.append({"Metric": f"{k} {name}", "Barça": b, "Opponent": o, "Barça − opponent": b - o, "Meaning": plain})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch",
                 column_config={"Metric": st.column_config.TextColumn(width="medium"),
                                "Meaning": st.column_config.TextColumn(width="large")}
                 | {c: st.column_config.NumberColumn(format="%.3f", width="small") for c in ("Barça", "Opponent")}
                 | {"Barça − opponent": st.column_config.NumberColumn(format="%+.3f", width="medium")})
    st.caption("Where does this match sit among all matches of each era? Boxes show the era distribution of "
               "Barça − opponent; the star is this match.")
    st.plotly_chart(C.distribution_figure(C.load_diffs(), mid), width="stretch")
    if len(be) and wm.loc[False, "n_triangles"] < 3:
        st.caption("Note: the opponent window was short, so some opponent metrics (e.g. M3) rest on few passes.")

    st.divider()
    with st.expander("Era-level result: did the two styles really differ?"):
        res = C.load_o1_results()
        plain = {"M1": "Reversed: Guardiola's side was more unequal, not less",
                 "M2": "Reversed: Guardiola relied more on one bridge player",
                 "M3": "Predicted direction, but not in every season",
                 "M4": "Predicted direction, but not in every season",
                 "M5": "No difference"}
        t = pd.DataFrame({
            "Metric": [f"{k} {C.METRIC_INFO[k][0]}" for k in res.metric],
            "Luis Enrique − Guardiola (95% CI)": [f"{r.T:+.3f} ({r.ci_low:+.3f}, {r.ci_high:+.3f})" for r in res.itertuples()],
            "p (BH-adjusted)": [f"{p:.3f}" if p >= 0.001 else "< 0.001" for p in res.p_BH],
            "In words": [plain[k] for k in res.metric]})
        st.dataframe(t, hide_index=True, width="stretch")
        st.markdown("**Verdict under the pre-registered rule: H1 (midfield-triangle style) is not supported, and H2 "
                    "(concentrated, forward-focused passing) is not supported.** M1 and M2 moved the opposite way "
                    "to the prediction; M3 and M4 moved as predicted on average but fail the season-by-season "
                    "condition; M5 shows no change.")
        st.image(str(C.FIGS / "o1_forest.png"), caption="Era effect per metric with 95% confidence interval "
                 "(Luis Enrique minus Guardiola, Barça minus opponent per match).", width=700)


# =================================================================== O2
def view_roles():
    st.header("Role map: what kind of passer is each player?")
    st.caption("Each dot is one player-season (101 in total, 900+ minutes) described by 25 passing features and "
               "squeezed into two dimensions (PCA). Players close together pass in similar ways; colours are "
               "the roles found by k-means clustering.")
    with st.expander("How to read this view", expanded=False):
        st.markdown(
            "- **Dot** = one player-season (e.g. Xavi 2010/11). **Colour** = role found by clustering; "
            "**shape** = era (circle Guardiola, diamond Luis Enrique).\n"
            "- **The axes read like a pitch:** left↔right runs from final-third play to deep build-up; "
            "the vertical axis runs from the right lane to the left lane.\n"
            "- **Close dots pass alike,** whatever their listed position: Messi sits with Rakitić, "
            "Busquets with Xavi.\n"
            "- **Inspect a player-season** to see why: the bars show how far above or below average he is on "
            "each feature; the heatmaps show where he makes and receives passes.\n"
            "- **Role mix by era** (bottom) is the tested comparison: p = 1/35 means the real split of seasons "
            "into eras is the most extreme of all 35 possible splits.")
    R = C.load_roles()
    f1, f2, f3 = st.columns([2, 4, 2])
    eras = f1.multiselect("Era", ["Guardiola", "Luis Enrique"], default=["Guardiola", "Luis Enrique"], key="o2_era")
    roles_sel = f2.multiselect("Role", C.ROLE_ORDER, default=C.ROLE_ORDER, key="o2_role")
    q = f3.text_input("Find a player", "", key="o2_q", placeholder="e.g. Xavi")
    df = R[R.era.isin(eras) & R.role_name.isin(roles_sel)]
    if q.strip():
        df = df[df.short.str.contains(q.strip(), case=False, regex=False) | df.player.str.contains(q.strip(), case=False, regex=False)]
    if df.empty:
        st.info("No player-season matches these filters.")
        return
    opts = df.sort_values(["short", "season"]).label.tolist()
    default = opts.index("Xavi 2010/2011") if "Xavi 2010/2011" in opts else 0
    sel = st.selectbox("Inspect a player-season", opts, index=default, key="o2_sel")
    st.plotly_chart(C.role_map_figure(df, selected=sel), width="stretch")
    st.caption("PC1 (34% of variance): left = final-third play, right = deep build-up with longer, more forward "
               "passes. PC2 (26%): bottom = right lane, top = left lane. Circles = Guardiola era, diamonds = "
               "Luis Enrique era; the black ring marks the selected player-season.")

    row = R[R.label == sel].iloc[0]
    st.divider()
    st.subheader(f"{row.short}, {row.season}: {row.role_name}")
    st.caption(f"{row.era} era · position group {row.position_group} · {row.minutes:,.0f} minutes.")
    a, b = st.columns([3, 2])
    Z = C.load_zscores()
    a.plotly_chart(C.zprofile_figure(Z.loc[row.name], "Passing profile (z-scores)"), width="stretch")
    a.caption("Bars to the right = more than the typical player-season on this feature; to the left = less.")
    b.plotly_chart(C.grid_heatmap_figure(row), width="stretch")
    b.caption("Share of this player's passes made from / received in each zone. Pitch drawn attacking upwards, "
              "left lane on the left (own third at the bottom).")

    st.divider()
    st.subheader("Do the eras use different roles?")
    st.markdown("**Deep-lying playmaker minutes halved; advanced playmaker more than doubled (exact p = 1/35).**")
    st.plotly_chart(C.role_mix_figure(C.load_role_mix()), width="stretch")
    st.caption("Share of outfield minutes spent in each role. Exact permutation test over all 35 ways to split "
               "the seven seasons into two eras: the observed era split is the most extreme possible, so "
               "p = 1/35 is the smallest value this test can give.")


# =================================================================== O3
def view_similar():
    st.header("Similar players across eras")
    st.caption("A player's era profile is his minute-weighted average passing profile in that era. Pick a player "
               "and an era to see who in the other era passed most like him (cosine similarity: 1 = same "
               "pattern, 0 = unrelated).")
    with st.expander("How to read this view", expanded=False):
        st.markdown(
            "- **Similarity** (cosine): 1 = identical passing pattern, 0 = unrelated. Roughly: above 0.8 is a "
            "close match, below 0.5 a weak one.\n"
            "- **Contribution bars** show which features make two players similar.\n"
            "- **Drift chart:** how much each player who played in both eras changed; longer bar = more change. "
            "Error bars are uncertainty, so overlapping bars mean *not clearly different*.\n"
            "- **Successor tabs:** Xavi's best match is only 0.42, so nobody replaced Xavi; his job was shared "
            "out. Puyol, Villa and Pedro all have matches above 0.83.\n"
            "- Similar profiles do not mean the club planned a replacement.")
    P = C.load_profiles()
    pid_name = P.reset_index().drop_duplicates("player_id").set_index("player_id").player.map(C.display_name)
    mins = P.reset_index().groupby("player_id").minutes.sum()
    pids = list(mins.sort_values(ascending=False).index)
    default_pid = next((p for p in pids if pid_name[p] == "Xavi"), pids[0])
    c1, c2, c3 = st.columns([2, 2, 2])
    pid = c1.selectbox("Player", pids, index=pids.index(default_pid), format_func=lambda p: pid_name[p], key="o3_player")
    avail = [e for e in ("Guardiola", "Luis Enrique") if (pid, e) in P.index]
    era = c2.radio("His era profile", avail, horizontal=True, key=f"o3_era_{pid}")
    k = c3.slider("How many matches to show", 3, 10, 5, key="o3_k")
    sim, other = C.similar_profiles(P, pid, era, k)
    name = pid_name[pid]
    ref_role = C.succession.modal_role(C.load_roles(), pid, era)
    st.divider()
    st.markdown(f"**{name}, {era} era ({ref_role})** is most similar to these {other} players:")
    a, b = st.columns([3, 2])
    a.plotly_chart(C.similar_bar_figure(sim, name, era, other), width="stretch")
    a.caption("Bar colour = the candidate's main role in the other era.")
    pick = b.selectbox("What drives the match?", list(sim.index), format_func=lambda i: sim.short[i], key="o3_pick")
    b.plotly_chart(C.contrib_figure(sim.contrib[pick], f"{sim.short[pick]}"), width="stretch")
    b.caption("Features where both players are far from the average in the same direction.")

    st.divider()
    st.subheader("How much did each core player's role change between eras?")
    d = C.load_drift()
    st.plotly_chart(C.drift_figure(d), width="stretch")
    st.caption("Drift = cosine distance between a player's Guardiola and Luis Enrique profiles. Players with only "
               "one or two seasons in an era (Xavi, Adriano) have wide intervals. Garnet = the five pre-chosen core players, grey = the others.")

    st.divider()
    st.subheader("Who took over from the departed? Pre-computed successor results")
    S = C.load_successors()
    tabs = st.tabs(list(S.reference.unique()))
    for tab, ref in zip(tabs, S.reference.unique()):
        s = S[S.reference == ref]
        with tab:
            st.dataframe(pd.DataFrame({
                "Rank": s["rank"], "Luis Enrique-era player": s.candidate, "Role there": s.candidate_LE_role,
                "Similarity": s.similarity, "Stays in top 3 (of 200 resamples)": s.boot_top3_freq,
                "Top shared features": [", ".join(C.short_feature_label(x.split(" (")[0]) for x in t.split("; ")[:2])
                                        for t in s.top_features]}),
                hide_index=True, width="stretch",
                column_config={"Top shared features": st.column_config.TextColumn(width="large"),
                               "Luis Enrique-era player": st.column_config.TextColumn(width="medium"),
                               "Role there": st.column_config.TextColumn(width="medium"),
                               "Rank": st.column_config.NumberColumn(width="small"),"Similarity": st.column_config.NumberColumn(format="%.2f"),
                               "Stays in top 3 (of 200 resamples)": st.column_config.NumberColumn(format="percent")})
    st.warning("Similarity is not tactical replacement. A high score means two players passed in a similar "
               "pattern, not that one was bought or used to replace the other.")


# =================================================================== About
def view_about():
    st.header("About")
    st.markdown(
        "This dashboard accompanies an SI 671 (Data Mining, University of Michigan) project by Aniket Panthri. "
        "It mines 246 FC Barcelona La Liga matches with pass networks (PageRank, betweenness), PCA + k-means "
        "for player roles, and cosine similarity for role succession, comparing Guardiola's side "
        "(2008/09–2011/12) with Luis Enrique's (2014/15–2016/17). The results describe differences and do not "
        "claim causes: an era bundles the coach with the squad.\n\n"
        "**Data:** StatsBomb Open Data. **Contributions and AI use:** Aniket Panthri is the only author and "
        "chose the question, set the decision rules, directed the analysis and authored the code, including "
        "this dashboard, using Claude's skeletons. Anthropic Claude (through Claude Code) designed the repository architecture and "
        "the code skeletons, helped edit the report and re-verified the results; see "
        "Section 9 of the report. "
        f"Code and decision log: [{C.REPO_URL}]({C.REPO_URL}).")


{VIEWS[0]: view_networks, VIEWS[1]: view_roles, VIEWS[2]: view_similar, VIEWS[3]: view_about}[view]()
st.sidebar.divider()
st.sidebar.caption("Data: StatsBomb Open Data. Built with AI assistance (Anthropic Claude); see About.")
st.sidebar.markdown(f"[GitHub repository]({C.REPO_URL})")
