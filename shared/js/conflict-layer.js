// ------------------------------------------------------------------
// UCDP conflict layer, shared by maps 2 and 5
//
// A heatmap of every UCDP event, like the Esri maps: each event adds a soft
// blob, and where blobs overlap the colour goes from grey to tan, brown and
// finally white (hotspots). It is recomputed at every zoom: zoomed out, blobs
// merge into large areas; zoomed in, they split into single events.
// Data: shared/conflict/ucdp_events_2015_2025.pmtiles (one file, read in pieces
// by the browser, no server), made by scripts/make_ucdp_tiles.py.
// Needs ../../shared/vendor/pmtiles-4.5.0/pmtiles.js, loaded before this file.
//
// Use, once a map has loaded:   addConflictLayer(map, CONFLICT_URL, CONFLICT_RAMP, "country-labels");
// Show / hide:                  setConflictVisibility(map, true / false);
// ------------------------------------------------------------------
(function () {
  // The pmtiles:// address type, registered once for every map of the page
  if (window.pmtiles && !window.__pmtilesReady) {
    maplibregl.addProtocol("pmtiles", new pmtiles.Protocol().tile);
    window.__pmtilesReady = true;
  }

  // ramp: 5 colours, from few events to hotspots, e.g. grey, grey-tan, tan, brown, white
  window.addConflictLayer = function (map, url, ramp, before) {
    map.addSource("conflict", {
      type: "vector",
      url: "pmtiles://" + new URL(url, location.href).href,
      attribution: 'Conflict: <a href="https://ucdp.uu.se/">UCDP GED 26.1</a>'
    });

    map.addLayer({
      id: "conflict", type: "heatmap", source: "conflict", "source-layer": "events",
      paint: {
        // Events stored together (very close at this zoom) count as many events
        "heatmap-weight": ["coalesce", ["get", "point_count"], 1],
        // Blob size in screen pixels: the same at every zoom, as in Esri
        "heatmap-radius": ["interpolate", ["linear"], ["zoom"], 2, 12, 5, 13, 9, 12],
        // How quickly overlapping blobs reach the hotspot colours (less when zoomed out,
        // where many more events fall on each pixel)
        "heatmap-intensity": ["interpolate", ["linear"], ["zoom"], 2, 0.025, 5, 0.05, 9, 0.2],
        "heatmap-opacity": 0.95,
        "heatmap-color": [
          "interpolate", ["linear"], ["heatmap-density"],
          0,    "rgba(168, 168, 168, 0)",
          0.015, "rgba(168, 168, 168, 0.45)",
          0.06,  ramp[0],      // grey: few events
          0.3,  ramp[1],
          0.55, ramp[2],      // tan
          0.8,  ramp[3],      // brown
          1,    ramp[4]       // white: hotspots
        ]
      }
    }, before);
  };

  window.setConflictVisibility = function (map, visible) {
    if (map.getLayer("conflict")) map.setLayoutProperty("conflict", "visibility", visible ? "visible" : "none");
  };
})();
