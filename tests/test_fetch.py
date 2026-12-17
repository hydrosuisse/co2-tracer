import pytest
import pandas as pd

from tracer import fetch as F


class FakeClient:
    def __init__(self, *a, **k):
        pass

    def query_generation(self, code, start, end):
        from entsoe.exceptions import NoMatchingDataError
        idx = pd.date_range(start, end, freq="h", inclusive="left").tz_convert("Europe/Brussels")
        if code == "IT":
            raise NoMatchingDataError
        cols = pd.MultiIndex.from_tuples([("Nuclear", "Actual Aggregated"), ("Hydro Pumped Storage", "Actual Aggregated"),
                                          ("Hydro Pumped Storage", "Actual Consumption")])
        return pd.DataFrame(1.0, index=idx, columns=cols)

    def query_crossborder_flows(self, a, b, start, end):
        from entsoe.exceptions import NoMatchingDataError
        if "RU" in (a, b):
            raise NoMatchingDataError
        return pd.Series(5.0, index=pd.date_range(start, end, freq="h", inclusive="left").tz_convert("Europe/Brussels"))


def test_fetch_writes_cache_and_markers(tmp_path, monkeypatch):
    import entsoe
    monkeypatch.setattr(entsoe, "EntsoePandasClient", FakeClient)
    s = F.fetch("x", [2024], tmp_path, workers=2)
    assert s["failed"] == [], s["failed"][:3]
    ch = pd.read_parquet(tmp_path / "raw/gen/CH_2024.parquet")
    assert set(ch.columns) == {"Nuclear", "Hydro Pumped Storage"}          # pumping consumption dropped
    assert str(ch.index.tz) == "UTC"
    it = pd.read_parquet(tmp_path / "raw/gen/IT_2024.parquet")              # fell back to the sum of bidding zones
    assert (it["Nuclear"] == 7.0).all()
    assert (tmp_path / "raw/flow/FI_RU_2024.none").exists()
    assert F.plan_jobs([2024], tmp_path / "raw") == []                       # resumable: nothing left to do


class MixedColumnsClient(FakeClient):
    """Reproduces entsoe-py 1.0: some months have 'Actual Consumption' columns, some don't, and one month
    fails with the NotImplementedError seen for IE 2018."""

    def query_generation(self, code, start, end):
        idx = pd.date_range(start, end, freq="h", inclusive="left").tz_convert("Europe/Brussels")
        if start.month == 5:
            raise NotImplementedError("Can only union MultiIndex with MultiIndex or Index of tuples")
        if start.month % 2:
            cols = pd.MultiIndex.from_tuples([("Nuclear", "Actual Aggregated"), ("Hydro Pumped Storage", "Actual Aggregated"),
                                              ("Hydro Pumped Storage", "Actual Consumption")])
            return pd.DataFrame(1.0, index=idx, columns=cols)
        return pd.DataFrame({"Nuclear": 2.0}, index=idx)


def test_month_by_month_survives_mixed_columns_and_bad_months(tmp_path, monkeypatch):
    import entsoe
    monkeypatch.setattr(entsoe, "EntsoePandasClient", MixedColumnsClient)
    monkeypatch.setattr(F.time, "sleep", lambda s: None)
    s = F.fetch("x", [2024], tmp_path, workers=2)
    assert s["failed"] == [], s["failed"][:3]                       # one bad month no longer stops anything
    ch = pd.read_parquet(tmp_path / "raw/gen/CH_2024.parquet")
    assert set(ch.columns) == {"Nuclear", "Hydro Pumped Storage"}
    assert ch.index.month.nunique() == 11                            # May skipped, rest kept
    assert (tmp_path / "raw/gen/CH_2024.partial").exists()           # ... and retried next run
    assert any(j.label() == "gen CH 2024" for j in F.plan_jobs([2024], tmp_path / "raw"))


def test_token_error_stops_the_run(tmp_path, monkeypatch):
    import entsoe
    import requests

    class Rejecting(FakeClient):
        def query_generation(self, code, start, end):
            r = requests.Response()
            r.status_code = 401
            raise requests.HTTPError(response=r)
    monkeypatch.setattr(entsoe, "EntsoePandasClient", Rejecting)
    with pytest.raises(F.TokenError):
        F.fetch("bad", [2024], tmp_path, workers=1)


def test_core_region_and_recent_years_first(tmp_path):
    jobs = F.plan_jobs([2016, 2025], tmp_path / "raw")
    first = jobs[:20]
    assert all(F._priority((j.zone,) if j.kind != "flow" else (j.src, j.dst)) == 0 for j in first)
    assert first[0].year == 2025 and first[0].kind == "gen"


def test_whole_year_requests_are_used_when_possible(tmp_path, monkeypatch):
    import entsoe
    calls = {"year_gen": 0, "year_flow": 0, "month": 0}

    def year_gen(client, code, start, end):
        calls["year_gen"] += 1
        idx = pd.date_range(start, end, freq="h", inclusive="left")
        return pd.DataFrame({"Nuclear": 1.0}, index=idx)

    def year_flow(client, a, b, start, end):
        calls["year_flow"] += 1
        return pd.Series(3.0, index=pd.date_range(start, end, freq="h", inclusive="left"))

    class Counting(FakeClient):
        def query_generation(self, *a, **k):
            calls["month"] += 1
            return super().query_generation(*a, **k)

    monkeypatch.setattr(entsoe, "EntsoePandasClient", Counting)
    monkeypatch.setattr(F, "_year_generation", year_gen)
    monkeypatch.setattr(F, "_year_flows", year_flow)
    s = F.fetch("x", [2024], tmp_path, workers=2)
    assert s["failed"] == []
    assert calls["month"] == 0 and calls["year_gen"] >= 34 and calls["year_flow"] > 0
    assert (pd.read_parquet(tmp_path / "raw/flow/CH_DE_2024.parquet")["mw"] == 3.0).all()
