// ------------------------------------------------------------------
// UCDP conflict layer, shared by maps 2 and 5
//
// Like the Esri maps: conflict events are grouped into clusters that split
// as you zoom in. Each circle shows how many events it holds; zoomed in far
// enough (zoom 10+), every event is a small dot of its own.
// Data: shared/conflict/ucdp_events_2015_2025.pmtiles (one file, read in pieces
// by the browser, no server), made by scripts/make_ucdp_tiles.py.
// Needs ../../shared/vendor/pmtiles-4.5.0/pmtiles.js, loaded before this file.
//
// Use, once a map has loaded:   addConflictLayer(map, CONFLICT_URL, CONFLICT_RAMP, "country-labels");
// Show / hide:                  setConflictVisibility(map, true / false);
// A click on a cluster zooms in on it.
// ------------------------------------------------------------------
(function () {
  // The pmtiles:// address type, registered once for every map of the page
  if (window.pmtiles && !window.__pmtilesReady) {
    maplibregl.addProtocol("pmtiles", new pmtiles.Protocol().tile);
    window.__pmtilesReady = true;
  }

  // Layers that sit above the conflict circles: a click on one of them is theirs
  const ON_TOP = ["seizures", "locations", "locations-single", "flows", "heads"];

  const count = ["coalesce", ["get", "point_count"], 1];    // single events have no point_count

  window.addConflictLayer = function (map, url, ramp, before) {
    map.addSource("conflict", {
      type: "vector",
      url: "pmtiles://" + new URL(url, location.href).href,
      attribution: 'Conflict: <a href="https://ucdp.uu.se/">UCDP GED 26.1</a>'
    });

    // I. Circles: size and colour by number of events (5 classes, light -> dark brown)
    map.addLayer({
      id: "conflict", type: "circle", source: "conflict", "source-layer": "events",
      paint: {
        "circle-color": ["step", count, ramp[0], 10, ramp[1], 100, ramp[2], 1000, ramp[3], 5000, ramp[4]],
        // radius: one event 3 px (6 px when zoomed right in); groups 9 to 26 px by size
        "circle-radius": ["interpolate", ["linear"], ["zoom"],
                          9,  ["step", count, 3, 2, 9, 10, 12, 100, 16, 1000, 21, 5000, 26],
                          14, ["step", count, 6, 2, 9, 10, 12, 100, 16, 1000, 21, 5000, 26]],
        "circle-opacity": 0.85,
        "circle-stroke-color": "rgba(255, 255, 255, 0.8)",
        "circle-stroke-width": ["step", count, 0.6, 2, 1]
      }
    }, before);

    // II. Number of events in each cluster (e.g. "640", "2.1k")
    map.addLayer({
      id: "conflict-count", type: "symbol", source: "conflict", "source-layer": "events",
      filter: ["has", "point_count"],
      layout: {
        "text-field": ["get", "point_count_abbreviated"],
        "text-font": ["LiberationSans-Bold"],
        "text-size": ["step", count, 10, 100, 11, 1000, 12],
        "text-allow-overlap": true
      },
      paint: { "text-color": ["step", count, "#3b1d0a", 100, "#ffffff"] }
    }, before);

    // III. Click on a group to zoom in on it (no hover box: the circles speak for themselves)
    const covered = e => {
      const layers = ON_TOP.filter(id => map.getLayer(id));
      return layers.length && map.queryRenderedFeatures(e.point, { layers }).length > 0;
    };
    map.on("mousemove", "conflict", e => {
      if (!covered(e) && e.features[0].properties.point_count) map.getCanvas().style.cursor = "pointer";
    });
    map.on("mouseleave", "conflict", () => { map.getCanvas().style.cursor = ""; });
    map.on("click", "conflict", e => {
      if (covered(e) || !e.features[0].properties.point_count) return;
      map.easeTo({ center: e.features[0].geometry.coordinates, zoom: Math.min(map.getZoom() + 2, 10) });
    });
  };

  window.setConflictVisibility = function (map, visible) {
    ["conflict", "conflict-count"].forEach(id => {
      if (map.getLayer(id)) map.setLayoutProperty(id, "visibility", visible ? "visible" : "none");
    });
  };
})();
