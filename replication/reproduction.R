# =====================================================================================================
#  Reproduction: CO2-eq intensity of the Swiss electricity consumption mix
#  Recomputes one month step by step from the raw ENTSO-E data and checks every step against the app.
#
#  How to run: open this file in RStudio, set the working directory to this folder
#  (Session > Set Working Directory > To Source File Location), then run it section by section
#  (Ctrl+Enter) or all at once with  source("reproduction.R", echo = TRUE).
#  Every intermediate table has its own name, so you can look at it in RStudio (Environment pane, View()).
#
#  Units: power in MW per quarter-hour, emission factors in g CO2-eq/kWh,
#  emission flows in MW * g/kWh (dividing by MW gives g/kWh again).
# =====================================================================================================

# -----------------------------------------------------------------------------------------------------
# Step 0: Packages and data
# -----------------------------------------------------------------------------------------------------
required_packages <- c("dplyr", "tidyr", "zoo", "ggplot2")
missing_packages <- required_packages[!required_packages %in% rownames(installed.packages())]
if (length(missing_packages) > 0) install.packages(missing_packages)
library(dplyr)     # data handling (filter, join, group, summarise)
library(tidyr)     # reshaping tables
library(zoo)       # rolling maximum for the merit-order view
library(ggplot2)   # comparison chart at the end

if (!dir.exists("data")) stop("Please set the working directory to the unzipped folder (the one containing 'data').")
options(width = 140)
tolerance <- 1e-4   # allowed relative deviation (the app stores its results with 7 significant digits)
check_results <- data.frame(step = character(), quantity = character(), max_relative_deviation = numeric())

# Raw data
raw_generation <- readRDS("data/raw_generation.rds")  # zone, ENTSO-E production type (psr), time (utc_s), MW
raw_flows      <- readRDS("data/raw_flows.rds")       # from zone (src), to zone (dst), time (utc_s), MW
time_resolution <- readRDS("data/time_resolution.rds") # time resolution of each raw file, in quarter-hours (k)

# Settings and lookup tables
settings_table        <- readRDS("data/settings.rds")
zone_table            <- readRDS("data/zones.rds")             # all zones; has_data = zone has generation data
border_table          <- readRDS("data/borders.rds")           # borders between zone a and zone b
technology_table      <- readRDS("data/technologies.rds")      # 22 technologies, factor type ("mode"), storage yes/no
production_type_table <- readRDS("data/production_type_to_technology.rds")  # ENTSO-E production type -> technology
merit_order_table     <- readRDS("data/merit_order.rds")       # order used by the marginal view
emission_factor_table <- readRDS("data/emission_factors.rds")  # Electricity Maps: country, mode, set, g/kWh
storage_factors_network        <- readRDS("data/storage_factors_network.rds")         # yearly, every zone
storage_factor_switzerland_app <- readRDS("data/storage_factor_switzerland_app.rds")  # yearly, Switzerland
neighbour_zones    <- readRDS("data/neighbours.rds")$zone           # DE, FR, AT, IT
origin_group_names <- readRDS("data/origin_groups.rds")$group       # CH, DE, FR, AT, IT (all others: "OTHER")

setting <- setNames(settings_table$value, settings_table$name)
all_zones        <- zone_table$zone
zones_with_data  <- all_zones[zone_table$has_data]
all_technologies <- technology_table$cat
factor_sets      <- c("direct", "lifecycle")
number_of_zones        <- length(all_zones)
number_of_technologies <- length(all_technologies)
number_of_borders      <- nrow(border_table)
index_switzerland      <- which(all_zones == "CH")
max_quarter_hours_to_interpolate <- setting[["max_fill_steps"]]

# Time axis: the start of every quarter-hour (UTC, seconds since 1970) in the data window
quarter_hour_start <- seq(setting[["window_start_s"]], setting[["window_end_s"]] - 900, by = 900)
number_of_quarter_hours <- length(quarter_hour_start)
quarter_hours_of_month  <- which(quarter_hour_start >= setting[["month_start_s"]] &
                                 quarter_hour_start <  setting[["month_end_s"]])
cat("Month", setting[["year"]], "-", setting[["month"]], ":", number_of_zones, "zones,", number_of_borders, "borders,",
    number_of_technologies, "technologies,", length(quarter_hours_of_month), "quarter-hours in the month (",
    number_of_quarter_hours, "in the data window )\n")

# -----------------------------------------------------------------------------------------------------
# Step 1: Generation of every zone on the 15-minute grid
#   1a) duplicate time stamps: keep the first; negative values -> 0
#   1b) one row for every quarter-hour of the data window
#   1c) hourly or half-hourly values hold for each quarter-hour of their interval:
#       a value is carried forward for at most k-1 quarter-hours (k = resolution in quarter-hours)
#   1d) short gaps are filled linearly, only between two known values, at most 8 quarter-hours (2 h);
#       in a longer gap the first 8 quarter-hours are filled (same rule as pandas' interpolate(limit=8))
#   1e) production types are summed into the 22 technologies; a quarter-hour without any value stays NA
#       (the zone is then missing in that quarter-hour)
# -----------------------------------------------------------------------------------------------------
# 1a) duplicates and negative values
generation_unique <- distinct(raw_generation, zone, psr, utc_s, .keep_all = TRUE)
generation_unique$mw <- pmax(generation_unique$mw, 0)           # NA stays NA

