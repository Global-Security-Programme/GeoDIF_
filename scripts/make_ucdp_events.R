# =====================================================================
# UCDP GED 26.1 events 2015-2025, one row per event, for the web maps
# Input : ucdpGed261_2015_2025.rds, made by scripts/download_ucdp_ged.R
# Output: ucdp_events_2015_2025.csv (same folder, outside the website repos)
#         -> Claude turns it into vector tiles (PMTiles) for the conflict layer
# Like the Esri maps: every event counts once, all location precisions kept
# Cite: Sundberg & Melander (2013), JPR 50(4); always state "UCDP GED 26.1"
# =====================================================================

# I. Libraries ----------------------------------------------------------
require(pacman)
pacman::p_load(tidyverse, janitor, sf)

g <- gc(reset = T)
rm(list = ls())
options(scipen = 999, warn = -1)

# II. Settings -----------------------------------------------------------
outDir  <- r'(C:\Users\hml91\Desktop\images\ucdp)'   # same folder as download_ucdp_ged.R
rdsPath <- file.path(outDir, "ucdpGed261_2015_2025.rds")

if (!file.exists(rdsPath)) {
  stop("Run scripts/download_ucdp_ged.R first: it creates ", rdsPath)
}

# III. Data ---------------------------------------------------------------
ged1525 <- readRDS(rdsPath) |>
  st_drop_geometry()

dim(ged1525)               # ~216,000 events
range(ged1525$year)        # 2015 2025

# IV. Slim table: only what the map draws or shows on hover ---------------
events <- ged1525 |>
  transmute(
    id,
    date      = as.Date(dateStart),
    year,
    violence  = violenceType,                 # State-based / Non-state / One-sided
    conflict  = conflictName,
    sideA,
    sideB,
    country,
    place     = whereDescription,
    precision = wherePrec,                    # 1 = exact place ... 7 = country only
    deaths    = best,                         # UCDP best estimate
    lon       = round(longitude, 4),          # ~10 m: plenty for a web map
    lat       = round(latitude, 4)
  ) |>
  filter(!is.na(lon), !is.na(lat))

# Quick checks
nrow(events)
events |> count(precision)
events |> count(year)

# V. Save -----------------------------------------------------------------
write_csv(events, file.path(outDir, "ucdp_events_2015_2025.csv"))
