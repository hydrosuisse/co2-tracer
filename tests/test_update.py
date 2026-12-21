import json

import pandas as pd

from tracer import update as U
from tracer.demo import write_demo
from tracer.pipeline import compute_year


def _setup(tmp_path, monkeypatch):
    d = tmp_path / "d"
    write_demo(d, years=(2024,))
    compute_year(d, 2024)
    monkeypatch.setattr(U, "years_to_refresh", lambda now: [2024])
    return d


def test_no_new_data_no_recompute(tmp_path, monkeypatch):
    d = _setup(tmp_path, monkeypatch)
    monkeypatch.setattr("tracer.fetch.fetch", lambda *a, **k: {"failed": [], "ok": 0, "empty": 0})
    before = (d / "results" / "ch_2024.parquet").stat().st_mtime_ns
    st = U.update(d, "token")
    assert st["changed_years"] == [] and "last_change" not in st
    assert (d / "results" / "ch_2024.parquet").stat().st_mtime_ns == before
    assert not U.due(d)                                  # checked just now: next check tomorrow
    assert U.due(d, pd.Timestamp.now(tz="UTC") + pd.Timedelta(hours=25))


def test_new_data_is_traced_and_web_merged(tmp_path, monkeypatch):
    d = _setup(tmp_path, monkeypatch)

    def fake_fetch(token, years, data_dir, **k):          # ENTSO-E corrected some values
        p = d / "raw" / "gen" / "CH_2024.parquet"
        df = pd.read_parquet(p)
        df.iloc[-100:] *= 1.05
        df.to_parquet(p)
        return {"failed": [], "ok": 1, "empty": 0}
    monkeypatch.setattr("tracer.fetch.fetch", fake_fetch)
    st = U.update(d, "token", web_out=tmp_path / "site")
    assert st["changed_years"] == [2024] and st["data_until"]
    meta = json.loads((tmp_path / "site" / "data" / "meta.json").read_text())
    assert meta["last_check"] == st["last_check"] and meta["data_until"]
    assert json.loads(U.state_path(d).read_text())["last_change"]


def test_scenario_merge_keeps_older_months():
    from tracer.web_export import _merge_scenario
    prev = {"monthly": {"year": [2024, 2024, 2025], "month": [2, 11, 1], "H": [1, 2, 3]}, "zones": {}}
    new = {"monthly": {"year": [2024, 2024, 2025, 2025], "month": [2, 11, 1, 2], "H": [9, 20, 30, 40]}, "zones": {}}
    m = pd.DataFrame(_merge_scenario(prev, new, (2024, 10))["monthly"]).sort_values(["year", "month"])
    assert m["H"].tolist() == [1, 20, 30, 40]            # Feb 2024 from before, the current winter recomputed


def test_active_winter():
    ts = lambda s: pd.Timestamp(s, tz="Europe/Zurich").tz_convert("UTC")
    assert U.active_winter(ts("2026-12-21")) == 2026
    assert U.active_winter(ts("2027-02-10")) == 2026
    assert U.active_winter(ts("2027-04-05")) == 2026          # March values can still be corrected
    assert U.active_winter(ts("2027-07-01")) is None          # summer: no scenario recomputation
    assert U.active_winter(ts("2026-10-01")) == 2026


def test_daily_scenarios_only_for_running_winter(tmp_path, monkeypatch):
    """Daily update: scenario variants only for the years of the running winter, none in summer."""
    from tracer import scenario as S
    d = tmp_path / "d"
    write_demo(d, years=(2024, 2025))
    compute_year(d, 2024)
    compute_year(d, 2025)
    monkeypatch.setattr(S, "web_grid", lambda data_dir=None: [S.Settings(twh_per_winter=1.0, dispersion="flat")])
    calls = []
    monkeypatch.setattr(U, "_scenario_job", lambda a: calls.append(a[1]) or "k")
    summer = pd.Timestamp("2025-07-01", tz="UTC")
    assert U._scenarios(d, summer, True) is None and calls == []
    assert U._scenarios(d, pd.Timestamp("2025-12-21", tz="UTC"), True) == (2025, 10)
    assert calls == [[2025]]
