# Plymouth Identity & Landmark Plan — M_Blockout01 District
Grounded in: Docs/plymouth_map_design.md (harbor anchors, asset staging), conductor/tracks.md Track 10 (OSM corridor 1260×1884m), Docs/7D_PLAN_PLYMOUTH_v03.md §9c (GPS anchors), CommandCenter/outputs/nightshift/MORNING_HANDOFF_2026-12-27.md + SEED_PROMPT_identity_pass.md (identity deficit + keep+anchor), NIGHT-043 (material/prop state). INFERRED items labeled.

## 0. The deficit (measured)
MORNING_HANDOFF: "Binding constraint: Zero identity assets — no harbor geometry, no waterfront, no period buildings, no landmarks." Plymouth Identity score: ZERO. Ebert Brand Fit 3.0 scores the district a "generic test arena" — the fix is landmark silhouettes + harbor material language (ocean, rock, sand, mossy_stone_wall = the named North Atlantic harbor kit targets, MORNING_HANDOFF).

## 1. Harbor edge orientation — verified from docs, not guessed
- plymouth_map_design.md: district = "waterfront district", Plymouth Harbor listed first anchor; playable scale ~1.5 km × 1.2 km.
- 7D_PLAN §9c GPS: house (7 Bettencourt) 41.9119664, -70.7043577 = SOUTH end; Lobster Hut 41.9626927, -70.6673676 = NORTH end (~5.7 km north, slightly east); Zone E "Downtown waterfront" (Carver Inn 41.9547, Mayflower II 41.9598, Plymouth Rock 41.9581) all cluster NORTH of the house.
- **Conclusion (derived from measured anchors): the harbor edge is the NORTH end of the corridor.** The route runs house(south) → Lobster Hut(north); the waterfront/wharf/Mayflower II anchors sit at the north. Not west: the west bound (-70.7550) contains the airport/residential side (Zone I, Bettencourt), per §9b/§9c.
- In arena terms: the district's north edge (toward +Y / the platform-NE side, INFERRED mapping of UE axes to compass until the OSM blockout transform is confirmed) is where water goes.

## 2. Landmark placement plan (district scale, north = harbor)

