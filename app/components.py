"""Data loading and plotting helpers for the Streamlit dashboard (no pipeline logic lives here).

Pitch convention used everywhere: StatsBomb coordinates (120 x 80, every team attacks toward x = 120,
y = 0 is the LEFT touchline when facing the attacking direction). Pitches are drawn vertically with the
attack pointing UP, so screen-x = y (left back on the left) and screen-y = x.
"""
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from barca import io, roles, succession  # noqa: E402

PROC = ROOT / "data" / "processed"
TABLES = ROOT / "report" / "tables"
FIGS = ROOT / "report" / "figures"
BARCA = io.BARCA_ID
REPO_URL = "https://github.com/QuantumApple99/barca-networks"
MIN_EDGE = 3

# One colour per role, defined once and used in every view (colour-blind-friendly).
ROLE_COLOURS = {
    "Deep-lying playmaker": "#0072B2",
    "Advanced playmaker": "#D55E00",
    "Advanced forward": "#CC79A7",
    "Ball-playing centre-back": "#009E73",
    "Left-sided full-back/defender": "#E69F00",
    "Attacking full-back": "#56B4E9",
}
ROLE_ORDER = list(ROLE_COLOURS)
ERA_COLOURS = {"Guardiola": "#2E86AB", "Luis Enrique": "#E07A1F"}   # distinct from team colours
ERA_SYMBOLS = {"Guardiola": "circle", "Luis Enrique": "diamond"}
BARCA_COL, OPP_COL = "#A50044", "#5F6B76"

METRIC_INFO = {
    "M1": ("PageRank inequality (Gini)", "How unequal the players' importance in the passing is"),
    "M2": ("Betweenness centralization", "How much play must pass through one bridge player"),
    "M3": ("Midfield triangle share", "Share of passing triangles formed by central players"),
    "M4": ("Front-line reception share", "Share of passes received by the forward line"),
    "M5": ("Progressive pass share", "Share of forward-zone passes that gain ≥ 25% toward goal"),
}

# ------------------------------------------------------------------ shared figure style
FONT = "Source Sans Pro, Helvetica, Arial, sans-serif"
INK, GRID, ZERO = "#1F2430", "#E6E9EF", "#B8BEC9"


def style_fig(fig, height=None, margin=None, **layout):
    """The one plotly style used by every figure: white background, light grid, same font and margins."""
    fig.update_layout(template="plotly_white", paper_bgcolor="white", plot_bgcolor="white",
                      font=dict(family=FONT, size=12, color=INK),
                      margin=margin or dict(l=10, r=10, t=40, b=10), **layout)
    if height:
        fig.update_layout(height=height)
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=ZERO, automargin=True, linecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=ZERO, automargin=True, linecolor=GRID)
    return fig


# ------------------------------------------------------------------ names
_EXTRA = {"José Manuel Pinto Colorado": "Pinto", "Víctor Valdés Arribas": "Valdés",
          "Claudio Andrés Bravo Muñoz": "Bravo", "Marc-André ter Stegen": "Ter Stegen",
          "Jordi Masip López": "Masip", "José Martín Cáceres Silva": "Cáceres",
          "Jonathan dos Santos Ramírez": "J. dos Santos", "Cristian Tello Herrera": "Tello",
          "Jeffren Isaac Suárez Bermúdez": "Jeffren", "Munir El Haddadi Mohamed": "Munir",
          "Sandro Ramírez Castillo": "Sandro", "Francisco Alcácer García": "Alcácer",
          "Martín Montoya Torralbo": "Montoya", "Douglas Pereira dos Santos": "Douglas",
          "Marlon Santos da Silva Barbosa": "Marlon", "Aleix Vidal Parreu": "A. Vidal",
          "Andreu Fontàs Prat": "Fontàs", "Sylvio Mendes Campos Junior": "Sílvio",
          "Cristiano Ronaldo dos Santos Aveiro": "Cristiano Ronaldo",
          "Kléper Laveran Lima Ferreira": "Pepe", "Ángel Fabián Di María Hernández": "Di María",
          "Marcelo Vieira da Silva Júnior": "Marcelo", "Sergio Ramos García": "Sergio Ramos",
          "Iker Casillas Fernández": "Casillas", "Xabier Alonso Olano": "Xabi Alonso",
          "Ricardo Alberto Silveira de Carvalho": "Carvalho"}
