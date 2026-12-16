"""
Turn a country's three GeoDIF tables into the GeoJSON files its maps read.

  <connections table> -> connections_unique.geojson   (flows: maps 1-5)
  <locations table>   -> locations.geojson            (locations: maps 2, 5)
  <seizures table>    -> seizures.geojson             (seizures: maps 3-5)

Every column is kept for the hover boxes, with the spreadsheet's own column
names, except the coordinates (they become the position on the map).
Extra fields, for the maps only (not shown in the hover boxes):
  "_type"  = the flow type in lower case: the maps colour by it.
             A flow with two types ("weapons, drugs" or "drugs; weapons") becomes
             one line per type, so each is coloured and filtered with its own type.
  "_level" (flows only) = "national" if BOTH ends of the flow are places with
             "insufficient geographical accuracy", otherwise "subnational"
             (two precise places, or one precise place and one imprecise).
             The ends are looked up by name ("From"/"To" = "Location", case and spaces
             ignored) in the "levels" table: the full locations table, stars included.
             A name missing from that table counts as imprecise if it is a bare place
             name with no comma (a country, e.g. "Panama" or "Aruba"), and as precise
             otherwise (e.g. "Golfito, Costa Rica" or "9 NM Aruba").
             Costa Rica instead uses its own "From/To Geographic Level" columns:
             national only if BOTH are "country" ("levels": "columns" below).

Run from the repo root, naming the country folder:
    python scripts/make_map_data.py costarica
    python scripts/make_map_data.py colombia
    python scripts/make_map_data.py chile
    python scripts/make_map_data.py jamaica
Needs: openpyxl, only for .xlsx tables  (uv pip install openpyxl)

To add a country: put its tables in <Country>/data/ and add one entry to COUNTRIES.
"""
import csv
import json
import sys

# I. Countries: the three input tables of each (.csv or .xlsx) ---------------
COUNTRIES = {
    "CostaRica": {"connections": "CR_Unique_connections.csv",
                  "locations":   "CR_locations.xlsx",
                  "levels":      "columns",        # "_level" from From/To Geographic Level
                  "seizures":    "CR_seizures.xlsx"},
    "Colombia":  {"connections": "Colombia_map_unique_connections.csv",
                  "locations":   "Colombia_map_locations(noStars).csv",   # drawn on the maps
                  "levels":      "Colombia_map_locations.csv",            # all locations, for "_level"
                  "seizures":    "Colombia_map_seizures.csv"},
    "Chile":     {"connections": "Chile_map_unique_connections.csv",
                  "locations":   "Chile_map_locations(noStars).csv",      # drawn on the maps
                  "levels":      "Chile_map_locations.csv",               # all locations, for "_level"
                  "seizures":    "Chile_map_seizures.csv"},
    "Jamaica":   {"connections": "Jamaica_map_unique_connections.csv",
                  "locations":   "Jamaica_map_locations(noStars).csv",    # drawn on the maps
                  "levels":      "Jamaica_map_locations.csv",             # all locations, for "_level"
                  "seizures":    "Jamaica_map_seizures.csv"},
}

# II. Helpers ----------------------------------------------------------------
def read_csv(path):
    """CSV as a list of dicts. Works for UTF-8 files and for Excel's Windows encoding."""
    raw = open(path, "rb").read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252")
    rows = [r for r in csv.DictReader(text.splitlines()) if any((v or "").strip() for v in r.values())]
    return [{column_name(k): v for k, v in r.items() if column_name(k)} for r in rows]

def column_name(name):
    """Column name as the maps expect it. Tables saved from R (write.csv) write
    "Location.type" for "Location type" and add an unnamed row-number column:
    dots become spaces, and the unnamed column is dropped (empty name)."""
    return (name or "").strip().replace(".", " ")

def read_xlsx(path):
    """First sheet as a list of dicts, skipping empty rows."""
    import openpyxl
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True).active
    rows = [r for r in ws.iter_rows(values_only=True) if any(v not in (None, "") for v in r)]
    header = [str(h).strip() for h in rows[0]]
    return [dict(zip(header, r)) for r in rows[1:]]

def read_table(path):
    return read_csv(path) if path.lower().endswith(".csv") else read_xlsx(path)

YES_NO_COLUMNS = {"Within 50 km of a border", "Within 100 km of a border"}

def clean(col, value):
    """Text for the hover box: no hard spaces, 0/1 shown as No/Yes, empty or R's "NA" -> ''."""
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    value = str(value).replace("\xa0", " ").strip()
    if value == "NA":
        return ""
    if col in YES_NO_COLUMNS and value in ("0", "1"):
        return "Yes" if value == "1" else "No"
    return value

