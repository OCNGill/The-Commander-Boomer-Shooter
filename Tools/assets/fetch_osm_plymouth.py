#!/usr/bin/env python3
"""
fetch_osm_plymouth.py — REAL Plymouth MA map vectors from OpenStreetMap (ODbL).

Queries the Overpass API for the Plymouth harbor/downtown district bounding box and
extracts: road centerlines, building footprints, water/coastline, parks. Outputs
local-metric JSON (meters, origin at district center) ready for Blender/UE layout.

Verified: Plymouth city relation = 135061 (admin_level 8). UA header REQUIRED
(overpass-api.de WAF returns 406 on bare curl).

Usage: python fetch_osm_plymouth.py [--bbox S,W,N,E]
Default bbox: Plymouth harbor district ~ 41.950,-70.674,41.968,-70.648 (~2km x 2.2km)
"""
import json
import math
import sys
import time
import urllib.request
import urllib.parse
from pathlib import Path

OVERPASS_MIRRORS = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
)
UA = "GillsystemsBoomerShooter/1.0 (OSM extract for game map; contact: stephenpatrickgill@gmail.com)"
OUT = Path(__file__).resolve().parent / "staging" / "osm_plymouth"

# Plymouth MA harbor district: Water St, Mayflower II berth, Town Row, Burial Hill edge
DEFAULT_BBOX = (41.950, -70.674, 41.968, -70.648)  # S, W, N, E

QUERY_ROADS = """[out:json][timeout:90];
way["highway"~"^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|pedestrian)$"]({bbox});
out body geom;"""

QUERY_WATER = """[out:json][timeout:90];
(
  way["natural"="water"]({bbox});
  way["waterway"~"^(riverbank|dock|canal)$"]({bbox});
);
out body geom;"""

QUERY_BUILDINGS = """[out:json][timeout:120];
way["building"]({bbox});
out body geom;"""

QUERY_PARKS = """[out:json][timeout:60];
way["leisure"="park"]({bbox});
out body geom;"""


def overpass(query: str, retries: int = 3):
    data = urllib.parse.urlencode({"data": query}).encode("utf-8")
    last = None
    for i in range(retries):
        mirror = OVERPASS_MIRRORS[i % len(OVERPASS_MIRRORS)]
        try:
            req = urllib.request.Request(mirror, data=data, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            last = e
            print(f"  retry {i+1}/{retries} ({mirror.split('//')[1].split('/')[0]}) after {e}", flush=True)
            time.sleep(15 * (i + 1))
    raise RuntimeError(f"overpass failed: {last}")


def main():
    bbox = DEFAULT_BBOX
    if "--bbox" in sys.argv:
        s, w, n, e = [float(x) for x in sys.argv[sys.argv.index("--bbox") + 1].split(",")]
        bbox = (s, w, n, e)
    OUT.mkdir(parents=True, exist_ok=True)

    lat0 = (bbox[0] + bbox[2]) / 2.0
    lon0 = (bbox[1] + bbox[3]) / 2.0
    m_per_deg_lat = 110540.0
    m_per_deg_lon = 111320.0 * math.cos(math.radians(lat0))

    def to_local(lat, lon):
        return (round((lon - lon0) * m_per_deg_lon, 2), round((lat - lat0) * m_per_deg_lat, 2))

    bstr = f"{bbox[0]},{bbox[1]},{bbox[2]},{bbox[3]}"
    print(f"querying roads bbox={bbox} ...", flush=True)
    elements = overpass(QUERY_ROADS.format(bbox=bstr)).get("elements", [])
    print(f"  {len(elements)} road ways", flush=True)
    for label, qkey in (("water", QUERY_WATER), ("parks", QUERY_PARKS)):
        print(f"querying {label} ...", flush=True)
        try:
            more = overpass(qkey.format(bbox=bstr)).get("elements", [])
            print(f"  {len(more)} {label} ways", flush=True)
            elements += more
        except Exception as e:
            print(f"  !! {label} query failed: {e}", flush=True)

    roads, buildings_q, water, parks = [], [], [], []
    # second pass for buildings (heavier query, separate to stay under timeout)
    print("querying buildings ...", flush=True)
    try:
        bdata = overpass(QUERY_BUILDINGS.format(bbox=bstr))
        belements = bdata.get("elements", [])
        print(f"  {len(belements)} building ways", flush=True)
    except Exception as e:
        print(f"  !! buildings query failed: {e}", flush=True)
        belements = []

    for el in elements:
        geom = el.get("geometry") or []
        pts = [to_local(g["lat"], g["lon"]) for g in geom]
        tags = el.get("tags", {})
        if not pts:
            continue
        if el["type"] == "way" and "highway" in tags:
            roads.append({"id": el["id"], "type": tags.get("highway"),
                          "name": tags.get("name", ""), "pts": pts})
        elif el["type"] == "way" and tags.get("natural") == "water":
            water.append({"id": el["id"], "name": tags.get("name", ""), "pts": pts + [pts[0]]})
        elif el["type"] == "way" and tags.get("waterway") in ("riverbank", "dock", "canal"):
            water.append({"id": el["id"], "name": tags.get("name", ""), "pts": pts + [pts[0]]})
        elif el["type"] == "way" and tags.get("leisure") == "park":
            parks.append({"id": el["id"], "name": tags.get("name", ""), "pts": pts + [pts[0]]})

    for el in belements:
        geom = el.get("geometry") or []
        pts = [to_local(g["lat"], g["lon"]) for g in geom]
        if len(pts) < 3:
            continue
        tags = el.get("tags", {})
        buildings_q.append({"id": el["id"],
                            "levels": tags.get("building:levels", ""),
                            "name": tags.get("name", ""),
                            "pts": pts + [pts[0]]})

    result = {
        "source": "OpenStreetMap contributors (ODbL)",
        "bbox": bbox,
        "origin": {"lat": lat0, "lon": lon0},
        "units": "meters (local equirectangular)",
        "roads": roads,
        "buildings": buildings_q,
        "water": water,
        "parks": parks,
    }
    (OUT / "plymouth_district.json").write_text(json.dumps(result), encoding="utf-8")
    stats = {
        "roads": len(roads), "buildings": len(buildings_q),
        "water": len(water), "parks": len(parks),
        "road_km": round(sum(_len(r["pts"]) for r in roads) / 1000.0, 2),
    }
    (OUT / "stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(f"SAVED {OUT/'plymouth_district.json'}", flush=True)
    print(f"STATS {json.dumps(stats)}", flush=True)


def _len(pts):
    total = 0.0
    for a, b in zip(pts, pts[1:]):
        total += math.hypot(b[0] - a[0], b[1] - a[1])
    return total


if __name__ == "__main__":
    main()
