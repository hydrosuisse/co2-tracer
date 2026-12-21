# =====================================================================================================
#  Reproduction of the winter-power scenario, one variant
#    +2 TWh storage hydropower per winter, price-guided (most expensive quarter-hours first),
#    replacing imports, neighbours balance with their most expensive plants first (merit order),
#    plus the 583 MW reserve power plants with a fixed 0.5 TWh per winter ("what if").
#
#  The script first runs reproduction.R (steps 0-6: raw data -> today's results), then:
#    S1  dispatch over the whole winter: in which quarter-hours the extra hydro and reserve output run
#    S2  network change in every quarter-hour of the month: fewer Swiss imports, neighbours produce less
#    S3  the pool rule again, with the changed network
#    S4  emissions of the reserve plants, for natural gas and for HVO
#    S5  monthly values, and the values to compare with the app
#
#  How to run: open this file in RStudio, set the working directory to this folder, then
#  source("reproduction_scenario.R", echo = TRUE)  (or section by section with Ctrl+Enter).
# =====================================================================================================

# -----------------------------------------------------------------------------------------------------
# S0: Today's results (reproduction.R) and the scenario data
# -----------------------------------------------------------------------------------------------------
source("reproduction.R")
if (!file.exists("data/scenario_settings.rds")) stop("This package has no scenario data (see README.md).")

scenario_settings_table <- readRDS("data/scenario_settings.rds")
scenario_setting <- setNames(scenario_settings_table$value, scenario_settings_table$name)
winter_inputs <- readRDS("data/scenario_winter_inputs.rds")            # every quarter-hour of the winter (today)
long_run_border_shares <- readRDS("data/long_run_border_shares.rds")   # used only where Switzerland exports nothing
storage_factor_switzerland_scenario <- readRDS("data/storage_factor_switzerland_scenario.rds")
app_dispatch <- readRDS("data/app_scenario_dispatch.rds")
app_changes  <- readRDS("data/app_scenario_changes.rds")
app_scenario_network <- readRDS("data/app_scenario_network_quarter_hours.rds")
app_scenario_results <- readRDS("data/app_scenario_results_quarter_hours.rds")
app_scenario_month   <- readRDS("data/app_scenario_month.rds")
scenario_check_results <- data.frame(step = character(), quantity = character(), max_relative_deviation = numeric())

cat("\nScenario: +", scenario_setting[["hydro_twh_per_winter"]], "TWh hydro and",
    scenario_setting[["reserve_twh_per_winter"]], "TWh from", scenario_setting[["reserve_mw"]],
    "MW reserve plants, winter", scenario_setting[["winter_start_year"]], "/", scenario_setting[["winter_start_year"]] + 1, "\n")

# -----------------------------------------------------------------------------------------------------
# S1: Dispatch over the winter
#   Energy per winter, prorated if the data cover only part of the winter:
#       energy (MWh) = TWh * 1e6 * quarter-hours in the data / quarter-hours of a full winter
#   Hydro: free turbine capacity = installed storage + pumped-storage turbines (WASTA) minus what they produce today.
#   Price-guided filling: sort the quarter-hours by price (most expensive first; no price: last), run at the full
#   available power until the energy is used up; the last quarter-hour gets the rest.
#   Reserve plants: the same with 583 MW in every quarter-hour.
# -----------------------------------------------------------------------------------------------------
quarter_hours_in_winter_data <- nrow(winter_inputs)
share_of_full_winter <- quarter_hours_in_winter_data / scenario_setting[["full_winter_quarter_hours"]]
hydro_energy_mwh   <- scenario_setting[["hydro_twh_per_winter"]]   * 1e6 * share_of_full_winter
reserve_energy_mwh <- scenario_setting[["reserve_twh_per_winter"]] * 1e6 * share_of_full_winter

price_for_sorting <- ifelse(is.na(winter_inputs$price_eur_mwh), -Inf, winter_inputs$price_eur_mwh)
most_expensive_first <- order(-price_for_sorting, method = "radix")      # stable: equal prices keep time order

# Hydro: free turbine capacity
reservoir_today <- coalesce(winter_inputs$reservoir_mw, 0)
pumped_today    <- coalesce(winter_inputs$pumped_mw, 0)
free_turbine_capacity <- pmax(scenario_setting[["turbine_capacity_mw"]] - reservoir_today - pumped_today, 0)

