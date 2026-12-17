// ----------------------------------------------------------------------
// Hover highlight for the curved flows of maps 2-5 (map 1 has its own, cyan, copy):
// the flow under the mouse gets a white glow underneath and becomes a little
// thicker, and the other flows and arrowheads fade back until the mouse moves off.
// (White, not map 1's cyan: cyan hardly shows on the light-blue land of these maps.)
// On the swipe maps (4, 5) it works on both sides of the divider.
// Same file as shared/js/flow-highlight.js in GeoDIF_XCEPT and js/flow-highlight.js in GeoDIF_Slides.
//
// Use: give the "flows" and "heads" sources generateId: true (each flow and its arrowhead
// get the same number, as both lists are made in the same order), then
//   addFlowHighlight(map)          once the "flows" and "heads" layers are on the map
//   setFlowHover(id)               in the "flows" mousemove (e.features[0].id)
//   setFlowHover(null)             on mouseleave, or when a dot on top takes over
// ----------------------------------------------------------------------
const FLOW_HOVER = ["boolean", ["feature-state", "hover"], false];
const FADED = 0.3;                 // opacity of the other flows while one is highlighted
const highlightMaps = [];
let hoveredFlow = null;

function addFlowHighlight(m) {
  m.addLayer({
    id: "flow-highlight", type: "line", source: "flows",
    layout: { "line-cap": "round", "line-join": "round" },
    paint: {
      "line-color": "#ffffff",
      "line-width": ["case", FLOW_HOVER, 7, 0],
      "line-blur": 1,
      "line-opacity": ["case", FLOW_HOVER, 0.95, 0]
    }
  }, "flows");                                                // under the flow itself
  m.setPaintProperty("flows", "line-width", ["case", FLOW_HOVER, 2.4, 1.6]);   // hovered flow a bit thicker
  highlightMaps.push(m);
}

function setFlowHover(id) {
  if (id === hoveredFlow) return;
  highlightMaps.forEach(m => {
    ["flows", "heads"].forEach(source => {
      if (hoveredFlow !== null) m.setFeatureState({ source, id: hoveredFlow }, { hover: false });
      if (id !== null)          m.setFeatureState({ source, id },              { hover: true });
    });
    // fade the others while a flow is highlighted; back to normal when none is
    m.setPaintProperty("flows", "line-opacity", id === null ? 0.9 : ["case", FLOW_HOVER, 1, FADED]);
    m.setPaintProperty("heads", "icon-opacity", id === null ? 1   : ["case", FLOW_HOVER, 1, FADED]);
  });
  hoveredFlow = id;
}