# 1b) one row per zone, production type and quarter-hour
generation_in_window <- filter(generation_unique, utc_s %in% quarter_hour_start)
generation_full_grid <- complete(generation_in_window, nesting(zone, psr), utc_s = quarter_hour_start)

generation_resolution <- time_resolution %>%
  filter(kind == "gen") %>%
  select(zone, quarter_hours_per_value = k)
generation_full_grid <- left_join(generation_full_grid, generation_resolution, by = "zone")
generation_full_grid <- arrange(generation_full_grid, zone, psr, utc_s)

# 1c) carry hourly / half-hourly values forward over their interval
generation_carried <- generation_full_grid %>%
  group_by(zone, psr) %>%
  mutate(
    position = row_number(),
    position_of_last_known_value = cummax(if_else(is.na(mw), 0L, position)),
    quarter_hours_since_known    = position - position_of_last_known_value,
    carry_forward = is.na(mw) & position_of_last_known_value > 0 &
                    quarter_hours_since_known <= quarter_hours_per_value - 1,
    mw = if_else(carry_forward, mw[pmax(position_of_last_known_value, 1)], mw)
  ) %>%
  ungroup()

# 1d) fill short gaps linearly between the known value before and the known value after the gap
no_value_after <- .Machine$integer.max
generation_interpolated <- generation_carried %>%
  group_by(zone, psr) %>%
  mutate(
    position_before_gap = cummax(if_else(is.na(mw), 0L, position)),
    position_after_gap  = rev(cummin(rev(if_else(is.na(mw), no_value_after, position)))),
    position_in_gap     = position - position_before_gap,
    gap_length          = position_after_gap - position_before_gap,
    value_before_gap    = mw[pmax(position_before_gap, 1)],
    value_after_gap     = mw[pmin(position_after_gap, n())],
    fill_this = is.na(mw) & position_before_gap > 0 & position_after_gap < no_value_after &
                position_in_gap <= max_quarter_hours_to_interpolate,
    mw = if_else(fill_this, value_before_gap + (value_after_gap - value_before_gap) * position_in_gap / gap_length, mw)
  ) %>%
  ungroup()

# 1e) production type -> technology (unknown production types count as "other")
generation_by_type <- left_join(generation_interpolated, production_type_table, by = "psr")
generation_by_type$cat <- coalesce(generation_by_type$cat, "other")

zone_has_value <- generation_by_type %>%
  group_by(zone, utc_s) %>%
  summarise(zone_present = any(!is.na(mw)), .groups = "drop")
generation_by_technology <- generation_by_type %>%
  group_by(zone, utc_s, cat) %>%
  summarise(mw = sum(mw, na.rm = TRUE), .groups = "drop")
generation_by_technology <- left_join(generation_by_technology, zone_has_value, by = c("zone", "utc_s"))
generation_by_technology$mw[!generation_by_technology$zone_present] <- NA

# Everything in one array: generation[quarter-hour, zone, technology]; zones without data stay NA
generation <- array(NA_real_, dim = c(number_of_quarter_hours, number_of_zones, number_of_technologies),
                    dimnames = list(NULL, all_zones, all_technologies))
for (zone_name in zones_with_data) generation[, zone_name, ] <- 0
array_position <- cbind(match(generation_by_technology$utc_s, quarter_hour_start),
                        match(generation_by_technology$zone, all_zones),
                        match(generation_by_technology$cat, all_technologies))
generation[array_position] <- generation_by_technology$mw

missing_zone_quarter_hours <- filter(zone_has_value, !zone_present)
for (row in seq_len(nrow(missing_zone_quarter_hours))) {
  time_index <- match(missing_zone_quarter_hours$utc_s[row], quarter_hour_start)
  generation[time_index, missing_zone_quarter_hours$zone[row], ] <- NA
}

# Check against the prepared generation of the app (month only). If Swissgrid values were used,
# Switzerland is checked after step 2b, where its production is completed.
app_generation <- readRDS("data/app_prepared_generation.rds")
zones_to_compare <- if (setting[["uses_swissgrid"]] == 1) setdiff(zones_with_data, "CH") else zones_with_data
app_rows <- which(app_generation$zone %in% zones_to_compare)
recomputed_values <- generation[cbind(rep(match(app_generation$utc_s[app_rows], quarter_hour_start), number_of_technologies),
                                      rep(match(app_generation$zone[app_rows], all_zones), number_of_technologies),
                                      rep(seq_len(number_of_technologies), each = length(app_rows)))]
app_values <- unlist(app_generation[app_rows, all_technologies], use.names = FALSE)
same_missing_values <- all(is.na(recomputed_values) == is.na(app_values))
relative_deviation  <- max(abs(recomputed_values - app_values) / pmax(1, abs(app_values)), na.rm = TRUE)
check_results <- rbind(check_results, data.frame(step = "1", quantity = "generation on the 15-min grid",
                       max_relative_deviation = if (same_missing_values) relative_deviation else Inf))

