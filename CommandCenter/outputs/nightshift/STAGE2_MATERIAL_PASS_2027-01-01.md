# STAGE-2 Material Pass — District (2027-01-01)

Night mission (Commander directive: textures/map/characters). Ebert path: district scored 3.39 FAIL (gap 2.81) at round 044; v7 lighting config FROZEN (Commander creative call), so this pass is materials/geometry-truth only.

## Diagnosis — flat-tan ground
M_MAT_road refs were ALIVE (asset registry -> T_asphalt_03_diff/nor_gl/rough, genuine 2K uassets on disk: diff 3.73MB / rough 2.93MB / nor 4.35MB). Editor-side mat_tile_report 7/7 was truthful. Failure surface: **UE 5.8 headless Python cannot make expression-to-expression connections** (connect_material_expressions returned False for EVERY name combo — raw-logged). The 16x UV-tile chain could not be rebuilt headless; fresh samples initially landed with unconnected UVs (single-texel = flat read).

## Repair (what landed)
- Texture-PROPERTY swap on the a01e745 verified chain's ORIGINAL sample nodes (TextureSample_2/_3; proven TexCoord->Mul(16)->UVs wiring kept) to fresh T_dist_asphalt_03_diff/rough imports; BaseColor/Roughness reconnected via connect_material_property (works headless); recompiled + force-saved.
- 10 ground actors (BO_Floor_N/S/E/W, BO_PitFloor, BO_PitRim_W/N/S/E1/E2) re-pointed onto Cube_PlyFloor, slot-0 M_MAT_road.
- 15/15 Poly Haven 2K maps imported to /Game/Textures/District/ as T_dist_{asphalt_03,cobblestone_02,concrete,gravel,dirt}_{diff,nor_gl,rough} (MD5-verified laptop->Main before transfer; sRGB per kind). cobblestone_street_night excluded (hdr-only, manifest-consistent).
- Walls: M_MAT_wall_0/1/2 two_sided False->True (albedo>0 undersides via textured backfaces); NEW M_MAT_wall_concrete (dup of M_MAT_wall_2, proven tiling kept, swapped to T_dist_concrete) assigned to BO_Wall_N/S/E/W slot 0 (4/4).
- MEGA re-bind: WRAITH07_Density slot 11 WorldGridMaterial -> BESTIARY_Bulwark_PLATE_DARK (mesh saved + 6/6 actor overrides). Slot 10 MAT_ground kept (legitimate). Slots 0-9 untouched (already correct BESTIARY_Bulwark MIC set).
- Emissive lamp heads — MAP-SIDE (no C++ compile lane tonight): EMSV_LampHead_{E,W,S,NE,NW} at the 5 section-6c fixture positions, M_IDN_lantern_glass, NoCollision: E(1300,750,315) W(-1300,750,315) S(0,-1400,315) NE(900,1500,640) NW(-900,1500,640). Light-actor intensities/radius FROZEN (v7 shipped).
- Identity: +3 actors on the west harbor strip — IDN_Dock_D(-3050,700,-20 yaw90), IDN_Props_B(-2850,-1150,-20 yaw0), IDN_Seawall_M(-2350,-250,-20 yaw90). (1332,726) near Platform_NE left CLEAR (bot unstuck ladder). IDN total=12 (9 existing + 3).
- Stray geometry: ZERO removals — all four Ebert-flagged items (00004 hull / 00006 platform / 00007 sky slabs / 00001 black wall) cross-check to monolith-class geometry (BO_Platform_NE, BO_PillarStep_1/2/3, PU_Armor_Platform, BO_Pillar_Center) = KEEP+ANCHOR doctrine. Black undersides were a MATERIAL gap (albedo>0 underside pass), not deletions.

## Verify (fresh reload, separate process, rc=0)
stage2_verify.json: status=OK, errors=[], checks all true — mega_slots_ok (6/6 actors: slot10=MAT_ground, slot11=BESTIARY_Bulwark_PLATE_DARK, no None slots), ground_ok, walls_ok, emissive_ok, identity count=12. actor_total 65 -> 73. Log: C:\Users\steph\boomer_evening\stage2_verify.log. Reports: Docs/generated/stage2_{material_pass,fixup,fixup2,verify}.json.

## Known limits (honest ledger)
- Normal maps NOT wirable headless in UE 5.8 (no MaterialExpressionNormalMap class; connect_material_expressions False headless) — surface relief needs an editor-GUI or C++ pass. Diffuse+roughness carry the visual pass.
- Editor-side verify is NOT package verify (TRACK-2 lesson): the full package/cook + 8-frame pixel gate rides the next leg (B2b).
- Emissive heads are map-side stand-ins; the clean fix (fixture head grabs an emissive material inside CommanderLevelFixSubsystem.cpp section 6c) is a future C++ lane requiring Commander nod.

Verse: Isaiah 60:19 — "The sun shall be no more thy light by day: neither shall the brightness of the moon shine upon thee: but the Lord shall be unto thee an everlasting light, and thy God thy glory." Chosen because this pass gives the district its own lamp-light (emissive heads) instead of leaning on the frozen sun-and-sky config.
