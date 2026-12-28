# Waterfront Extension Concept — District → Harbor Edge
Grounded in: Docs/plymouth_map_design.md (harbor anchors, asset staging, build phases), conductor/tracks.md Track 10 (OSM corridor 1260×1884m; "harbor water" already in the Track-10 FBX), Docs/7D_PLAN_PLYMOUTH_v03.md §9c (waterfront GPS cluster north of house), identity_landmark_plan.md (harbor edge = NORTH, anchor-derived), nightshift MORNING_HANDOFF_2026-12-27 (identity kit list, water surface "configured, ready for turnkey placement"). UE Water plugin: **now enabled** (task input; not independently re-verified in this pass — flagged in §6). INFERRED labeled.

## 1. Where the water goes (orientation, verified from docs)
- Harbor edge = **NORTH** end of the corridor: house anchor 41.9120,-70.7044 (south) → Lobster Hut 41.9627,-70.6674 (north); downtown waterfront cluster (Carver Inn 41.9547, Plymouth Rock 41.9581, Mayflower II 41.9598) all north of house (7D §9c). West bound holds airport/residential (Zone I), not water.
- Track 10 already lists "harbor water" as a component of the OSM corridor FBX — the extension should reuse that coastline geometry, not invent one.
- Arena mapping caveat: the blockout's +Y↔compass mapping is undocumented in read files (INFERRED +Y=north, consistent with identity_landmark_plan.md §1). Confirm against the OSM blockout import before freezing water-plane coordinates.

## 2. Water surface placement (UE Water plugin)
- **Extent:** one large Water plugin plane north of the seawall line, sized to the district's north quarter (INFERRED: ~1260m E-W × enough N-S to fill the horizon from the arena's high points; the corridor is 1260×1884m total).
- **Z level:** water surface at or slightly below grade z=0 (arena floor deck is z=0; real Plymouth waterfront is 13 ft elevation per 7D §10c — in arena terms, water ≈ −20 to −50uu below grade so the seawall has freeboard). INFERRED exact offset until coastline/bathymetry pull (7D §11d lists coastline + bathymetry as NEED).
- **Plugin settings (INFERRED defaults to tune):** ocean spectrum for the outer water; disable foam choppiness at distance; match Poly Haven kloofendal_28d_misty HDRI for the grey New England coast day look, cobblestone_street_night + neon practicals for night (plymouth_map_design §4). Wet-reflection asphalt (staged asphalt_03) near the wharf ties land to water.
- **Collision:** water plane = no collision (player never swims in a boomer shooter; DESIGN.md has no swim mechanic). Seawall + wharf pilings carry all collision. Enemies path on land only — the water edge becomes a natural arena boundary, solving NIGHT-041's "CLAMP XY named the fall root cause (enemies exit past PERIMETER WALLS at map edges)" on the north side: the seawall IS the north perimeter wall, in-fiction.

## 3. Seawall transition (grade → water)
- **Geometry:** granite seawall run along the full north edge (identity_landmark_plan.md §2): cap stones at grade z=0, face dropping to water line. Tonight's kitbash: extruded box run + STAGED rock/mossy_stone texture; Leg B upgrades to Quixel granite coast (plymouth_map_design §1 "rocky shoreline + ledges — Plymouth's granite coast, tidal pools").
- **Gameplay function:** the seawall is a **cover line and a sightline frame** — cover as geometry only, never a mechanic (DESIGN.md locked rule). Players fight along it; enemies flank around its ends.
- **Transition detail:** 2–3 stair blocks down to a tidal-pool shelf at the water line (Plymouth texture per design doc) — INFERRED placement west of center so the wharf stays the hero.
- **Tidal pools/ledges** double as the "Pitfall/Tomb Raider hazard" spirit DESIGN.md asks for: shallow water = slow zone, not damage (no hazard system documented; keep it soft).

