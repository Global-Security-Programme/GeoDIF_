// ----------------------------------------------------------------------
// Hover-box text, shared by the maps of every country (loaded from shared/js/info.js).
// Shows every column of the spreadsheet, with its column name in Title Case, in
// spreadsheet order. Coordinates are not in the map files, and fields
// starting with "_" are for the map itself (e.g. "_type" for colours).
// Empty cells are shown as "–".
// ----------------------------------------------------------------------
// Column names in Title Case: "Illicit flow type" -> "Illicit Flow Type".
// Small words stay lower case (unless first), units like "km" and acronyms like "IPM" are kept.
const SMALL_WORDS = ["a", "an", "and", "as", "at", "by", "for", "in", "of", "on", "or", "the", "to", "km"];
function titleCase(text) {
  return text.split(" ").map((w, i) => {
    if (w === w.toUpperCase() && /[A-Z]/.test(w)) return w;                 // IPM, PUB
    if (i > 0 && SMALL_WORDS.includes(w.toLowerCase())) return w.toLowerCase();
    return w.charAt(0).toUpperCase() + w.slice(1).toLowerCase();
  }).join(" ");
}

function infoHtml(title, p, skip = []) {
  const rows = Object.keys(p)
    .filter(k => !k.startsWith("_") && !skip.includes(k) && k !== "angle")
    .map(k => `<div><span class="label">${titleCase(k)}:</span> ${p[k] === "" || p[k] == null ? "–" : p[k]}</div>`);
  return `<b>${title}</b>` + rows.join("");
}

// One per data file: the title line, then all other columns.
// The seizures place column is "Seizure location" in Costa Rica and "Location" in Colombia:
// whichever the table has becomes the title.
const flowInfo     = p => infoHtml(`${p["From"] || "?"} &rarr; ${p["To"] || "?"}`, p, ["From", "To"]);
const locationInfo = p => infoHtml(p["Location"], p, ["Location"]);
const seizureInfo  = p => infoHtml(`Seizure: ${p["Seizure location"] || p["Location"]}`, p, ["Seizure location", "Location"]);
