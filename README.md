# GeoDIF-LAC web maps

Interactive maps of illicit flows, seizures and security in Latin America and the Caribbean
(Global Security Programme, Pembroke College, University of Oxford; supported by CAF).
Built with MapLibre GL JS (open source), served by GitHub Pages. No API keys, no paid services.

## Layout

```
index.html                 landing page: one card per country
countries/
  costarica/
    index.html             the country page (cover, text, the maps in frames)
    cover.jpeg             cover photo
    data/                  the country's tables (.csv/.xlsx) and the .geojson files made from them
    map1/ … map5/          one folder per map, each with its own index.html
  colombia/                same layout (department boundaries in data/src/)
shared/                    used by every country, kept once
  basemap/                 world countries and place names (Natural Earth)
  conflict/                UCDP GED 26.1 conflict grid, 2015–2025, worldwide
  fonts/                   label fonts for the maps
  images/                  logos
  js/info.js               hover-box text
  vendor/                  MapLibre GL JS
scripts/
  make_map_data.py              tables -> .geojson, for any country
  make_cantons_costarica.py     Costa Rica cantons + indicators (maps 4 and 5)
  make_departments_colombia.py  Colombia departments + indicators (maps 4 and 5)
  download_ucdp_ged.R           builds shared/conflict/ucdp_grid_2015_2025.geojson
```

Addresses: `hernanmanrique.com/GeoDIF/countries/<country>/`, and each map on its own at
`…/countries/<country>/map1/`.

## Updating a country's data

Replace the tables in `countries/<country>/data/`, then from the repo root:

```
python scripts/make_map_data.py <country>      # e.g. colombia
```

## Adding a country

1. Copy `countries/colombia/` to `countries/<newcountry>/` and put the new tables and cover photo in it.
2. Add the table names to `COUNTRIES` at the top of `scripts/make_map_data.py` and run it.
3. In each map's `index.html`, change the country settings (country outline, start view).
4. In `countries/<newcountry>/index.html`, change the country name and text.
5. Add a card to the landing page `index.html`.
