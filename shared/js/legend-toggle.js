// ----------------------------------------------------------------------
// Minimize / expand button for the legend, shared by all maps
// (loaded from shared/js/legend-toggle.js).
// Each map calls addLegendToggle() once, right after buildLegend().
// Minimized: the legend shrinks to a small "Legend" bar. The layers that
// were switched on or off stay as they were.
// ----------------------------------------------------------------------
function addLegendToggle() {
  const legend = document.getElementById("legend");

  const style = document.createElement("style");
  style.textContent = `
    #legend-toggle {
      position: absolute; top: 7px; right: 7px; width: 24px; height: 24px; padding: 0;
      display: flex; align-items: center; justify-content: center;
      background: transparent; color: #cccccc; border: 0; border-radius: 4px; cursor: pointer;
    }
    #legend-toggle:hover { background: #444444; color: #ffffff; }
    #legend-toggle:focus-visible { outline: 2px solid #ffffff; }
    #legend-toggle .bar-title { display: none; }

    /* Minimized: hide everything except the button, which becomes the whole bar */
    #legend.minimized { padding: 0; min-width: 0; }
    #legend.minimized > :not(#legend-toggle) { display: none; }
    #legend.minimized #legend-toggle {
      position: static; width: auto; height: auto; padding: 9px 12px; gap: 10px; border-radius: 6px;
    }
    #legend.minimized .bar-title {
      display: inline; font-size: 11px; font-weight: bold; letter-spacing: .08em; text-transform: uppercase;
    }`;
  document.head.appendChild(style);

  // The arrow points down (minimize) or up (expand)
  const arrow = d => `<svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor"
    stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
  const DOWN = arrow("M2 4l4 4 4-4"), UP = arrow("M2 8l4-4 4 4");

  const button = document.createElement("button");
  button.id = "legend-toggle";
  button.type = "button";

  function update() {
    const minimized = legend.classList.contains("minimized");
    button.innerHTML = `<span class="bar-title">Legend</span>${minimized ? UP : DOWN}`;
    button.title = minimized ? "Expand legend" : "Minimize legend";
    button.setAttribute("aria-label", button.title);
    button.setAttribute("aria-expanded", String(!minimized));
  }
  button.onclick = () => { legend.classList.toggle("minimized"); update(); };

  update();
  legend.appendChild(button);
}