capacity_in_price_order <- free_turbine_capacity[most_expensive_first]
energy_if_filled_up_to  <- cumsum(capacity_in_price_order * 0.25)       # MWh, cumulated in price order
quarter_hours_at_full_power <- sum(energy_if_filled_up_to <= hydro_energy_mwh)
extra_hydro_mw <- rep(0, quarter_hours_in_winter_data)
full_power_positions <- most_expensive_first[seq_len(quarter_hours_at_full_power)]
extra_hydro_mw[full_power_positions] <- free_turbine_capacity[full_power_positions]
hydro_energy_left <- hydro_energy_mwh - if (quarter_hours_at_full_power > 0) energy_if_filled_up_to[quarter_hours_at_full_power] else 0
if (quarter_hours_at_full_power < quarter_hours_in_winter_data && hydro_energy_left > 0) {
  extra_hydro_mw[most_expensive_first[quarter_hours_at_full_power + 1]] <- hydro_energy_left * 4
}

# Reserve plants: constant capacity; without any price the ranking uses today's net imports
if (any(is.finite(winter_inputs$price_eur_mwh))) {
  reserve_order <- most_expensive_first
} else {
  net_imports_today <- pmax(winter_inputs$imports_mw - winter_inputs$exports_mw, 0)
  reserve_order <- order(-net_imports_today, method = "radix")
}
reserve_capacity <- rep(scenario_setting[["reserve_mw"]], quarter_hours_in_winter_data)
reserve_energy_if_filled <- cumsum(reserve_capacity[reserve_order] * 0.25)
reserve_quarter_hours_at_full_power <- sum(reserve_energy_if_filled <= reserve_energy_mwh)
reserve_mw <- rep(0, quarter_hours_in_winter_data)
reserve_full_positions <- reserve_order[seq_len(reserve_quarter_hours_at_full_power)]
reserve_mw[reserve_full_positions] <- scenario_setting[["reserve_mw"]]
reserve_energy_left <- reserve_energy_mwh -
  if (reserve_quarter_hours_at_full_power > 0) reserve_energy_if_filled[reserve_quarter_hours_at_full_power] else 0
if (reserve_quarter_hours_at_full_power < quarter_hours_in_winter_data && reserve_energy_left > 0) {
  reserve_mw[reserve_order[reserve_quarter_hours_at_full_power + 1]] <- reserve_energy_left * 4
}

cat("Placed in the winter:", round(sum(extra_hydro_mw) * 0.25 / 1e6, 3), "TWh hydro,",
    round(sum(reserve_mw) * 0.25 / 1e6, 3), "TWh reserve plants\n")
app_dispatch <- app_dispatch[match(winter_inputs$utc_s, app_dispatch$utc_s), ]
scenario_check_results <- rbind(scenario_check_results,
  data.frame(step = "S1", quantity = "extra hydro per quarter-hour (winter)",
             max_relative_deviation = max(abs(extra_hydro_mw - app_dispatch$hydro_mw) / pmax(1, abs(app_dispatch$hydro_mw)))),
  data.frame(step = "S1", quantity = "reserve output per quarter-hour (winter)",
             max_relative_deviation = max(abs(reserve_mw - app_dispatch$reserve_mw) / pmax(1, abs(app_dispatch$reserve_mw)))))

# -----------------------------------------------------------------------------------------------------
# S2: Network change in every quarter-hour of the month
#   On the network the reserve output acts like further Swiss production: extra = hydro + reserve.
#   It is added to Swiss production (traced in the reservoir slot; its own emissions follow in S4).
#   Swiss imports fall on all borders in proportion to today's imports, by at most what is imported;
#   anything beyond is exported in proportion to today's exports (long-run shares if there are none).
#   Each neighbour balances the change with its own generation, so that its demand stays the same: it produces
#   less, most expensive technology first (merit order); what is left, pro rata over what still runs.
# -----------------------------------------------------------------------------------------------------
scenario_generation <- generation            # copies of today's network (steps 1-2), changed below
scenario_net_flow   <- net_flow
month_times <- quarter_hour_start[quarter_hours_of_month]
extra_mw_in_month <- (extra_hydro_mw + reserve_mw)[match(month_times, winter_inputs$utc_s)]
extra_mw_in_month[is.na(extra_mw_in_month)] <- 0
reserve_mw_in_month <- reserve_mw[match(month_times, winter_inputs$utc_s)]
reserve_mw_in_month[is.na(reserve_mw_in_month)] <- 0

