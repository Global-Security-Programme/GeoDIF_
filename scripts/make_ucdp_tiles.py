# =====================================================================
# UCDP conflict layer for the web maps: vector tiles (PMTiles) for the heatmap
# Input : ucdp_events_2015_2025.csv, made by scripts/make_ucdp_events.R
# Output: shared/conflict/ucdp_events_2015_2025.pmtiles (one file, no server needed)
#
# The maps draw these events as a heatmap, like the Esri maps: one soft blob per event,
# recomputed at every zoom. To keep the file small, events closer than CLUSTER_PX screen
# pixels at a given zoom are stored once, with their number (point_count) as the heatmap
# weight, so no event is lost. From zoom 10 every event is stored on its own.
# Only the position is kept (no hover box on the maps).
#
# Needs tippecanoe (https://github.com/felt/tippecanoe): Linux, macOS or WSL.
# Use:  python scripts/make_ucdp_tiles.py path/to/ucdp_events_2015_2025.csv shared/conflict/
# Cite: Sundberg & Melander (2013), JPR 50(4); always state "UCDP GED 26.1"
# =====================================================================
import csv, json, subprocess, sys, tempfile
from pathlib import Path

# I. Settings ---------------------------------------------------------------
CLUSTER_PX  = 2      # events closer than this (screen pixels) are stored once, with their count
MAX_ZOOM    = 10     # zoom where every event is stored on its own

csvPath = Path(sys.argv[1])
outDir  = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(".")
outPath = outDir / "ucdp_events_2015_2025.pmtiles"

# II. CSV -> one GeoJSON feature per line ------------------------------------
tmp = Path(tempfile.mkdtemp()) / "events.geojsonl"
n = 0
with open(csvPath, newline="", encoding="utf-8") as f, open(tmp, "w", encoding="utf-8") as out:
    for r in csv.DictReader(f):
        if not r["lon"] or not r["lat"]:
            continue
        p = {}
        out.write(json.dumps({"type": "Feature", "properties": p,
                              "geometry": {"type": "Point",
                                           "coordinates": [float(r["lon"]), float(r["lat"])]}},
                             ensure_ascii=False) + "\n")
        n += 1
print(f"{n:,} events read")

# III. Tiles ---------------------------------------------------------------
subprocess.run([
    "tippecanoe", "-o", str(outPath), "--force",
    "-q", "-l", "events", "-P",                       # layer name; read the file in parallel
    "-Z0", f"-z{MAX_ZOOM}",
    "-r1",                                        # never drop events: merge them instead
    f"--cluster-distance={CLUSTER_PX}",
    f"--cluster-maxzoom={MAX_ZOOM - 1}",          # no merging at the last zoom
    "--no-tile-size-limit", "--no-feature-limit",
    "--attribution", '<a href="https://ucdp.uu.se/">UCDP GED 26.1</a>',
    "--name", "UCDP GED 26.1 events, 2015-2025",
    str(tmp)
], check=True)
print(f"Saved {outPath} ({outPath.stat().st_size / 1e6:.1f} MB)")