# -----------------------------------------------------------------------------------------------------
# Step 2: Cross-border flows on the 15-minute grid, netted per border
#   Same steps 1c) and 1d) as for generation; negative values are set to 0 only afterwards.
#   A missing value on a border is set to 0 (and counted in the data-quality table of the app).
#   net flow[t, border] = flow a -> b minus flow b -> a.
# -----------------------------------------------------------------------------------------------------
flows_unique    <- distinct(raw_flows, src, dst, utc_s, .keep_all = TRUE)
flows_in_window <- filter(flows_unique, utc_s %in% quarter_hour_start)
flows_full_grid <- complete(flows_in_window, nesting(src, dst), utc_s = quarter_hour_start)

flow_resolution <- time_resolution %>%
  filter(kind == "flow") %>%
  select(src, dst, quarter_hours_per_value = k)
flows_full_grid <- left_join(flows_full_grid, flow_resolution, by = c("src", "dst"))
flows_full_grid <- arrange(flows_full_grid, src, dst, utc_s)

flows_carried <- flows_full_grid %>%
  group_by(src, dst) %>%
  mutate(
    position = row_number(),
    position_of_last_known_value = cummax(if_else(is.na(mw), 0L, position)),
    quarter_hours_since_known    = position - position_of_last_known_value,
    carry_forward = is.na(mw) & position_of_last_known_value > 0 &
                    quarter_hours_since_known <= quarter_hours_per_value - 1,
    mw = if_else(carry_forward, mw[pmax(position_of_last_known_value, 1)], mw)
  ) %>%
  ungroup()

flows_interpolated <- flows_carried %>%
  group_by(src, dst) %>%
  mutate(
    position_before_gap = cummax(if_else(is.na(mw), 0L, position)),
    position_after_gap  = rev(cummin(rev(if_else(is.na(mw), no_value_after, position)))),
    position_in_gap     = position - position_before_gap,
    gap_length          = position_after_gap - position_before_gap,
    value_before_gap    = mw[pmax(position_before_gap, 1)],
    value_after_gap     = mw[pmin(position_after_gap, n())],
    fill_this = is.na(mw) & position_before_gap > 0 & position_after_gap < no_value_after &
                position_in_gap <= max_quarter_hours_to_interpolate,
    mw = if_else(fill_this, value_before_gap + (value_after_gap - value_before_gap) * position_in_gap / gap_length, mw)
  ) %>%
  ungroup()
flows_interpolated$mw <- pmax(flows_interpolated$mw, 0)

# gross_flow[t, border, 1] = flow a -> b, gross_flow[t, border, 2] = flow b -> a
gross_flow <- array(0, dim = c(number_of_quarter_hours, number_of_borders, 2))
for (border in seq_len(number_of_borders)) {
  for (direction in 1:2) {
    from_zone <- if (direction == 1) border_table$a[border] else border_table$b[border]
    to_zone   <- if (direction == 1) border_table$b[border] else border_table$a[border]
    flow_this_direction <- flows_interpolated %>%
      filter(src == from_zone, dst == to_zone) %>%
      arrange(utc_s)
    if (nrow(flow_this_direction) == 0) next          # no file for this direction: flow 0
    gross_flow[, border, direction] <- if_else(is.na(flow_this_direction$mw), 0, flow_this_direction$mw)
  }
}

# Step 2b (only if the app used Swissgrid data): Swiss borders and Swiss production
#   Swissgrid's metered values replace the Swiss border flows. Where Swissgrid measures more Swiss production
#   than ENTSO-E reports (thermal plants, small plants), the difference is added as "unknown"; where it measures
#   less, Swiss production is scaled down (at most to half).
if (setting[["uses_swissgrid"]] == 1 && file.exists("data/swissgrid.rds")) {
  swissgrid <- readRDS("data/swissgrid.rds")
  swissgrid <- swissgrid[match(quarter_hour_start, swissgrid$utc_s), ]
  swissgrid_available <- !is.na(swissgrid$utc_s) & complete.cases(swissgrid)
  for (neighbour in neighbour_zones) {
    border <- which((border_table$a == "CH" & border_table$b == neighbour) |
                    (border_table$a == neighbour & border_table$b == "CH"))
    if (length(border) == 0) next
    flow_out_of_switzerland <- swissgrid[[paste0("CH->", neighbour)]]
    flow_into_switzerland   <- swissgrid[[paste0(neighbour, "->CH")]]
    rows <- swissgrid_available
    if (border_table$a[border] == "CH") {
      gross_flow[rows, border, 1] <- flow_out_of_switzerland[rows]
      gross_flow[rows, border, 2] <- flow_into_switzerland[rows]
    } else {
      gross_flow[rows, border, 1] <- flow_into_switzerland[rows]
      gross_flow[rows, border, 2] <- flow_out_of_switzerland[rows]
    }
  }
  swiss_production_entsoe <- rowSums(generation[, index_switzerland, ], na.rm = TRUE)
  comparable <- swissgrid_available & swiss_production_entsoe > 0 & !is.na(generation[, index_switzerland, 1])
  production_gap <- ifelse(comparable, swissgrid$prod_mw - swiss_production_entsoe, 0)
  swissgrid_measures_more <- which(production_gap > 0)
  generation[swissgrid_measures_more, "CH", "unknown"] <-
    coalesce(generation[swissgrid_measures_more, "CH", "unknown"], 0) + production_gap[swissgrid_measures_more]
  swissgrid_measures_less <- which(comparable & production_gap < 0)
  scale_down <- pmin(pmax(swissgrid$prod_mw[swissgrid_measures_less] / swiss_production_entsoe[swissgrid_measures_less], 0.5), 1)
  generation[swissgrid_measures_less, "CH", ] <- generation[swissgrid_measures_less, "CH", ] * scale_down
  cat("Swissgrid used; Swiss production added in the data window:",
      round(sum(production_gap[swissgrid_measures_more]) / 4 / 1000), "GWh\n")

  app_rows_ch <- which(app_generation$zone == "CH")
  recomputed_ch <- generation[match(app_generation$utc_s[app_rows_ch], quarter_hour_start), "CH", ]
  app_ch <- as.matrix(app_generation[app_rows_ch, all_technologies])
  both_missing <- is.na(recomputed_ch) & is.na(app_ch)
  deviation_ch <- abs(recomputed_ch - app_ch)[!both_missing] / pmax(1, abs(app_ch[!both_missing]))
  check_results <- rbind(check_results, data.frame(step = "2b", quantity = "Swiss production with Swissgrid",
                         max_relative_deviation = max(deviation_ch, na.rm = TRUE)))
}
net_flow <- gross_flow[, , 1] - gross_flow[, , 2]

