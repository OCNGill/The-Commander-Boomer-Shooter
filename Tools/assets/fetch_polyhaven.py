#!/usr/bin/env python3
"""
fetch_polyhaven.py — CC0 asset acquisition for The Commander Boomer Shooter.

Pulls realistic PBR textures + HDRIs from the Poly Haven public API (free, keyless,
CC0 — assets need no attribution; we credit Poly Haven in the manifest anyway).

Downloads land in Tools/assets/staging/polyhaven/<slug>/ with md5 verification.
Manifest: Tools/assets/staging/polyhaven/MANIFEST.json (slug, category, files, md5, size).

Usage:
  python fetch_polyhaven.py list            # show curated targets, exit
  python fetch_polyhaven.py fetch           # download everything missing
  python fetch_polyhaven.py fetch --only asphalt_02,concrete_wall_02
"""
import json
import hashlib
import sys
import time
import urllib.request
import urllib.parse
from pathlib import Path

API = "https://api.polyhaven.com"
UA = "GillsystemsBoomerShooter/1.0 (asset acquisition; CC0)"
STAGING = Path(__file__).resolve().parent / "staging" / "polyhaven"

# Curated target list — realistic Plymouth/urban environment kit.
# Each entry: (search query, type, preferred resolution hint, purpose)
TEXTURE_TARGETS = [
    # roads / ground
    ("asphalt", "textures", "2k", "roads, parking, waterfront aprons"),
    ("cobblestone", "textures", "2k", "old-town Plymouth streets"),
    ("concrete", "textures", "2k", "seawalls, foundations, industrial pads"),
    ("dirt", "textures", "2k", "shoulders, construction, trails"),
    ("gravel", "textures", "2k", "yards, drainage, rough ground"),
    ("grass", "textures", "2k", "parks, verges, hills (Plymouth Common)"),
    # masonry / building skins
    ("brick", "textures", "2k", "New England brick buildings"),
    ("plaster", "textures", "2k", "painted facades, stucco"),
    ("wood planks", "textures", "2k", "docks, sheds, barns, board-and-batten"),
    ("roof tiles", "textures", "2k", "shingle/tile roofs"),
    # metal / industrial
    ("rusty metal", "textures", "2k", "ships, containers, docks, industrial"),
    ("metal plate", "textures", "2k", "machinery, hazards, WRAITH-07 kitbash"),
    # water / wet surfaces (harbor town!)
    ("wet asphalt", "textures", "2k", "rain-slick streets — Turbo Overkill mood"),
    # === PLYMOUTH IDENTITY targets (harbor town) — added 2026-12-26 for the #4 identity pass ===
    ("ocean", "textures", "2k", "harbor / open-water surface (Plymouth waterfront)"),
    ("rock", "textures", "2k", "rocky coastline, granite outcrops, harbor rock"),
    ("sand", "textures", "2k", "beach, harbor sand, tidal flats"),
    ("mossy stone wall", "textures", "2k", "old seawall, granite boundary wall, period masonry"),
]
HDRI_TARGETS = [
    ("city night", "hdris", "2k", "neon night sky for the boomer mood"),
    ("urban overcast", "hdris", "2k", "grey Plymouth-day atmosphere"),
    ("kloofendal", "hdris", "2k", "neutral daylight backup"),
    # === identity HDRIs — North Atlantic coastal sky ===
    ("coast", "hdris", "2k", "coastal sea sky — harbor horizon"),
    ("sea", "hdris", "2k", "overcast open sea — grey New England day"),
    ("storm", "hdris", "2k", "North Atlantic storm — boomer horror mood"),
]


