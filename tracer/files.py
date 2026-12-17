"""Safe file writing.

Parquet files are first built in memory and then written with Python's own file functions into a temporary file
next to the target, which then replaces the target in one step. This avoids half-written files and works around
Windows cases where Arrow's own file writer fails ("Bad file descriptor"), e.g. when a virus scanner, a sync client
or another program briefly holds the file. A failing write is retried a few times.
"""
from __future__ import annotations

import io
import os
import time
from pathlib import Path

import pandas as pd

RETRIES = 5


class WriteError(OSError):
    pass


def save_parquet(df: pd.DataFrame, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    df.to_parquet(buf)
    data = buf.getvalue()
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    last: Exception | None = None
    for attempt in range(RETRIES):
        try:
            with open(tmp, "wb") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, path)
            return
        except OSError as e:
            last = e
            time.sleep(1.5 * (attempt + 1))
        finally:
            if tmp.exists():
                try:
                    tmp.unlink()
                except OSError:
                    pass
    raise WriteError(
        f"Could not write {path} ({last}). Another program may be holding the folder: close the app and any "
        f"other Python windows; check whether the folder is protected (Windows Security > Ransomware protection > "
        f"Controlled folder access) or synced (OneDrive). Otherwise put the data in a plain folder such as "
        f"C:\\swiss_co2_data (--data C:\\swiss_co2_data, and TRACER_DATA for the app).") from last
