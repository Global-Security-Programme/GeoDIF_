"""
Build countries/costarica/data/cantons.geojson for maps 4 and 5.

Joins the canton indicators (canton_map.csv: Multidimensional Poverty Index
and Public Safety Index) to Costa Rica's canton boundaries.

Boundaries: geoBoundaries gbOpen, CRI ADM2 (cantons), simplified version.
That file still has 83 cantons: it predates Monteverde (canton since 2021,
split off from Puntarenas). So we cut the old Monte Verde district (ADM3)
out of Puntarenas and add it back as its own canton -> 84 cantons, as in the CSV.

Run from the repo root:   python scripts/make_cantons_costarica.py
Needs: shapely  (uv pip install shapely)
"""
import csv, json, unicodedata
from shapely import set_precision
from shapely.geometry import shape, mapping, MultiPolygon, Polygon

SRC        = "countries/costarica/data/src/"
CANTONS    = SRC + "geoBoundaries-CRI-ADM2_simplified.geojson"
MONTEVERDE = SRC + "geoBoundaries-CRI-ADM3_MonteVerde.geojson"
VALUES     = "countries/costarica/data/canton_map.csv"
OUT        = "countries/costarica/data/cantons.geojson"

# I. Helpers ---------------------------------------------------------------
def key(name):
    """Compare names without accents or capitals: 'Río Cuarto' == 'rio cuarto'."""
    return unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower().strip()

FIX_NAMES = {"palmeras": "palmares"}   # spelling mistake in geoBoundaries

def clean(geom):
    """Round to ~10 m (keeps the file small) and keep only the polygon parts
    (cutting shapes can leave stray lines or points behind)."""
    geom = set_precision(geom, 0.0001)
    parts = [geom] if isinstance(geom, Polygon) else [g for g in getattr(geom, "geoms", []) if isinstance(g, (Polygon, MultiPolygon))]
    polys = [p for g in parts for p in (g.geoms if isinstance(g, MultiPolygon) else [g])]
    return polys[0] if len(polys) == 1 else MultiPolygon(polys)

# II. Read the indicator values -------------------------------------------
with open(VALUES, encoding="utf-8-sig") as f:
    rows = {key(r["canton"]): r for r in csv.DictReader(f)}

# III. Boundaries, with Monteverde split from Puntarenas -------------------
shapes = {}
for f in json.load(open(CANTONS, encoding="utf-8"))["features"]:
    k = key(f["properties"]["shapeName"])
    shapes[FIX_NAMES.get(k, k)] = shape(f["geometry"])

mv = shape(json.load(open(MONTEVERDE, encoding="utf-8"))["features"][0]["geometry"])
shapes["puntarenas"] = shapes["puntarenas"].difference(mv)
shapes["monteverde"] = mv

# IV. Join and write --------------------------------------------------------
missing = set(rows) ^ set(shapes)
assert not missing, f"names that do not match: {missing}"

features = []
for k, r in rows.items():
    features.append({
        "type": "Feature",
        "properties": {
            "id":     int(r["ID"]),
            "canton": r["canton"],
            "ipm":    round(float(r["Multidimnesional Poverty Index"]), 4),
            "pub":    round(float(r["Public Safety Index"]), 4),
        },
        "geometry": mapping(clean(shapes[k])),
    })

with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"type": "FeatureCollection", "features": features}, f, ensure_ascii=False, separators=(",", ":"))
print(f"wrote {len(features)} cantons to {OUT}")