def api_get(path: str):
    req = urllib.request.Request(API + path, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def search_slugs(query: str, typ: str, limit: int = 5):
    q = urllib.parse.quote(query)
    data = api_get(f"/search?q={q}&t={typ}")
    if isinstance(data, dict):
        results = data.get("results", [])
        slugs = [r.get("slug") for r in results if isinstance(r, dict) and r.get("slug")]
    elif isinstance(data, list):
        slugs = data
    else:
        slugs = []
    return slugs[:limit]


RES_KEYS = ("2k", "1k", "4k", "8k", "16k", "24k")


def md5_of(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_asset(slug: str, res_hint: str, purpose: str, manifest: dict) -> bool:
    """Download a full PBR map set (textures) or single HDR (hdris), md5-verified."""
    files = api_get(f"/files/{slug}")
    dest_dir = STAGING / slug
    dest_dir.mkdir(parents=True, exist_ok=True)
    entry = manifest.setdefault(slug, {"purpose": purpose, "files": {}})
    top_keys = [k for k in files if isinstance(files[k], dict)]
    is_hdri = any(k in RES_KEYS for k in top_keys)
    downloads = []
    if is_hdri:
        res_node = None
        chosen = None
        for rk in (res_hint, "1k", "2k", "4k"):
            if rk in files and isinstance(files[rk], dict):
                res_node, chosen = files[rk], rk
                break
        if res_node:
            fmt = res_node.get("hdr") or res_node.get("exr") or next(
                (v for v in res_node.values() if isinstance(v, dict) and "url" in v), None)
            if isinstance(fmt, dict) and "url" in fmt:
                downloads.append((fmt["url"], fmt.get("md5", ""), fmt.get("size", 0)))
        entry["resolution"] = chosen
    else:
        # texture map set: {MapType: {res: {fmt: file}}}
        chosen_res = None
        for rk in (res_hint, "2k", "1k"):
            if any(rk in files[mt] for mt in top_keys if isinstance(files.get(mt), dict)):
                chosen_res = rk
                break
        for mt in top_keys:
            node = files[mt]
            if not isinstance(node, dict) or not chosen_res:
                continue
            res_node = node.get(chosen_res)
            if not isinstance(res_node, dict):
                continue
            fmt = (res_node.get("jpg") or res_node.get("png")
                   or next((v for v in res_node.values()
                            if isinstance(v, dict) and "url" in v), None))
            if isinstance(fmt, dict) and "url" in fmt:
                downloads.append((fmt["url"], fmt.get("md5", ""), fmt.get("size", 0)))
        entry["resolution"] = chosen_res
    ok = True
    for url, md5, size in downloads:
        fname = url.rsplit("/", 1)[-1]
        dest = dest_dir / fname
        if dest.exists() and md5 and md5_of(dest) == md5:
            print(f"  = {slug}/{fname} cached", flush=True)
            entry["files"][fname] = {"md5": md5, "size": size, "url": url}
            continue
        print(f"  -> {slug}/{fname} ({size / 1e6:.1f} MB)", flush=True)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=900) as r, open(dest, "wb") as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
            if md5 and md5_of(dest) != md5:
                print(f"  !! MD5 MISMATCH {slug}/{fname}", flush=True)
                dest.unlink(missing_ok=True)
                ok = False
                continue
            entry["files"][fname] = {"md5": md5, "size": size, "url": url}
        except Exception as e:
            print(f"  !! {fname}: {e}", flush=True)
            ok = False
    return ok


def main():
    args = sys.argv[1:]
    mode = args[0] if args else "fetch"
    only = None
    if "--only" in args:
        only = set(args[args.index("--only") + 1].split(","))

    manifest_path = STAGING / "MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    targets = []
    if mode == "list" or not only:
        for q, typ, res, purpose in TEXTURE_TARGETS:
            targets.append((q, typ, res, purpose))
        for q, typ, res, purpose in HDRI_TARGETS:
            targets.append((q, typ, res, purpose))
    if mode == "list":
        for q, typ, res, purpose in targets:
            try:
                slugs = search_slugs(q, typ)
                print(f"{q:16s} [{typ}] -> {slugs}")
            except Exception as e:
                print(f"{q:16s} [{typ}] -> SEARCH FAIL {e}")
        return
    if only:
        for slug in sorted(only):
            print(f"fetching {slug}", flush=True)
            fetch_asset(slug, "2k", "manual", manifest)
    else:
        for q, typ, res, purpose in targets:
            try:
                slugs = search_slugs(q, typ)
            except Exception as e:
                print(f"?? {q}: search failed {e}", flush=True)
                continue
            if not slugs:
                print(f"?? {q}: no results", flush=True)
                continue
            slug = slugs[0]
            print(f"[{q}] -> {slug}", flush=True)
            try:
                fetch_asset(slug, res, purpose, manifest)
            except Exception as e:
                print(f"!! {slug}: fetch failed {e}", flush=True)
            time.sleep(1.0)  # be polite to the API

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    total = sum(f.get("size", 0) for e in manifest.values() for f in e.get("files", {}).values())
    print(f"MANIFEST: {len(manifest)} slugs, {total/1e6:.1f} MB total", flush=True)


if __name__ == "__main__":
    main()