switzerland_present <- !is.na(generation[quarter_hours_of_month, "CH", 1])
extra_mw_in_month[!switzerland_present] <- 0
scenario_generation[quarter_hours_of_month, "CH", "hydro_reservoir"] <-
  generation[quarter_hours_of_month, "CH", "hydro_reservoir"] + extra_mw_in_month

# Today's imports and exports on each Swiss border
swiss_border_of <- list()
imports_today <- exports_today <- matrix(0, number_of_month_quarter_hours, length(neighbour_zones),
                                         dimnames = list(NULL, neighbour_zones))
for (neighbour in neighbour_zones) {
  border <- which((border_table$a == "CH" & border_table$b == neighbour) | (border_table$a == neighbour & border_table$b == "CH"))
  if (length(border) == 0) next
  swiss_border_of[[neighbour]] <- border
  flow_from_a_to_b <- net_flow[quarter_hours_of_month, border]
  switzerland_is_a <- border_table$a[border] == "CH"
  imports_today[, neighbour] <- pmax(if (switzerland_is_a) -flow_from_a_to_b else flow_from_a_to_b, 0)
  exports_today[, neighbour] <- pmax(if (switzerland_is_a) flow_from_a_to_b else -flow_from_a_to_b, 0)
}
total_imports_today <- rowSums(imports_today)
total_exports_today <- rowSums(exports_today)
imports_avoided <- pmin(extra_mw_in_month, total_imports_today)
extra_exports   <- extra_mw_in_month - imports_avoided

merit_order_most_expensive_first <- rev(merit_order_table$cat)
largest_flow_change_deviation <- 0
largest_generation_change_deviation <- 0
for (neighbour in names(swiss_border_of)) {
  border <- swiss_border_of[[neighbour]]
  long_run <- long_run_border_shares[long_run_border_shares$neighbour == neighbour, ]
  import_share <- ifelse(total_imports_today > 1e-9, imports_today[, neighbour] / pmax(total_imports_today, 1e-9), long_run$import_share)
  export_share <- ifelse(total_exports_today > 1e-9, exports_today[, neighbour] / pmax(total_exports_today, 1e-9), long_run$export_share)
  new_imports <- pmax(imports_today[, neighbour] - imports_avoided * import_share, 0)
  new_exports <- pmax(exports_today[, neighbour] + extra_exports * export_share, 0)
  scenario_net_flow[quarter_hours_of_month, border] <-
    if (border_table$a[border] == "CH") new_exports - new_imports else new_imports - new_exports

  # The neighbour produces less by what Switzerland takes less (or sends more)
  production_cut <- (imports_today[, neighbour] - new_imports) + (new_exports - exports_today[, neighbour])
  generation_change <- rep(0, number_of_month_quarter_hours)
  generation_before <- rep(0, number_of_month_quarter_hours)
  if (zone_table$has_data[zone_table$zone == neighbour]) {
    neighbour_generation <- generation[quarter_hours_of_month, neighbour, ]
    neighbour_present <- !is.na(neighbour_generation[, 1])
    neighbour_generation[is.na(neighbour_generation)] <- 0
    before <- rowSums(neighbour_generation)
    generation_before <- before
    still_to_cut <- ifelse(neighbour_present, pmax(production_cut, 0), 0)
    for (technology in merit_order_most_expensive_first) {
      cut_here <- pmin(still_to_cut, neighbour_generation[, technology])
      neighbour_generation[, technology] <- neighbour_generation[, technology] - cut_here
      still_to_cut <- still_to_cut - cut_here
    }
    remaining_generation <- rowSums(neighbour_generation)
    pro_rata_cut <- ifelse(remaining_generation > 0, pmin(still_to_cut, remaining_generation) / pmax(remaining_generation, 1e-300), 0)
    neighbour_generation <- neighbour_generation * (1 - pro_rata_cut)
    neighbour_generation <- pmax(neighbour_generation, 0)
    generation_change <- rowSums(neighbour_generation) - before
    neighbour_generation[!neighbour_present, ] <- NA
    scenario_generation[quarter_hours_of_month, neighbour, ] <- neighbour_generation
  }

  # Check against the app's changes on this border
  app_rows <- match(month_times, app_changes$utc_s)
  for (quantity in c("dI", "dE")) {
    column <- paste0(quantity, "__", neighbour)
    if (!column %in% names(app_changes)) next
    recomputed <- if (quantity == "dI") new_imports - imports_today[, neighbour] else new_exports - exports_today[, neighbour]
    app_value <- app_changes[[column]][app_rows]
    largest_flow_change_deviation <- max(largest_flow_change_deviation, abs(recomputed - app_value) / pmax(1, abs(app_value)))
  }
  # The change of generation is the difference of two large numbers that the app stores with 7 digits
  # (single precision): it is compared relative to the neighbour's whole generation.
  column <- paste0("dG__", neighbour)
  if (column %in% names(app_changes)) {
    app_value <- app_changes[[column]][app_rows]
    deviation <- abs(generation_change - app_value) / pmax(1, abs(app_value), generation_before)
    largest_generation_change_deviation <- max(largest_generation_change_deviation, deviation)
  }
}
scenario_check_results <- rbind(scenario_check_results,
  data.frame(step = "S2", quantity = "changes of Swiss imports and exports per border",
             max_relative_deviation = largest_flow_change_deviation),
  data.frame(step = "S2", quantity = "change of the neighbours' generation (relative to their generation)",
             max_relative_deviation = largest_generation_change_deviation))

