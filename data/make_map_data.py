"""
Turn the GeoDIF connections table (CSV) into a small GeoJSON file the web maps can read.

Usage (from the repo folder):
    python costa-rica/data/make_map_data.py costa-rica/data/CR_Unique_connections.csv costa-rica/data/connections_unique.geojson

Each row becomes one straight line from (from_lon, from_lat) to (to_lon, to_lat).
The map page bends it into an arc itself, so this file stays simple.
Rows without coordinates at both ends are skipped and listed on screen.
"""
import csv
import json
import sys

# Columns copied into the map (everything else, e.g. the long source texts, stays in the CSV)
KEEP = [
    "ID_conn", "flow_type", "flow_specific",
    "transportation_mode", "transportation_mode_specific",
    "from_location", "to_location",
    "from_location_actors", "source",
]

def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

def main(csv_path, out_path):
    features, skipped = [], []
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            a = (number(row["from_lon"]), number(row["from_lat"]))
            b = (number(row["to_lon"]), number(row["to_lat"]))
            if None in a or None in b:
                skipped.append(row["ID_conn"])
                continue
            props = {k: (row.get(k) or "").replace("\xa0", " ").strip() for k in KEEP}
            props["flow_type"] = props["flow_type"].lower()
            features.append({
                "type": "Feature",
                "properties": props,
                "geometry": {"type": "LineString", "coordinates": [list(a), list(b)]},
            })

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f, ensure_ascii=False)

    print(f"{len(features)} connections written to {out_path}")
    if skipped:
        print("Skipped (missing coordinates):", ", ".join(skipped))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
