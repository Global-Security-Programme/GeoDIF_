library(dplyr)

dta <- read.csv(r'(C:\Users\hml91\Desktop\HM\_Oxford\8. Github sites\GeoDIF_LAC\Colombia\data\Colombia_map_locations.csv)')
dim(dta)
names(dta)
head(dta)

dta <- dta |> 
  filter(Location.type != 'insufficient geographical accuracy')

write.csv(dta, r'(C:\Users\hml91\Desktop\HM\_Oxford\8. Github sites\GeoDIF_LAC\Colombia\data\Colombia_map_locations(noStars).csv)')
