"""Robustness checks (D46): O1 variants (a)-(f) and O2 variants. Descriptive only; the frozen verdicts stay.

Nothing here changes an existing function: O1 variants recompute metrics with the same m1..m5 /
networks helpers on filtered inputs, then call the same stats machinery as notebooks/02_O1_style.py.
"""
import numpy as np
import pandas as pd

from . import io, metrics, networks, roles, stats

SET_PIECES = ("Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off")
MIN_WINDOW = 30.0
MESSI_SEASON = "2015/2016"
TIER_CUTS_ALT = (6, 14)                      # tiers 1-6 / 7-14 / 15-20
TIER_LABELS_ALT = {1: "top6", 2: "7-14", 3: "15-20"}
O1_METRICS = list(stats.PRED_SIGN)


def _load(name):
    return pd.read_parquet(io.PROCESSED / f"{name}.parquet")


# ------------------------------------------------------------------ metric recomputation
def drop_set_pieces(passes):
    """Remove passes whose pass_type is a set piece (D46c). Everything else (incl. Recovery, Interception) stays."""
    return passes[~passes.pass_type.isin(SET_PIECES)]


def team_match_metrics(passes, xi, touches, windows, window="own", min_edge=metrics.MIN_EDGE, only_m3=False,
                       barca_id=io.BARCA_ID):
    """Same loop as metrics.compute_team_match_metrics but on supplied tables, with an M3 edge threshold.

    only_m3: skip M1/M2/M4/M5 (they are NaN) for speed. Returns one row per (match, team)."""
    col = networks.WINDOW_COL[window]
    P = passes[passes.completed & passes[col]]
    T = touches[touches[col]]
    pg = {k: v for k, v in P.groupby(["match_id", "team_id"])}
    tg = {k: v for k, v in T.groupby(["match_id", "team_id"])}
    rows = []
    for (mid, tid), x in xi.groupby(["match_id", "team_id"]):
        p = pg.get((mid, tid), P.iloc[0:0])
        t = tg.get((mid, tid), T.iloc[0:0])
        t = t[t.player_id.isin(x.player_id)]
        G = networks.build_window_network(p.assign(**{col: True}), x, mid, tid, window, t.assign(**{col: True}))
        nan = float("nan")
        rows.append(dict(match_id=mid, team_id=tid, is_barca=tid == barca_id,
                         M1=nan if only_m3 else metrics.m1(G), M2=nan if only_m3 else metrics.m2(G),
                         M3=metrics.m3(G, min_edge),
                         M4=nan if only_m3 else metrics.m4(G, p), M5=nan if only_m3 else metrics.m5(G, p)))
    return pd.DataFrame(rows)


def diffs_from_tm(tm):
    return metrics.build_diffs(tm)


# ------------------------------------------------------------------ variant definitions on the diff table
def short_window_matches(windows, minutes=MIN_WINDOW):
    """match_ids where either team's OWN window is < `minutes` (D25)."""
    w = windows[windows.window_minutes_own < minutes]
    return sorted(w.match_id.unique())


def drop_short_windows(D, windows, minutes=MIN_WINDOW):
    bad = set(short_window_matches(windows, minutes))
    return D[~D.match_id.isin(bad)].copy(), len(bad)


def messi_match_ids(appearances, barca_id=io.BARCA_ID):
    a = appearances[(appearances.team_id == barca_id) & appearances.player.str.contains("Messi") & (appearances.minutes_played > 0)]
    return set(a.match_id)


def restrict_messi_season(D, appearances, season=MESSI_SEASON):
    """2015/16 matches kept only if Messi played (minutes > 0); other seasons unchanged. Returns (D, n_dropped)."""
    keep = messi_match_ids(appearances)
    drop = (D.season == season) & ~D.match_id.isin(keep)
    return D[~drop].copy(), int(drop.sum())


def tier_alt(position, cuts=TIER_CUTS_ALT):
    """Alternative opponent tiers (D46f): 1 = 1-6, 2 = 7-14, 3 = 15-20."""
    return 1 if position <= cuts[0] else (2 if position <= cuts[1] else 3)


def restratify_alt(D):
    out = D.copy()
    tier = out.opp_position.map(tier_alt)
    out["stratum"] = out.barca_home.map({True: "home", False: "away"}) + "_" + tier.map(TIER_LABELS_ALT)
    return out


# ------------------------------------------------------------------ frozen O1 machinery on a diff table
def run_o1(D, variant, seed=671, n_perm=10000, n_boot=10000):
    """D: one row per match with era, season, stratum, dM1..dM5. Returns (rows DataFrame, decision dict).
    Identical procedure to notebooks/02_O1_style.py (minus the OLS secondary check)."""
    rows = []
    for m, sign in stats.PRED_SIGN.items():
        use = D[D[f"d{m}"].notna()]
        T, p = stats.stratified_permutation_test(use[f"d{m}"], use.era, use.stratum, n_perm=n_perm, seed=seed)
        lo, hi = stats.stratified_bootstrap_ci(use[f"d{m}"], use.era, use.stratum, n_boot=n_boot, seed=seed)
        ok, _, _ = stats.season_condition(use[f"d{m}"], use.era, use.season, sign)
        rows.append(dict(variant=variant, metric=m, n=len(use), T=T, ci_low=lo, ci_high=hi, p=p,
                         sign_ok=bool(np.sign(T) == sign), season_condition=ok))
    R = pd.DataFrame(rows)
    R["p_BH"] = stats.bh(R.p)
    R["supports"] = (R.p_BH < 0.05) & R.sign_ok
    dec = stats.decide(dict(zip(R.metric, R.supports)), dict(zip(R.metric, R.season_condition)))
    R["H1"], R["H2"] = dec["H1_text"], dec["H2_text"]
    return R[["variant", "metric", "n", "T", "ci_low", "ci_high", "p", "p_BH", "sign_ok", "supports",
              "season_condition", "H1", "H2"]], dec


