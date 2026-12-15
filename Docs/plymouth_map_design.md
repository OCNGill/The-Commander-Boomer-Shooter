# PLYMOUTH MAP — Design Doc (Job D)

**Directive:** "Built on top of a realistic map of Plymouth - not 'an arena'." (Commander,
2026-12-14 night). Quality bar: Turbo Overkill graphics x H1Z1 open structure.

## 1. The Map: Plymouth, MA — waterfront district, 2087 ops overlay

Real Plymouth, Massachusetts anchors:
- **Plymouth Harbor** — working waterfront: docks, boats, Mayflower II replica berth,
  Tourist Park line, fishing fleet, harbor walk.
- **Water Street / Mercurytowne row** — low-rise commercial + restaurant row (the
  Lobster-Hut-adjacent texture of the town).
- **Plymouth Center / sandwich shops & colonial brick** — New England mixed-use:
  2-3 story brick, wood clapboard, storefront glass.
- **Burial Hill / town green** — elevation, rocks, old trees, cemetery ironwork.
- **Rocky shoreline + ledges** — Plymouth's granite coast, tidal pools.
- **Residential grids** (Commander's actual neighborhood texture: Bettencourt Rd side
  streets — double-deckers, driveways, hedges).

Playable scale: **~1.5 km x 1.2 km** bounded district (H1Z1-style open but shippable),
verticality from Burial Hill + 3-story row + crane/dock structures.

## 2. REAL layout, not invented — Overpass/OSM vector
The streets, shoreline, and building footprints come from **OpenStreetMap data for
Plymouth, MA** (free, no key):
- Overpass API: `area["name"="Plymouth"]["boundary"="administrative"]` (or relation
  lookup) -> extract highway/waterway/building/leisure ways.
- Pipeline: Overpass JSON -> QGIS-free python transform -> road centerline splines +
  building footprint polygons + coastline -> Blender import -> extrude/instance ->
  UE Datasmith/FBX.
- Fallback if OSM extraction is slow: hand-block the harbor district from satellite
  memory + Fab asset placement (still "realistic Plymouth", not fantasy arena).

## 3. Asset acquisition plan (free-first, per directive)
| Need | Source | Status |
|---|---|---|
| Ground/road textures (asphalt, cobble, concrete, gravel, dirt, grass) | Poly Haven CC0 | **STAGED** (Tools/assets/staging/polyhaven/, 257MB, 12 texture sets + 3 HDRIs) |
| Building skins (brick, plaster, wood planks, roof tiles) | Poly Haven CC0 | **STAGED** |
| Industrial/dock metal (rusty_metal, metal_plate) | Poly Haven CC0 | **STAGED** |
| Night/overcast sky + ambient light | Poly Haven HDRIs (cobblestone_street_night, urban_street_02, kloofendal_28d_misty) | **STAGED** |
| More CC0 packs (fabric, rock, foliage) | ambientCG API v3 (CC0) | queued — downloader pattern exists |
| Trees/rocks/foliage | Fab free packs (anonymous download OK) or Quixel Megascans via Commander's Epic account (browser channel) | queued |
| Buildings/docks/harbor props | Fab free + Quixel (Commander account) | queued — NEEDS Epic login session |
| Animations (humanoid) | Mixamo (Adobe login) or Blender built-in | queued |
| **RULE:** "Don't make stuff you don't need" — kitbash from free packs first; sculpt only WRAITH-07 + enemies. |

## 4. Lighting & mood
- Day: kloofendal_28d_misty HDRI (grey New England coast) + SkyAtmosphere.
- Night ops: cobblestone_street_night HDRI + neon practicals (Turbo Overkill mood),
  wet-asphalt reflections (staged asphalt_03 + rough map).
- Fog: exponential height fog (already in level-fix subsystem) tuned per-time-of-day.

## 5. Build phases
1. **Layout greybox** from OSM vectors (roads/water/building masses) — proves scale +
   sightlines. (No textures yet — geometry first.)
2. **Building pass** — facade kit from Fab/Quixel + staged skins; instance + material
   variants (brick/clapboard/brick-commercial).
3. **Terrain pass** — granite coast, Burial Hill, roads with staged asphalt/cobble.
4. **Prop pass** — docks, boats, crates, signage, lobster-shack clutter.
5. **Foliage pass** — trees/rocks from free packs, instanced (HLOD-ready).
6. **Lighting pass** — HDRI + atmospherics + night neon set.
7. **Performance pass** — instancing, HLOD, culling; 144+ FPS target stays.

## 6. Integration with existing code
- Current arena map stays as the **combat testing ground** until the district is cut.
- CommanderEnemy/PlayerController/Health/HUD/wave code = reusable core; wave spawner
  becomes world-encounter spawner (gameplay doc).
- Level-fix subsystem pattern (idempotent runtime injection) = how textures/lighting
  get applied to the frozen map without editing map assets.

## LOG
- 2026-12-14 night: doc written; Poly Haven staged; Overpass extraction test pending.