def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

def get(row, name):
    """Column value, ignoring upper/lower case in the column name
    (Colombia writes from_latitude and From_longitude, Costa Rica From_latitude)."""
    for k, v in row.items():
        if k.lower() == name.lower():
            return v
    return None

def write(features, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f, ensure_ascii=False)
    print(f"{len(features):4d} features -> {path}")

# III. Points: locations and seizures ----------------------------------------
def points(src, out):
    features, skipped = [], []
    for row in read_table(src):
        lon, lat = number(get(row, "longitude")), number(get(row, "latitude"))
        if None in (lon, lat):
            skipped.append(row); continue
        props = {k: clean(k, v) for k, v in row.items() if k.lower() not in ("longitude", "latitude")}
        props["_type"] = props.get("Illicit flow type", "").lower()
        features.append({"type": "Feature", "properties": props,
                         "geometry": {"type": "Point", "coordinates": [lon, lat]}})
    write(features, out)
    if skipped:
        print("     skipped (no coordinates):", [clean("", next(iter(r.values()))) for r in skipped])

# IV. Lines: connections -------------------------------------------------------
COORDS = ("from_latitude", "from_longitude", "to_latitude", "to_longitude")
APPROX = "insufficient geographical accuracy"

def name_key(value):
    """Place name for matching From/To with Location: lower case, single spaces."""
    return " ".join(clean("", value).lower().split())

class LevelColumns:
    """National only if both "From Geographic Level" and "To Geographic Level" are "country"."""
    def national(self, props):
        return all(clean("", props.get(f"{e} Geographic Level")).lower() == "country" for e in ("From", "To"))
    guessed = ()

class Levels:
    """Tells whether a place is imprecise ("insufficient geographical accuracy")."""
    def __init__(self, locations_src):
        rows = read_table(locations_src)
        self.approx = {name_key(r.get("Location")) for r in rows if APPROX in clean("", r.get("Location type")).lower()}
        self.known = {name_key(r.get("Location")) for r in rows}
        self.guessed = set()                     # names not in the table (reported at the end)
    def national(self, props):
        return self.imprecise(props["From"]) and self.imprecise(props["To"])
    def imprecise(self, name):
        key = name_key(name)
        if key in self.known:
            return key in self.approx
        self.guessed.add(clean("", name))
        return "," not in key and not key[:1].isdigit()   # bare name (a country) = imprecise

def connections(src, out, levels=None):
    features, skipped = [], []
    for row in read_table(src):
        a = (number(get(row, "From_longitude")), number(get(row, "From_latitude")))
        b = (number(get(row, "To_longitude")), number(get(row, "To_latitude")))
        if None in a or None in b:
            skipped.append(f'{clean("", row["From"])} -> {clean("", row["To"])}'); continue
        props = {k: clean(k, v) for k, v in row.items() if k.lower() not in COORDS}
        if levels:
            props["_level"] = "national" if levels.national(props) else "subnational"
        types = [t.strip() for t in props["Illicit flow type"].lower().replace(";", ",").split(",") if t.strip()]
        for t in types or [""]:                          # one line per flow type
            features.append({"type": "Feature", "properties": {**props, "_type": t},
                             "geometry": {"type": "LineString", "coordinates": [list(a), list(b)]}})
    write(features, out)
    if levels:
        n = [f["properties"]["_level"] for f in features]
        print(f"     national: {n.count('national')}, subnational: {n.count('subnational')}")
        if levels.guessed:
            print("     not in the locations table (bare name = imprecise, otherwise precise):",
                  "; ".join(sorted(levels.guessed)))
    if skipped:
        print("     skipped (missing coordinates):", "; ".join(skipped))

# V. Run ----------------------------------------------------------------------
if __name__ == "__main__":
    names = {c.lower(): c for c in COUNTRIES}               # "chile" or "Chile" both work
    if len(sys.argv) != 2 or sys.argv[1].lower() not in names:
        sys.exit("Usage: python scripts/make_map_data.py <country>   (one of: " + ", ".join(COUNTRIES) + ")")
    country = names[sys.argv[1].lower()]
    files = COUNTRIES[country]
    data = f"{country}/data/"
    # "_level": from the full locations table (Colombia) or from the Geographic Level columns (Costa Rica)
    levels = (LevelColumns() if files.get("levels") == "columns"
              else Levels(data + files["levels"]) if "levels" in files else None)
    connections(data + files["connections"], data + "connections_unique.geojson", levels)
    points(data + files["locations"], data + "locations.geojson")
    points(data + files["seizures"], data + "seizures.geojson")
