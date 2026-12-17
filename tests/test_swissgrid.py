import pandas as pd

from tracer.swissgrid import read_workbook


def test_reads_swissgrid_layout(tmp_path):
    ts = pd.date_range("2024-01-01 00:15", periods=8, freq="15min").strftime("%d.%m.%Y %H:%M")
    cols = ["Zeitstempel", "Summe produzierte Energie Regelblock Schweiz\nTotal energy production Swiss controlblock"]
    for nb in ["AT", "DE", "FR", "IT"]:
        cols += [f"Verbundaustausch CH->{nb}\nCross Border Exchange CH->{nb}",
                 f"Verbundaustausch {nb}->CH\nCross Border Exchange {nb}->CH"]
    rows = [["", "kWh"] + ["kWh"] * 8] + [[t, 1_000_000] + [250_000] * 8 for t in ts]
    p = tmp_path / "EnergieUebersichtCH_2024.xlsx"
    with pd.ExcelWriter(p) as w:
        pd.DataFrame([["Übersicht"]]).to_excel(w, sheet_name="Übersicht", index=False, header=False)
        pd.DataFrame(rows, columns=cols).to_excel(w, sheet_name="Zeitreihen0h15", index=False)
    df = read_workbook(p)
    assert df["prod_mw"].iloc[0] == 4000           # 1 GWh per 15 min = 4000 MW
    assert df["DE->CH"].iloc[0] == 1000
    assert str(df.index[0]) == "2023-12-31 23:00:00+00:00"   # 00:00 local = 23:00 UTC
