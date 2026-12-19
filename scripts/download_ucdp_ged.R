# =====================================================================
# Download UCDP Georeferenced Event Dataset (GED) v26.1, keep 2015-2025
# Source: Uppsala Conflict Data Program, https://ucdp.uu.se/downloads/
# Produces ucdpGed261_2015_2025.rds, used by scripts/make_ucdp_events.R, then
# scripts/make_ucdp_tiles.py, for the conflict clusters of maps 2 and 5.
# (Section VII, the 0.25-degree grid, was the old heatmap layer: the maps no longer use it.)
# Cite: Sundberg & Melander (2013), JPR 50(4); always state "UCDP GED 26.1"
# =====================================================================

# I. Libraries ----------------------------------------------------------
require(pacman)
pacman::p_load(tidyverse, janitor, sf)

g <- gc(reset = T)
rm(list = ls())
options(scipen = 999, warn = -1, timeout = 1200)   # big file: allow 20 min

# II. Settings -----------------------------------------------------------
outDir    <- r'(C:\Users\hml91\Desktop\images\ucdp)'   # change if you like
gedUrl    <- "https://ucdp.uu.se/downloads/ged/ged261-csv.zip"
yearStart <- 2015
yearEnd   <- 2025

dir.create(outDir, showWarnings = FALSE, recursive = TRUE)
zipPath <- file.path(outDir, "ged261-csv.zip")

# III. Download and unzip -------------------------------------------------
if (!file.exists(zipPath)) {
  download.file(gedUrl, zipPath, mode = "wb")   # mode = "wb" matters on Windows
}
csvPath <- unzip(zipPath, exdir = outDir)
csvPath

# IV. Read and filter -----------------------------------------------------
ged <- read_csv(csvPath[str_detect(csvPath, "\\.csv$")][1], show_col_types = FALSE) |>
  clean_names("lower_camel")

dim(ged)
range(ged$year)          # check the file really reaches 2025

ged1525 <- ged |>
  filter(year >= yearStart, year <= yearEnd) |>
  mutate(
    violenceType = case_when(
      typeOfViolence == 1 ~ "State-based",
      typeOfViolence == 2 ~ "Non-state",
      typeOfViolence == 3 ~ "One-sided"
    )
  )

# Quick look
ged1525 |> count(year)
ged1525 |> count(region, sort = TRUE)
ged1525 |> count(violenceType, sort = TRUE)

# V. Spatial version ------------------------------------------------------
ged1525Sf <- ged1525 |>
  st_as_sf(coords = c("longitude", "latitude"), crs = 4326, remove = FALSE)

# VI. Save ------------------------------------------------------------------
# Full table, for analysis and ggplot2 maps in R
saveRDS(ged1525Sf, file.path(outDir, "ucdpGed261_2015_2025.rds"))

# Slim GeoJSON for the web maps (only the columns a map needs)
ged1525Sf |>
  select(id, year, country, region, violenceType, best, wherePrec) |>
  st_write(file.path(outDir, "ucdpGed261_2015_2025.geojson"), delete_dsn = TRUE)

# VII. Grid for the web maps (maps 2 and 5) ----------------------------------------
# The full 2015-2025 file is ~54 MB: too heavy for a web page.
# We group events into 0.25-degree cells (~25 km) and keep one point per cell,
# placed at the average location of its events. For each cell we keep:
#   events = number of events
#   deaths = sum of UCDP "best" death estimates
#   w      = heatmap weight: each event adds between 0.2 and 1,
#            more when it caused more deaths (log scale, capped at 1)
cellSize <- 0.25

ucdpGrid <- ged1525 |> 
  mutate(
    cellX = floor(longitude / cellSize),
    cellY = floor(latitude / cellSize),
    w     = pmin(1, 0.2 + 0.16 * log1p(best))
  ) |> 
  group_by(cellX, cellY) |> 
  summarise(
    events = n(),
    deaths = sum(best, na.rm = TRUE),
    w      = round(sum(w), 2),
    lon    = mean(longitude),
    lat    = mean(latitude),
    .groups = "drop"
  ) |> 
  st_as_sf(coords = c("lon", "lat"), crs = 4326) |> 
  select(events, deaths, w)

nrow(ucdpGrid)          # ~10,500 cells
sum(ucdpGrid$events)    # should equal nrow(ged1525)

# Save straight into the website repo folder, then commit it to GitHub
st_write(
  ucdpGrid,
  file.path(outDir, "ucdp_grid_2015_2025.geojson"),
  layer_options = "COORDINATE_PRECISION=3",
  delete_dsn = TRUE
)
