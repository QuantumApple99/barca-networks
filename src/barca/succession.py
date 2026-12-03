"""Week 4 / O3: role succession (D42-D44).

Era profile = minute-weighted mean of a player's z-scored season feature vectors over his qualifying
seasons in that era. Drift = cosine distance between his Guardiola and Luis Enrique profiles.
Successors = candidates' Luis Enrique profiles ranked by cosine similarity to a reference player's
Guardiola profile (reference excluded). All functions are pure; `bootstrap_o3` reuses the O2 machinery.
"""
import numpy as np
import pandas as pd

from . import roles

ERAS = ("Guardiola", "Luis Enrique")
CORE = ("Messi", "Iniesta", "Busquets", "Piqué", "Alves")
REFERENCES = ("Xavi", "Puyol", "Villa", "Pedro")

_SHORT = {"Xavier Hernández Creus": "Xavi", "Andrés Iniesta Luján": "Iniesta",
          "Lionel Andrés Messi Cuccittini": "Messi", "Sergio Busquets i Burgos": "Busquets",
          "Carles Puyol i Saforcada": "Puyol", "Gerard Piqué Bernabéu": "Piqué", "Daniel Alves da Silva": "Alves",
          "David Villa Sánchez": "Villa", "Pedro Eliezer Rodríguez Ledesma": "Pedro", "Thierry Henry": "Henry",
          "Samuel Eto''o Fils": "Eto'o", "Zlatan Ibrahimović": "Ibrahimović", "Gnégnéri Yaya Touré": "Yaya Touré",
          "Eric-Sylvain Bilal Abidal": "Abidal", "Rafael Márquez Álvarez": "Márquez",
          "Javier Alejandro Mascherano": "Mascherano", "Ivan Rakitić": "Rakitić",
          "Luis Alberto Suárez Díaz": "Suárez", "Neymar da Silva Santos Junior": "Neymar",
          "Jordi Alba Ramos": "Alba", "Francesc Fàbregas i Soler": "Fàbregas", "Seydou Kéita": "Keita",
          "Sergi Roberto Carnicer": "Sergi Roberto", "Thiago Alcântara do Nascimento": "Thiago",
          "Maxwell Scherrer Cabelino Andrade": "Maxwell", "Bojan Krkíc Pérez": "Bojan", "Jérémy Mathieu": "Mathieu",
          "Samuel Yves Umtiti": "Umtiti", "Rafael Alcântara do Nascimento": "Rafinha",
          "Denis Suárez Fernández": "D. Suárez", "Adriano Correia Claro": "Adriano", "Arda Turan": "Arda",
          "Alexis Alejandro Sánchez Sánchez": "Alexis", "Marc Bartra Aregall": "Bartra",
          "André Filipe Tavares Gomes": "André Gomes", "Juan Isaac Cuenca López": "Cuenca", "Lucas Digne": "Digne"}


def short_name(name):
    """Common short name for a StatsBomb full name; fallback = last token of the name."""
    return _SHORT.get(name, name.split()[-1])


