"""Optional: read Swissgrid "Energy Statistic Switzerland" workbooks (EnergieUebersichtCH_<year>.xlsx).

Download them by hand from
    https://www.swissgrid.ch/en/home/operation/grid-data/generation.html  (section Downloads)
and drop them into data/swissgrid/. When present, they are used for two things:
  1. the four Swiss borders (CH<->AT/DE/FR/IT) are replaced by Swissgrid's metered 15-minute values;
  2. Swiss generation per technology (hourly on ENTSO-E) is rescaled so that, in every 15-minute
     interval, it sums to Swissgrid's metered 15-minute production of the control block.

The parser looks for the 15-minute time-series sheet and finds columns by pattern, because
Swissgrid's headers are bilingual and have changed slightly over the years. Values are kWh per
15 minutes; they are converted to MW (x 4 / 1000).
"""
from __future__ import annotations

import logging
import re
from pathlib import Path

import numpy as np
import pandas as pd

from .files import save_parquet

log = logging.getLogger(__name__)

_BORDER_OUT = re.compile(r"CH\s*->\s*(AT|DE|FR|IT)\b")
_BORDER_IN = re.compile(r"\b(AT|DE|FR|IT)\s*->\s*CH\b")
_PROD = re.compile(r"(produzierte\s+energie|energy\s+production|production).*(regelblock|control\s+block)", re.I | re.S)


def _find_sheet(xls: pd.ExcelFile) -> str:
    for name in xls.sheet_names:
        if re.search(r"zeitreihe|time\s*series", name, re.I) and "15" in name:
            return name
    for name in xls.sheet_names:
        if re.search(r"zeitreihe|time\s*series", name, re.I):
            return name
    raise ValueError(f"No 15-minute time-series sheet in {xls.io}; sheets: {xls.sheet_names}")


def read_workbook(path: Path) -> pd.DataFrame:
    """Return a UTC-indexed frame (interval start) with columns prod_mw, CH->XX and XX->CH in MW."""
    xls = pd.ExcelFile(path)
    sheet = _find_sheet(xls)
    head = pd.read_excel(xls, sheet_name=sheet, header=None, nrows=5)
    header_row = int(np.argmax([head.iloc[i].astype(str).str.contains("->").sum() for i in range(len(head))]))
    df = pd.read_excel(xls, sheet_name=sheet, header=header_row)
    # Skip a unit row (e.g. "kWh") directly below the header, if any.
    first = pd.to_numeric(df.iloc[0, 1:], errors="coerce")
    if first.isna().all():
        df = df.iloc[1:]
    ts_col = df.columns[0]
    out = {}
    for col in df.columns[1:]:
        name = str(col)
        m_out, m_in = _BORDER_OUT.search(name), _BORDER_IN.search(name)
        if m_out:
            out[f"CH->{m_out.group(1)}"] = col
        elif m_in:
            out[f"{m_in.group(1)}->CH"] = col
        elif _PROD.search(name) and "prod_mw" not in out:
            out["prod_mw"] = col
    if "prod_mw" not in out or sum(k.startswith("CH->") for k in out) < 4:
        raise ValueError(f"Could not identify production and border columns in {path.name}: found {list(out)}")
    vals = df[list(out.values())].apply(pd.to_numeric, errors="coerce") * 4 / 1000.0  # kWh/15min -> MW
    vals.columns = list(out.keys())
    # Timestamps are local (Europe/Zurich) and mark the END of the interval. Rebuild a clean UTC grid
    # from the first timestamp, which avoids ambiguity around the DST switch.
    t0 = pd.to_datetime(df[ts_col].iloc[0], dayfirst=True)
    start_local = (t0 - pd.Timedelta(minutes=15)).tz_localize("Europe/Zurich")
    vals.index = pd.date_range(start_local.tz_convert("UTC"), periods=len(vals), freq="15min")
    return vals


def load_all(folder: Path) -> pd.DataFrame | None:
    folder = Path(folder)
    if not folder.exists():
        return None
    files = sorted(folder.glob("*.xls*"))
    if not files:
        return None
    # Reading the workbooks is slow (~10 s each); keep a parsed copy, renewed whenever a workbook changes. The key
    # is a hash of the file contents, not their dates: a git checkout gives every file a new date.
    import hashlib
    stamp = ";".join(f"{p.name}:{hashlib.sha1(p.read_bytes()).hexdigest()[:16]}" for p in files)
    cache, cache_key = folder / "_parsed.parquet", folder / "_parsed.key"
    if cache.exists() and cache_key.exists() and cache_key.read_text() == stamp:
        try:
            return pd.read_parquet(cache)
        except Exception:
            pass
    frames = []
    for p in files:
        try:
            frames.append(read_workbook(p))
            log.info("Swissgrid: read %s", p.name)
        except Exception as e:
            log.warning("Swissgrid: skipped %s (%s)", p.name, e)
    if not frames:
        return None
    df = pd.concat(frames).sort_index()
    df = df[~df.index.duplicated(keep="last")]
    try:
        save_parquet(df, cache)
        cache_key.write_text(stamp)
    except Exception as e:                       # read-only folder: just don't cache
        log.info("Swissgrid: no cache (%s)", e)
    return df
