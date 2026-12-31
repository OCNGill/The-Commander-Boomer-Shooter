# NIGHT MAP AUDIT — 2026-12-31 (read-only commandlet on Main)

**Run:** `night_map_audit.py` via UnrealEditor-Cmd on Main @ `C:\Users\steph\boomer_evening\repo` (35c2923),
log `C:\Users\steph\boomer_evening\night_audit2.log`, JSON `Docs/generated/night_map_audit_20261231.json`.
**Integrity:** umap 109,755 bytes before AND after (unchanged=True), `MAP_UNSAVED_READONLY_OK`, 65 actors
(matches the 12-28 end state: 47 → 56 anchors → 65 identity kit). Map check: 0 errors, 0 warnings.

## Flag A — the (1332, 726) pin pocket: RESOLVED, NO STRAY ACTOR

Center-distance query (r=150uu, z<400): **ZERO hits.** Nearest actors by AABB distance:

| d (uu) | actor | loc | note |
|---|---|---|---|
| 492 | BO_Platform_NE | (1200,1200,250) | the monolith the v4-era bot pinned against (telemetry-corrected 12-28) |
| 492 | BO_Anchor_Platform_Base | (1200,1200,40) | its anchor plinth |
| 575 | PU_Armor_Platform | (1300,1300,520) | overhead |
| 709 | BO_Ramp_NE | (1120,50,250) | |

**Verdict:** the pocket is open floor adjacent to the Platform_NE/anchor collision mass — exactly the
mechanism the 12-28 correction named (bot pushed into Platform_NE collision, camera inside solid).
There is NO stray/debug actor at the coordinate. The v5 unstuck ladder (2a21df8) already fixed the
behavior (teleports at 45/90/135°, bot WON, vel=0 windows 40→2). No map change needed; the flag
closes as "identified, by-design geometry, behavior fixed."

## Flag B — cross-hatched cylinder: IDENTIFIED, NOT A DEBUG MATERIAL

Cylinder-class inventory (4 actors):

| actor | material | loc |
|---|---|---|
| BO_Pillar_Center | M_MAT_wall_0 (brick) | (0,0,300) |
| BO_PillarStep_1/2/3 | M_MAT_wall_1 | spiral positions |

**Verdict:** the "cross-hatched cylinder" (shot 00002 right-of-frame; also described in tonight's
vision pass on 00003 as "cylindrical tower wrapped in tan/brown diamond cross-hatch") is
**BO_Pillar_Center in brick material** — the brick texture UV-wrapped on a cylinder reads as
diamond lattice at distance. Round-043 vision already reached this read ("brick UV-wrapped on a
cylinder + shadow — NOT the gray defect, which is gone"). It is NOT a placeholder/debug material.
Craft option for a later pass: UV-scale or material swap on the pillar if the lattice read bothers
Ebert — flagged, not acted on (no destructive guesses).

## NEW FINDING — 6 actors shipping on WorldGridMaterial

`WRAITH07_MEGA_0..5` (the perimeter 3x statues, ring at r≈2900uu) all read **WorldGridMaterial**
on slot 0 in the CURRENT committed map. This contradicts the 12-17 density import report
(`Docs/generated/density_import_report.json`: megas swapped onto WRAITH07_Density mesh with
BESTIARY_Bulwark MIC slots, "slots-writeback:ok", fresh-reload verify PASS).

Caveats (honest list):
- The map uasset DOES still contain `WRAITH07_Density` string refs (2) — the mesh import survived.
- The mesh-name probe read empty for ALL 65 actors (same as the proven 12-17 dump) — the
  `get_static_mesh()` path is unreliable in commandlets on this build; the material probe DID
  return real district materials for 49 other actors, so the WorldGrid reads are probably real,
  but the exact slot state of the megas is UNVERIFIED at mesh level.
- Lineage suspect: `801f108` "pass-3: megas OUTSIDE the walls + district on the project's OWN
  textured bases" moved/re-based the megas AFTER the density swap — material slots may have been
  reset in that move and never re-bound.

**Action:** NO blind re-bind tonight (map-mutating leg needs its own verify cycle + fresh-process
readback per doctrine). Flagged for Commander: re-bind megas to the proven Bulwark MIC set via the
`import_density_wraith07.py` assign-by-name path, or confirm the WorldGrid read is intentional.
Note the megas sit OUTSIDE the perimeter walls (r≈2900) — in-game visibility is limited to wide
framings; this is a craft/consistency item, not an active visual bug in arena shots.

## Tooling note

`night_map_audit.py` extends the proven `dump_level_transforms.py` read-only pattern (multi-strategy
enumeration, no-save contract, size-unchanged assertion) with: material-per-slot read, AABB
half-extent probe (returned zeros this run — bounds API unreliable in commandlet; center-distance
query used instead), pocket/cylinder/placeholder classifiers. Kept in Tools/python/ for reuse.

---
*Ledger rows appended separately. Evidence: night_audit2.log + night_map_audit_20261231.json (committed 35c2923).*