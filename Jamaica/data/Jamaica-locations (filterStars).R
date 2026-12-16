# Locations drawn on the Jamaica maps: drop "insufficient geographical accuracy"

library(dplyr)

dta <- read.csv('data/Jamaica_map_locations.csv', check.names = FALSE, fileEncoding = 'UTF-8-BOM')
dim(dta)

dta <- dta |>
  filter(!grepl('insufficient geographical accuracy', `Location type`))

write.csv(dta, 'data/Jamaica_map_locations(noStars).csv', row.names = FALSE)
