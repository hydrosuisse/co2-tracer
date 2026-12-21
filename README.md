# CO₂-eq im Schweizer Stromkonsummix · CO₂-éq. dans le mix de consommation électrique suisse

The dashboard is available in **German, French and English**. The language switch is at the top right of the page,
and the language can be set from the address (see *Embedding*).

Rebuilds the CO₂ intensity of electricity **consumed** in Switzerland, every 15 minutes, for the last ten years.
It uses full European flow tracing with a pooled (proportional) allocation of imports, and adds a merit-order
(marginal) view of imports.

- **Data**: ENTSO-E Transparency Platform (generation per production type for ~34 countries, physical flows on
  ~90 borders). Optionally Swissgrid's metered 15-minute border flows and production total.
- **Tracing**: in each 15-minute interval every country is a well-mixed pool, and the whole European network is
  solved at once. An export always carries the sending country's pooled intensity (its production plus its own
  imports). A re-exporting country mixes it proportionally with its own production and other imports. A third
  country's consumption mix is proportional to its own production and its imports. This is checked in every
  country and interval, and the result is written to `data/results/zones_monthly_<year>.parquet  (every country, per month: consumption, generation and emissions)
results/notes_<year>.txt`. Swiss consumption therefore carries an origin (country) and a technology, including power that
  passed through several countries.
- **Re-exports**: under the pooled rule, the share of imports consumed in Switzerland = consumption ÷
  (production + imports). The rest is re-exported. Swissgrid's "transit" convention is shown for reference only.
- **Emission factors: one source, Electricity Maps** (github.com/electricitymaps/electricitymaps-contrib, AGPL-3.0),
  so all values come from the same documented method. Direct (stack CO₂) and life-cycle (CO₂-eq). Country-specific
  values are used where Electricity Maps publishes them. For EU countries these are yearly coal, gas and oil factors
  from verified EU ETS emissions and ENTSO-E unit generation; otherwise its defaults (IPCC 2014, UNECE 2022) apply.
  Where several values exist for one country and technology (per year, per sub-zone), the **mean** is used.
  Storage output carries the intensity of the stored power (Electricity Maps method). For Switzerland, which has no
  published storage value, it is computed from the model's own annual Swiss consumption intensity. Factors are
  explained in the *Explanations, sources & assumptions* tab and editable in the *Emission factors* tab. Refresh them with `python tools/build_factors.py`.
- **Marginal view**: two estimates of which plants supply additional imports. The first is a merit-order proxy, the
  most expensive fossil technology running. The second uses **statistical marginal emission factors**: for each
  neighbour, the regression slope of hourly ΔCO₂ on hourly Δ dispatchable generation, by year × winter/summer ×
  load level. Wind, solar and run-of-river are excluded from the regressor.

## 1. Install (once)

Python 3.10 or newer.

