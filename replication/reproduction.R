# =====================================================================================================
#  Reproduction: CO2-eq intensity of the Swiss electricity consumption mix
#  Recomputes one month step by step from the raw ENTSO-E data and checks every step against the app.
#
#  How to run: open this file in RStudio, set the working directory to this folder
#  (Session > Set Working Directory > To Source File Location), then run it section by section
#  (Ctrl+Enter) or all at once with  source("reproduction.R", echo = TRUE).
#
#  Units: power in MW per quarter-hour, emission factors in g CO2-eq/kWh,
#  emission flows in MW * g/kWh (dividing by MW gives g/kWh again).
# =====================================================================================================

# -----------------------------------------------------------------------------------------------------
# Step 0: Packages and data
# -----------------------------------------------------------------------------------------------------
packages <- c("dplyr", "tidyr", "zoo", "ggplot2")
to_install <- packages[!packages %in% rownames(installed.packages())]
if (length(to_install) > 0) install.packages(to_install)
library(dplyr)     # data handling (filter, join, group, summarise)
library(tidyr)     # reshaping tables
library(zoo)       # rolling maximum for the merit-order view
library(ggplot2)   # comparison chart at the end

if (!dir.exists("daten")) stop("Please set the working directory to the unzipped folder (the one containing 'daten').")
options(width = 140)
tolerance <- 1e-4   # allowed relative deviation (the app stores its results with 7 significant digits)
checks <- data.frame(step = character(), quantity = character(), max_rel_deviation = numeric())

raw_gen      <- readRDS("daten/roh_erzeugung.rds")      # zone, ENTSO-E production type (psr), time, MW
raw_flow     <- readRDS("daten/roh_fluesse.rds")        # from (src), to (dst), time, MW (physical flow)
resolution   <- readRDS("daten/aufloesung.rds")         # time resolution of each raw file, in quarter-hours (k)
settings     <- readRDS("daten/einstellungen.rds")
nodes        <- readRDS("daten/knoten.rds")             # all zones; has_data = zone has generation data
borders      <- readRDS("daten/grenzen.rds")            # borders (a, b)
categories   <- readRDS("daten/kategorien.rds")         # 22 technologies, their factor type ("mode"), storage yes/no
psr_to_cat   <- readRDS("daten/psr_kategorie.rds")      # ENTSO-E production type -> technology
merit_order  <- readRDS("daten/merit_order.rds")        # order used by the marginal view
factors      <- readRDS("daten/emissionsfaktoren.rds")  # Electricity Maps: country, mode, set, g/kWh
storage_pipe <- readRDS("daten/speicherfaktoren_pipeline.rds")   # yearly storage factors used in the network
storage_ch   <- readRDS("daten/speicherfaktor_ch_dashboard.rds") # yearly Swiss storage factor used by the dashboard
neighbours   <- readRDS("daten/nachbarn.rds")$zone              # DE, FR, AT, IT
origin_groups <- readRDS("daten/herkunftsgruppen.rds")$group    # CH, DE, FR, AT, IT (all others = "OTHER")

S <- setNames(settings$value, settings$name)
zones  <- nodes$zone
cats   <- categories$cat
sets   <- c("direct", "lifecycle")
nN <- length(zones); nC <- length(cats); nB <- nrow(borders)
ch <- which(zones == "CH")
max_fill <- S[["max_fill_steps"]]

# Time axis: every quarter-hour (start, UTC, seconds since 1970) of the data window
time_s <- seq(S[["window_start_s"]], S[["window_end_s"]] - 900, by = 900)
nT <- length(time_s)
in_month <- which(time_s >= S[["month_start_s"]] & time_s < S[["month_end_s"]])
cat("Month", S[["year"]], "-", S[["month"]], ":", nN, "zones,", nB, "borders,", nC, "technologies,",
    length(in_month), "quarter-hours in the month (", nT, "in the data window )\n")