_PARTICLES = {"de", "del", "da", "do", "dos", "di", "van", "ter", "von", "el", "la", "i", "y"}


def display_name(full):
    """Short name: Barça helper from src/barca/succession.py, then overrides, then a heuristic."""
    if full in succession._SHORT:
        return succession._SHORT[full]
    if full in _EXTRA:
        return _EXTRA[full]
    toks = full.split()
    if len(toks) <= 2:
        return toks[-1]
    second = toks[-2]
    return second if second.lower() not in _PARTICLES else toks[-1]


# ------------------------------------------------------------------ loaders
@st.cache_data(show_spinner=False)
def load_matches():
    m = pd.read_parquet(PROC / "matches.parquet").sort_values("date").reset_index(drop=True)
    m["barca_goals"] = np.where(m.barca_home, m.home_score, m.away_score)
    m["opp_goals"] = np.where(m.barca_home, m.away_score, m.home_score)
    m["label"] = (m.date.dt.strftime("%Y-%m-%d") + " · Barça " + m.barca_goals.astype(str) + "–"
                  + m.opp_goals.astype(str) + " " + m.opponent + np.where(m.barca_home, " (H)", " (A)"))
    return m


@st.cache_data(show_spinner=False)
def load_match_data(match_id):
    """Everything needed to draw one match: starters, window edges, touches, per-team metrics, window length."""
    f = [("match_id", "==", int(match_id))]
    xi = pd.read_parquet(PROC / "starting_xi.parquet", filters=f)
    ed = pd.read_parquet(PROC / "edges_window.parquet", filters=f)
    ed = ed[ed.scope == "own"]
    tc = pd.read_parquet(PROC / "touches.parquet", filters=f)
    tc = tc[tc.in_window_own]
    mt = pd.read_parquet(PROC / "metrics_window.parquet", filters=f)
    return xi, ed, tc, mt


@st.cache_data(show_spinner=False)
def load_diffs():
    return pd.read_parquet(PROC / "o1_diffs.parquet")


@st.cache_data(show_spinner=False)
def load_o1_results():
    return pd.read_csv(TABLES / "o1_results.csv")


@st.cache_data(show_spinner=False)
def load_roles():
    d = pd.read_parquet(PROC / "o2_roles.parquet")
    d["short"] = d.player.map(display_name)
    d["label"] = d.short + " " + d.season
    return d


@st.cache_data(show_spinner=False)
def load_role_mix():
    d = pd.read_csv(TABLES / "o2_role_mix.csv")
    return d[d.cluster.str.startswith("Role")].copy()


@st.cache_data(show_spinner=False)
def load_loadings():
    return pd.read_csv(TABLES / "o2_loadings.csv", index_col=0)


@st.cache_data(show_spinner=False)
def load_profiles():
    """Era profiles exactly as in src/barca/succession.py (z fitted on all 101 rows)."""
    U = load_roles()
    return succession.era_profiles(U[["season", "player_id", "player", "era", "minutes", *roles.FEATURES]])


@st.cache_data(show_spinner=False)
def load_drift():
    d = pd.read_csv(TABLES / "o3_drift.csv")
    return d


@st.cache_data(show_spinner=False)
def load_successors():
    return pd.read_csv(TABLES / "o3_successors.csv")


@st.cache_data(show_spinner=False)
def load_zscores():
    U = load_roles()
    Z = pd.DataFrame(succession.zscore(U[roles.FEATURES]), columns=roles.FEATURES, index=U.index)
    return Z


# ------------------------------------------------------------------ feature labels
_X = {0: "own third", 1: "middle third", 2: "final third"}
_Y = {0: "left", 1: "centre", 2: "right"}


