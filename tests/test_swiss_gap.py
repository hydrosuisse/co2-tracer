import numpy as np
import pandas as pd

from tracer import config
from tracer.demo import write_demo
from tracer.prepare import load_year


def test_swissgrid_gap_goes_to_unknown_not_spread_over_hydro(tmp_path):
    write_demo(tmp_path, years=(2024,))
    base = load_year(tmp_path, 2024)
    ch = base.nodes.index("CH")
    tot = np.nansum(base.gen[:, ch, :], axis=1)
    sg = pd.DataFrame({"prod_mw": tot * 1.10}, index=base.index)       # Swissgrid sees 10 % more
    for nb in config.SWISS_NEIGHBOURS:
        sg[f"CH->{nb}"] = 0.0
        sg[f"{nb}->CH"] = 0.0
    yd = load_year(tmp_path, 2024, sg)
    unk = config.CATEGORIES.index("unknown")
    hyd = config.CATEGORIES.index("hydro_reservoir")
    assert np.allclose(np.nansum(yd.gen[:, ch, :], axis=1), tot * 1.10, rtol=1e-4)
    assert np.allclose(np.nan_to_num(yd.gen[:, ch, unk]) - np.nan_to_num(base.gen[:, ch, unk]), tot * 0.10, rtol=1e-3)
    assert np.allclose(np.nan_to_num(yd.gen[:, ch, hyd]), np.nan_to_num(base.gen[:, ch, hyd]))
    assert any("not in ENTSO-E" in n for n in yd.notes)
    # the Swiss residual carries Electricity Maps' Swiss value, not the 575/700 thermal default
    assert config.factor("direct", "CH", "unknown") < 200