| Landmark | Where | Why | Source anchor |
|---|---|---|---|
| **Lighthouse** | North-northeast harbor mouth, visible from arena center over the platform | Plymouth's silhouette anchor; gives the district a "you are at the harbor" read from every high point (platform z=500, pillar top z=620) | plymouth_map_design §1 working waterfront; INFERRED exact spot until OSM coastline pull |
| **Church steeple** | Mid-district, west-center ridge line | Second silhouette so the skyline isn't lighthouse-only; New England town read; vertical marker for navigability | plymouth_map_design §1 (colonial brick, town green); 7D Zone H Faith Community Church (coords TBD at P0 — do not place until confirmed, per plan) |
| **Wharf / dock section** | North edge, along the water line, east of center | The harbor IS the identity; docks + Mayflower II berth + tourist-fleet texture = the "real Plymouth, not arena" directive | plymouth_map_design §1 (docks, Mayflower II replica berth, fishing fleet, harbor walk) |
| **Seawall** | Full north edge, arena→water transition | Granite coast read (Plymouth's granite shoreline); also the natural collision boundary for the water extension (see waterfront_extension.md) | plymouth_map_design §1 rocky shoreline + ledges |
| **Fish shack (Lobster-Hut-adjacent)** | North edge near wharf, one hero building with signage + clutter | The Commander's real texture; the corridor's destination (Lobster Hut 41.9627,-70.6674) is the mission spine endpoint | plymouth_map_design §1 Water St/Mercurytowne row; 7D §10a route ends → Lobster Hut |
| **Boats (fishing fleet + Mayflower II replica)** | Berthed along the wharf, 2–3 hulls visible from arena center | Water without boats reads as a swimming pool; boats sell "working waterfront" | plymouth_map_design §1 |
| **Harbor props** (barrels, crates, rope, anchors, lobster pots, wharf furniture) | Scatter along wharf + dock edges; MORNING_HANDOFF names this exact kit list | Ground-level identity density; also solves NIGHT-043 "prop haul EMPTY" | MORNING_HANDOFF_2026-12-27 |
| **Burial Hill / green + colonial brick row** | South-center (behind player start) | Completes the town read on the non-water side; elevation texture per design doc | plymouth_map_design §1 |
| **Water St restaurant row (2–3 story brick/clapboard)** | East or west flanks of the north half | Frames the harbor approach; "restaurant row texture" per design doc | plymouth_map_design §1 |

Placement rule INFERRED: every landmark must be visible from at least one of the three vertical bands (pit rim, platform deck z=500, pillar top z=620) — landmarks are the pacing reward for verticality (district_level_design.md §3).

## 3. Tonight (Leg 3 — CC0 + Blender kitbash) vs Leg B (Commander's Fab/Quixel login)

Measured asset state (plymouth_map_design §3 + MORNING_HANDOFF):
- **STAGED (Poly Haven CC0, 257MB on disk):** asphalt/cobble/concrete/gravel/dirt/grass ground textures; brick/plaster/wood/roof building skins; rusty_metal + metal_plate (dock metal); 3 HDRIs (cobblestone_street_night, urban_street_02, kloofendal_28d_misty).
- **Queued free:** ambientCG CC0 packs (fabric, rock, foliage) — downloader pattern exists; Fab free packs (anonymous download OK).
- **NEEDS Commander's Epic login (Leg B):** Fab/Quixel buildings/docks/harbor props, trees/rocks/foliage at quality bar.

### Leg 3 — kitbash TONIGHT (no login needed)
| Item | How |
|---|---|
| Seawall | Blender: extruded box run + Poly Haven rock/mossy_stone texture (ambientCG rock pack if pulled tonight) |
| Wharf/dock deck | Blender planks + rusty_metal/metal_plate (STAGED) on pilings; instance 2–3 dock segments |
| Fish shack | Blender box + STAGED clapboard/wood skin + roof tiles; signage plane (text is cheap, identity is expensive) |
| Boats (simple hulls) | Blender low-poly hull silhouettes from curves; hull shape reads at distance even untextured — paint simple two-tone |
| Harbor props | Blender primitives: barrel (cylinder), crate (cube), piling (cylinder), rope coil (torus) — MORNING_HANDOFF kit list; NIGHT-043 said prop haul empty, so these are new placements |
| Lighthouse (blockout-grade) | Tapered cylinder + emissive lamp room; silhouette is 80% of the read; texture later |
| Church steeple (blockout-grade) | Box + steep pyramid roof + tall narrow tower; same silhouette-first logic |
| Brick row buildings | STAGED brick skin on extruded footprints from the OSM blockout (Track 10 FBX already has building boxes) |
| Water-side lighting | 2 harbor floods already exist as light actors (CommanderHarborFloodNE/NW) — add fixture meshes tonight (NIGHT-043 fix) |

### Leg B — waits for Commander's Fab/Quixel session
- Quixel Megascans rocks/granite coast + foliage (quality bar for the seawall and Burial Hill).
- Fab harbor prop packs (named in MORNING_HANDOFF: search "Seaside Town"/"coastal"/"harbor" on Fab) — detailed boats, wharf furniture, lobster pots.
- Mayflower II replica (hero asset; 7D §11c NEED list) — Fab or scratch-build after login.
- Period building facade packs (colonial brick storefronts) to replace kitbash shacks.
- Rule from design doc: "Don't make stuff you don't need — kitbash from free packs first; sculpt only WRAITH-07 + enemies." Leg 3 respects this; Leg B replaces only what kitbash can't carry.

## 4. Scale / placement notes
- Corridor is 1260×1884m (Track 10, measured) — the blockout arena (~4000×4000uu ≈ 40m slabs per floor transforms) is the combat core; landmarks sit at district scale OUTSIDE the arena walls, visible from it, so graybox arena + distant skyline reads as one place. INFERRED: landmark distances 300–800uu from arena edge.
- North edge = water (verified §1). Seawall runs the full north edge; wharf juts into water; lighthouse at the mouth (NE corner INFERRED).
- Material language targets (MORNING_HANDOFF, measured): ocean, rock, sand, mossy_stone_wall. Any identity pass that doesn't hit these four material families won't move Brand Fit.
- Night pass: cobblestone_street_night HDRI + neon practicals on the fish shack/wharf (plymouth_map_design §4) — the lobster-shack glow is the single cheapest "real Plymouth" signal at night.

## 5. Not verifiable tonight (flagged)
- Exact coastline geometry: OSM/Overpass extraction still "pending" (plymouth_map_design LOG 2026-12-14) — all north-edge placement is anchor-derived, not coastline-measured. Re-verify against the OSM blockout FBX when pulled.
- Faith Community Church coordinates: 7D plan says "confirm at P0 via Street View — will not guess." Steeple placement is provisional until then.
- UE-axis→compass mapping for M_Blockout01 is not documented in any read file; the +Y=north assumption is INFERRED and must be confirmed against the OSM blockout import before landmark coords are frozen.