app_net_flows <- readRDS("data/app_net_flows.rds")
recomputed_net <- net_flow[match(app_net_flows$utc_s, quarter_hour_start), , drop = FALSE]
app_net <- as.matrix(app_net_flows[, -1])
check_results <- rbind(check_results, data.frame(step = "2", quantity = "net border flows",
                       max_relative_deviation = max(abs(recomputed_net - app_net) / pmax(1, abs(app_net)))))

# -----------------------------------------------------------------------------------------------------
# Step 3: Emission factors per zone and technology (g CO2-eq/kWh), two sets
#   Rule: the country's own value from Electricity Maps, otherwise the fallback value ("DEFAULT").
#   Storage output (pumped hydro, batteries) of a country without its own value carries the country's mean
#   consumption intensity of the whole year. These yearly values need a full year of data, so they are inputs.
#   factor_network: used for every zone in the network (as in the app's network calculation)
#   factor_app:     used by the app for the origin countries CH, DE, FR, AT, IT; the Swiss storage value is the
#                   app's yearly value (inserted per quarter-hour in step 4); all other zones as factor_network
# -----------------------------------------------------------------------------------------------------
own_country_values <- rename(emission_factor_table, zone = country, own_value = value)
fallback_values <- emission_factor_table %>%
  filter(country == "DEFAULT") %>%
  select(mode, set, fallback_value = value)
countries_with_own_direct_value <- emission_factor_table %>%
  filter(set == "direct") %>%
  distinct(zone = country, mode) %>%
  mutate(has_own_direct_value = TRUE)
yearly_storage_values <- rename(storage_factors_network, yearly_storage_value = value)

factor_table <- expand_grid(zone = all_zones, cat = all_technologies, set = factor_sets)
factor_table <- left_join(factor_table, select(technology_table, cat, mode, storage), by = "cat")
factor_table <- left_join(factor_table, own_country_values, by = c("zone", "mode", "set"))
factor_table <- left_join(factor_table, fallback_values, by = c("mode", "set"))
factor_table <- left_join(factor_table, countries_with_own_direct_value, by = c("zone", "mode"))
factor_table <- left_join(factor_table, yearly_storage_values, by = c("zone", "set"))

factor_table$has_own_direct_value <- coalesce(factor_table$has_own_direct_value, FALSE)
factor_table$zone_has_data  <- factor_table$zone %in% zones_with_data
factor_table$looked_up_value <- coalesce(factor_table$own_value, factor_table$fallback_value)
# network: storage without own value (checked on the direct set) -> yearly value of the zone
uses_yearly_storage_value <- factor_table$storage & factor_table$zone_has_data & !factor_table$has_own_direct_value
factor_table$network_value <- if_else(uses_yearly_storage_value, coalesce(factor_table$yearly_storage_value, 0),
                                      factor_table$looked_up_value)
# app: CH, DE, FR, AT, IT with looked-up values (Swiss storage without own value: set in step 4); others as network
factor_table$swiss_storage_from_app <- factor_table$zone == "CH" & factor_table$storage & is.na(factor_table$own_value)
factor_table$app_value <- case_when(!factor_table$zone %in% origin_group_names ~ factor_table$network_value,
                                    factor_table$swiss_storage_from_app ~ 0,
                                    TRUE ~ factor_table$looked_up_value)

factor_network <- array(NA_real_, dim = c(number_of_zones, number_of_technologies, 2),
                        dimnames = list(all_zones, all_technologies, factor_sets))
factor_app <- factor_network
factor_position <- cbind(match(factor_table$zone, all_zones), match(factor_table$cat, all_technologies),
                         match(factor_table$set, factor_sets))