# -----------------------------------------------------------------------------------------------------
# S3: The pool rule again, with the changed network (same as step 4 of reproduction.R)
#   Storage factors stay those of today in the network; the app's Swiss storage factor is the yearly mean
#   consumption intensity of the scenario (an input, like in reproduction.R).
# -----------------------------------------------------------------------------------------------------
scenario_results <- data.frame(utc_s = month_times, T = 0, D = 0, E = 0, I = 0)
scenario_consumption_by_origin <- array(0, dim = c(number_of_month_quarter_hours, length(group_names), number_of_technologies),
                                        dimnames = list(NULL, group_names, all_technologies))
emissions_scenario_consumption <- matrix(0, number_of_month_quarter_hours, 2, dimnames = list(NULL, factor_sets))

for (month_row in seq_len(number_of_month_quarter_hours)) {
  time_index <- quarter_hours_of_month[month_row]
  production <- scenario_generation[time_index, , ]
  zone_without_data <- is.na(production[, 1]) | !zone_table$has_data
  production[is.na(production)] <- 0
  production[zone_without_data, ] <- 0

  flow_matrix <- matrix(0, number_of_zones, number_of_zones, dimnames = list(all_zones, all_zones))
  for (border in seq_len(number_of_borders)) {
    zone_a <- match(border_table$a[border], all_zones)
    zone_b <- match(border_table$b[border], all_zones)
    flow_matrix[zone_a, zone_b] <- max(scenario_net_flow[time_index, border], 0)
    flow_matrix[zone_b, zone_a] <- max(-scenario_net_flow[time_index, border], 0)
  }
  imports_by_zone <- colSums(flow_matrix)
  exports_by_zone <- rowSums(flow_matrix)
  passed_on <- pmax(exports_by_zone - imports_by_zone, 0)
  production[zone_without_data, "unknown"] <- production[zone_without_data, "unknown"] + passed_on[zone_without_data]
  supply_gap <- ifelse(zone_without_data, 0, pmax(exports_by_zone - (rowSums(production) + imports_by_zone), 0))
  production[, "unknown"] <- production[, "unknown"] + supply_gap

  throughput_by_zone <- rowSums(production) + imports_by_zone
  throughput_safe <- ifelse(throughput_by_zone > 1e-9, throughput_by_zone, 1)
  system_matrix <- diag(number_of_zones) - sweep(t(flow_matrix), 2, throughput_safe, "/")
  swiss_row_of_inverse <- solve(t(system_matrix), unit_vector_switzerland)
  swiss_pool <- swiss_row_of_inverse * production
  swiss_throughput <- throughput_by_zone[index_switzerland]
  swiss_exports    <- exports_by_zone[index_switzerland]
  swiss_consumption_mw <- max(swiss_throughput - swiss_exports, 0)
  consumed_share <- if (swiss_throughput > 1e-9) swiss_consumption_mw / swiss_throughput else 0
  consumed_in_switzerland <- swiss_pool * consumed_share

  scenario_results$T[month_row] <- swiss_throughput
  scenario_results$D[month_row] <- swiss_consumption_mw
  scenario_results$E[month_row] <- swiss_exports
  scenario_results$I[month_row] <- imports_by_zone[index_switzerland]
  for (group in group_names) {
    scenario_consumption_by_origin[month_row, group, ] <- colSums(consumed_in_switzerland[group_of_zone == group, , drop = FALSE])
  }
  for (factor_set in factor_sets) {
    factors_this_set <- factor_app[, , factor_set]
    swiss_storage_value <- storage_factor_switzerland_scenario$value[storage_factor_switzerland_scenario$set == factor_set &
                             storage_factor_switzerland_scenario$year == local_year_of_quarter_hour[time_index]]
    if (length(swiss_storage_value) == 1) {
      storage_technologies <- swiss_storage_technologies$cat[swiss_storage_technologies$set == factor_set]
      factors_this_set["CH", storage_technologies] <- swiss_storage_value
    }
    emissions_scenario_consumption[month_row, factor_set] <- sum(consumed_in_switzerland * factors_this_set)
  }
}

