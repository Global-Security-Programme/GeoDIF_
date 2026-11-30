"""
Turn the three GeoDIF spreadsheets for Costa Rica into the GeoJSON files the maps read.

  CR_Unique_connections.csv  -> connections_unique.geojson   (flows: maps 1, 2, 3, 4, 5)
  CR_locations.xlsx          -> locations.geojson            (locations: map 2)
  CR_seizures.xlsx           -> seizures.geojson             (seizures: maps 3, 4, 5)

Every column is kept for the hover boxes, with the spreadsheet's own column
names, except the coordinates (they become the position on the map).
One extra field, "_type", is the flow type in lower case: the maps colour by it.

Run from the repo root:   python scripts/make_map_data.py
Needs: openpyxl  (uv pip install openpyxl)
"""
import csv
import json
import openpyxl

DATA = "costarica/data/"

# I. Helpers ---------------------------------------------------------------
def read_csv(path):
    """CSV as a list of dicts. Works for UTF-8 files and for Excel's Windows encoding."""
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252")
    rows = [r for r in csv.DictReader(text.splitlines()) if any((v or "").strip() for v in r.values())]
    return [{k.strip(): v for k, v in r.items()} for r in rows]

def read_table(path):
    return read_csv(path) if path.lower().endswith(".csv") else read_xlsx(path)

def read_xlsx(path):
    """First sheet as a list of dicts, skipping empty rows."""
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True).active
    rows = [r for r in ws.iter_rows(values_only=True) if any(v not in (None, "") for v in r)]
    header = [str(h).strip() for h in rows[0]]
    return [dict(zip(header, r)) for r in rows[1:]]

YES_NO_COLUMNS = {"Within 50 km of a border", "Within 100 km of a border"}

def clean(col, value):
    """Text for the hover box: no hard spaces, 0/1 shown as No/Yes, empty -> ''."""
    if value is None:
        return ""
    if col in YES_NO_COLUMNS and str(value).strip() in ("0", "1"):
        return "Yes" if str(value).strip() == "1" else "No"
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).replace("\xa0", " ").strip()

def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

def write(features, name):
    with open(DATA + name, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f, ensure_ascii=False)
    print(f"{len(features):4d} features -> {DATA + name}")

# II. Points: locations and seizures ---------------------------------------
def points(xlsx, out):
    features, skipped = [], []
    for row in read_table(DATA + xlsx):
        lon, lat = number(row.get("longitude")), number(row.get("latitude"))
        if None in (lon, lat):
            skipped.append(row); continue
        props = {k: clean(k, v) for k, v in row.items() if k not in ("longitude", "latitude")}
        props["_type"] = props.get("Illicit flow type", "").lower()
        features.append({"type": "Feature", "properties": props,
                         "geometry": {"type": "Point", "coordinates": [lon, lat]}})
    write(features, out)
    if skipped:
        print("     skipped (no coordinates):", [clean("", next(iter(r.values()))) for r in skipped])

# III. Lines: connections ----------------------------------------------------
COORDS = ("From_latitude", "From_longitude", "To_latitude", "To_longitude")

def connections(xlsx, out):
    features, skipped = [], []
    for row in read_table(DATA + xlsx):
        a = (number(row["From_longitude"]), number(row["From_latitude"]))
        b = (number(row["To_longitude"]), number(row["To_latitude"]))
        if None in a or None in b:
            skipped.append(f'{clean("", row["From"])} -> {clean("", row["To"])}'); continue
        props = {k: clean(k, v) for k, v in row.items() if k not in COORDS}
        props["_type"] = props["Illicit flow type"].lower()
        features.append({"type": "Feature", "properties": props,
                         "geometry": {"type": "LineString", "coordinates": [list(a), list(b)]}})
    write(features, out)
    if skipped:
        print("     skipped (missing coordinates):", "; ".join(skipped))

if __name__ == "__main__":
    connections("CR_Unique_connections.csv", "connections_unique.geojson")
    points("CR_locations.xlsx", "locations.geojson")
    points("CR_seizures.xlsx", "seizures.geojson")
