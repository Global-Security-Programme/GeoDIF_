"""
Builds data/outline.geojson: the country border that the globe map (map1) draws in white.

The outline is kept at every zoom, on top of the OpenStreetMap basemap
(shared/js/detail-basemap.js), so it has to be detailed: Natural Earth 1:50m was too
rough when zoomed in. Two ways to make it:

  1. From the country's own admin units (best): they are dissolved into one shape.
       python make_outline.py  <country>/data/<admin units>.geojson  <country>/data/outline.geojson  "<name>"
     e.g. CostaRica/data/cantons.geojson, Colombia/data/departments.geojson,
          Chile/data/regions.geojson, Jamaica/data/regions.geojson

  2. With no admin file: from Natural Earth 1:10m (world-atlas npm package:
     npm pack world-atlas@2, then package/countries-10m.json). Several names are merged
     into one outline, e.g. Somalia + Somaliland.
       python make_outline.py  --world countries-10m.json  <country>/data/outline.geojson  "<name>"  "Somalia,Somaliland"

Needs: pip install shapely
"""
import json, sys
from shapely.geometry import shape, mapping, Polygon, MultiPolygon
from shapely.ops import unary_union


def clean(geom):
    # outer rings only (drops slivers between units), no specks under ~1 km2, ~50 m simplification
    polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    polys = [Polygon(p.exterior) for p in polys if p.area > 1e-4]
    g = MultiPolygon(polys).simplify(0.0005, preserve_topology=True)
    return g if isinstance(g, MultiPolygon) else MultiPolygon([g])


def from_admin(path):
    units = [shape(f["geometry"]).buffer(0) for f in json.load(open(path, encoding="utf-8"))["features"]]
    # a tiny buffer out and back in closes the hairline gaps between neighbouring units
    return unary_union([u.buffer(0.0003) for u in units]).buffer(-0.0003)


def from_world_atlas(path, names):
    # decode the named countries from the world-atlas TopoJSON (Natural Earth 1:10m) and merge them
    topo = json.load(open(path, encoding="utf-8"))
    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]

    def arc(i):
        x = y = 0
        pts = []
        for dx, dy in topo["arcs"][i if i >= 0 else ~i]:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        return pts if i >= 0 else pts[::-1]

    def ring(ids):
        pts = []
        for i in ids:
            pts += arc(i)[1 if pts else 0:]
        return pts

    parts = []
    for g in topo["objects"]["countries"]["geometries"]:
        if g["properties"]["name"] in names:
            polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
            parts += [Polygon(ring(p[0])) for p in polys]
    return unary_union([p.buffer(0) for p in parts])


def rounded(x, nd=5):  # 5 decimals = about 1 m
    return [rounded(v, nd) for v in x] if isinstance(x, (list, tuple)) else round(x, nd)


if sys.argv[1] == "--world":
    _, _, world, OUT, NAME, NAMES = sys.argv
    geom = from_world_atlas(world, NAMES.split(","))
else:
    _, ADMIN, OUT, NAME = sys.argv
    geom = from_admin(ADMIN)

geom = clean(geom)
g = mapping(geom)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump({"type": "FeatureCollection",
               "features": [{"type": "Feature", "properties": {"name": NAME},
                             "geometry": {"type": g["type"], "coordinates": rounded(g["coordinates"])}}]},
              fh, separators=(",", ":"))
print(f"{OUT}: {NAME}, {len(geom.geoms)} parts, {sum(len(p.exterior.coords) for p in geom.geoms)} points")