# -----------------------------------------------------------------------------------------------------
# Step 1: Generation of every zone on the 15-minute grid
#   a) duplicate time stamps: keep the first; negative values -> 0
#   b) hourly or half-hourly values hold for each quarter-hour of their interval:
#      a value is carried forward for at most k-1 quarter-hours (k = resolution in quarter-hours)
#   c) short gaps are filled linearly, only between two known values, at most 8 quarter-hours (2 h);
#      in a longer gap the first 8 quarter-hours are filled (same rule as pandas' interpolate(limit=8))
#   d) production types are summed into the 22 technologies; a quarter-hour without any value stays NA
#      (the zone is then missing in that quarter-hour)
# -----------------------------------------------------------------------------------------------------
gen_long <- raw_gen %>%
  distinct(zone, psr, utc_s, .keep_all = TRUE) %>%                          # a) first of duplicates
  mutate(mw = pmax(mw, 0)) %>%                                               # a) negatives -> 0 (NA stays NA)
  filter(utc_s %in% time_s) %>%
  complete(nesting(zone, psr), utc_s = time_s) %>%                           # one row per quarter-hour
  left_join(resolution %>% filter(kind == "gen") %>% select(zone, k), by = "zone") %>%
  arrange(zone, psr, utc_s) %>%
  group_by(zone, psr) %>%
  mutate(
    i        = row_number(),
    last_obs = cummax(if_else(is.na(mw), 0L, i)),                            # position of the last known value
    mw       = if_else(is.na(mw) & last_obs > 0 & (i - last_obs) <= k - 1,   # b) carry forward
                       mw[pmax(last_obs, 1)], mw),
    prev     = cummax(if_else(is.na(mw), 0L, i)),                            # c) known value before the gap
    nxt      = rev(cummin(rev(if_else(is.na(mw), .Machine$integer.max, i)))),#    known value after the gap
    q        = i - prev,                                                     #    position inside the gap
    mw       = if_else(is.na(mw) & prev > 0 & nxt < .Machine$integer.max & q <= max_fill,
                       mw[pmax(prev, 1)] + (mw[pmin(nxt, n())] - mw[pmax(prev, 1)]) * q / (nxt - prev), mw)
  ) %>%
  ungroup() %>%
  left_join(psr_to_cat, by = "psr") %>%
  mutate(cat = coalesce(cat, "other"))                                        # d) unknown type -> "other"

gen_cat <- gen_long %>%
  group_by(zone, utc_s) %>%
  mutate(present = any(!is.na(mw))) %>%                                       # does the zone have any value?
  group_by(zone, utc_s, cat, present) %>%
  summarise(mw = sum(mw, na.rm = TRUE), .groups = "drop") %>%
  mutate(mw = if_else(present, mw, NA_real_))

# Put everything into one array gen[quarter-hour, zone, technology]; zones without data stay NA
gen <- array(NA_real_, dim = c(nT, nN, nC), dimnames = list(NULL, zones, cats))
for (z in zones[nodes$has_data]) gen[, z, ] <- 0
gen[as.matrix(data.frame(match(gen_cat$utc_s, time_s), match(gen_cat$zone, zones), match(gen_cat$cat, cats)))] <- gen_cat$mw
missing_zone_time <- gen_cat %>% filter(!present) %>% distinct(zone, utc_s)
gen[as.matrix(data.frame(rep(match(missing_zone_time$utc_s, time_s), nC),
                         rep(match(missing_zone_time$zone, zones), nC),
                         rep(seq_len(nC), each = nrow(missing_zone_time))))] <- NA

# Check against the prepared generation of the Python pipeline (month only). If Swissgrid values were used,
# Switzerland is checked after step 2b, where its production is completed.
ref_gen <- readRDS("daten/ref_aufbereitet_erzeugung.rds")
compare_zones <- if (S[["uses_swissgrid"]] == 1) setdiff(zones[nodes$has_data], "CH") else zones[nodes$has_data]
rows <- which(ref_gen$zone %in% compare_zones)
r_vals   <- gen[cbind(rep(match(ref_gen$utc_s[rows], time_s), nC), rep(match(ref_gen$zone[rows], zones), nC),
                      rep(seq_len(nC), each = length(rows)))]
ref_vals <- unlist(ref_gen[rows, cats], use.names = FALSE)
same_missing <- all(is.na(r_vals) == is.na(ref_vals))
dev <- max(abs(r_vals - ref_vals) / pmax(1, abs(ref_vals)), na.rm = TRUE)
checks <- rbind(checks, data.frame(step = "1", quantity = "generation on the 15-min grid",
                                   max_rel_deviation = if (same_missing) dev else Inf))

