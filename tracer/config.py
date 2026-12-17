"""Static configuration: zones, borders, technology categories, emission factors, merit order.

Everything here can be edited. Emission factors can also be edited live in the dashboard
(tab "Method & factors"); edits there do not require re-running the flow tracing, because
the tracing stores the *composition* of Swiss consumption (MW by origin x technology),
not a pre-multiplied CO2 number.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Zones
# ---------------------------------------------------------------------------
# Country-level zones used as nodes of the tracing network. Each entry lists the
# entsoe-py area codes to try for *generation*, in order. A tuple inside the list
# means "sum these bidding zones" (used when the country-level query is empty).
GEN_ZONES: dict[str, list] = {
    "AL": ["AL"],
    "AT": ["AT"],
    "BA": ["BA"],
    "BE": ["BE"],
    "BG": ["BG"],
    "CH": ["CH"],
    "CZ": ["CZ"],
    "DE": ["DE", "DE_LU"],
    "DK": ["DK", ("DK_1", "DK_2")],
    "EE": ["EE"],
    "ES": ["ES"],
    "FI": ["FI"],
    "FR": ["FR"],
    "GB": ["GB", "UK"],
    "GR": ["GR"],
    "HR": ["HR"],
    "HU": ["HU"],
    "IE": ["IE_SEM", "IE"],
    "IT": ["IT", ("IT_NORD", "IT_CNOR", "IT_CSUD", "IT_SUD", "IT_CALA", "IT_SICI", "IT_SARD")],
    "LT": ["LT"],
    "LU": ["LU"],
    "LV": ["LV"],
    "ME": ["ME"],
    "MK": ["MK"],
    "NL": ["NL"],
    "NO": ["NO", ("NO_1", "NO_2", "NO_3", "NO_4", "NO_5")],
    "PL": ["PL"],
    "PT": ["PT"],
    "RO": ["RO"],
    "RS": ["RS"],
    "SE": ["SE", ("SE_1", "SE_2", "SE_3", "SE_4")],
    "SI": ["SI"],
    "SK": ["SK"],
    "XK": ["XK"],
}

# Zones outside the traced network (no usable generation data on ENTSO-E, or not
# ENTSO-E members). Electricity flowing *from* them enters the network with the
# "unknown" technology and the boundary emission factor below.
BOUNDARY_ZONES = ["UA", "MD", "TR", "BY", "RU", "MT", "MA"]

# Code to use for each zone when querying cross-border flows (first that works).
FLOW_CODES: dict[str, list[str]] = {z: [c for c in codes if isinstance(c, str)] for z, codes in GEN_ZONES.items()}
FLOW_CODES.update({
    "IT": ["IT", "IT_NORD"],
    "IE": ["IE_SEM", "IE"],
    "GB": ["GB", "UK"],
    "DE": ["DE", "DE_LU"],
})
for _b in BOUNDARY_ZONES:
    FLOW_CODES.setdefault(_b, [_b])
FLOW_CODES["UA"] = ["UA", "UA_IPS", "UA_BEI"]

# Physical interconnections (undirected). Flows are fetched in both directions.
BORDERS: list[tuple[str, str]] = sorted({tuple(sorted(p)) for p in [
    ("AT", "CH"), ("AT", "CZ"), ("AT", "DE"), ("AT", "HU"), ("AT", "IT"), ("AT", "SI"),
    ("BE", "FR"), ("BE", "LU"), ("BE", "NL"), ("BE", "DE"), ("BE", "GB"),
    ("BG", "GR"), ("BG", "MK"), ("BG", "RO"), ("BG", "RS"), ("BG", "TR"),
    ("CH", "DE"), ("CH", "FR"), ("CH", "IT"),
    ("CZ", "DE"), ("CZ", "PL"), ("CZ", "SK"),
    ("DE", "DK"), ("DE", "FR"), ("DE", "LU"), ("DE", "NL"), ("DE", "NO"), ("DE", "PL"), ("DE", "SE"),
    ("DK", "NO"), ("DK", "SE"), ("DK", "NL"), ("DK", "GB"),
    ("EE", "FI"), ("EE", "LV"), ("EE", "RU"),
    ("ES", "FR"), ("ES", "PT"), ("ES", "MA"),
    ("FI", "NO"), ("FI", "SE"), ("FI", "RU"),
    ("FR", "GB"), ("FR", "IT"),
    ("GB", "NL"), ("GB", "NO"), ("GB", "IE"),
    ("GR", "AL"), ("GR", "IT"), ("GR", "MK"), ("GR", "TR"),
    ("HR", "BA"), ("HR", "HU"), ("HR", "RS"), ("HR", "SI"),
    ("HU", "RO"), ("HU", "RS"), ("HU", "SK"), ("HU", "SI"), ("HU", "UA"),
    ("IT", "SI"), ("IT", "ME"), ("IT", "MT"),
    ("LT", "LV"), ("LT", "PL"), ("LT", "SE"), ("LT", "BY"), ("LT", "RU"),
    ("LV", "RU"),
    ("ME", "AL"), ("ME", "BA"), ("ME", "RS"), ("ME", "XK"),
    ("MK", "RS"), ("MK", "AL"), ("MK", "XK"),
    ("NL", "NO"),
    ("NO", "SE"),
    ("PL", "SE"), ("PL", "SK"), ("PL", "UA"),
    ("RO", "RS"), ("RO", "UA"), ("RO", "MD"),
    ("RS", "BA"), ("RS", "AL"), ("RS", "XK"),
    ("SK", "UA"),
    ("AL", "XK"),
    ("MD", "UA"),
]})

SWISS_NEIGHBOURS = ["DE", "FR", "AT", "IT"]
# Origin groups kept at full 15-minute detail for Swiss consumption.
ORIGIN_GROUPS = ["CH", "DE", "FR", "AT", "IT"]  # everything else -> "OTHER"

# ---------------------------------------------------------------------------
# Technology categories
# ---------------------------------------------------------------------------
PSR_TO_CAT = {
    "Nuclear": "nuclear",
    "Fossil Brown coal/Lignite": "lignite",
    "Fossil Hard coal": "hard_coal",
    "Fossil Coal-derived gas": "coal_gas",
    "Fossil Gas": "gas",
    "Fossil Oil": "oil",
    "Fossil Oil shale": "oil_shale",
    "Fossil Peat": "peat",
    "Biomass": "biomass",
    "Waste": "waste",
    "Geothermal": "geothermal",
    "Hydro Run-of-river and poundage": "hydro_ror",
    "Hydro Water Reservoir": "hydro_reservoir",
    "Hydro Pumped Storage": "hydro_pumped",
    "Wind Onshore": "wind_onshore",
    "Wind Offshore": "wind_offshore",
    "Solar": "solar",
    "Marine": "marine",
    "Other renewable": "other_renewable",
    "Energy storage": "storage",
    "Other": "other",
}
CATEGORIES = [
    "nuclear", "lignite", "hard_coal", "coal_gas", "gas", "oil", "oil_shale", "peat",
    "biomass", "waste", "geothermal", "hydro_ror", "hydro_reservoir", "hydro_pumped",
    "wind_onshore", "wind_offshore", "solar", "marine", "other_renewable", "storage",
    "other", "unknown",
]
CAT_LABEL = {
    "nuclear": "Nuclear", "lignite": "Lignite", "hard_coal": "Hard coal", "coal_gas": "Coal-derived gas",
    "gas": "Natural gas", "oil": "Oil", "oil_shale": "Oil shale", "peat": "Peat", "biomass": "Biomass",
    "waste": "Waste", "geothermal": "Geothermal", "hydro_ror": "Hydro run-of-river",
    "hydro_reservoir": "Hydro reservoir", "hydro_pumped": "Pumped storage", "wind_onshore": "Wind onshore",
    "wind_offshore": "Wind offshore", "solar": "Solar", "marine": "Marine", "other_renewable": "Other renewable",
    "storage": "Battery/other storage", "other": "Other (mostly fossil)", "unknown": "Unknown (outside ENTSO-E data)",
}
FOSSIL = {"lignite", "hard_coal", "coal_gas", "gas", "oil", "oil_shale", "peat", "other"}

# ---------------------------------------------------------------------------
# Emission factors: one source, Electricity Maps (tracer/data/emission_factors.csv)
# ---------------------------------------------------------------------------
# Built by tools/build_factors.py from github.com/electricitymaps/electricitymaps-contrib (AGPL-3.0).
# Each value is the mean over all years (and sub-zones) Electricity Maps publishes for that country and
# technology. Country-specific values are used where they exist, otherwise the Electricity Maps default.
# Electricity Maps works with 12 technologies; our 22 ENTSO-E categories map onto them exactly as in its
# own ENTSO-E parser (e.g. lignite, hard coal, oil shale and peat -> coal; waste -> biomass).
CAT_TO_MODE = {
    "nuclear": "nuclear", "lignite": "coal", "hard_coal": "coal", "oil_shale": "coal", "peat": "coal",
    "coal_gas": "gas", "gas": "gas", "oil": "oil", "biomass": "biomass", "waste": "biomass",
    "geothermal": "geothermal", "hydro_ror": "hydro", "hydro_reservoir": "hydro",
    "hydro_pumped": "hydro discharge", "storage": "battery discharge",
    "wind_onshore": "wind", "wind_offshore": "wind", "solar": "solar",
    "marine": "unknown", "other_renewable": "unknown", "other": "unknown", "unknown": "unknown",
}
MODES = ["nuclear", "coal", "gas", "oil", "biomass", "geothermal", "hydro", "hydro discharge",
         "battery discharge", "wind", "solar", "unknown"]
# Storage output carries the carbon intensity of the electricity that was stored (Electricity Maps
# method). Where Electricity Maps has no country value, the dashboard computes it the same way from
# this model's own results: the country's annual mean consumption intensity.
STORAGE_MODES = {"hydro discharge", "battery discharge"}
FACTOR_FILE = Path(__file__).parent / "data" / "emission_factors.csv"
_TABLE: dict | None = None


def factor_table(path: Path | None = None) -> pd.DataFrame:
    """Long table: country (or DEFAULT), mode, set, value (mean), n, years, zones, source."""
    return pd.read_csv(path or FACTOR_FILE, comment="#")


def factor_lookup(table: pd.DataFrame) -> dict:
    return {(r.country, r.mode, r.set): float(r.value) for r in table.itertuples() if pd.notna(r.value)}


def factor(set_: str, country: str, cat: str, lookup: dict | None = None) -> float:
    """g/kWh for a technology category in a country: country value if published, else the default."""
    global _TABLE
    if lookup is None:
        if _TABLE is None:
            _TABLE = factor_lookup(factor_table())
        lookup = _TABLE
    mode = CAT_TO_MODE[cat]
    v = lookup.get((country, mode, set_))
    return v if v is not None else lookup[("DEFAULT", mode, set_)]


def has_country_factor(set_: str, country: str, mode: str, lookup: dict) -> bool:
    return (country, mode, set_) in lookup


# ---------------------------------------------------------------------------
# Merit order (marginal view)
# ---------------------------------------------------------------------------
# Fossil technologies, cheapest first. The marginal technology of a zone in a 15-minute
# interval is the most expensive fossil technology in this list that is running clearly
# (above MARGINAL_MIN_MW and above MARGINAL_MIN_SHARE of its own 28-day maximum).
# Gas and hard coal swapped places several times in 2016-2025 depending on fuel and CO2
# prices; the default reflects the more common order after 2019 in continental Europe.
MERIT_ORDER = ["lignite", "hard_coal", "gas", "coal_gas", "other", "peat", "oil_shale", "oil"]
# If no fossil unit is clearly running: flexible hydro if running, otherwise nuclear
# (later entries take precedence). Biomass and waste are treated as must-run.
MERIT_FALLBACK = ["nuclear", "hydro_pumped", "hydro_reservoir"]
MARGINAL_MIN_MW = 50.0
MARGINAL_MIN_SHARE = 0.10

# ---------------------------------------------------------------------------
# Time handling
# ---------------------------------------------------------------------------
FREQ = "15min"
MAX_FILL_STEPS = 8          # interpolate gaps up to 2 h in 15-min steps; longer gaps stay missing
DEFAULT_YEARS = list(range(2016, 2026))