def feature_label(f):
    if f.startswith(("made_", "recv_")):
        c, r = int(f[-2]), int(f[-1])
        return f"{'Passes made' if f[0] == 'm' else 'Passes received'}: {_X[c]}, {_Y[r]}"
    return {"pagerank_n": "PageRank (importance)", "betweenness": "Betweenness (bridge role)",
            "passes_made_p90": "Passes made per 90", "passes_recv_p90": "Passes received per 90",
            "progressive_share": "Progressive-pass share", "mean_pass_length": "Mean pass length",
            "forward_share": "Forward-pass share"}[f]


def short_feature_label(f):
    """Compact feature name for tables."""
    if f.startswith(("made_", "recv_")):
        c, r = int(f[-2]), int(f[-1])
        return f"{'Made' if f[0] == 'm' else 'Recv'} {_X[c].replace(' third', '')} {_Y[r]}"
    return {"pagerank_n": "PageRank", "betweenness": "Betweenness", "passes_made_p90": "Passes made/90",
            "passes_recv_p90": "Passes recv/90", "progressive_share": "Progressive share",
            "mean_pass_length": "Pass length", "forward_share": "Forward share"}[f]


def feature_group(f):
    if f in roles.CENTRALITY:
        return "Centrality"
    if f in roles.VOLUME:
        return "Volume"
    if f in roles.STYLE:
        return "Style"
    return "Space: passes made" if f.startswith("made_") else "Space: passes received"


GROUP_COLOURS = {"Centrality": "#0072B2", "Volume": "#009E73", "Space: passes made": "#D55E00",
                 "Space: passes received": "#E69F00", "Style": "#CC79A7"}
GROUP_ORDER = list(GROUP_COLOURS)


# ------------------------------------------------------------------ pitch drawing (vertical, attack up)
def _pitch_shapes():
    """Pitch lines in screen coordinates (sx = y in 0..80, sy = x in 0..120)."""
    line = dict(color="#9aa5a0", width=1.5)
    sh = [dict(type="rect", x0=0, y0=0, x1=80, y1=120, line=line, layer="below"),
          dict(type="line", x0=0, y0=60, x1=80, y1=60, line=line, layer="below"),
          dict(type="circle", x0=30.85, y0=50.85, x1=49.15, y1=69.15, line=line, layer="below")]
    for y0, y1 in ((0, 18), (102, 120)):                        # penalty boxes
        sh.append(dict(type="rect", x0=18, y0=y0, x1=62, y1=y1, line=line, layer="below"))
    for y0, y1 in ((0, 6), (114, 120)):                         # six-yard boxes
        sh.append(dict(type="rect", x0=30, y0=y0, x1=50, y1=y1, line=line, layer="below"))
    return sh


def style_pitch(fig, row=None, col=None, title=None):
    kw = {} if row is None else dict(row=row, col=col)
    for s in _pitch_shapes():
        fig.add_shape(**s, **kw)
    fig.update_xaxes(range=[-3, 83], visible=False, fixedrange=True, **kw)
    fig.update_yaxes(range=[-4, 124], visible=False, fixedrange=True, scaleanchor=None, **kw)
    return fig


def _pitch_annotations(fig, row, col):
    fig.add_annotation(x=40, y=122, text="attacking direction ↑", showarrow=False,
                       font=dict(size=10, color="#7a8680"), row=row, col=col)


# ------------------------------------------------------------------ O1: network
def team_network(xi, ed, tc, team_id):
    """Node table (name, pos, pagerank) and directed edge table for one team's own-window network."""
    x = xi[xi.team_id == team_id]
    e = ed[(ed.team_id == team_id) & ed.passer_id.isin(x.player_id) & ed.recipient_id.isin(x.player_id)
           & (ed.passer_id != ed.recipient_id)]
    G = nx.DiGraph()
    G.add_nodes_from(x.player_id)
    for r in e.itertuples():
        G.add_edge(int(r.passer_id), int(r.recipient_id), weight=int(r.weight))
    pr = nx.pagerank(G, alpha=0.85, weight="weight")
    pos = tc[(tc.team_id == team_id) & tc.player_id.isin(x.player_id)].groupby("player_id")[["x", "y"]].mean()
    nodes = x.set_index("player_id")[["player", "position"]].join(pos)
    nodes["name"] = nodes.player.map(display_name)
    nodes["pagerank"] = pd.Series(pr)
    return nodes.dropna(subset=["x", "y"]), e