# -----------------------------------------------------------------------------------------------------
# Step 2: Cross-border flows on the 15-minute grid, netted per border
#   Same steps b) and c) as for generation; negative values are set to 0 only afterwards.
#   A missing Swiss border value is set to 0 (and counted in the data-quality table of the app).
#   net[t, border] = flow a -> b minus flow b -> a.
# -----------------------------------------------------------------------------------------------------
flow_long <- raw_flow %>%
  distinct(src, dst, utc_s, .keep_all = TRUE) %>%
  filter(utc_s %in% time_s) %>%
  complete(nesting(src, dst), utc_s = time_s) %>%
  left_join(resolution %>% filter(kind == "flow") %>% select(src, dst, k), by = c("src", "dst")) %>%
  arrange(src, dst, utc_s) %>%
  group_by(src, dst) %>%
  mutate(
    i        = row_number(),
    last_obs = cummax(if_else(is.na(mw), 0L, i)),
    mw       = if_else(is.na(mw) & last_obs > 0 & (i - last_obs) <= k - 1, mw[pmax(last_obs, 1)], mw),
    prev     = cummax(if_else(is.na(mw), 0L, i)),
    nxt      = rev(cummin(rev(if_else(is.na(mw), .Machine$integer.max, i)))),
    q        = i - prev,
    mw       = if_else(is.na(mw) & prev > 0 & nxt < .Machine$integer.max & q <= max_fill,
                       mw[pmax(prev, 1)] + (mw[pmin(nxt, n())] - mw[pmax(prev, 1)]) * q / (nxt - prev), mw),
    mw       = pmax(mw, 0)
  ) %>%
  ungroup()

gross <- array(0, dim = c(nT, nB, 2))          # gross[t, b, 1] = flow a -> b, gross[t, b, 2] = flow b -> a
for (b in seq_len(nB)) {
  for (direction in 1:2) {
    from <- if (direction == 1) borders$a[b] else borders$b[b]
    to   <- if (direction == 1) borders$b[b] else borders$a[b]
    x <- flow_long %>% filter(src == from, dst == to) %>% arrange(utc_s) %>% pull(mw)
    if (length(x) == 0) next                   # no file for this direction: flow 0
    gross[, b, direction] <- if_else(is.na(x), 0, x)
  }
}

# Step 2b (only if the app used Swissgrid data): Swiss borders and Swiss production
#   Swissgrid's metered values replace the Swiss border flows. Where Swissgrid measures more Swiss production
#   than ENTSO-E reports (thermal plants, small plants), the difference is added as "unknown"; where it measures
#   less, Swiss production is scaled down (at most to half).
if (S[["uses_swissgrid"]] == 1 && file.exists("daten/swissgrid.rds")) {
  sg <- readRDS("daten/swissgrid.rds")
  sg <- sg[match(time_s, sg$utc_s), ]
  have <- !is.na(sg$utc_s) & complete.cases(sg)
  for (nb in neighbours) {
    b <- which((borders$a == "CH" & borders$b == nb) | (borders$a == nb & borders$b == "CH"))
    if (length(b) == 0) next
    out_of_ch <- sg[[paste0("CH->", nb)]]
    into_ch   <- sg[[paste0(nb, "->CH")]]
    if (borders$a[b] == "CH") { gross[have, b, 1] <- out_of_ch[have]; gross[have, b, 2] <- into_ch[have] }
    else                      { gross[have, b, 1] <- into_ch[have];   gross[have, b, 2] <- out_of_ch[have] }
  }
  entsoe_total <- rowSums(gen[, ch, ], na.rm = TRUE)
  ok  <- have & entsoe_total > 0 & !is.na(gen[, ch, 1])
  gap <- ifelse(ok, sg$prod_mw - entsoe_total, 0)
  more <- which(gap > 0)
  gen[more, ch, "unknown"] <- coalesce(gen[more, ch, "unknown"], 0) + gap[more]
  less <- which(ok & gap < 0)
  gen[less, ch, ] <- gen[less, ch, ] * pmin(pmax(sg$prod_mw[less] / entsoe_total[less], 0.5), 1)
  cat("Swissgrid used; Swiss production added in the data window:", round(sum(gap[more]) / 4 / 1000), "GWh\n")

  rows <- which(ref_gen$zone == "CH")
  r_ch <- gen[match(ref_gen$utc_s[rows], time_s), "CH", ]
  ref_ch <- as.matrix(ref_gen[rows, cats])
  both_na <- is.na(r_ch) & is.na(ref_ch)
  checks <- rbind(checks, data.frame(step = "2b", quantity = "Swiss production with Swissgrid",
              max_rel_deviation = max(abs(r_ch - ref_ch)[!both_na] / pmax(1, abs(ref_ch[!both_na])), na.rm = TRUE)))
}
net <- gross[, , 1] - gross[, , 2]