app_scenario_network <- app_scenario_network[match(month_times, app_scenario_network$utc_s), ]
for (quantity in c("T", "D", "E", "I")) {
  deviation <- abs(scenario_results[[quantity]] - app_scenario_network[[quantity]]) / pmax(1, abs(app_scenario_network[[quantity]]))
  scenario_check_results <- rbind(scenario_check_results, data.frame(step = "S3", quantity = paste("Swiss", quantity, "(scenario)"),
                                  max_relative_deviation = max(deviation)))
}
largest_origin_deviation <- 0
for (group in group_names) {
  for (technology in all_technologies) {
    column <- paste0("cons__", group, "__", technology)
    app_column <- if (column %in% names(app_scenario_network)) app_scenario_network[[column]] else rep(0, number_of_month_quarter_hours)
    deviation <- abs(scenario_consumption_by_origin[, group, technology] - app_column) / pmax(1, abs(app_column))
    largest_origin_deviation <- max(largest_origin_deviation, deviation)
  }
}
scenario_check_results <- rbind(scenario_check_results, data.frame(step = "S3",
  quantity = "Swiss consumption by origin x technology (scenario)", max_relative_deviation = largest_origin_deviation))
app_scenario_results <- app_scenario_results[match(month_times, app_scenario_results$utc_s), ]
for (factor_set in factor_sets) {
  column <- paste0("int_cons__", factor_set)
  scenario_results[[column]] <- ifelse(scenario_results$D > 0, emissions_scenario_consumption[, factor_set] / scenario_results$D, NA)
  deviation <- abs(scenario_results[[column]] - app_scenario_results[[column]]) / pmax(1, abs(app_scenario_results[[column]]))
  scenario_check_results <- rbind(scenario_check_results, data.frame(step = "S3",
    quantity = paste("intensity of Swiss consumption (scenario),", factor_set), max_relative_deviation = max(deviation, na.rm = TRUE)))
}

# -----------------------------------------------------------------------------------------------------
# S4: Emissions of the reserve plants
#   They were traced in the reservoir slot. By the pool rule, the part of their output that is not exported
#   stays in Swiss consumption:  reserve in Swiss consumption = reserve * (T_CH - exports) / T_CH.
#   Its emissions are added with the difference between the fuel's factor and the slot's factor.
# -----------------------------------------------------------------------------------------------------
reserve_in_swiss_consumption <- ifelse(scenario_results$T > 0,
  reserve_mw_in_month - reserve_mw_in_month / scenario_results$T * scenario_results$E, 0)
fuel_factor_difference <- data.frame(
  fuel = c("gas", "gas", "hvo", "hvo"), set = rep(factor_sets, 2))