```bash
cd swiss_co2_tracer
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Get an ENTSO-E token (free)

1. Register at https://transparency.entsoe.eu (top right, "Login" → "Register").
2. Email transparency@entsoe.eu with the subject **"Restful API access"** and your account email in the body.
   Access is usually granted within a few working days.
3. Log in → *My Account Settings* → **Generate a new token**.

Keep the token private. The app never shows or asks for it; set it once as an environment variable for the
download commands (online, it is a GitHub secret, see `DEPLOY.md`):

```bash
export ENTSOE_TOKEN=your-token            # Windows PowerShell: $env:ENTSOE_TOKEN="your-token"
```

## 3. Download and trace ten years

```bash
python -m tracer.pipeline all --years 2016-2025
```

- **It takes a while.** About 2,100 jobs, each normally one request for a whole year (generation and flows). If a
  whole-year request fails, that job falls back to month by month. ENTSO-E's servers are often busy (`HTTP 599`,
  retried automatically). Expect a few hours.
- **It is resumable.** If it stops or you stop it, run the same command again: only missing parts are fetched.
  A year where single months failed is kept and fetched again on the next run.
- **Core region first.** Switzerland, Germany, France, Austria and Italy and the most recent years come first, so
  early results are already meaningful for the Swiss mix.
- **Check progress** at any time (also while a download runs in another window):

```bash
python -m tracer.pipeline status --years 2016-2025
```

- **Trace what you have**: `python -m tracer.pipeline compute --years 2016-2025` traces every year that has Swiss
  data and lists the ones it skipped. Countries not downloaded yet count as *Unknown* for that year, so re-run
  `compute` once `status` shows the download complete.
- **Tip for Windows/OneDrive.** Keep the data outside a OneDrive-synced folder (thousands of small files), e.g.
  `--data C:\swiss_co2_data`, and start the app with `TRACER_DATA` set to the same folder.

`fetch` also downloads the Swiss day-ahead prices (one small request per year), used by the price-guided scenario.
If you already have all other data, running `fetch` again downloads only these.

**Optional, recommended: Swissgrid 15-minute metering.** Swiss generation per technology is only hourly on
ENTSO-E. Download the yearly *Energy Statistic Switzerland* files (`EnergieUebersichtCH_<year>.xlsx`) from
https://www.swissgrid.ch/en/home/operation/grid-data/generation.html and put them in `data/swissgrid/`.
Then (re)run `compute`. The four Swiss borders then use metered 15-minute values, and the gap between ENTSO-E's Swiss
generation and Swissgrid's metered production total (thermal plants such as waste incineration, gas CHP and biomass,
plus small plants ENTSO-E doesn't report) is added as "unknown" with Electricity Maps' Swiss factor for that residual.
Without these files, that part of Swiss production is missing. If the parser can't read a file (Swissgrid has changed headers before),
the tracer skips it and logs a warning.

### Replication in R

`python -m tracer.pipeline replication --month 2025-01 --out co2_reproduction_2025-01.zip` writes a package with one
month of raw ENTSO-E data (.rds) and `reproduction.R`, a step-by-step R script (English comments, no own functions; uses dplyr, tidyr,
zoo and ggplot2) that recomputes the preparation of the raw data, the netting of border flows, the pool rule for all of
Europe, emissions, intensities and the merit-order view, and compares every step with the Python results. The web
export puts this package (latest complete January) under `downloads/` and links it in the methodology tab; the local
app builds it for any month on the same tab.

### Daily automatic update

`python -m tracer.pipeline update` fetches what is new (current year; in January also the previous one) and traces
only the years whose data changed. The local app starts this check by itself in the background once a day (at the
first page view after 24 hours; after 3 hours if ENTSO-E was unreachable), if `ENTSOE_TOKEN` is set when the app
starts. Set it permanently so you don't have to type it each time:

```bash
setx ENTSOE_TOKEN "your-token"          # Windows (then open a new terminal)
export ENTSOE_TOKEN=your-token          # macOS/Linux: put this line into ~/.bashrc or ~/.zshrc
```

The page shows "Daten bis … · zuletzt geprüft …" under the title; the log is in `data/update.log`. Online, the
GitHub workflow does the same every day (see DEPLOY.md).

## 4. Open the dashboard (local app)

For the web version (static page on GitHub Pages, data built by GitHub Actions) see **DEPLOY.md**.

```bash
python -m streamlit run app.py
```

The app reads the data folder from the environment variable `TRACER_DATA` (default `data`). Years and season are
chosen at the top of the page; downloading and tracing run in the terminal (`python -m tracer.pipeline all`).

On Windows you can also double-click `run_app.bat` (macOS/Linux: `./run_app.sh`). Use `python -m streamlit` rather
than `streamlit`: it works even when Python's script folder is not on the PATH (`streamlit: command not found`).

### Embedding (iframe) and links

- `?lang=de|fr|en` sets the language. Any case and region codes work (`fr`, `FR`, `fr-CH`), so the embedding page can
  pass its own `<html lang>` value. Without it, the browser language is used, else German.
- `?tab=<tab title>` opens a tab, e.g. `?lang=fr&tab=Sources`. The address updates as
  readers switch tabs, so links can be shared.
- Only the open tab is computed.

Tabs:

| Tab | What it shows |
|---|---|
| Introduction | What the app does; the pool rule step by step on a map of Europe (six steps, worked example); the merit-order principle |
| Overview | Consumption vs production vs marginal intensity, monthly. Yearly (or per-winter) table with energy, imports consumed/re-exported, emissions |
| 15-minute explorer | Any period up to 31 days: consumption stacked by origin or technology, intensities, imports/exports |
| Imports & re-exports | Per border: consumed vs re-exported (pooled), shares, Swissgrid transit reference |
| Origin of emissions | Emissions of Swiss consumption by country of origin (whole Europe) and technology |
| Daily & seasonal patterns | Month × hour heatmaps, duration curve |
| Marginal view | Pooled average vs merit-order marginal vs statistical marginal; fitted marginal factors (with R²) per neighbour, year, season and load level |
| Winter power scenario | Winter half-year only (BFE: Oct–Mar). Adds X TWh of storage hydro per winter (default 2 TWh, the Stromgesetz target for 2040): flat, by net imports, by imported CO₂ or price-guided (Swiss day-ahead price), always within the free capacity of the storage and pumped-storage turbines (WASTA: 11,631 MW installed, minus what they already produce). It replaces imports (surplus exported) or Swiss thermal first. Each neighbour balances the change with its own generation, at its merit-order margin or pro rata. The European network is traced again in every changed quarter-hour |
| Emission factors | Three tables: the factors used for Switzerland (with origin: Swiss, EU value, fallback, computed), the fallback values, every other country's own values. Editable. Computed Swiss storage factor per year |
| Explanations & assumptions | Factor source and scope, equations of the tracing, marginal view, scenario settings, assumptions and limitations, data quality |
| Sources | Reference list (APA, 6th edition) |

Every data tab shows both factor sets: life-cycle (solid lines) and direct (dashed). Years and season are chosen at the top
(the season is hidden on the scenario tab). *Winter (Oct–Mar)* also groups the yearly table by winter (e.g. 2024/25).

The introduction map uses Europe outlines shipped in `static/topojson` (from the MIT-licensed `sane-topojson`,
Natural Earth data), served by Streamlit (`.streamlit/config.toml`: `enableStaticServing`), so it needs no CDN.

**Trying it without a token:** `python -m tracer.demo` writes invented data to `data_demo/`. Start the app with
`TRACER_DATA=data_demo` (PowerShell: `$env:TRACER_DATA="data_demo"`). The demo numbers are not real.

## Chart downloads and licence

Every chart has a source line (hydrosuisse CO₂-tracer, data from ENTSO-E, Swissgrid, list of emission factors;
licence CC BY-SA 4.0, all linked) and can be downloaded as PNG, SVG or PDF, always 16:9 (1600 × 900 px, PNG at
1.5×), with title, period and source printed into the file.

- Web page: works in the browser, nothing to install (PDF via the bundled jsPDF/svg2pdf, `web/vendor/pdf`).
- Local app: needs `pip install kaleido` and Chrome; if Chrome is missing, run `plotly_get_chrome` once.

## Files

```
app.py                Streamlit dashboard
tracer/config.py      zones, borders, technology mapping, emission factors (with derivation), merit order
tracer/fetch.py       cached, resumable ENTSO-E download (entsoe-py)
tracer/swissgrid.py   optional Swissgrid 15-min workbook reader
tracer/prepare.py     alignment to a 15-min UTC grid, gap handling, flow netting
tracer/tracing.py     flow-tracing solver
tracer/merit.py       merit-order proxy for the marginal technology
tracer/pipeline.py    yearly computation + CLI; writes data/results/
tracer/analysis.py    applies emission factors, endogenous Swiss storage factor, statistical marginal factors
tracer/data/emission_factors.csv          factor table (means), built from Electricity Maps
tracer/data/emission_factors_by_year.csv  the same values per year and zone, before averaging
tools/build_factors.py                    rebuilds both files from the Electricity Maps repository
tracer/i18n.py        German / French / English texts
tracer/scenario.py    winter storage-hydro scenario: dispatch, replacement, re-dispatch abroad, full European re-trace
tests/                unit tests (pytest)
```

## Key assumptions and limits

- **Scenario.** Run per selected years from the raw ENTSO-E data (`tracer.scenario.run`), with results in
  `data/scenarios/<key>/`. Swiss reservoir output, the four Swiss borders and the neighbours' generation are changed,
  then Europe is traced again. Flows between third countries stay as measured. Line congestion, reservoir levels and
  price responses are not modelled. Partly covered winters at the edges of the selected years get a prorated share of
  the winter energy. Attributed and physical changes can diverge by country (e.g. a coal-heavy neighbour that turns
  down marginal gas). Across Europe, the change in generation emissions equals the sum of attributed changes; the
  tests check this.
- Hourly series (older years, Swiss generation by type, Italy) are held constant over their four quarter-hours.
  Gaps up to 2 h are interpolated. Longer gaps leave the country without data for that interval, and its exports
  then count as *Unknown*.
- Countries without data (non-ENTSO-E neighbours, data gaps) follow the same pooling rule. Their unknown own
  production is set to max(0, exports − imports).
- Inconsistent data (a country exporting more than it generates + imports) is balanced with *Unknown* supply. Its
  share is shown in the data-quality table.
- Italy, Norway, Sweden and Denmark are single nodes (country level, not bidding zones).
- Pumped storage output gets the hydro factor; pumping energy is part of consumption.
- Rooftop solar that ENTSO-E does not capture, and self-consumption, are outside the grid data.
- Both marginal estimates look only at the exporting neighbour and ignore interconnector congestion. The merit-order
  proxy also ignores gas–coal switching; the statistical factors capture it but need enough variation (check R² in
  the app). Treat both as a range.
- One factor per country and technology, averaged over the years: year-to-year shifts (e.g. gas–coal switching) are
  averaged out. Electricity Maps uses 12 technologies, so lignite and hard coal share the country's coal factor, and
  waste is counted with biomass (direct 0).
- Switzerland gets Electricity Maps' EU life-cycle values for nuclear, hydro and wind (UNECE 2022: 5.1, 10.7 and
  12.6 g/kWh; see `EU_VALUES_FOR` in tools/build_factors.py). Its other technologies use its own values where
  published (PV, unknown/other), else Electricity Maps' defaults. Other non-EU countries use the defaults.