factor_network[factor_position] <- factor_table$network_value
factor_app[factor_position]     <- factor_table$app_value
swiss_storage_technologies <- filter(factor_table, zone == "CH", swiss_storage_from_app)
local_year_of_quarter_hour <- as.integer(format(as.POSIXct(quarter_hour_start, origin = "1970-01-01", tz = "UTC"),
                                                "%Y", tz = "Europe/Zurich"))
cat("Swiss storage factor used by the app (yearly mean consumption intensity):\n")
print(storage_factor_switzerland_app)

# -----------------------------------------------------------------------------------------------------
# Step 4: The pool rule, every quarter-hour of the month
#   flow_matrix[i, j] = flow from zone i to zone j (from the net flows; per border only one direction is positive).
#   Zones without data: own production = max(0, exports - imports), technology "unknown".
#   Zones with data that export more than they have: the gap is filled with "unknown".
#   Throughput of each zone: T_n = production_n + imports_n. Every zone is a well-mixed pool:
#       X_n = G_n + sum_m F[m, n] * X_m / T_m           (X_n = everything that passes through zone n, by origin)
#   In matrix form (I - A) X = G with A[n, m] = F[m, n] / T_m. For Switzerland only one row of the inverse is
#   needed: solve t(I - A) y = e_CH; then y_n * G[n, c] is the part of zone n, technology c, in the Swiss pool.
#   Swiss consumption D = T_CH - exports; the share D / T_CH of the pool is consumed in Switzerland.
# -----------------------------------------------------------------------------------------------------
number_of_month_quarter_hours <- length(quarter_hours_of_month)
group_names <- c(origin_group_names, "OTHER")
group_of_zone <- ifelse(all_zones %in% origin_group_names, all_zones, "OTHER")
unit_vector_switzerland <- as.numeric(all_zones == "CH")

# Results, one row per quarter-hour of the month
swiss_results <- data.frame(utc_s = quarter_hour_start[quarter_hours_of_month],
                            T = 0, D = 0, E = 0, I = 0)   # throughput, consumption, exports, imports (MW)
swiss_consumption_by_origin <- array(0, dim = c(number_of_month_quarter_hours, length(group_names), number_of_technologies),
                                     dimnames = list(NULL, group_names, all_technologies))
swiss_production <- matrix(0, number_of_month_quarter_hours, number_of_technologies, dimnames = list(NULL, all_technologies))
emissions_swiss_consumption <- matrix(0, number_of_month_quarter_hours, 2, dimnames = list(NULL, factor_sets))
emissions_swiss_production  <- emissions_swiss_consumption
emissions_marginal          <- emissions_swiss_consumption
imports_from_neighbour <- matrix(0, number_of_month_quarter_hours, length(neighbour_zones), dimnames = list(NULL, neighbour_zones))
neighbour_pool_mix <- array(0, dim = c(number_of_month_quarter_hours, length(neighbour_zones), number_of_technologies),
                            dimnames = list(NULL, neighbour_zones, all_technologies))
largest_rule_deviation <- 0

# The quarter-hour with the largest Swiss imports is printed in detail below
swiss_net_imports <- rep(0, number_of_quarter_hours)
for (border in which(border_table$a == "CH" | border_table$b == "CH")) {
  flow_into_switzerland <- if (border_table$a[border] == "CH") -net_flow[, border] else net_flow[, border]
  swiss_net_imports <- swiss_net_imports + pmax(flow_into_switzerland, 0)
}
example_quarter_hour <- quarter_hours_of_month[which.max(swiss_net_imports[quarter_hours_of_month])]

