"""Smoke tests for the Streamlit dashboard: each view renders without exceptions."""
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")
VIEWS = ["Pass networks (O1)", "Role map (O2)", "Similar players (O3)", "About"]


@pytest.mark.parametrize("view", VIEWS)
def test_view_renders(view):
    at = AppTest.from_file(APP, default_timeout=90).run()
    assert not at.exception
    at.sidebar.radio(key="view").set_value(view).run()
    assert not at.exception, [e.value for e in at.exception]


def test_default_match_is_real_madrid_5_0():
    at = AppTest.from_file(APP, default_timeout=90).run()
    assert "Barça 5–0 Real Madrid (H)" in at.selectbox(key="o1_match_Guardiola_2010/2011").value


def test_similar_players_matches_pipeline_successors():
    import sys
    sys.path.insert(0, str(Path(APP).parent))
    import components as C
    P = C.load_profiles()
    xavi = 20131
    ours, _ = C.similar_profiles(P, xavi, "Guardiola", 3)
    ref = C.succession.successors(P, xavi, top=3)
    assert list(ours.player_id) == list(ref.player_id)
    assert ours.similarity.round(10).tolist() == ref.similarity.round(10).tolist()


def test_interactions_do_not_raise():
    at = AppTest.from_file(APP, default_timeout=90).run()
    at.selectbox(key="o1_era").set_value("Luis Enrique").run()
    assert not at.exception
    at.sidebar.radio(key="view").set_value(VIEWS[1]).run()
    at.text_input(key="o2_q").set_value("messi").run()
    assert not at.exception
    at.sidebar.radio(key="view").set_value(VIEWS[2]).run()
    at.slider(key="o3_k").set_value(8).run()
    assert not at.exception
