"""Verify preservation of the last usable snapshot without network access."""
from types import SimpleNamespace

import pandas as pd
import pytest

from data_pipeline import refresh


@pytest.mark.parametrize("replacement", [
    {"date": [1, 2]},
    {"date": [1, 2], "other": [5, 8]},
    {"date": [1, 2], "value": [None, None], "other": [5, 8]},
    {"date": [1, 2], "value": [None, None]},
])
def test_bad_snapshot_preserves_prior_bytes(tmp_path, monkeypatch, replacement):
    monkeypatch.setattr(refresh, "RAW_FEEDS", tmp_path)
    adapter = SimpleNamespace(fetch=lambda _: pd.DataFrame(replacement))
    monkeypatch.setitem(refresh.ADAPTERS, "fixture", adapter)
    path = tmp_path / "S001__fixture.parquet"
    pd.DataFrame({"date": [1, 2], "value": [3, 4]}).to_parquet(path, index=False)
    before = path.read_bytes()
    log = {}
    ok, _ = refresh.refresh_series("S001", "fixture", log)
    assert not ok
    assert path.read_bytes() == before
    assert log == {}


def test_fetch_error_does_not_print_request_url(tmp_path, monkeypatch):
    def broken(_):
        raise RuntimeError("https://example.invalid?api_key=fixture_value")

    monkeypatch.setattr(refresh, "RAW_FEEDS", tmp_path)
    monkeypatch.setitem(refresh.ADAPTERS, "fixture", SimpleNamespace(fetch=broken))
    ok, message = refresh.refresh_series("S001", "fixture", {})
    assert not ok and "RuntimeError" in message
    assert "fixture_value" not in message


def test_valid_growth_updates_snapshot_and_log(tmp_path, monkeypatch):
    monkeypatch.setattr(refresh, "RAW_FEEDS", tmp_path)
    new = pd.DataFrame({"date": [1, 2], "value": [3, 4], "other": [None, None]})
    monkeypatch.setitem(refresh.ADAPTERS, "fixture", SimpleNamespace(fetch=lambda _: new))
    path = tmp_path / "S001__fixture.parquet"
    new.iloc[:1, :2].to_parquet(path, index=False)
    log = {}
    assert refresh.refresh_series("S001", "fixture", log)[0]
    assert log["fixture"]["S001"]["rows"] == 2
    pd.testing.assert_frame_equal(pd.read_parquet(path), new)
