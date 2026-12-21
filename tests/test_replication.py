import shutil
import subprocess
import zipfile

import pytest

from tracer.demo import write_demo
from tracer.pipeline import compute_year
from tracer.replication import build


def test_replication_package_and_r_script_match(tmp_path):
    d = tmp_path / "d"
    write_demo(d, years=(2024,))
    compute_year(d, 2024)
    zp = build(d, tmp_path / "pkg.zip", 2024, 2, use_swissgrid=False)
    names = zipfile.ZipFile(zp).namelist()
    assert "reproduction.R" in names and "daten/roh_erzeugung.rds" in names and "README.md" in names
    if not shutil.which("Rscript"):
        pytest.skip("R not installed")
    out = tmp_path / "x"
    zipfile.ZipFile(zp).extractall(out)
    r = subprocess.run(["Rscript", "reproduction.R"], cwd=out, capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    assert "DEVIATION" not in r.stdout and "All steps match the app." in r.stdout, r.stdout[-3000:]