for (month_row in seq_len(number_of_month_quarter_hours)) {
  time_index <- quarter_hours_of_month[month_row]

  # Generation of this quarter-hour; zones without data produce nothing of their own (yet)
  production <- generation[time_index, , ]
  zone_without_data <- is.na(production[, 1]) | !zone_table$has_data
  production[is.na(production)] <- 0
  production[zone_without_data, ] <- 0

  # Flows between zones: flow_matrix[from, to]
  flow_matrix <- matrix(0, number_of_zones, number_of_zones, dimnames = list(all_zones, all_zones))
  for (border in seq_len(number_of_borders)) {
    zone_a <- match(border_table$a[border], all_zones)
    zone_b <- match(border_table$b[border], all_zones)
    flow_matrix[zone_a, zone_b] <- max(net_flow[time_index, border], 0)
    flow_matrix[zone_b, zone_a] <- max(-net_flow[time_index, border], 0)
  }
  imports_by_zone <- colSums(flow_matrix)
  exports_by_zone <- rowSums(flow_matrix)

  # Zones without data: production = what they pass on; zones short of supply: the gap as "unknown"
  passed_on <- pmax(exports_by_zone - imports_by_zone, 0)
  production[zone_without_data, "unknown"] <- production[zone_without_data, "unknown"] + passed_on[zone_without_data]
  supply_gap <- ifelse(zone_without_data, 0, pmax(exports_by_zone - (rowSums(production) + imports_by_zone), 0))
  production[, "unknown"] <- production[, "unknown"] + supply_gap

  # The linear system of the pool rule
  throughput_by_zone <- rowSums(production) + imports_by_zone
  throughput_safe <- ifelse(throughput_by_zone > 1e-9, throughput_by_zone, 1)
  share_matrix  <- sweep(t(flow_matrix), 2, throughput_safe, "/")       # A[n, m] = flow[m, n] / T_m
  system_matrix <- diag(number_of_zones) - share_matrix                 # I - A
  swiss_row_of_inverse <- solve(t(system_matrix), unit_vector_switzerland)

  # The Swiss pool by origin zone and technology, and the part consumed in Switzerland
  swiss_pool <- swiss_row_of_inverse * production                         # MW
  swiss_throughput <- throughput_by_zone[index_switzerland]
  swiss_exports    <- exports_by_zone[index_switzerland]
  swiss_consumption_mw <- max(swiss_throughput - swiss_exports, 0)
  consumed_share <- if (swiss_throughput > 1e-9) swiss_consumption_mw / swiss_throughput else 0
  consumed_in_switzerland <- swiss_pool * consumed_share                   # MW

  swiss_results$T[month_row] <- swiss_throughput
  swiss_results$D[month_row] <- swiss_consumption_mw
  swiss_results$E[month_row] <- swiss_exports
  swiss_results$I[month_row] <- imports_by_zone[index_switzerland]
  for (group in group_names) {
    zones_in_group <- group_of_zone == group
    swiss_consumption_by_origin[month_row, group, ] <- colSums(consumed_in_switzerland[zones_in_group, , drop = FALSE])
  }
  swiss_production[month_row, ] <- production["CH", ]
  for (neighbour in neighbour_zones) {
    imports_from_neighbour[month_row, neighbour] <- flow_matrix[neighbour, "CH"]
    neighbour_row_of_inverse <- solve(t(system_matrix), as.numeric(all_zones == neighbour))
    neighbour_pool_mix[month_row, neighbour, ] <- colSums(neighbour_row_of_inverse * production)  # mix of its pool
  }

  # Emissions with the app's factors (Swiss storage: the app's yearly value)
  for (factor_set in factor_sets) {
    factors_this_set <- factor_app[, , factor_set]
    swiss_storage_value <- storage_factor_switzerland_app$value[storage_factor_switzerland_app$set == factor_set &
                             storage_factor_switzerland_app$year == local_year_of_quarter_hour[time_index]]
    if (length(swiss_storage_value) == 1) {
      storage_technologies <- swiss_storage_technologies$cat[swiss_storage_technologies$set == factor_set]
      factors_this_set["CH", storage_technologies] <- swiss_storage_value
    }
    emissions_swiss_consumption[month_row, factor_set] <- sum(consumed_in_switzerland * factors_this_set)
    emissions_swiss_production[month_row, factor_set]  <- sum(production["CH", ] * factors_this_set["CH", ])
  }

  # Check of the rule in every zone: intensity_n * T_n = own emissions_n + sum over imports of import * intensity
  own_emissions <- cbind(rowSums(production * factor_network[, , "direct"]),
                         rowSums(production * factor_network[, , "lifecycle"]))
  intensity_by_zone <- solve(system_matrix, own_emissions) / throughput_safe
  left_side  <- intensity_by_zone * throughput_by_zone
  right_side <- own_emissions + t(flow_matrix) %*% intensity_by_zone
  largest_rule_deviation <- max(largest_rule_deviation, max(abs(left_side - right_side) / pmax(abs(left_side), 1)))

  if (time_index == example_quarter_hour) {                                # look at one quarter-hour in detail
    cat("\nExample: the quarter-hour with the largest Swiss imports,",
        format(as.POSIXct(quarter_hour_start[time_index], origin = "1970-01-01", tz = "UTC"), "%d.%m.%Y %H:%M UTC"), "\n")
    example_neighbours <- data.frame(neighbour = neighbour_zones,
                                     import_MW = round(flow_matrix[neighbour_zones, "CH"]),
                                     export_MW = round(flow_matrix["CH", neighbour_zones]),
                                     pool_intensity_lifecycle = round(intensity_by_zone[neighbour_zones, 2]))
    print(example_neighbours, row.names = FALSE)
    cat("Swiss production", round(sum(production["CH", ])), "MW + imports", round(imports_by_zone[index_switzerland]),
        "MW = pool", round(swiss_throughput), "MW; exports", round(swiss_exports), "MW; consumption",
        round(swiss_consumption_mw), "MW\n")
    swiss_pool_by_origin_percent <- 100 * tapply(rowSums(swiss_pool), group_of_zone, sum) / swiss_throughput
    cat("Swiss pool by origin (%):\n")
    print(round(swiss_pool_by_origin_percent, 1))
    cat("Intensity of Swiss consumption (life-cycle):",
        round(emissions_swiss_consumption[month_row, "lifecycle"] / swiss_consumption_mw, 1), "g CO2-eq/kWh\n\n")
  }
}
cat(sprintf("Pool rule holds in all %d zones and %d quarter-hours up to %.1e (relative)\n",
            number_of_zones, number_of_month_quarter_hours, largest_rule_deviation))

