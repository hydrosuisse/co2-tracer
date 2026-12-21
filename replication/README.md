# Reproduction in R

This package recomputes the CO₂-eq intensity of the Swiss electricity consumption mix for **one month**, step by
step, from the raw ENTSO-E data, and compares every intermediate result with the app.

## How to run

1. Unzip the folder.
2. Open `reproduction.R` in RStudio (or any R ≥ 4.1) and set the working directory to this folder
   (RStudio: *Session → Set Working Directory → To Source File Location*).
3. Run it section by section (Ctrl+Enter), or all at once: `source("reproduction.R", echo = TRUE)`.

The script installs the packages it needs if they are missing: `dplyr`, `tidyr`, `zoo`, `ggplot2`.
It runs in well under a minute and ends with a table of all checks ("OK" or "DEVIATION") and a chart
(`comparison.png`) of the recomputed and the app's intensity for every quarter-hour.

## Steps

| Step | What it does | Compared with |
|---|---|---|
| 0 | Load packages, data and settings | – |
| 1 | Generation of every zone on the 15-minute grid (hourly values spread, gaps up to 2 h filled, production types summed into technologies) | prepared generation of the app |
| 2 | Cross-border flows on the grid, netted per border; Swissgrid values if the app used them | net flows of the app |
| 3 | Emission factors per zone and technology (Electricity Maps; storage: yearly values) | – |
| 4 | Pool rule for all of Europe in every quarter-hour (linear system), with a check of the rule in every zone; Swiss consumption by origin and technology, emissions, intensity; one quarter-hour printed in detail | app, every quarter-hour |
| 5 | Marginal view by merit order (method 2) | app, every quarter-hour |
| 6 | Monthly values | app, month |

## Files in `daten/`

Times are seconds since 1 January 1970 UTC (`utc_s`); in R: `as.POSIXct(utc_s, origin = "1970-01-01", tz = "UTC")`.

- `roh_erzeugung.rds`, `roh_fluesse.rds`: raw ENTSO-E data (Actual Generation per Production Type, Cross-Border
  Physical Flows) for the month, plus 29 days before it (28-day rolling maximum of the marginal view) and 3 days after.
- `aufloesung.rds`: time resolution of each raw file in quarter-hours (determined from the whole year's file).
- `swissgrid.rds`: Swissgrid 15-minute values, only if the app used them.
- `emissionsfaktoren.rds`: emission factors (Electricity Maps); `speicherfaktoren_*.rds`: yearly values for storage
  without a country value (they need the whole year and are therefore inputs).
- `knoten.rds`, `grenzen.rds`, `kategorien.rds`, `psr_kategorie.rds`, `merit_order.rds`, `einstellungen.rds`: settings.
- `ref_*.rds`: results of the app (Python pipeline and dashboard) for the comparison.

## Not included

The **statistical** marginal emission factors (a regression over a whole year) and the yearly storage factors are
not re-estimated here, because they need the data of a whole year.