def network_figure(nodes, edges, colour, wmax, prmax, title):
    """One pitch with nodes at mean touch location (area ∝ PageRank) and edges with ≥ 3 passes."""
    fig = go.Figure()
    style_pitch(fig)
    e = edges[edges.weight >= MIN_EDGE]
    pairs = {}
    for r in e.itertuples():
        k = tuple(sorted((r.passer_id, r.recipient_id)))
        d = pairs.setdefault(k, {})
        d[(r.passer_id, r.recipient_id)] = r.weight
    for (a, b), d in pairs.items():
        if a not in nodes.index or b not in nodes.index:
            continue
        tot = sum(d.values())
        txt = "<br>".join(f"{nodes.at[p, 'name']} → {nodes.at[q, 'name']}: {w} passes" for (p, q), w in d.items())
        fig.add_trace(go.Scatter(
            x=[nodes.at[a, "y"], nodes.at[b, "y"]], y=[nodes.at[a, "x"], nodes.at[b, "x"]], mode="lines",
            line=dict(color=colour, width=0.8 + 6.5 * tot / (2 * wmax)), opacity=0.45,
            hoverinfo="text", hovertext=txt, showlegend=False))
    fig.add_trace(go.Scatter(
        x=nodes.y, y=nodes.x, mode="markers",
        marker=dict(size=nodes.pagerank, sizemode="area", sizeref=2 * prmax / 44 ** 2, sizemin=6, color=colour,
                    line=dict(color="white", width=1.5)),
        hovertext=[f"{n} ({p})<br>PageRank {pr:.3f}" for n, p, pr in zip(nodes.name, nodes.position, nodes.pagerank)],
        hoverinfo="text", showlegend=False))
    style_fig(fig, height=620, margin=dict(l=5, r=5, t=45, b=5), title=dict(text=title, font=dict(size=16)))
    fig.update_layout(plot_bgcolor="#F1F5F2")
    _add_labels(fig, nodes, prmax)
    fig.add_annotation(x=40, y=122, text="attacking ↑", showarrow=False, font=dict(size=10, color="#7a8680"))
    return fig


def _add_labels(fig, nodes, prmax):
    """Name labels just below each node (white halo). A label that would overlap another label or node
    is moved to the next free spot (above, further below, right, left)."""
    PXX, PXY, H = 5.7, 4.5, 15                  # approx. pixels per pitch unit (x, y) and label height
    pts = [dict(px=r.y * PXX, py=r.x * PXY, name=r.name,
                rad=max(6.0, 44 * np.sqrt(r.pagerank / prmax)) / 2) for r in nodes.sort_values("x").itertuples()]
    boxes = []                                  # (x0, y0, x1, y1) of placed labels

    def hit(b1, b2):
        return b1[0] < b2[2] and b2[0] < b1[2] and b1[1] < b2[3] and b2[1] < b1[3]
    for it in pts:
        w = 6.4 * len(it["name"]) + 6
        r = it["rad"]
        cands = [(0, -(r + 9)), (0, r + 9), (0, -(r + 9 + H)), (r + w / 2 + 2, 0), (-(r + w / 2 + 2), 0),
                 (0, r + 9 + H)]
        node_boxes = [(o["px"] - o["rad"], o["py"] - o["rad"], o["px"] + o["rad"], o["py"] + o["rad"])
                      for o in pts if o is not it]
        pick = cands[0]
        for dx, dy in cands:
            bx = (it["px"] + dx - w / 2, it["py"] + dy - H / 2, it["px"] + dx + w / 2, it["py"] + dy + H / 2)
            if not any(hit(bx, o) for o in boxes + node_boxes):
                pick = (dx, dy)
                break
        dx, dy = pick
        boxes.append((it["px"] + dx - w / 2, it["py"] + dy - H / 2, it["px"] + dx + w / 2, it["py"] + dy + H / 2))
        fig.add_annotation(x=it["px"] / PXX, y=it["py"] / PXY, text=it["name"], showarrow=False, xshift=dx, yshift=dy,
                           font=dict(size=11, color=INK), bgcolor="rgba(255,255,255,0.75)", borderpad=1)