# Checks against the app's network results
app_network <- readRDS("data/app_network_quarter_hours.rds")
app_network <- app_network[match(swiss_results$utc_s, app_network$utc_s), ]
for (quantity in c("T", "D", "E", "I")) {
  deviation <- abs(swiss_results[[quantity]] - app_network[[quantity]]) / pmax(1, abs(app_network[[quantity]]))
  check_results <- rbind(check_results, data.frame(step = "4", quantity = paste("Swiss", quantity),
                         max_relative_deviation = max(deviation)))
}
largest_origin_deviation <- 0
for (group in group_names) {
  for (technology in all_technologies) {                 # every origin group x technology column
    column <- paste0("cons__", group, "__", technology)
    app_column <- if (column %in% names(app_network)) app_network[[column]] else rep(0, number_of_month_quarter_hours)
    deviation <- abs(swiss_consumption_by_origin[, group, technology] - app_column) / pmax(1, abs(app_column))
    largest_origin_deviation <- max(largest_origin_deviation, deviation)
  }
}
check_results <- rbind(check_results, data.frame(step = "4", quantity = "Swiss consumption by origin x technology",
                       max_relative_deviation = largest_origin_deviation))

app_results <- readRDS("data/app_results_quarter_hours.rds")
app_results <- app_results[match(swiss_results$utc_s, app_results$utc_s), ]
for (factor_set in factor_sets) {
  column <- paste0("int_cons__", factor_set)
  swiss_results[[column]] <- ifelse(swiss_results$D > 0, emissions_swiss_consumption[, factor_set] / swiss_results$D, NA)
  deviation <- abs(swiss_results[[column]] - app_results[[column]]) / pmax(1, abs(app_results[[column]]))
  check_results <- rbind(check_results, data.frame(step = "4", quantity = paste("intensity of Swiss consumption,", factor_set),
                         max_relative_deviation = max(deviation, na.rm = TRUE)))
}

# -----------------------------------------------------------------------------------------------------
# Step 5: Marginal view by merit order (method 2)
#   For each neighbour and quarter-hour, the marginal technology is the most expensive fossil technology that is
#   clearly running: at least 50 MW and at least 10 % of its maximum over the last 28 days. Without one: flexible
#   hydro, then nuclear; otherwise the neighbour's pool mix. Swiss imports from that neighbour get the factor of
#   this technology (in that country):
#       marginal emissions = Swiss production * factor + sum over neighbours of import * marginal factor
#       marginal intensity = marginal emissions / Swiss throughput T_CH
# -----------------------------------------------------------------------------------------------------
quarter_hours_in_28_days <- 28 * 96
marginal_technology <- matrix(-1L, number_of_quarter_hours, length(neighbour_zones), dimnames = list(NULL, neighbour_zones))
for (neighbour in neighbour_zones) {
  neighbour_generation <- generation[, neighbour, ]
  neighbour_missing <- is.na(neighbour_generation[, 1])
  neighbour_generation[is.na(neighbour_generation)] <- 0
  for (technology in merit_order_table$cat) {            # in merit order: later (more expensive) ones overwrite earlier
    output <- neighbour_generation[, technology]
    if (max(output) <= 0) next
    maximum_last_28_days <- rollapplyr(output, width = quarter_hours_in_28_days, FUN = max, partial = TRUE)
    maximum_last_28_days[1:95] <- maximum_last_28_days[96]          # needs at least one day of data (as in the app)
    clearly_running <- output >= setting[["marginal_min_mw"]] &
                       output >= setting[["marginal_min_share"]] * maximum_last_28_days
    marginal_technology[clearly_running, neighbour] <- match(technology, all_technologies) - 1L   # index from 0, as in the app
  }
  marginal_technology[neighbour_missing, neighbour] <- -1L
}
share_of_quarter_hours_that_differ <- 0
for (neighbour in neighbour_zones) {
  column <- paste0("mcat__", neighbour)
  if (column %in% names(app_network)) {
    differ <- mean(marginal_technology[quarter_hours_of_month, neighbour] != app_network[[column]])
    share_of_quarter_hours_that_differ <- max(share_of_quarter_hours_that_differ, differ)
  }
}
check_results <- rbind(check_results, data.frame(step = "5", quantity = "marginal technology (share of quarter-hours that differ)",
                       max_relative_deviation = share_of_quarter_hours_that_differ))

for (month_row in seq_len(number_of_month_quarter_hours)) {
  time_index <- quarter_hours_of_month[month_row]
  for (factor_set in factor_sets) {
    marginal_emissions <- emissions_swiss_production[month_row, factor_set]
    for (neighbour in neighbour_zones) {
      neighbour_factors <- factor_app[neighbour, , factor_set]          # factors of the neighbouring country
      pool_mix <- neighbour_pool_mix[month_row, neighbour, ]
      pool_intensity <- if (sum(pool_mix) > 0) sum(pool_mix * neighbour_factors) / sum(pool_mix) else 0
      technology_index <- marginal_technology[time_index, neighbour]
      marginal_factor <- if (technology_index >= 0) neighbour_factors[technology_index + 1] else pool_intensity
      marginal_emissions <- marginal_emissions + imports_from_neighbour[month_row, neighbour] * marginal_factor
    }
    emissions_marginal[month_row, factor_set] <- marginal_emissions
  }
}
for (factor_set in factor_sets) {
  column <- paste0("int_marg__", factor_set)
  swiss_results[[column]] <- ifelse(swiss_results$T > 0, emissions_marginal[, factor_set] / swiss_results$T, NA)
  deviation <- abs(swiss_results[[column]] - app_results[[column]]) / pmax(1, abs(app_results[[column]]))
  check_results <- rbind(check_results, data.frame(step = "5", quantity = paste("marginal intensity,", factor_set),
                         max_relative_deviation = max(deviation, na.rm = TRUE)))
}

