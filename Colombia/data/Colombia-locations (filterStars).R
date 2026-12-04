library(dplyr)

dta <- read.csv('data/Colombia_map_locations.csv')
dim(dta)
names(dta)
head(dta)

dta <- dta |> 
  filter(Location.type != 'insufficient geographical accuracy')

write.csv(dta, 'data/Colombia_map_locations(noStars).csv')
