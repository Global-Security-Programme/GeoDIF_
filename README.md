# GeoDIF-LAC web maps

Interactive maps of illicit flows, seizures and security in Latin America and the Caribbean
(Global Security Programme, Pembroke College, University of Oxford; supported by CAF).
Built with MapLibre GL JS (open source), served by GitHub Pages.

## Layout

```
index.html                 landing page: one card per country

CostaRica/
    index.html             the country page (cover, text, the maps in frames)
    cover.jpeg             cover photo
    data/                  the country's tables (.csv/.xlsx) and the .geojson files made from them
    map1/ … map5/          one folder per map, each with its own index.html

Colombia/                  same layout than CR (department boundaries in data/src/)
Chile/                     same layout (region boundaries + indicators in data/)
Jamaica/                   same layout (parish boundaries + indicators in data/)

map1/ is the same in every country: the four-country globe (Global Connections), which reads
the flows and outlines of all four countries from Colombia/, CostaRica/, Chile/ and Jamaica/ data/.
A new country needs adding to CASE_FOLDERS in each map1/index.html.

shared/                    used by every single country:
  basemap/                 world countries and place names (Natural Earth)
  conflict/                UCDP GED 26.1 conflict events, 2015–2025, worldwide (tiles, .pmtiles)
  fonts/                   label fonts for the maps
  images/                  logos
  js/info.js               hover-box text
  js/conflict-layer.js     conflict heatmap of every event (maps 2 and 5)
  vendor/                  MapLibre GL JS, PMTiles reader
scripts/
  make_map_data.py              tables -> .geojson, for any country
  make_cantons_costarica.py     Costa Rica cantons + indicators (maps 4 and 5)
  make_departments_colombia.py  Colombia departments + indicators (maps 4 and 5)
  make_regions_chile.py         Chile regions + indicators (maps 4 and 5)
  make_parishes_jamaica.py      Jamaica parishes + indicators (maps 4 and 5)
  download_ucdp_ged.R           downloads UCDP GED 26.1 and keeps 2015–2025
  make_ucdp_events.R            one row per event -> ucdp_events_2015_2025.csv
  make_ucdp_tiles.py            csv -> shared/conflict/ucdp_events_2015_2025.pmtiles (needs tippecanoe)
```

Addresses: `global-security-programme.github.io/GeoDIF_/<Country>/`, and each map on its own at
`…/<Country>/map1/`.

## Updating a country's data

Replace the tables in `<Country>/data/`, then from the repo root:

```
python scripts/make_map_data.py <country>      # e.g. colombia
```

## Adding a country

1. Copy `Colombia/` to `<NewCountry>/` and put the new tables and cover photo in it.
2. Add the table names to `COUNTRIES` at the top of `scripts/make_map_data.py` and run it.
3. In each map's `index.html`, change the country settings (country outline, start view).
4. In `<NewCountry>/index.html`, change the country name and text.
5. Add a card to the landing page `index.html`.