fuel_factor_difference$difference <- c(
  scenario_setting[["factor_gas_direct"]]    - scenario_setting[["factor_slot_direct"]],
  scenario_setting[["factor_gas_lifecycle"]] - scenario_setting[["factor_slot_lifecycle"]],
  scenario_setting[["factor_hvo_direct"]]    - scenario_setting[["factor_slot_direct"]],
  scenario_setting[["factor_hvo_lifecycle"]] - scenario_setting[["factor_slot_lifecycle"]])
print(fuel_factor_difference[, c("fuel", "set", "difference")], row.names = FALSE)

# -----------------------------------------------------------------------------------------------------
# S5: Monthly values, and the values to compare with the app
# -----------------------------------------------------------------------------------------------------
scenario_consumption_mwh <- sum(scenario_results$D)
monthly_scenario <- data.frame(name = character(), value = numeric())
for (factor_set in factor_sets) {
  traced_emissions <- sum(emissions_scenario_consumption[, factor_set])
  monthly_scenario <- rbind(monthly_scenario, data.frame(name = paste0("cons_traced__", factor_set),
                                                         value = traced_emissions / scenario_consumption_mwh))
  for (fuel in c("gas", "hvo")) {
    difference <- fuel_factor_difference$difference[fuel_factor_difference$fuel == fuel & fuel_factor_difference$set == factor_set]
    reserve_emissions <- difference * sum(reserve_in_swiss_consumption)
    monthly_scenario <- rbind(monthly_scenario, data.frame(name = paste0("cons_", fuel, "__", factor_set),
                                                           value = (traced_emissions + reserve_emissions) / scenario_consumption_mwh))
  }
}
monthly_scenario <- rbind(monthly_scenario,
  data.frame(name = "hydro_twh_winter",   value = sum(extra_hydro_mw) * 0.25 / 1e6),
  data.frame(name = "reserve_twh_winter", value = sum(reserve_mw) * 0.25 / 1e6))
monthly_scenario <- left_join(monthly_scenario, rename(app_scenario_month, app = value), by = "name")
monthly_scenario$relative_deviation <- abs(monthly_scenario$value - monthly_scenario$app) / pmax(1, abs(monthly_scenario$app))
scenario_check_results <- rbind(scenario_check_results, data.frame(step = "S5", quantity = paste("monthly", monthly_scenario$name),
                                max_relative_deviation = monthly_scenario$relative_deviation))

scenario_check_results$result <- ifelse(scenario_check_results$max_relative_deviation < tolerance, "OK", "DEVIATION")
scenario_check_results$max_relative_deviation <- signif(scenario_check_results$max_relative_deviation, 2)
cat("\nScenario checks (relative deviation from the app; tolerance", tolerance, "):\n")
print(scenario_check_results, row.names = FALSE)
cat(if (all(scenario_check_results$result == "OK")) "\nAll scenario steps match the app.\n" else "\nSome scenario steps deviate - see above.\n")

# Values to compare with the app (tab "Method & data" > "Reproduction", table "Values to compare")
value_of <- setNames(monthly_scenario$value, monthly_scenario$name)
values_to_compare <- data.frame(
  script = c("1", "1", "1", "1", "2", "2", "2", "2", "2", "2"),
  quantity = c("Swiss consumption mix today, life cycle", "Swiss consumption mix today, direct",
               "Marginal view (merit order), life cycle", "Marginal view (merit order), direct",
               "Extra hydro in the winter (TWh)", "Reserve output in the winter (TWh)",
               "Consumption mix with scenario, natural gas, life cycle", "Consumption mix with scenario, natural gas, direct",
               "Consumption mix with scenario, HVO, life cycle", "Consumption mix with scenario, HVO, direct"),
  recomputed_in_R = c(monthly_consumption_lifecycle, monthly_consumption_direct, monthly_marginal_lifecycle, monthly_marginal_direct,
                      value_of[["hydro_twh_winter"]], value_of[["reserve_twh_winter"]],
                      value_of[["cons_gas__lifecycle"]], value_of[["cons_gas__direct"]],
                      value_of[["cons_hvo__lifecycle"]], value_of[["cons_hvo__direct"]]))
values_to_compare$recomputed_in_R <- round(values_to_compare$recomputed_in_R, 2)
cat("\nValues to compare with the app (Method & data > Reproduction), month", setting[["year"]], "-", setting[["month"]],
    "(g CO2-eq/kWh unless stated):\n")
print(values_to_compare, row.names = FALSE)
