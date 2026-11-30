"""
Turn CR_seizures.csv into costarica/data/seizures.geojson (the seizure points on the maps).

Every column is kept for the hover box, except longitude and latitude,
which become the point's position.

Run from the repo root:   python scripts/make_seizures.py
"""
import csv, json

SRC = "costarica/data/CR_seizures.csv"
OUT = "costarica/data/seizures.geojson"

features, skipped = [], []
with open(SRC, newline="", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        try:
            lon, lat = float(row["longitude"]), float(row["latitude"])
        except ValueError:
            skipped.append(row.get("ID_loc_uniq")); continue
        props = {k: (v or "").replace("\xa0", " ").strip() for k, v in row.items() if k not in ("longitude", "latitude")}
        props["flow_type"] = props["flow_type"].lower()
        features.append({"type": "Feature", "properties": props,
                         "geometry": {"type": "Point", "coordinates": [lon, lat]}})

with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": features}, f, ensure_ascii=False)
print(f"{len(features)} seizures written to {OUT}")
if skipped: print("Skipped (no coordinates):", skipped)