def distribution_figure(diffs, match_id):
    """Where this match's Barça − opponent difference sits within each era's distribution (box + star)."""
    row = diffs[diffs.match_id == match_id].iloc[0]
    titles = ["M1 Gini", "M2 Centralization", "M3 Triangles", "M4 Front line", "M5 Progressive"]
    fig = make_subplots(rows=1, cols=5, subplot_titles=titles, horizontal_spacing=0.06)
    ticks = {"Guardiola": "Guardiola", "Luis Enrique": "Luis<br>Enrique"}
    star_shown = False
    for i in range(1, 6):
        m = f"dM{i}"
        for era in ("Guardiola", "Luis Enrique"):
            d = diffs[diffs.era == era][m].dropna()
            fig.add_trace(go.Box(y=d, x=[ticks[era]] * len(d), name=era, marker_color=ERA_COLOURS[era],
                                 boxpoints=False, showlegend=False, line=dict(width=1.5), hoverinfo="skip"),
                          row=1, col=i)
        if pd.notna(row[m]):
            fig.add_trace(go.Scatter(x=[ticks[row.era]], y=[row[m]], mode="markers", name="this match",
                                     showlegend=not star_shown, legendgroup="star",
                                     marker=dict(symbol="star", size=16, color="#FFC400",
                                                 line=dict(color="#1F2430", width=1.2)),
                                     hovertemplate=f"this match: {row[m]:+.3f}<extra></extra>"), row=1, col=i)
            star_shown = True
    style_fig(fig, height=340, margin=dict(l=10, r=10, t=70, b=10),
              legend=dict(orientation="h", x=1, xanchor="right", y=1.22, yanchor="bottom"))
    fig.update_annotations(font_size=13)
    fig.update_xaxes(tickfont=dict(size=10))
    fig.update_yaxes(zeroline=True, zerolinecolor="#6B7280", zerolinewidth=1.2)
    return fig


# ------------------------------------------------------------------ O2
def role_map_figure(df, selected=None, dim_all=None):
    """PC1 x PC2 scatter: colour = role, symbol = era. `selected` = row label to ring."""
    fig = go.Figure()
    for role in ROLE_ORDER:
        for era in ("Guardiola", "Luis Enrique"):
            d = df[(df.role_name == role) & (df.era == era)]
            if d.empty:
                continue
            fig.add_trace(go.Scatter(
                x=d.PC1, y=d.PC2, mode="markers", name=role, legendgroup=role, showlegend=(era == "Guardiola"),
                marker=dict(color=ROLE_COLOURS[role], symbol=ERA_SYMBOLS[era], size=11,
                            line=dict(color="white", width=1)), opacity=0.9,
                customdata=np.c_[d.short, d.season, d.position_group, d.minutes.round(0), d.role_name, d.era],
                hovertemplate="<b>%{customdata[0]}</b> %{customdata[1]} (%{customdata[5]})<br>"
                              "Position group: %{customdata[2]}<br>Minutes: %{customdata[3]:,.0f}<br>"
                              "Role: %{customdata[4]}<extra></extra>"))
    if selected is not None and selected in set(df.label):
        s = df[df.label == selected].iloc[0]
        fig.add_trace(go.Scatter(x=[s.PC1], y=[s.PC2], mode="markers", showlegend=False, hoverinfo="skip",
                                 marker=dict(size=24, symbol="circle-open", color="black", line=dict(width=3))))
    # symbol legend (era) via dummy traces
    for era, sym in ERA_SYMBOLS.items():
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name=f"{era} era ({ERA_SYMBOLS[era]})", legendgroup="era",
                                 marker=dict(symbol=sym, size=10, color="#666")))
    style_fig(fig, height=640, margin=dict(l=10, r=10, t=10, b=10),
              xaxis=dict(title="PC1: final-third play  ←  →  deep build-up"),
              yaxis=dict(title="PC2: right lane  ←  →  left lane"),
              legend=dict(orientation="h", y=-0.14, yanchor="top", x=0.5, xanchor="center", font=dict(size=12)))
    return fig


