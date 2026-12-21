// ------------------------------------------------------------------
// Detailed basemap, shared by all maps
//
// The Natural Earth countries file (1:50m) is too rough when zoomed in:
// coastlines become straight lines and ports end up "in the sea". So this
// script replaces its land, borders and city names with OpenStreetMap data
// from OpenFreeMap (free, no API key), at every zoom: one basemap throughout,
// no switch from Natural Earth to OpenStreetMap while zooming.
// Wetlands, rivers, roads and smaller towns are added as you zoom in.
//
// Use, once a map has loaded:   addDetailBasemap(map, COLORS.ocean);
// Other colours for one map:     addDetailBasemap(map, COLORS.ocean, { land: COLORS.land });
// With regions as thin lines:    addDetailBasemap(map, COLORS.ocean, { regions: true });
//   (admin level 1: departamentos, provinces, states...; used on maps 2-5,
//    while the globe, map 1, shows national borders only)
// ------------------------------------------------------------------
(function () {
  // Basemap colours (light blue land, as in the Esri maps)
  const DEFAULT = {
    land:    "#90aad8",
    wetland: "#7f98c6",
    road:    "rgba(255, 255, 255, 0.6)",
    border:  "#ffffff",   // national borders (admin level 0): white, as in the Esri maps
    region:  "#dfe0dd",   // regions (admin level 1): light warm grey, as in the Esri maps
                          // (the globes, map 1, pass their own pink border: border: COLORS.border)
    text:    "#4a5a78",
    halo:    "rgba(255, 255, 255, 0.5)"
  };

  const TILES_URL   = "https://tiles.openfreemap.org/planet";
  const ATTRIBUTION = '<a href="https://openfreemap.org">OpenFreeMap</a> © <a href="https://www.openmaptiles.org/">OpenMapTiles</a> ' +
                      'Data from <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>';

  window.addDetailBasemap = function (map, oceanColor, options = {}) {
    const { regions = false, ...colors } = options;   // "regions" turns the admin-1 lines on; the rest are colours
    const has = id => !!map.getLayer(id);
    const DETAIL = { ...DEFAULT, ...colors };   // default colours, unless the map gives its own

    // I. Hide the Natural Earth land and borders: OpenStreetMap is used at every zoom.
    //    The background becomes the land colour; the sea is drawn on top of it.
    map.setPaintProperty("ocean", "background-color", DETAIL.land);
    if (has("land"))    map.setLayoutProperty("land", "visibility", "none");
    if (has("borders")) map.setLayoutProperty("borders", "visibility", "none");

    //    Natural Earth city names are hidden too: OpenStreetMap names are used at every zoom.
    //    (Natural Earth country and sea names stay: they are just labels, with no shapes.)
    if (has("city-labels")) map.setLayoutProperty("city-labels", "visibility", "none");
    if (has("city-dots"))   map.setLayoutProperty("city-dots", "visibility", "none");

    // II. Add the OpenStreetMap layers, under the country names
    map.addSource("osm", { type: "vector", url: TILES_URL, attribution: ATTRIBUTION });
    const before = has("country-labels") ? "country-labels" : undefined;
    const add = layer => map.addLayer({ source: "osm", ...layer }, before);

    add({ id: "osm-wetland", type: "fill", "source-layer": "landcover", minzoom: 5,
          filter: ["==", ["get", "class"], "wetland"],
          paint: { "fill-color": DETAIL.wetland, "fill-opacity": 0.7 } });

    // Sea and lakes, with a coastline that gets more detailed as you zoom in
    add({ id: "osm-water", type: "fill", "source-layer": "water",
          paint: { "fill-color": oceanColor } });

    add({ id: "osm-rivers", type: "line", "source-layer": "waterway", minzoom: 7,
          filter: ["==", ["get", "class"], "river"],
          paint: { "line-color": oceanColor,
                   "line-width": ["interpolate", ["linear"], ["zoom"], 7, 0.5, 12, 2] } });

    add({ id: "osm-roads", type: "line", "source-layer": "transportation", minzoom: 7,
          filter: ["match", ["get", "class"], ["motorway", "trunk", "primary", "secondary"], true, false],
          paint: { "line-color": DETAIL.road,
                   "line-width": ["interpolate", ["linear"], ["zoom"], 7, 0.4, 13, 1.5] } });

    // Regions (OpenStreetMap admin level 4: Colombia's departamentos, Chile's regiones,
    // Brazil's and Mexico's states...), thin and light, under the national borders.
    // Land borders only (no sea limits), as for the countries.
    if (regions) {
      add({ id: "osm-regions", type: "line", "source-layer": "boundary",
            filter: ["all", ["==", ["get", "admin_level"], 4], ["==", ["get", "maritime"], 0]],
            layout: { "line-join": "round" },
            paint: { "line-color": DETAIL.region,
                     "line-width": ["interpolate", ["linear"], ["zoom"], 3, 0.5, 6, 1.1, 10, 1.5] } });
    }

    // National borders: a crisp line, a little thicker than the regions
    add({ id: "osm-borders", type: "line", "source-layer": "boundary",
          filter: ["all", ["==", ["get", "admin_level"], 2], ["==", ["get", "maritime"], 0]],
          layout: { "line-join": "round" },
          paint: { "line-color": DETAIL.border,
                   "line-width": ["interpolate", ["linear"], ["zoom"], 2, 0.9, 6, 1.4, 10, 2.0] } });

    // Place names at every zoom: cities first, towns from zoom 5, villages from zoom 8
    add({ id: "osm-places", type: "symbol", "source-layer": "place",
          filter: ["any", ["==", ["get", "class"], "city"],
                          ["all", ["==", ["get", "class"], "town"],    [">=", ["zoom"], 5]],
                          ["all", ["==", ["get", "class"], "village"], [">=", ["zoom"], 8]]],
          layout: { "text-field": ["coalesce", ["get", "name:latin"], ["get", "name"]],
                    "text-font": ["LiberationSans-Regular"],                  // font stored in the repo
                    "text-size": ["match", ["get", "class"], "city", 13, "town", 12, 11],
                    "symbol-sort-key": ["coalesce", ["get", "rank"], 99] },   // bigger places first
          paint: { "text-color": DETAIL.text, "text-halo-color": DETAIL.halo, "text-halo-width": 1 } });

    // III. The white outline of the focus countries (globe maps) goes on top of the
    //      OpenStreetMap sea, so the coast is outlined too. It is kept at every zoom:
    //      the outline file is detailed (dissolved from the admin units), not Natural Earth.
    if (has("focus-outline")) map.moveLayer("focus-outline", before);
    //      Sea names likewise go above the OpenStreetMap sea, so they are not hidden under it.
    if (has("sea-labels"))    map.moveLayer("sea-labels", before);
  };
})();