# -----------------------------------------------------------------------------------------------------
# Step 6: Monthly values (as in the app: sum of emissions / sum of energy)
# -----------------------------------------------------------------------------------------------------
monthly_consumption_direct    <- sum(emissions_swiss_consumption[, "direct"])    / sum(swiss_results$D)
monthly_consumption_lifecycle <- sum(emissions_swiss_consumption[, "lifecycle"]) / sum(swiss_results$D)
monthly_production_direct     <- sum(emissions_swiss_production[, "direct"])     / sum(swiss_production)
monthly_production_lifecycle  <- sum(emissions_swiss_production[, "lifecycle"])  / sum(swiss_production)
monthly_marginal_direct       <- sum(emissions_marginal[, "direct"])             / sum(swiss_results$T)
monthly_marginal_lifecycle    <- sum(emissions_marginal[, "lifecycle"])          / sum(swiss_results$T)

monthly_values <- data.frame(
  quantity = c("int_cons__direct", "int_cons__lifecycle", "int_prod__direct", "int_prod__lifecycle",
               "int_marg__direct", "int_marg__lifecycle"),
  recomputed_in_R = c(monthly_consumption_direct, monthly_consumption_lifecycle, monthly_production_direct,
                      monthly_production_lifecycle, monthly_marginal_direct, monthly_marginal_lifecycle))
app_month <- rename(readRDS("data/app_results_month.rds"), quantity = name, app = value)
monthly_values <- left_join(monthly_values, app_month, by = "quantity")
monthly_values$relative_deviation <- abs(monthly_values$recomputed_in_R - monthly_values$app) / pmax(1, abs(monthly_values$app))

cat("\nMonthly values in g CO2-eq/kWh\n")
monthly_values_rounded <- mutate(monthly_values, recomputed_in_R = round(recomputed_in_R, 3), app = round(app, 3),
                                 relative_deviation = signif(relative_deviation, 2))
print(monthly_values_rounded, row.names = FALSE)
check_results <- rbind(check_results, data.frame(step = "6", quantity = paste("monthly", monthly_values$quantity),
                       max_relative_deviation = monthly_values$relative_deviation))
import_share_of_consumption <- sum(swiss_results$I * swiss_results$D / swiss_results$T) / sum(swiss_results$D)
cat("Share of imports in Swiss consumption this month:", round(100 * import_share_of_consumption, 1), "%\n")

# -----------------------------------------------------------------------------------------------------
# All checks
# -----------------------------------------------------------------------------------------------------
check_results$result <- ifelse(check_results$max_relative_deviation < tolerance, "OK", "DEVIATION")
check_results$max_relative_deviation <- signif(check_results$max_relative_deviation, 2)
cat("\nAll checks (relative deviation from the app; tolerance", tolerance, "):\n")
print(check_results, row.names = FALSE)
cat(if (all(check_results$result == "OK")) "\nAll steps match the app.\n" else "\nSome steps deviate - see above.\n")

# Values to compare with the app (tab "Method & data" > "Reproduction", table "Values to compare")
values_to_compare_script_1 <- data.frame(
  quantity = c("Swiss consumption mix today, life cycle", "Swiss consumption mix today, direct",
               "Marginal view (merit order), life cycle", "Marginal view (merit order), direct"),
  recomputed_in_R = round(c(monthly_consumption_lifecycle, monthly_consumption_direct,
                            monthly_marginal_lifecycle, monthly_marginal_direct), 2))
cat("\nValues to compare with the app (Method & data > Reproduction), month", setting[["year"]], "-", setting[["month"]],
    "(g CO2-eq/kWh):\n")
print(values_to_compare_script_1, row.names = FALSE)

# Chart: intensity of Swiss consumption, R (line) and app (points), every quarter-hour of the month
quarter_hour_times <- as.POSIXct(swiss_results$utc_s, origin = "1970-01-01", tz = "UTC")
line_recomputed <- data.frame(time = quarter_hour_times, value = swiss_results$int_cons__lifecycle, source = "R")
points_app <- data.frame(time = quarter_hour_times, value = app_results$int_cons__lifecycle, source = "app")
points_app <- points_app[seq(1, number_of_month_quarter_hours, by = 8), ]      # every 2nd hour
comparison_chart <- ggplot() +
  geom_line(data = line_recomputed, aes(time, value, colour = source), linewidth = 0.6) +
  geom_point(data = points_app, aes(time, value, colour = source), size = 0.8) +
  scale_colour_manual(values = c(R = "#00335D", app = "#E08A2E")) +
  labs(x = NULL, y = "g CO2-eq/kWh", colour = NULL,
       title = "Intensity of the Swiss consumption mix (life-cycle), every quarter-hour",
       subtitle = "Line: recomputed in R. Points: app (every 2nd hour).") +
  theme_minimal()
ggsave("comparison.png", comparison_chart, width = 10, height = 4, dpi = 120)
print(comparison_chart)
cat("Chart saved as comparison.png\n")