ref_net <- readRDS("daten/ref_aufbereitet_netto.rds")
r_net <- net[match(ref_net$utc_s, time_s), , drop = FALSE]
checks <- rbind(checks, data.frame(step = "2", quantity = "net border flows",
                max_rel_deviation = max(abs(r_net - as.matrix(ref_net[, -1])) / pmax(1, abs(as.matrix(ref_net[, -1]))))))

# -----------------------------------------------------------------------------------------------------
# Step 3: Emission factors per zone and technology (g CO2-eq/kWh), two sets
#   Rule: the country's own value from Electricity Maps, otherwise the fallback value ("DEFAULT").
#   Storage output (pumped hydro, batteries) of a country without its own value carries the country's mean
#   consumption intensity of the whole year. These yearly values need a full year of data, so they are inputs.
#   ef_network: used for every zone in the network (as in the pipeline)
#   ef_app:     used by the app for the origin countries CH, DE, FR, AT, IT; the Swiss storage value is the
#               app's yearly value (inserted per quarter-hour in step 4); all other zones as ef_network
# -----------------------------------------------------------------------------------------------------
factor_table <- expand_grid(zone = zones, cat = cats, set = sets) %>%
  left_join(categories %>% select(cat, mode, storage), by = "cat") %>%
  left_join(factors %>% rename(zone = country, own = value), by = c("zone", "mode", "set")) %>%
  left_join(factors %>% filter(country == "DEFAULT") %>% select(mode, set, fallback = value), by = c("mode", "set")) %>%
  left_join(factors %>% filter(set == "direct") %>% distinct(zone = country, mode) %>% mutate(own_direct = TRUE),
            by = c("zone", "mode")) %>%
  left_join(storage_pipe %>% rename(yearly = value), by = c("zone", "set")) %>%
  mutate(
    own_direct = coalesce(own_direct, FALSE),
    has_data   = zone %in% zones[nodes$has_data],
    value_lookup  = coalesce(own, fallback),
    # pipeline: storage without own value (checked on the direct set) -> yearly value of the zone
    value_network = if_else(storage & has_data & !own_direct, coalesce(yearly, 0), value_lookup),
    # app: CH, DE, FR, AT, IT with looked-up values (Swiss storage without own value: set below); others as network
    ch_storage_yearly = zone == "CH" & storage & is.na(own),
    value_app = case_when(!zone %in% origin_groups ~ value_network,
                          ch_storage_yearly ~ 0,
                          TRUE ~ value_lookup)
  )
ef_network <- array(NA_real_, dim = c(nN, nC, 2), dimnames = list(zones, cats, sets))
ef_app     <- ef_network
idx <- cbind(match(factor_table$zone, zones), match(factor_table$cat, cats), match(factor_table$set, sets))
ef_network[idx] <- factor_table$value_network
ef_app[idx]     <- factor_table$value_app
ch_storage_cats <- factor_table %>% filter(zone == "CH", ch_storage_yearly)        # cat x set to replace
local_year <- as.integer(format(as.POSIXct(time_s, origin = "1970-01-01", tz = "UTC"), "%Y", tz = "Europe/Zurich"))
cat("Swiss storage factor used by the app (yearly mean consumption intensity):\n"); print(storage_ch)

