"""
Build countries/colombia/data/departments.geojson for maps 4 and 5.

Joins the department indicators (Colombia_department_socioeco_data.csv:
Multidimensional Poverty Index "ipm" and Security and Justice "security")
to the department boundaries in the shapefile of the same name.

The shapefile is ~9.5 MB, too heavy for a web page, so the boundaries are
simplified. The simplification works on the shared borders (a "topology"),
so neighbouring departments still meet exactly: no gaps or overlaps.

Also prints natural breaks (Jenks, 5 classes) for both indicators,
the class limits used in the maps' legends.

Run from the repo root:   python scripts/make_departments_colombia.py
Needs: pyshp, shapely, topojson   (uv pip install pyshp shapely topojson)
"""
import csv
import json
import unicodedata

import shapefile                 # pyshp
import topojson
from shapely.geometry import shape, mapping

SRC        = "countries/colombia/data/src/Colombia_department_socioeco_data"   # .shp/.dbf/.csv
OUT        = "countries/colombia/data/departments.geojson"
TOLERANCE  = 0.004   # degrees (~400 m): simplification strength; smaller = more detail, bigger file

# I. Helpers ---------------------------------------------------------------
def key(name):
    """Compare names without accents or capitals: 'Bogotá D.C.' == 'bogota d.c.'."""
    return unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower().strip()

def jenks(values, classes=5):
    """Natural breaks (Jenks): the class limits that keep each class as uniform as possible.
    Returns the values where classes 2..n start (len = classes - 1)."""
    v = sorted(values); n = len(v)
    # cost[i][j] = best total within-class variance for the first i values in j classes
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

# II. Indicators (the CSV is the source for the numbers) ---------------------
values = {}
with open(SRC + ".csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        values[key(r["department"])] = {"department": r["department"],
                                         "ipm": float(r["ipm"]), "security": float(r["security"])}

# III. Boundaries, joined by name ---------------------------------------------
reader = shapefile.Reader(SRC, encoding="utf-8")
features, missing = [], []
for rec, shp in zip(reader.records(), reader.shapes()):
    k = key(rec["department"])
    if k not in values:
        missing.append(rec["department"]); continue
    features.append({"type": "Feature", "properties": values.pop(k),
                     "geometry": shp.__geo_interface__})
if missing:
    print("In the shapefile but not in the CSV:", missing)
if values:
    print("In the CSV but not in the shapefile:", [v["department"] for v in values.values()])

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
                "properties": {k: f["properties"][k] for k in ("department", "ipm", "security")},
                "geometry": {"type": g["type"], "coordinates": rounded(json.loads(json.dumps(g["coordinates"])))}})

with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": out}, f, ensure_ascii=False, separators=(",", ":"))
print(f"wrote {len(out)} departments to {OUT}")

# V. Class limits for the legends ----------------------------------------------
for field in ("ipm", "security"):
    vals = [f["properties"][field] for f in out]
    print(f"{field}: min {min(vals)}  breaks {jenks(vals)}  max {max(vals)}")