## 4. Dock / wharf geometry
- **Wharf deck:** plank deck on pilings jutting north from the seawall at 1–2 points (east of center INFERRED, toward the Mayflower II berth side). Kitbash tonight: STAGED wood planks + rusty_metal pilings (Poly Haven staged, 257MB on disk). Leg B: Fab harbor packs (MORNING_HANDOFF: search "Seaside Town"/"coastal"/"harbor").
- **Mayflower II berth:** the replica ship is the hero landmark (7D §11c NEED list; plymouth_map_design §1 "Mayflower II replica berth"). Blockout hull tonight (curves → low-poly hull, two-tone paint); real asset waits for Fab/Quixel login (Leg B).
- **Fishing fleet:** 2–3 simple hulls berthed along the wharf — water without boats reads as a pool (identity_landmark_plan.md §2).
- **Wharf furniture:** barrels, crates, rope coils, anchors, lobster pots (MORNING_HANDOFF kit list, measured) — scatter density is what sells "working waterfront" vs "arena with a blue plane".
- **Fish shack:** one hero building at the wharf head with signage + night neon practical (plymouth_map_design §1 Water St/Mercurytowne row; §4 night mood). The Lobster Hut is the route's endpoint (7D §10a) — the shack is the district's emotional landmark.
- **Lighthouse:** harbor mouth (NE corner INFERRED) — silhouette anchor visible from platform deck (z=500) and pillar top (z=620).

## 5. Sightlines — how the extension reads from the arena center
Measured high points: pillar top ≈600uu (keycard 620), platform deck 500uu, ramp mid 250uu. From these:
1. **From pillar top (0,0,~600):** the north edge + water + wharf + lighthouse silhouette all visible over the arena — this is the "reveal" moment. Design beat: wave 12/15 clarity (district_level_design.md §2) pays off by opening the north view.
2. **From platform deck (1200,1200,500):** oblique view down the wharf line — boats + fish shack neon frame the right side. Platform becomes the "harbor overwatch" position; armor reward (PU_Armor_Platform 1300,1300,520) sits in that sightline.
3. **From grade (z=0):** seawall caps the view — players see water only at the wall's ends and over the wharf. This keeps the graybox arena honest: the harbor is *present but bounded*, so wave combat never breaks.
4. **Anti-graybox rule (INFERRED):** every sightline from a high point must contain ≥2 identity elements (lighthouse+boats, wharf+shack, seawall+lighthouse). A sightline with only water = re-frame or add a prop.
- **Fog:** exponential height fog (level-fix subsystem already has it, plymouth_map_design §4) tuned so the water fades to mist at distance — hides the extension's far edge and sells the coast.

## 6. What it needs from the identity kitbash to not read as graybox
| Need | Tonight (Leg 3, CC0+Blender) | Leg B (Fab/Quixel, needs Commander login) |
|---|---|---|
| Water | Plugin plane + HDRI-matched color (no assets needed) | Quixel waterline rocks/granite |
| Seawall | Kitbash run + staged rock/mossy_stone | Megascans granite coast |
| Wharf/docks | Plank+piling kitbash (staged wood/rusty_metal) | Fab harbor pack detail |
| Boats | Low-poly hulls, two-tone | Fab/Quixel workboats + Mayflower II |
| Fish shack | Clapboard box + signage plane | Period facade pack |
| Props | Primitive kitbash (barrel/crate/piling/rope) | Fab prop scatter |
| Light | 2 harbor floods already exist as actors (CommanderHarborFloodNE/NW) — add fixture meshes tonight (NIGHT-043: invisible in frames) | Night neon set for wharf/shack |

Rule (plymouth_map_design §3, locked): "Don't make stuff you don't need — kitbash from free packs first." The extension ships graybox-geometric but identity-material from Leg 3; Leg B swaps skins, never re-blocks.

## 7. Build order (ties to plymouth_map_design §5 phases)
1. Confirm +Y↔compass mapping against OSM blockout import (gate for everything below).
2. Water plane + seawall run (north edge) — boundary + sightline frame.
3. Wharf kitbash + 2–3 hulls + fish shack (identity density).
4. Lighthouse + church steeple silhouettes (skyline).
5. Prop scatter + night practicals (harbor floods into frustum, fixtures meshed).
6. Fog + HDRI tune; re-shoot the 9-frame Ebert set with north-edge frames added.

## 8. Unverified / flagged
- UE Water plugin "now enabled" is task-provided; not re-verified in the project file this pass.
- Exact coastline: OSM/Overpass extraction still pending (plymouth_map_design LOG) — all water-edge coords are anchor-derived, not coastline-measured.
- +Y↔compass mapping for M_Blockout01 is INFERRED (see §1).
- Water Z offset vs grade is INFERRED (−20 to −50uu) pending bathymetry (7D §11d NEED).
