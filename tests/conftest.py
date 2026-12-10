import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from barca import parse  # noqa: E402


RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


@pytest.fixture(scope="session")
def tables():
    if not (RAW / "events").exists() and not any(RAW.glob("**/*.json")):
        pytest.skip("raw StatsBomb files not downloaded; run ./scripts/download.sh to enable these tests")
    res = [parse.parse_match(m) for m in (69276, 69299, 267183)]
    return parse.assemble(res)
