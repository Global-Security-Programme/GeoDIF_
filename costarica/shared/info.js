// ----------------------------------------------------------------------
// Hover-box text, shared by all Costa Rica maps.
// Shows every column of the spreadsheet, with its own column name, in
// spreadsheet order. Coordinates are not in the map files, and fields
// starting with "_" are for the map itself (e.g. "_type" for colours).
// Empty cells are shown as "–".
// ----------------------------------------------------------------------
function infoHtml(title, p, skip = []) {
  const rows = Object.keys(p)
    .filter(k => !k.startsWith("_") && !skip.includes(k) && k !== "angle")
    .map(k => `<div><span class="label">${k}:</span> ${p[k] === "" || p[k] == null ? "–" : p[k]}</div>`);
  return `<b>${title}</b>` + rows.join("");
}

// One per data file: the title line, then all other columns
const flowInfo     = p => infoHtml(`${p["From"] || "?"} &rarr; ${p["To"] || "?"}`, p, ["From", "To"]);
const locationInfo = p => infoHtml(p["Location"], p, ["Location"]);
const seizureInfo  = p => infoHtml(`Seizure: ${p["Seizure location"]}`, p, ["Seizure location"]);
