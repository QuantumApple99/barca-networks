import numpy as np
import pandas as pd
import pytest

from barca import io, metrics, robustness as rb, roles, stats


def L(n):
    return pd.read_parquet(io.PROCESSED / f"{n}.parquet")


def test_alt_tiers_boundaries():
    got = {p: rb.tier_alt(p) for p in (1, 6, 7, 14, 15, 20)}
    assert got == {1: 1, 6: 1, 7: 2, 14: 2, 15: 3, 20: 3}
    D = rb.restratify_alt(L("o1_diffs"))
    assert set(D.stratum) == {f"{h}_{t}" for h in ("home", "away") for t in ("top6", "7-14", "15-20")}
    assert len(D) == 246 and (D.stratum.str.endswith("top6") == (D.opp_position <= 6)).all()


def test_set_piece_filter_removes_exactly_those_types():
    P = L("passes")
    F = rb.drop_set_pieces(P)
    assert set(P.pass_type) - set(F.pass_type) == set(rb.SET_PIECES)
    assert len(F) == (~P.pass_type.isin(rb.SET_PIECES)).sum()
    assert {"Open Play", "Recovery", "Interception"} <= set(F.pass_type)


def test_drop_short_windows_drops_the_right_matches():
    D, W = L("o1_diffs"), L("windows")
    Dk, n = rb.drop_short_windows(D, W)
    assert n == 27 and len(Dk) == 246 - 27
    short = set(W[W.window_minutes_own < 30].match_id)
    assert len(short) == 27 and not (set(Dk.match_id) & short)
    assert W[W.match_id.isin(Dk.match_id)].window_minutes_own.min() >= 30


def test_messi_restriction_only_touches_2015_16():
    D, A = L("o1_diffs"), L("appearances")
    Dk, n = rb.restrict_messi_season(D, A)
    gone = D[~D.match_id.isin(Dk.match_id)]
    assert n == len(gone) == 5 and set(gone.season) == {"2015/2016"}
    keep = rb.messi_match_ids(A)
    assert Dk[Dk.season == "2015/2016"].match_id.isin(keep).all()
    assert (Dk.season != "2015/2016").sum() == (D.season != "2015/2016").sum()


def test_recompute_reproduces_stored_metrics():
    tm = rb.team_match_metrics(L("passes"), L("starting_xi"), L("touches"), L("windows"))
    ref = L("metrics_window")
    j = tm.merge(ref, on=["match_id", "team_id"], suffixes=("", "_r"))
    assert len(j) == len(ref) == 492
    for m in ("M1", "M2", "M3", "M4", "M5"):
        assert np.allclose(j[m], j[m + "_r"], equal_nan=True, atol=1e-12), m


def test_main_variant_reproduces_o1_results():
    R, dec = rb.run_o1(L("o1_diffs"), "main", n_perm=500, n_boot=500)
    ref = pd.read_csv(io.ROOT / "report" / "tables" / "o1_results.csv").set_index("metric")
    assert np.allclose(R.set_index("metric")["T"], ref["T"])
    assert not dec["H1"] and not dec["H2"]


def test_unit_table_at_900_equals_roles_unit_table():
    ms = roles.match_stats()
    a, b = rb.unit_table_at(ms, 900.0), roles.unit_table(ms)
    pd.testing.assert_frame_equal(a, b)
    assert len(rb.unit_table_at(ms, 600.0)) > len(a) > len(rb.unit_table_at(ms, 1200.0))


def test_symbol():
    mk = lambda p, s: pd.Series(dict(p_BH=p, sign_ok=s))  # noqa: E731
    assert rb.symbol(mk(0.01, True)) == "+" and rb.symbol(mk(0.01, False)) == "−" and rb.symbol(mk(0.2, True)) == "0"