def zprofile_figure(z_row, title):
    """25-feature z-score bar chart, grouped by feature group."""
    rows = []
    for g in GROUP_ORDER:
        for f in roles.FEATURES:
            if feature_group(f) == g:
                rows.append((g, feature_label(f), float(z_row[f])))
    d = pd.DataFrame(rows, columns=["group", "feature", "z"])
    fig = go.Figure()
    for g in GROUP_ORDER:
        s = d[d.group == g]
        fig.add_trace(go.Bar(y=s.feature, x=s.z, orientation="h", name=g, marker_color=GROUP_COLOURS[g],
                             hovertemplate="%{y}: z = %{x:+.2f}<extra></extra>"))
    fig.update_yaxes(autorange="reversed", categoryorder="array", categoryarray=list(d.feature), tickfont=dict(size=11))
    style_fig(fig, height=680, margin=dict(l=10, r=10, t=40, b=10), bargap=0.25,
              title=dict(text=title, font=dict(size=15)),
              xaxis=dict(title="z-score vs all 101 player-seasons", zerolinecolor="#6B7280"),
              legend=dict(orientation="h", y=-0.09, yanchor="top", font=dict(size=11)))
    return fig


def grid_heatmap_figure(row):
    """3 x 3 pitch heatmaps (attack up, left lane on the left) of where a player-season makes / receives passes."""
    fig = make_subplots(rows=1, cols=2, subplot_titles=["Passes made from", "Passes received at"],
                        horizontal_spacing=0.04)
    for j, pre in enumerate(("made", "recv"), start=1):
        z = np.array([[row[f"{pre}_{c}{r}"] * 100 for r in range(3)] for c in range(3)])   # rows = x band
        fig.add_trace(go.Heatmap(z=z, x=["left", "centre", "right"], y=["own third", "middle", "final third"],
                                 colorscale=[[0, "#F4F6FA"], [1, "#2E75B6"]], zmin=0, zmax=90, showscale=False,
                                 text=[[f"{v:.0f}%" for v in rw] for rw in z], texttemplate="%{text}",
                                 textfont=dict(size=13, color=INK),
                                 hovertemplate="%{y}, %{x}: %{z:.1f}%<extra></extra>", xgap=3, ygap=3), row=1, col=j)
    style_fig(fig, height=330, margin=dict(l=10, r=10, t=40, b=10))
    fig.update_xaxes(gridcolor="white")
    fig.update_yaxes(gridcolor="white")
    fig.update_yaxes(showticklabels=False, row=1, col=2)
    fig.update_layout(margin=dict(l=70, r=10, t=40, b=10))
    return fig


def role_mix_figure(mix):
    fig = go.Figure()
    for col, era in (("share_Guardiola", "Guardiola"), ("share_Luis_Enrique", "Luis Enrique")):
        fig.add_trace(go.Bar(x=mix.role_name, y=mix[col] * 100, name=era, marker_color=ERA_COLOURS[era],
                             text=[f"{v * 100:.0f}%" for v in mix[col]], textposition="outside", textfont=dict(color=INK, size=12), cliponaxis=False,
                             hovertemplate="%{x}<br>" + era + ": %{y:.1f}% of minutes<extra></extra>"))
    style_fig(fig, height=400, margin=dict(l=10, r=10, t=40, b=10), barmode="group",
              yaxis=dict(title="% of outfield minutes", range=[0, 40]),
              legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, xanchor="left"))
    return fig