# ------------------------------------------------------------------ geometry
def cosine_distance(a, b):
    """1 - cosine similarity of two vectors (0 identical direction, 1 orthogonal, 2 opposite)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(1.0 - a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def zscore(X):
    """StandardScaler-equivalent z-scores (population SD, ddof = 0) of the rows of X."""
    X = np.asarray(X, float)
    return (X - X.mean(axis=0)) / X.std(axis=0)


# ------------------------------------------------------------------ profiles and drift
def era_profiles(U, cols=roles.FEATURES, min_minutes=roles.MIN_MINUTES):
    """Minute-weighted mean z-vector per (player_id, era).

    U: one row per qualifying player-season with player_id, player, era, minutes and `cols`.
    z-scores are fitted on all rows of U. Rows below `min_minutes` are dropped (qualification).
    Returns DataFrame indexed (player_id, era): columns = cols, plus player, minutes, n_seasons."""
    U = U.reset_index(drop=True)
    Z = pd.DataFrame(zscore(U[cols]), columns=cols)
    keep = (U.minutes >= min_minutes).to_numpy()
    Z, V = Z[keep], U[keep]
    w = V.minutes.to_numpy(float)
    key = [V.player_id.to_numpy(), V.era.to_numpy()]
    num = Z.mul(w, axis=0).groupby(key).sum()
    mins = pd.Series(w).groupby(key).sum()
    prof = num.div(mins, axis=0)
    prof.index = prof.index.set_names(["player_id", "era"])
    prof["player"] = V.groupby(key).player.first().to_numpy()
    prof["minutes"] = mins.to_numpy()
    prof["n_seasons"] = V.groupby(key).size().to_numpy()
    return prof


def drift_table(profiles, cols=roles.FEATURES):
    """Cosine distance between Guardiola and Luis Enrique profiles for players present in both eras.
    Returns DataFrame indexed player_id with player, drift, n/minutes per era."""
    ids = sorted(set(profiles.xs(ERAS[0], level="era").index) & set(profiles.xs(ERAS[1], level="era").index))
    rows = []
    for i in ids:
        a, b = profiles.loc[(i, ERAS[0])], profiles.loc[(i, ERAS[1])]
        rows.append(dict(player_id=i, player=a.player, drift=cosine_distance(a[cols].to_numpy(float), b[cols].to_numpy(float)),
                         n_pep=int(a.n_seasons), n_le=int(b.n_seasons), min_pep=float(a.minutes), min_le=float(b.minutes)))
    return pd.DataFrame(rows).set_index("player_id")


def sanity_check(drift, core, messi, busquets):
    """D42 sanity check on a Series of drifts indexed by any key (population = whole Series).

    PASS iff `messi` has the largest drift among `core` AND drift[busquets] < median of the whole population."""
    core_d = drift.loc[list(core)]
    messi_first = bool(drift[messi] == core_d.max() and (core_d == core_d.max()).sum() == 1)
    median = float(drift.median())
    busq_below = bool(drift[busquets] < median)
    return dict(messi_first=messi_first, busquets_below_median=busq_below, median=median,
                messi=float(drift[messi]), busquets=float(drift[busquets]), passed=messi_first and busq_below)


# ------------------------------------------------------------------ successors
def successors(profiles, reference_id, top=3, cols=roles.FEATURES):
    """Rank Luis Enrique profiles (excluding the reference player) by cosine similarity to the
    reference's Guardiola profile. Returns DataFrame (player_id, player, similarity, top_features),
    best first, `top` rows. top_features: the 3 features with the largest product of the two
    unit-normalized vectors' components."""
    ref = profiles.loc[(reference_id, ERAS[0]), cols].to_numpy(float)
    ru = ref / np.linalg.norm(ref)
    le = profiles.xs(ERAS[1], level="era")
    le = le[le.index != reference_id]
    rows = []
    for pid, r in le.iterrows():
        v = r[cols].to_numpy(float)
        vu = v / np.linalg.norm(v)
        prod = ru * vu
        best = np.argsort(-prod)[:3]
        rows.append(dict(player_id=pid, player=r.player, similarity=float(prod.sum()),
                         top_features="; ".join(f"{cols[j]} ({prod[j]:+.3f})" for j in best)))
    out = pd.DataFrame(rows).sort_values(["similarity", "player_id"], ascending=[False, True])
    return out.head(top).reset_index(drop=True)


def modal_role(U_roles, player_id, era="Luis Enrique"):
    """Role name with the most minutes for a player in an era. U_roles needs player_id, era, minutes, role_name."""
    s = U_roles[(U_roles.player_id == player_id) & (U_roles.era == era)]
    return s.groupby("role_name").minutes.sum().sort_values(ascending=False).index[0]


# ------------------------------------------------------------------ bootstrap
def bootstrap_o3(ms, units, U, core_ids, messi, busquets, ref_ids, n_boot=200, seed=671, top=3):
    """Match bootstrap (as in O2 stability): resample every player-season's matches, recompute the
    25 features, refit z-scores on the 101 rows, recompute profiles, drifts and successors.

    The qualifying set and the drift population are those of the base data (U); profile weights are the
    resampled minutes. Returns dict(drifts: DataFrame (n_boot x population), sanity: DataFrame,
    top3: {ref_id: list of tuples of candidate ids})."""
    ms = ms.merge(units.reset_index()[roles.PS_KEY], on=roles.PS_KEY).reset_index(drop=True)
    rng = np.random.default_rng(seed)
    base = U[["season", "player_id", "player", "era"]].reset_index(drop=True)
    pop = list(drift_table(era_profiles(U)).index)
    drifts, sanity, top3 = [], [], {r: [] for r in ref_ids}
    for _ in range(n_boot):
        w = roles.resample_matches(ms, units, rng)
        F = roles.features_from_weights(ms, w).reset_index()
        Ub = base.merge(F, on=["season", "player_id"], how="left")
        assert len(Ub) == len(base) and Ub[roles.FEATURES].notna().all().all()
        prof = era_profiles(Ub, min_minutes=0.0)       # qualification fixed by the base rows
        d = drift_table(prof)
        drifts.append(d.drift.reindex(pop))
        sanity.append(sanity_check(d.drift, core_ids, messi, busquets))
        for r in ref_ids:
            top3[r].append(tuple(successors(prof, r, top=top).player_id))
    return dict(drifts=pd.DataFrame(drifts).reset_index(drop=True), sanity=pd.DataFrame(sanity), top3=top3)
