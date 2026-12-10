# Locations drawn on the Chile maps: drop "insufficient geographical accuracy"
# (also the combined type "route location; insufficient geographical accuracy")

library(dplyr)

dta <- read.csv('data/Chile_map_locations.csv', check.names = FALSE)
dim(dta)

dta <- dta |>
  filter(!grepl('insufficient geographical accuracy', `Location type`))

write.csv(dta, 'data/Chile_map_locations(noStars).csv', row.names = FALSE)