def symbol(row):
    """'+' significant (BH < 0.05) in the predicted direction, '-' significant opposite, '0' not significant."""
    if row.p_BH >= 0.05:
        return "0"
    return "+" if row.sign_ok else "−"


def summarize(R):
    """variant x metric symbol matrix + verdict columns + metrics that pass the season condition."""
    out = []
    for v, g in R.groupby("variant", sort=False):
        r = {"variant": v}
        for x in g.itertuples():
            r[x.metric] = symbol(x)
        r["season_cond_pass"] = ",".join(x.metric for x in g.itertuples() if x.season_condition) or "none"
        r["H1"], r["H2"] = g.H1.iloc[0], g.H2.iloc[0]
        out.append(r)
    return pd.DataFrame(out)


# ------------------------------------------------------------------ O2
O2_ANCHORS = dict(roles.ROLE_ANCHORS)               # D45 anchors (main role number -> (player, season))
XAVI_ANCHOR = ("Xavier", "2010/2011")


def unit_table_at(ms, min_minutes):
    """roles.unit_table with a different minutes threshold (copy of its logic; equal at 900)."""
    pos = ms.groupby(roles.PS_KEY + ["position_group"]).minutes_played.sum().reset_index()
    pos = pos.sort_values(roles.PS_KEY + ["minutes_played", "position_group"], ascending=[True, True, False, True])
    modal = pos.drop_duplicates(roles.PS_KEY).set_index(roles.PS_KEY).position_group
    mins = ms.groupby(roles.PS_KEY).minutes_played.sum()
    meta = ms.drop_duplicates(roles.PS_KEY).set_index(roles.PS_KEY)[["era", "player"]]
    U = meta.join(mins.rename("minutes")).join(modal)
    return U[(U.minutes >= min_minutes) & (U.position_group != "GK")]


def run_o2_variant(ms, tag, min_minutes=roles.MIN_MINUTES, cols=None, k=None, n_boot=200, n_init_boot=50,
                   seed=671, processes=1):
    """Frozen O2 pipeline (D36-D39, D41) at a different threshold / forced k / feature set.
    k=None: silhouette selection over 3-6 as in roles.run_analysis. Returns (summary row dict, U, labels)."""
    cols = cols or roles.FEATURES
    units = unit_table_at(ms, min_minutes)
    U = roles.build_player_season_features(ms=ms, units=units)
    U["position_group"] = units.position_group.to_numpy()
    X = U[cols].to_numpy()
    fit = roles.fit_roles(X, seed=seed, n_init=roles.BASE_N_INIT, k=k)
    labels = roles.order_by_size(fit["labels"])
    _, st = roles.stability(ms, units, cols, fit["k"], fit["labels"], n_boot=n_boot, seed=seed,
                            n_init=n_init_boot, processes=processes)
    val = roles.position_validity(labels, U.position_group)
    mix = roles.era_role_mix_test(labels, U.minutes, U.season, U.era)
    sil = float(fit["table"].set_index("k").silhouette[fit["k"]])
    split = val["groups"][val["groups"].split].position_group.tolist()
    row = dict(variant=tag, n_player_seasons=len(U), n_features=len(cols), n_pca=fit["n_components"], k=fit["k"],
               silhouette=sil, stability_median_ARI=st["median"], stability_p05_ARI=st["p05"],
               ARI_vs_positions=val["ari"], n_split=len(split), split_groups=", ".join(split),
               era_mix_TV=mix["observed_tv"], era_mix_p=mix["p"])
    U = U.assign(label=labels)
    return row, U


def _find(U, who, season):
    m = (U.player.str.contains(who) & (U.season == season)).to_numpy()
    return int(U.label[m].iloc[0]) if m.sum() == 1 else None


def compare_to_main(U, main_roles):
    """ARI of variant labels vs main labels on overlapping (season, player_id); n overlap."""
    from sklearn.metrics import adjusted_rand_score
    mm = main_roles.assign(main_label=main_roles.cluster.str.replace("Role ", "").astype(int))[["season", "player_id", "main_label"]]
    j = U[["season", "player_id", "label"]].merge(mm, on=["season", "player_id"])
    return float(adjusted_rand_score(j.main_label, j.label)), len(j)


def anchor_columns(U):
    """Variant cluster of each D45 anchor (+ Xavi 2010/11) and whether Busquets, Messi, Alves, Xavi-vs-Messi-vs-Alves
    anchors sit in three distinct clusters, and all six D45 anchors in six distinct clusters."""
    a = {f"anchor_{who.split()[0]}_{s[2:4]}{s[7:9]}": _find(U, who, s) for who, s in O2_ANCHORS.values()}
    a["anchor_Xavi_1011"] = _find(U, *XAVI_ANCHOR)
    b, m, al, x = (a["anchor_Busquets_1516"], a["anchor_Messi_1415"], a["anchor_Alves_1112"], a["anchor_Xavi_1011"])
    a["busquets_messi_alves_distinct"] = len({b, m, al}) == 3
    a["xavi_same_as_busquets"] = x == b
    a["all_six_anchors_distinct"] = len({v for k_, v in a.items() if k_.startswith("anchor_") and k_ != "anchor_Xavi_1011"}) == 6
    return a
