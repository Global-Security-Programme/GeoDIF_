"""
Build Jamaica/data/regions.geojson (the 14 parishes) for maps 4 and 5.
Same method as scripts/make_regions_chile.py.

Joins the parish indicators (Jamaica_department_socioeco_data.csv: "mpi" and
"security") to the parish boundaries in the shapefile of the same name.

The boundaries are made lighter for the web page:
  1. tiny islets (smaller than MIN_AREA) are dropped;
  2. the boundaries are simplified along the shared borders (a "topology"),
     so neighbouring parishes still meet exactly: no gaps or overlaps.

Also prints natural breaks (Jenks, 5 classes) for both indicators,
the class limits used in the maps' legends.

Run from the repo root:   python scripts/make_parishes_jamaica.py
Needs: pyshp, shapely, topojson   (uv pip install pyshp shapely topojson)
"""
import csv
import json
import unicodedata

import shapefile                 # pyshp
import topojson
from shapely.geometry import shape, mapping, MultiPolygon

SRC        = "Jamaica/data/Jamaica_department_socioeco_data"   # .shp/.dbf/.csv
OUT        = "Jamaica/data/regions.geojson"
TOLERANCE  = 0.002   # degrees (~200 m): simplification strength; smaller = more detail, bigger file
MIN_AREA   = 0.00005 # square degrees (~0.6 km²): smaller islets are dropped

# I. Helpers ---------------------------------------------------------------
def key(name):
    """Compare names without accents or capitals: 'Saint Ann' == 'saint ann'."""
    return unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower().strip()

def jenks(values, classes=5):
    """Natural breaks (Jenks): the class limits that keep each class as uniform as possible.
    Returns the values where classes 2..n start (len = classes - 1)."""
    v = sorted(values); n = len(v)
    INF = float("inf")
    cost = [[INF] * (classes + 1) for _ in range(n + 1)]
    cut = [[0] * (classes + 1) for _ in range(n + 1)]
    cost[0][0] = 0
    def ssd(a, b):                     # sum of squared deviations of v[a:b]
        seg = v[a:b]; m = sum(seg) / len(seg)
        return sum((x - m) ** 2 for x in seg)
    for i in range(1, n + 1):
        for j in range(1, min(classes, i) + 1):
            for k in range(j - 1, i):
                c = cost[k][j - 1] + ssd(k, i)
                if c < cost[i][j]:
                    cost[i][j], cut[i][j] = c, k
    starts, i = [], n
    for j in range(classes, 1, -1):
        i = cut[i][j]; starts.append(v[i])
    return sorted(starts)

def drop_small_islands(geom):
    """Keep the polygons of a region bigger than MIN_AREA (always keep the biggest one)."""
    parts = list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]
    biggest = max(parts, key=lambda p: p.area)
    kept = [p for p in parts if p.area >= MIN_AREA or p is biggest]
    return kept[0] if len(kept) == 1 else MultiPolygon(kept)

# II. Indicators (the CSV is the source for the numbers) ---------------------
values = {}
with open(SRC + ".csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        values[key(r["region"])] = {"region": r["region"],
                                     "mpi": round(float(r["mpi"]), 1),
                                     "security": round(float(r["security"]), 1)}

# III. Boundaries, joined by name ---------------------------------------------
reader = shapefile.Reader(SRC, encoding="utf-8")
features, missing = [], []
for rec, shp in zip(reader.records(), reader.shapes()):
    k = key(rec["region"])
    if k not in values:
        missing.append(rec["region"]); continue
    geom = drop_small_islands(shape(shp.__geo_interface__).buffer(0))
    features.append({"type": "Feature", "properties": values.pop(k), "geometry": mapping(geom)})
if missing:
    print("In the shapefile but not in the CSV:", missing)
if values:
    print("In the CSV but not in the shapefile:", [v["region"] for v in values.values()])

# IV. Simplify along shared borders, then save ---------------------------------
fc = {"type": "FeatureCollection", "features": features}
topo = topojson.Topology(fc, prequantize=False, toposimplify=TOLERANCE)
simple = json.loads(topo.to_geojson())

def rounded(coords):
    """Round coordinates to 4 decimals (~10 m) to keep the file small."""
    if isinstance(coords[0], (int, float)):
        return [round(coords[0], 4), round(coords[1], 4)]
    return [rounded(c) for c in coords]

out = []
for f in simple["features"]:
    g = mapping(shape(f["geometry"]))
    out.append({"type": "Feature",
                "properties": {k: f["properties"][k] for k in ("region", "mpi", "security")},
                "geometry": {"type": g["type"], "coordinates": rounded(json.loads(json.dumps(g["coordinates"])))}})

with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": out}, f, ensure_ascii=False, separators=(",", ":"))
print(f"wrote {len(out)} parishes to {OUT}")

# V. Class limits for the legends ----------------------------------------------
for field in ("mpi", "security"):
    vals = [f["properties"][field] for f in out]
    print(f"{field}: min {min(vals)}  breaks {jenks(vals)}  max {max(vals)}")
