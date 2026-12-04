// ------------------------------------------------------------------
// Detailed basemap for zoomed-in views, shared by all maps
//
// The Natural Earth countries file (1:50m) is too rough when zoomed in:
// coastlines become straight lines and ports end up "in the sea". So this
// script replaces its land and borders with OpenStreetMap data from
// OpenFreeMap (free, no API key), at every zoom: coastline, wetlands, rivers,
// roads, borders and, from zoom FROM-TO, town names.
//
// Use, once a map has loaded:   addDetailBasemap(map, COLORS.ocean);
// Other colours for one map:     addDetailBasemap(map, COLORS.ocean, { land: COLORS.land });
// ------------------------------------------------------------------
(function () {
  const FROM = 5.5;   // zoom where Natural Earth city names start fading into OpenStreetMap ones
  const TO   = 6.5;   // zoom where only OpenStreetMap names are left

  // Basemap colours (light blue land, as in the Esri maps)
  const DEFAULT = {
    land:    "#90aad8",
    wetland: "#7f98c6",
    road:    "rgba(255, 255, 255, 0.6)",
    border:  "#b98a96",
    text:    "#4a5a78",
    halo:    "rgba(255, 255, 255, 0.5)"
  };

  const TILES_URL   = "https://tiles.openfreemap.org/planet";
  const ATTRIBUTION = '<a href="https://openfreemap.org">OpenFreeMap</a> © <a href="https://www.openmaptiles.org/">OpenMapTiles</a> ' +
                      'Data from <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>';

  // Opacity that goes 0 -> max (fade in) or max -> 0 (fade out) between FROM and TO
  const fadeIn  = (max = 1) => ["interpolate", ["linear"], ["zoom"], FROM, 0, TO, max];
  const fadeOut = (max = 1) => ["interpolate", ["linear"], ["zoom"], FROM, max, TO, 0];

  window.addDetailBasemap = function (map, oceanColor, colors = {}) {
    const has = id => !!map.getLayer(id);
    const DETAIL = { ...DEFAULT, ...colors };   // default colours, unless the map gives its own

    // I. Hide the Natural Earth land and borders: OpenStreetMap is used at every zoom.
    //    The background becomes the land colour; the sea is drawn on top of it.
    map.setPaintProperty("ocean", "background-color", DETAIL.land);
    if (has("land"))    map.setLayoutProperty("land", "visibility", "none");
    if (has("borders")) map.setLayoutProperty("borders", "visibility", "none");

    // Natural Earth names and the country outline stay for the zoomed-out view,
    // and fade out when zooming in (OpenStreetMap town names take over)
    if (has("focus-outline")) map.setPaintProperty("focus-outline", "line-opacity", fadeOut());
    if (has("city-labels"))   map.setPaintProperty("city-labels", "text-opacity", fadeOut());
    if (has("city-dots"))     map.setPaintProperty("city-dots", "circle-opacity", fadeOut());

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

    add({ id: "osm-borders", type: "line", "source-layer": "boundary",
          filter: ["all", ["==", ["get", "admin_level"], 2], ["==", ["get", "maritime"], 0]],
          paint: { "line-color": DETAIL.border,
                   "line-width": ["interpolate", ["linear"], ["zoom"], 2, 0.6, 8, 1.2] } });

    add({ id: "osm-places", type: "symbol", "source-layer": "place", minzoom: FROM,
          filter: ["match", ["get", "class"], ["city", "town", "village"], true, false],
          layout: { "text-field": ["coalesce", ["get", "name:latin"], ["get", "name"]],
                    "text-font": ["LiberationSans-Regular"],                  // font stored in the repo
                    "text-size": ["match", ["get", "class"], "city", 14, "town", 12, 11] },
          paint: { "text-color": DETAIL.text, "text-halo-color": DETAIL.halo, "text-halo-width": 1,
                   "text-opacity": fadeIn() } });
  };
})();
