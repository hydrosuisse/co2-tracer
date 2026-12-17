"""Build the emission-factor table from a single source: the Electricity Maps open-source repository.

    python tools/build_factors.py                      # clones github.com/electricitymaps/electricitymaps-contrib
    python tools/build_factors.py --config /path/to/electricitymaps-contrib/config

Why one source: every factor comes from the same provider and the same documented method
(Electricity Maps, "Emission factors methodology", 2024), so direct and life-cycle values are
calculated consistently. Country-specific values are used where Electricity Maps publishes them
(e.g. yearly coal/gas/oil factors derived from verified EU ETS emissions and ENTSO-E generation);
otherwise its default factors apply. Where several values exist for the same country and
technology (one per year, or one per sub-zone such as the Italian or Nordic bidding zones),
the table holds their arithmetic MEAN.

Writes tracer/data/emission_factors.csv (means) and tracer/data/emission_factors_by_year.csv.
The repository is licensed AGPL-3.0; keep the attribution in the CSV.
"""
from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

import pandas as pd
import yaml

REPO = "https://github.com/electricitymaps/electricitymaps-contrib.git"
OUT = Path(__file__).resolve().parents[1] / "tracer" / "data"

# Our country nodes -> Electricity Maps zones. The first zone is the country file; if a technology
# is missing there, the mean over the listed sub-zones is used (mainland sub-zones only).
ZONES = {
    "AL": ["AL"], "AT": ["AT"], "BA": ["BA"], "BE": ["BE"], "BG": ["BG"], "CH": ["CH"], "CZ": ["CZ"],
    "DE": ["DE"], "DK": ["DK", "DK-DK1", "DK-DK2"], "EE": ["EE"], "ES": ["ES"], "FI": ["FI"], "FR": ["FR"],
    "GB": ["GB"], "GR": ["GR"], "HR": ["HR"], "HU": ["HU"], "IE": ["IE", "GB-NIR"],
    "IT": ["IT", "IT-NO", "IT-CNO", "IT-CSO", "IT-SO", "IT-CA", "IT-SI", "IT-SA"],
    "LT": ["LT"], "LU": ["LU"], "LV": ["LV"], "ME": ["ME"], "MK": ["MK"], "NL": ["NL"],
    "NO": ["NO", "NO-NO1", "NO-NO2", "NO-NO3", "NO-NO4", "NO-NO5"], "PL": ["PL"], "PT": ["PT"], "RO": ["RO"],
    "RS": ["RS"], "SE": ["SE", "SE-SE1", "SE-SE2", "SE-SE3", "SE-SE4"], "SI": ["SI"], "SK": ["SK"],
    "XK": ["XK"], "UA": ["UA"], "MD": ["MD"], "TR": ["TR"], "BY": ["BY"], "RU": ["RU"], "MT": ["MT"], "MA": ["MA"],
}
EU = "AT BE BG HR CZ DK EE FI FR DE GR HU IE IT LV LT LU NL PL PT RO SK SI ES SE".split()
# Non-EU countries that take Electricity Maps' EU life-cycle values where they have none of their own
# (otherwise they would fall back to the older IPCC 2014 defaults while identical EU plants get UNECE 2022).
EU_VALUES_FOR = {"CH": ["nuclear", "hydro", "wind"]}
MODES = ["nuclear", "coal", "gas", "oil", "biomass", "geothermal", "hydro", "hydro discharge",
         "battery discharge", "wind", "solar", "unknown"]
SETS = ["direct", "lifecycle"]


def _entries(v) -> list[dict]:
    items = v if isinstance(v, list) else [v]
    return [x for x in items if isinstance(x, dict) and x.get("value") is not None]


def _rows_for(ef: dict, zone: str) -> list[dict]:
    rows = []
    for s in SETS:
        for mode, v in (ef or {}).get(s, {}).items():
            if mode not in MODES:
                continue
            for x in _entries(v):
                dt = str(x.get("datetime", ""))[:4]
                rows.append({"zone": zone, "set": s, "mode": mode, "year": int(dt) if dt.isdigit() else None,
                             "value": float(x["value"]), "source": str(x.get("source", ""))})
    return rows


def build(config_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    defaults = yaml.safe_load((config_dir / "defaults.yaml").read_text())["emissionFactors"]
    by_year = [dict(r, country="DEFAULT") for r in _rows_for(defaults, "defaults")]
    for country, zones in ZONES.items():
        found = {}
        for z in zones:
            p = config_dir / "zones" / f"{z}.yaml"
            if not p.exists():
                continue
            ef = (yaml.safe_load(p.read_text()) or {}).get("emissionFactors")
            for r in _rows_for(ef, z):
                found.setdefault((r["set"], r["mode"]), []).append(r)
        for (s, mode), rs in found.items():
            own = [r for r in rs if r["zone"] == zones[0]]
            by_year += [dict(r, country=country) for r in (own or rs)]   # country file first, else sub-zones
    by_year = pd.DataFrame(by_year)
    added = []
    for country, modes in EU_VALUES_FOR.items():
        for mode in modes:
            have = by_year[(by_year.country == country) & (by_year["mode"] == mode) & (by_year.set == "lifecycle")]
            eu = by_year[by_year.country.isin(EU) & (by_year["mode"] == mode) & (by_year.set == "lifecycle")]
            if have.empty and not eu.empty:
                added.append({"zone": "EU", "set": "lifecycle", "mode": mode, "year": eu["year"].min(),
                              "value": eu["value"].mean(), "country": country,
                              "source": "Electricity Maps EU value applied to " + country + ": "
                                        + "; ".join(sorted(set(eu["source"])))})
    by_year = pd.concat([by_year, pd.DataFrame(added)], ignore_index=True)
    means = (by_year.groupby(["country", "mode", "set"])
             .agg(value=("value", "mean"), n=("value", "size"),
                  years=("year", lambda y: f"{int(y.min())}–{int(y.max())}" if y.notna().any() else ""),
                  zones=("zone", lambda z: " ".join(sorted(set(z)))),
                  source=("source", lambda x: "; ".join(sorted(set(x)))[:300]))
             .reset_index())
    means["value"] = means["value"].round(1)
    return means, by_year


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=Path, help="path to electricitymaps-contrib/config (cloned if omitted)")
    a = ap.parse_args()
    if a.config is None:
        tmp = Path(tempfile.mkdtemp())
        subprocess.run(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse", REPO, str(tmp / "em")], check=True)
        subprocess.run(["git", "-C", str(tmp / "em"), "sparse-checkout", "set", "--skip-checks",
                        "config/zones", "config/defaults.yaml"], check=True)
        a.config = tmp / "em" / "config"
    commit = subprocess.run(["git", "-C", str(a.config.parent), "log", "-1", "--format=%h %cs"],
                            capture_output=True, text=True).stdout.strip()
    means, by_year = build(a.config)
    OUT.mkdir(parents=True, exist_ok=True)
    header = (f"# Emission factors from Electricity Maps (github.com/electricitymaps/electricitymaps-contrib, "
              f"commit {commit}, AGPL-3.0). value = mean over years and sub-zones, g per kWh.\n")
    with open(OUT / "emission_factors.csv", "w") as f:
        f.write(header)
        means.to_csv(f, index=False)
    with open(OUT / "emission_factors_by_year.csv", "w") as f:
        f.write(header)
        by_year.to_csv(f, index=False)
    print(f"{len(means)} country/technology/set values from {by_year['country'].nunique()} countries (commit {commit})")


if __name__ == "__main__":
    main()