# -----------------------------------------------------------------------------------------------------
# Step 4: The pool rule, every quarter-hour of the month
#   F[i, j] = flow from zone i to zone j (from the net flows; per border only one direction is positive).
#   Zones without data: own production = max(0, exports - imports), technology "unknown".
#   Zones with data that export more than they have: the gap is filled with "unknown".
#   Throughput of each zone: T_n = production_n + imports_n. Every zone is a well-mixed pool:
#       X_n = G_n + sum_m F[m, n] * X_m / T_m           (X_n = everything that passes through zone n, by origin)
#   In matrix form (I - A) X = G with A[n, m] = F[m, n] / T_m. For Switzerland only one row of the inverse is
#   needed: solve t(I - A) y = e_CH; then y_n * G[n, c] is the part of zone n, technology c, in the Swiss pool.
#   Swiss consumption D = T_CH - exports; the share D / T_CH of the pool is consumed in Switzerland.
# -----------------------------------------------------------------------------------------------------
nM <- length(in_month)
res <- data.frame(utc_s = time_s[in_month], T = 0, D = 0, E = 0, I = 0)
res_cons <- array(0, dim = c(nM, length(origin_groups) + 1, nC), dimnames = list(NULL, c(origin_groups, "OTHER"), cats))
res_prod <- matrix(0, nM, nC, dimnames = list(NULL, cats))
res_em_cons <- res_em_prod <- res_em_marg <- matrix(0, nM, 2, dimnames = list(NULL, sets))
res_imp  <- matrix(0, nM, length(neighbours), dimnames = list(NULL, neighbours))
res_pool <- array(0, dim = c(nM, length(neighbours), nC), dimnames = list(NULL, neighbours, cats))
rule_deviation <- 0
group_of_zone <- ifelse(zones %in% origin_groups, zones, "OTHER")
e_ch <- as.numeric(zones == "CH")
swiss_imports <- rep(0, nT)                                 # net imports into Switzerland over each border
for (b in which(borders$a == "CH" | borders$b == "CH"))
  swiss_imports <- swiss_imports + pmax(if (borders$a[b] == "CH") -net[, b] else net[, b], 0)
example <- in_month[which.max(swiss_imports[in_month])]     # quarter-hour shown in detail below

for (m in seq_len(nM)) {
  ti <- in_month[m]
  G <- gen[ti, , ]
  missing <- is.na(G[, 1]) | !nodes$has_data
  G[is.na(G)] <- 0
  G[missing, ] <- 0
  flow <- matrix(0, nN, nN, dimnames = list(zones, zones))
  for (b in seq_len(nB)) {
    i <- match(borders$a[b], zones); j <- match(borders$b[b], zones)
    flow[i, j] <- max(net[ti, b], 0)
    flow[j, i] <- max(-net[ti, b], 0)
  }
  imports <- colSums(flow)
  exports <- rowSums(flow)
  G[missing, "unknown"] <- G[missing, "unknown"] + pmax(exports - imports, 0)[missing]
  deficit <- ifelse(missing, 0, pmax(exports - (rowSums(G) + imports), 0))
  G[, "unknown"] <- G[, "unknown"] + deficit
  throughput <- rowSums(G) + imports
  safe_T <- ifelse(throughput > 1e-9, throughput, 1)
  A <- diag(nN) - sweep(t(flow), 2, safe_T, "/")              # A[n, m] = delta_nm - flow[m, n] / T_m
  y <- solve(t(A), e_ch)
  in_pool <- y * G                                            # MW in the Swiss pool by origin zone and technology
  D <- max(throughput[ch] - exports[ch], 0)
  consumed <- in_pool * (if (throughput[ch] > 1e-9) D / throughput[ch] else 0)   # MW consumed in Switzerland

  res$T[m] <- throughput[ch]; res$D[m] <- D; res$E[m] <- exports[ch]; res$I[m] <- imports[ch]
  for (g in c(origin_groups, "OTHER")) res_cons[m, g, ] <- colSums(consumed[group_of_zone == g, , drop = FALSE])
  res_prod[m, ] <- G[ch, ]
  for (nb in neighbours) {
    res_imp[m, nb] <- flow[nb, "CH"]
    res_pool[m, nb, ] <- colSums(solve(t(A), as.numeric(zones == nb)) * G)   # technology mix of the neighbour's pool
  }
  for (s in sets) {
    ef <- ef_app[, , s]
    f_ch <- storage_ch$value[storage_ch$set == s & storage_ch$year == local_year[ti]]
    if (length(f_ch) == 1) ef["CH", ch_storage_cats$cat[ch_storage_cats$set == s]] <- f_ch
    res_em_cons[m, s] <- sum(consumed * ef)                   # emissions of Swiss consumption
    res_em_prod[m, s] <- sum(G[ch, ] * ef["CH", ])             # emissions of Swiss production
  }
  # Check of the rule in every zone: intensity_n * T_n = own emissions_n + sum over imports of import * intensity
  own_em <- cbind(rowSums(G * ef_network[, , "direct"]), rowSums(G * ef_network[, , "lifecycle"]))
  intensity <- solve(A, own_em) / safe_T
  lhs <- intensity * throughput
  rhs <- own_em + t(flow) %*% intensity
  rule_deviation <- max(rule_deviation, max(abs(lhs - rhs) / pmax(abs(lhs), 1)))

  if (ti == example) {                                        # look at one quarter-hour in detail
    cat("\nExample: the quarter-hour with the largest Swiss imports,",
        format(as.POSIXct(time_s[ti], origin = "1970-01-01", tz = "UTC"), "%d.%m.%Y %H:%M UTC"), "\n")
    print(data.frame(neighbour = neighbours, import_MW = round(flow[neighbours, "CH"]),
                     export_MW = round(flow["CH", neighbours]),
                     pool_intensity_lifecycle = round(intensity[neighbours, 2])), row.names = FALSE)
    cat("Swiss production", round(sum(G["CH", ])), "MW + imports", round(imports[ch]), "MW = pool", round(throughput[ch]),
        "MW; exports", round(exports[ch]), "MW; consumption", round(D), "MW\n")
    cat("Swiss pool by origin (%):\n")
    print(round(100 * tapply(rowSums(in_pool), group_of_zone, sum) / throughput[ch], 1))
    cat("Intensity of Swiss consumption (life-cycle):", round(res_em_cons[m, "lifecycle"] / D, 1), "g CO2-eq/kWh\n\n")
  }
}
cat(sprintf("Pool rule holds in all %d zones and %d quarter-hours up to %.1e (relative)\n", nN, nM, rule_deviation))

