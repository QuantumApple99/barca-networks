import numpy as np
import pandas as pd
import pytest

from barca import io, roles, succession as su


def toy_units(cols):
    """4 player-seasons, 2 players; feature columns are the first len(cols) of a hand-made matrix."""
    X = np.array([[1.0, 0.0, 3.0], [3.0, 0.0, 1.0], [0.0, 2.0, 0.0], [0.0, 1.0, 2.0], [2.0, 2.0, 2.0]])
    U = pd.DataFrame(X, columns=cols)
    U["player_id"] = [1, 1, 2, 2, 3]
    U["player"] = ["A", "A", "B", "B", "C"]
    U["era"] = ["Guardiola", "Guardiola", "Guardiola", "Luis Enrique", "Luis Enrique"]
    U["minutes"] = [1000.0, 3000.0, 2000.0, 1000.0, 1500.0]
    return U


COLS = ["f1", "f2", "f3"]


def test_cosine_distance_toys():
    assert su.cosine_distance([1, 2, 3], [2, 4, 6]) == pytest.approx(0)
    assert su.cosine_distance([1, 2], [-1, -2]) == pytest.approx(2)
    assert su.cosine_distance([1, 0], [0, 5]) == pytest.approx(1)


def test_minute_weighting_and_shapes():
    U = toy_units(COLS)
    P = su.era_profiles(U, cols=COLS)
    Z = su.zscore(U[COLS])
    # player 1, Guardiola: weights 1000 / 3000
    expect = (1000 * Z[0] + 3000 * Z[1]) / 4000
    assert np.allclose(P.loc[(1, "Guardiola"), COLS].to_numpy(float), expect)
    assert P.loc[(1, "Guardiola"), "minutes"] == 4000 and P.loc[(1, "Guardiola"), "n_seasons"] == 2
    assert len(P) == 4 and set(P.index.names) == {"player_id", "era"}
    assert {"player", "minutes", "n_seasons", *COLS} <= set(P.columns)
    # z-scores have mean 0, SD 1 (ddof 0) over the rows
    assert np.allclose(Z.mean(axis=0), 0) and np.allclose(Z.std(axis=0), 1)


def test_qualification_drops_short_seasons():
    U = toy_units(COLS)
    U.loc[0, "minutes"] = 500.0
    P = su.era_profiles(U, cols=COLS)
    Z = su.zscore(U[COLS])           # scaler still fitted on all rows
    assert np.allclose(P.loc[(1, "Guardiola"), COLS].to_numpy(float), Z[1])
    assert P.loc[(1, "Guardiola"), "n_seasons"] == 1


def test_drift_population_needs_both_eras():
    P = su.era_profiles(toy_units(COLS), cols=COLS)
    D = su.drift_table(P, cols=COLS)
    assert list(D.index) == [2]                      # only player 2 has both eras
    a, b = P.loc[(2, "Guardiola"), COLS], P.loc[(2, "Luis Enrique"), COLS]
    assert D.loc[2, "drift"] == pytest.approx(su.cosine_distance(a, b))


def test_successor_excludes_reference_and_ranks_by_cosine():
    cols = ["a", "b", "c"]
    idx = pd.MultiIndex.from_tuples([(1, "Guardiola"), (1, "Luis Enrique"), (2, "Luis Enrique"),
                                     (3, "Luis Enrique"), (4, "Luis Enrique")], names=["player_id", "era"])
    P = pd.DataFrame([[1, 0, 0], [1, 0, 0], [1, 0.1, 0], [0, 1, 0], [-1, 0, 0]], index=idx, columns=cols)
    P["player"] = list("PPQRS")
    S = su.successors(P, 1, top=3, cols=cols)
    assert 1 not in set(S.player_id)                 # his own LE profile is the most similar but excluded
    assert list(S.player_id) == [2, 3, 4]
    assert S.similarity.iloc[0] == pytest.approx(1 / np.hypot(1, 0.1))
    assert S.top_features.iloc[0].startswith("a (")


def test_sanity_check_logic():
    d = pd.Series({"Messi": 0.5, "Iniesta": 0.3, "Busquets": 0.1, "Piqué": 0.2, "Alves": 0.4, "X": 0.35, "Y": 0.45})
    core = ["Messi", "Iniesta", "Busquets", "Piqué", "Alves"]
    r = su.sanity_check(d, core, "Messi", "Busquets")
    assert r["passed"] and r["messi_first"] and r["busquets_below_median"]
    assert r["median"] == pytest.approx(0.35)
    d2 = d.copy(); d2["Alves"] = 0.6                  # Messi no longer first
    r2 = su.sanity_check(d2, core, "Messi", "Busquets")
    assert not r2["passed"] and not r2["messi_first"] and r2["busquets_below_median"]
    d3 = d.copy(); d3["Busquets"] = 0.4               # Busquets above median (0.4 > 0.35)
    r3 = su.sanity_check(d3, core, "Messi", "Busquets")
    assert not r3["passed"] and r3["messi_first"] and not r3["busquets_below_median"]


def test_short_names():
    assert su.short_name("Xavier Hernández Creus") == "Xavi"
    assert su.short_name("Some Unknown Player") == "Player"


def test_real_population_and_bootstrap_smoke():
    O = pd.read_parquet(io.PROCESSED / "o2_roles.parquet")
    P = su.era_profiles(O)
    D = su.drift_table(P)
    assert len(P) > 0 and D.drift.between(0, 2).all()
    names = {su.short_name(n) for n in D.player}
    assert set(su.CORE) <= names
    ms = roles.match_stats()
    units = roles.unit_table(ms)
    U = roles.build_player_season_features(ms=ms, units=units)
    ids = {su.short_name(n): i for i, n in zip(D.index, D.player)}
    out = su.bootstrap_o3(ms, units, U, [ids[c] for c in su.CORE], ids["Messi"], ids["Busquets"], [ids["Xavi"]], n_boot=2)
    assert out["drifts"].shape == (2, len(D)) and len(out["top3"][ids["Xavi"]]) == 2