# ------------------------------------------------------------------ O3
def similar_profiles(profiles, player_id, era, k=5):
    """Top-k most similar profiles from the OTHER era (cosine similarity), same maths as succession.successors.

    Returns DataFrame: player_id, player, short, similarity, role, minutes, plus a `contrib` dict per row
    (elementwise product of the two unit vectors, which sums to the similarity)."""
    other = [e for e in succession.ERAS if e != era][0]
    cols = roles.FEATURES
    ref = profiles.loc[(player_id, era), cols].to_numpy(float)
    ru = ref / np.linalg.norm(ref)
    U = load_roles()
    rows = []
    for pid, r in profiles.xs(other, level="era").iterrows():
        if pid == player_id:
            continue
        v = r[cols].to_numpy(float)
        prod = ru * v / np.linalg.norm(v)
        rows.append(dict(player_id=pid, player=r.player, short=display_name(r.player), similarity=float(prod.sum()),
                         role=succession.modal_role(U, pid, other), minutes=float(r.minutes),
                         n_seasons=int(r.n_seasons), contrib=dict(zip(cols, prod))))
    out = pd.DataFrame(rows).sort_values(["similarity", "player_id"], ascending=[False, True]).head(k)
    return out.reset_index(drop=True), other


def similar_bar_figure(sim, ref_name, ref_era, other):
    sim = sim.iloc[::-1]
    fig = go.Figure(go.Bar(
        y=[f"{s} ({r})" for s, r in zip(sim.short, sim.role)], x=sim.similarity, orientation="h",
        marker_color=[ROLE_COLOURS.get(r, "#888") for r in sim.role], text=[f"{v:.2f}" for v in sim.similarity],
        textposition="outside", textfont=dict(color=INK, size=13), cliponaxis=False,
        hovertemplate="%{y}<br>cosine similarity %{x:.3f}<extra></extra>"))
    style_fig(fig, height=80 + 48 * len(sim), margin=dict(l=10, r=40, t=10, b=10),
              xaxis=dict(title=f"Cosine similarity to {ref_name} ({ref_era} era)",
                         range=[min(0, sim.similarity.min() - 0.05), min(1.05, sim.similarity.max() + 0.2)]))
    return fig


def contrib_figure(contrib, name, n=8):
    s = pd.Series(contrib).sort_values(ascending=False).head(n)[::-1]
    fig = go.Figure(go.Bar(y=[feature_label(f) for f in s.index], x=s.values, orientation="h",
                           marker_color=[GROUP_COLOURS[feature_group(f)] for f in s.index],
                           hovertemplate="%{y}: %{x:+.3f}<extra></extra>"))
    style_fig(fig, height=90 + 38 * n, margin=dict(l=10, r=10, t=10, b=10),
              xaxis=dict(title="Contribution to similarity"))
    fig.update_yaxes(tickfont=dict(size=11))
    return fig


def drift_figure(d):
    d = d.sort_values("drift")
    fig = go.Figure(go.Bar(
        y=d.player, x=d.drift, orientation="h", showlegend=False,
        marker_color=[BARCA_COL if c else "#A9B1BD" for c in d["core"]],
        error_x=dict(type="data", symmetric=False, array=d.ci_hi - d.drift, arrayminus=d.drift - d.ci_lo,
                     color="#1F2430", thickness=1.8, width=4),
        hovertemplate="%{y}: drift %{x:.3f}<extra></extra>"))
    for nm, col in (("Core player", BARCA_COL), ("Other player", "#A9B1BD")):
        fig.add_trace(go.Bar(y=[None], x=[None], name=nm, marker_color=col, orientation="h"))
    style_fig(fig, height=110 + 34 * len(d), margin=dict(l=10, r=10, t=30, b=10),
              xaxis=dict(title="Role drift (cosine distance; whiskers: 95% bootstrap interval)"),
              legend=dict(orientation="h", x=1, xanchor="right", y=1.02, yanchor="bottom"))
    return fig