ref_q <- readRDS("daten/ref_pipeline_viertelstunde.rds")
ref_q <- ref_q[match(res$utc_s, ref_q$utc_s), ]
for (v in c("T", "D", "E", "I"))
  checks <- rbind(checks, data.frame(step = "4", quantity = paste("Swiss", v),
                  max_rel_deviation = max(abs(res[[v]] - ref_q[[v]]) / pmax(1, abs(ref_q[[v]])))))
dev <- 0
for (g in c(origin_groups, "OTHER")) for (kat in cats) {          # every origin group x technology column
  column <- paste0("cons__", g, "__", kat)
  ref <- if (column %in% names(ref_q)) ref_q[[column]] else rep(0, nM)
  dev <- max(dev, abs(res_cons[, g, kat] - ref) / pmax(1, abs(ref)))
}
checks <- rbind(checks, data.frame(step = "4", quantity = "Swiss consumption by origin x technology", max_rel_deviation = dev))

ref_app <- readRDS("daten/ref_dashboard_viertelstunde.rds")
ref_app <- ref_app[match(res$utc_s, ref_app$utc_s), ]
for (s in sets) {
  res[[paste0("int_cons__", s)]] <- ifelse(res$D > 0, res_em_cons[, s] / res$D, NA)
  ref <- ref_app[[paste0("int_cons__", s)]]
  checks <- rbind(checks, data.frame(step = "4", quantity = paste("intensity of Swiss consumption,", s),
                  max_rel_deviation = max(abs(res[[paste0("int_cons__", s)]] - ref) / pmax(1, abs(ref)), na.rm = TRUE)))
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
window <- 28 * 96
marginal_cat <- matrix(-1L, nT, length(neighbours), dimnames = list(NULL, neighbours))
for (nb in neighbours) {
  g_nb <- gen[, nb, ]
  missing <- is.na(g_nb[, 1])
  g_nb[is.na(g_nb)] <- 0
  for (kat in merit_order$cat) {                    # in merit order: later (more expensive) ones overwrite earlier
    x <- g_nb[, kat]
    if (max(x) <= 0) next
    rolling_max <- rollapplyr(x, width = window, FUN = max, partial = TRUE)   # maximum of the last 28 days
    rolling_max[1:95] <- rolling_max[96]            # needs at least one day of data (as in the app)
    running <- x >= S[["marginal_min_mw"]] & x >= S[["marginal_min_share"]] * rolling_max
    marginal_cat[running, nb] <- match(kat, cats) - 1L          # index starting at 0, as in the app
  }
  marginal_cat[missing, nb] <- -1L
}
share_different <- 0
for (nb in neighbours) {
  column <- paste0("mcat__", nb)
  if (column %in% names(ref_q)) share_different <- max(share_different, mean(marginal_cat[in_month, nb] != ref_q[[column]]))
}
checks <- rbind(checks, data.frame(step = "5", quantity = "marginal technology (share of quarter-hours that differ)",
                                   max_rel_deviation = share_different))

for (m in seq_len(nM)) {
  ti <- in_month[m]
  for (s in sets) {
    em <- res_em_prod[m, s]
    for (nb in neighbours) {
      f_nb <- ef_app[nb, , s]                                     # factors of the neighbouring country
      pool <- res_pool[m, nb, ]
      pool_intensity <- if (sum(pool) > 0) sum(pool * f_nb) / sum(pool) else 0
      marginal_factor <- if (marginal_cat[ti, nb] >= 0) f_nb[marginal_cat[ti, nb] + 1] else pool_intensity
      em <- em + res_imp[m, nb] * marginal_factor
    }
    res_em_marg[m, s] <- em
  }
}
for (s in sets) {
  res[[paste0("int_marg__", s)]] <- ifelse(res$T > 0, res_em_marg[, s] / res$T, NA)
  ref <- ref_app[[paste0("int_marg__", s)]]
  checks <- rbind(checks, data.frame(step = "5", quantity = paste("marginal intensity,", s),
                  max_rel_deviation = max(abs(res[[paste0("int_marg__", s)]] - ref) / pmax(1, abs(ref)), na.rm = TRUE)))
}

# -----------------------------------------------------------------------------------------------------
# Step 6: Monthly values (as in the app: sum of emissions / sum of energy)
# -----------------------------------------------------------------------------------------------------
ref_month <- readRDS("daten/ref_dashboard_monat.rds")
monthly <- data.frame(
  quantity = c("int_cons__direct", "int_cons__lifecycle", "int_prod__direct", "int_prod__lifecycle",
               "int_marg__direct", "int_marg__lifecycle"),
  R = c(sum(res_em_cons[, "direct"]) / sum(res$D), sum(res_em_cons[, "lifecycle"]) / sum(res$D),
        sum(res_em_prod[, "direct"]) / sum(res_prod), sum(res_em_prod[, "lifecycle"]) / sum(res_prod),
        sum(res_em_marg[, "direct"]) / sum(res$T), sum(res_em_marg[, "lifecycle"]) / sum(res$T))) %>%
  left_join(ref_month %>% rename(quantity = name, app = value), by = "quantity") %>%
  mutate(rel_deviation = abs(R - app) / pmax(1, abs(app)))
cat("\nMonthly values in g CO2-eq/kWh\n")
print(monthly %>% mutate(R = round(R, 3), app = round(app, 3), rel_deviation = signif(rel_deviation, 2)), row.names = FALSE)
checks <- rbind(checks, data.frame(step = "6", quantity = paste("monthly", monthly$quantity),
                                   max_rel_deviation = monthly$rel_deviation))
cat("Share of imports in Swiss consumption this month:", round(100 * sum(res$I * res$D / res$T) / sum(res$D), 1), "%\n")

# -----------------------------------------------------------------------------------------------------
# Result of all checks
# -----------------------------------------------------------------------------------------------------
checks$result <- ifelse(checks$max_rel_deviation < tolerance, "OK", "DEVIATION")
checks$max_rel_deviation <- signif(checks$max_rel_deviation, 2)
cat("\nAll checks (relative deviation from the app; tolerance", tolerance, "):\n")
print(checks, row.names = FALSE)
cat(if (all(checks$result == "OK")) "\nAll steps match the app.\n" else "\nSome steps deviate - see above.\n")

# Chart: intensity of Swiss consumption, R (line) and app (points), every quarter-hour of the month
times <- as.POSIXct(res$utc_s, origin = "1970-01-01", tz = "UTC")
r_line     <- data.frame(time = times, value = res$int_cons__lifecycle, source = "R")
app_points <- data.frame(time = times, value = ref_app$int_cons__lifecycle, source = "app")[seq(1, nM, by = 8), ]
p <- ggplot() +
  geom_line(data = r_line, aes(time, value, colour = source), linewidth = 0.6) +
  geom_point(data = app_points, aes(time, value, colour = source), size = 0.8) +
  scale_colour_manual(values = c(R = "#257de0", app = "#f47230")) +
  labs(x = NULL, y = "g CO2-eq/kWh", colour = NULL,
       title = "Intensity of the Swiss consumption mix (life-cycle), every quarter-hour",
       subtitle = "Line: recomputed in R. Points: app (every 2nd hour).") +
  theme_minimal()
ggsave("comparison.png", p, width = 10, height = 4, dpi = 120)
print(p)
cat("Chart saved as comparison.png\n")
