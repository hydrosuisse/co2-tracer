import json
import re
from pathlib import Path

from tracer.demo import write_demo
from tracer.pipeline import compute_year
from tracer.web_export import export

ROOT = Path(__file__).resolve().parent.parent


def test_export_writes_page_data_without_token(tmp_path, monkeypatch):
    monkeypatch.setenv("ENTSOE_TOKEN", "SECRET-TOKEN-123")
    d = tmp_path / "d"
    write_demo(d, years=(2024,))
    compute_year(d, 2024)
    out = export(d, tmp_path / "site")
    for f in ("index.html", "app.js", "data/meta.json", "data/i18n.json", "data/monthly.json", "data/heat.json",
              "data/origin.json", "data/factors.json", "data/quality.json", "static/topojson/europe_50m.json",
              "vendor/plotly.min.js"):
        assert (out / f).exists(), f
    meta = json.loads((out / "data/meta.json").read_text())
    assert meta["years"] == [2024] and len(meta["qh_months"]) >= 12
    # the page must never contain the token
    for p in out.rglob("*"):
        if p.is_file() and p.suffix in (".json", ".html", ".js"):
            assert "SECRET-TOKEN-123" not in p.read_text(errors="ignore")


def test_page_uses_only_existing_text_keys():
    from tracer.i18n import S
    js = (ROOT / "web" / "app.js").read_text()
    keys = {k for k in re.findall(r'\bt\("([a-z_0-9]+)"', js) if not k.endswith("_")}
    assert not sorted(k for k in keys if k not in S)


def test_scenario_export_when_only_later_year_recomputed(tmp_path):
    """The daily update recomputes only recent years. Local year 2025 starts at 2024-12-31 23:00 UTC, which lies in
    the 2024 result file; the export must not require that file for the scenario (regression: KeyError)."""
    from tracer import scenario as S
    d = tmp_path / "d"
    write_demo(d, years=(2024, 2025))
    compute_year(d, 2024)
    compute_year(d, 2025)
    s = S.web_grid()[0]
    S.run(d, [2025], s)
    assert not (S.scenario_dir(d, s) / "results" / "ch_2024.parquet").exists()
    out = export(d, tmp_path / "site")
    body = json.loads((out / "data" / "scenarios" / f"{s.key()}.json").read_text())
    assert body["monthly"]


def test_full_run_over_older_years_keeps_recent_scenario_months():
    from tracer.web_export import _merge_scenario
    rows = lambda ym, v: {"monthly": {"year": [y for y, m in ym], "month": [m for y, m in ym], "x": [v] * len(ym)},
                          "zones": {}}
    prev = rows([(2024, 12), (2025, 1), (2025, 10), (2025, 11)], "prev")      # published, incl. winter 2025/26
    new = rows([(2024, 12), (2025, 1), (2025, 10)], "new")                   # full run 2016-2025 (2025/26 cut off)
    out = _merge_scenario(prev, new, (2025, 10), new_first=True)["monthly"]
    got = {(y, m): x for y, m, x in zip(out["year"], out["month"], out["x"])}
    assert got == {(2024, 12): "new", (2025, 1): "new", (2025, 10): "prev", (2025, 11): "prev"}


def test_summary_after_run_equals_export_from_full_results(tmp_path, monkeypatch):
    """Variants are summarised right after they ran and their full results deleted (disk space on GitHub);
    the page must get exactly the same scenario file as when built from the full results."""
    import shutil
    from tracer import scenario as S
    from tracer.web_export import summarise_scenario
    d = tmp_path / "d"
    write_demo(d, years=(2024, 2025))
    compute_year(d, 2024)
    compute_year(d, 2025)
    s = S.Settings(twh_per_winter=2.0, dispersion="flat", reserve="fixed", reserve_twh=0.5)
    monkeypatch.setattr(S, "web_grid", lambda data_dir=None: [s])
    S.run(d, [2024, 2025], s)
    full = export(d, tmp_path / "site_full")
    a = json.loads((full / "data" / "scenarios" / f"{s.key()}.json").read_text())
    summarise_scenario(d, s)
    assert not S.scenario_dir(d, s).exists()                       # full results deleted
    small = export(d, tmp_path / "site_small")
    b = json.loads((small / "data" / "scenarios" / f"{s.key()}.json").read_text())
    assert a == b
    shutil.rmtree(d / "scenario_json")
