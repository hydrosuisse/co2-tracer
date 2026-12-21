# Reproduction in R

This package recomputes the CO₂-eq intensity of the Swiss electricity consumption mix for **one month**, step by
step, from the raw ENTSO-E data, and compares every intermediate result with the app.

- `reproduction.R`: method 1 (pooling) and the merit-order view (method 2).
- `reproduction_scenario.R`: one variant of the winter-power scenario (+2 TWh storage hydropower, price-guided,
  replacing imports, merit-order balancing abroad, plus the 583 MW reserve power plants with a fixed 0.5 TWh per
  winter). It runs `reproduction.R` first and then recomputes the dispatch over the whole winter, the network change
  and the pool rule for the month.

Both scripts end with a table **"Values to compare"**. The same numbers are in the app under *Method & data →
Reproduction*, table *Values to compare*: if they agree, the calculation has been reproduced.

## How to run

1. Unzip the folder.
2. Open `reproduction.R` in RStudio (or any R ≥ 4.1) and set the working directory to this folder
   (RStudio: *Session → Set Working Directory → To Source File Location*).
3. Run it section by section (Ctrl+Enter), or all at once: `source("reproduction.R", echo = TRUE)`.
4. For the scenario: `source("reproduction_scenario.R", echo = TRUE)`.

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

## Files in `data/`

Times are seconds since 1 January 1970 UTC (`utc_s`); in R: `as.POSIXct(utc_s, origin = "1970-01-01", tz = "UTC")`.

- `raw_generation.rds`, `raw_flows.rds`: raw ENTSO-E data (Actual Generation per Production Type, Cross-Border
  Physical Flows) for the month, plus 29 days before it (28-day rolling maximum of the marginal view) and 3 days after.
- `time_resolution.rds`: time resolution of each raw file in quarter-hours (determined from the whole year's file).
- `swissgrid.rds`: Swissgrid 15-minute values, only if the app used them.
- `emission_factors.rds`: emission factors (Electricity Maps); `storage_factors_network.rds`, `storage_factor_switzerland_app.rds`: yearly values for storage
  without a country value (they need the whole year and are therefore inputs).
- `zones.rds`, `borders.rds`, `technologies.rds`, `production_type_to_technology.rds`, `merit_order.rds`, `neighbours.rds`, `origin_groups.rds`, `settings.rds`: settings.
- `app_*.rds`: results of the app (Python pipeline and dashboard) for the comparison.

## Steps of the scenario script

| Step | What it does | Compared with |
|---|---|---|
| S1 | Dispatch over the winter: extra hydro in the free turbine capacity and the reserve plants (583 MW), most expensive quarter-hours first | app, every quarter-hour of the winter |
| S2 | Network change: Swiss imports fall pro rata per border (surplus exported), neighbours produce less, most expensive technology first | app, every quarter-hour and border |
| S3 | Pool rule with the changed network | app, every quarter-hour |
| S4 | Emissions of the reserve plants: the part of their output not exported, times the fuel's factor (natural gas or HVO) | – |
| S5 | Monthly values and the values to compare | app, month |

Scenario inputs in `data/`: `scenario_settings.rds`, `scenario_winter_inputs.rds` (prices and today's storage output
for the whole winter), `long_run_border_shares.rds`, `storage_factor_switzerland_scenario.rds`, and the app's
results `app_scenario_*.rds`.

## Not included

The **statistical** marginal emission factors (a regression over a whole year) and the yearly storage factors are
not re-estimated here, because they need the data of a whole year.
