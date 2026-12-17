"""Pack the downloaded ENTSO-E data (and Swissgrid workbooks) into one zip file for GitHub.

    python -m tracer.pipeline bundle --out C:\\Users\\<you>\\Desktop\\co2-data.zip

Upload the file to a GitHub release with the tag "data". On its first run, the workflow unpacks it instead of
downloading ten years from ENTSO-E again. The zip contains public data only, never the token.
"""
from __future__ import annotations

import zipfile
from pathlib import Path

PARTS = ("raw", "swissgrid")
SKIP_SUFFIX = (".tmp", ".lock")


def bundle(data_dir: Path, out: Path) -> Path:
    data_dir, out = Path(data_dir), Path(out)
    files = [p for part in PARTS if (data_dir / part).exists() for p in sorted((data_dir / part).rglob("*"))
             if p.is_file() and not p.name.endswith(SKIP_SUFFIX) and not p.name.startswith("_parsed")]
    if not files:
        raise SystemExit(f"No data found in {data_dir / 'raw'}")
    out.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as z:   # parquet is already compressed
        for i, p in enumerate(files, 1):
            z.write(p, p.relative_to(data_dir).as_posix())
            total += p.stat().st_size
            if i % 200 == 0 or i == len(files):
                print(f"  {i}/{len(files)} files", flush=True)
    size = out.stat().st_size / 1e6
    print(f"wrote {out} ({size:,.0f} MB, {len(files)} files)")
    if size > 1900:
        print("WARNING: GitHub accepts at most 2 GB per release file. Bundle fewer years with a second data folder, "
              "or ask me for the split option.")
    return out
