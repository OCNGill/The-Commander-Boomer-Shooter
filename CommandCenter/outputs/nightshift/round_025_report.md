# NIGHTSHIFT ROUND 025 REPORT

- When: 2026-12-17T04:14 (pkg29b — clean v6 map + density WRAITH07 + HUD/body fixes)
- Raw log: `round_025_log.txt`
- Bot seconds configured: 90

## Evidence

| Marker | Value |
|---|---|
| Elapsed | 18.0s |
| Shots fired | 57 |
| Hits landed | 45 |
| Kills | 8 |
| Waves spawned | 1:3 (type0 x2, type1), 2:5 (type0, type1 x2, type2, type4) |
| Player health at end | 0 (lost) |
| Log errors | 0 |
| Screenshots pulled | 4 (round_025_shots/shot_00..03) |

## Verdict

**FIRE->KILL PROVEN, BOT DIED - pacing/difficulty data: wave 1-2, 18.0s survived, 57/45/8**

## FIX VERIFICATION — THREE FOR THREE

1. **HUD de-wave reskin ✅** — all four shots read "HOSTILES n / KILLS n"
   (shot_00: HOSTILES 3 KILLS 0; shot_02: HOSTILES 5 KILLS 3; shot_03:
   HOSTILES 3 KILLS 5). Zero "WAVE" text in frame. Theo batch-2 violation
   cleared at the HUD layer (internal spawner still wave-shaped pending the
   Commander's encounter-lattice call).
2. **Player body hidden ✅** — the white dome/slab that contaminated the
   lower foreground of EVERY frame since round 008 is GONE (shot_00 vision:
   "no large white dome or slab occluding the camera or the player body
   anymore; the view into the scene is open"). The /Engine/BasicShapes/
   Cylinder placeholder no longer scores against us.
3. **Density WRAITH07 renders colored + beveled ✅** — shot_00: two large
   figures with "chunky, beveled/chamfered geometry, layered chest/torso
   plating, asymmetric shoulder armor... dark chitin-like green/brown body
   tones accented with red and yellow plates — not a plain white/gray
   blockout." The HTPC density pass (23,634 Blender tris / 38,489 UE tris)
   is IN THE ENGINE and the Bulwark MIC name-map assignment held through
   package+cook.

## NEW FINDING — GRAYTAIDE RENDERS WHITE IN THE PACKAGE

Shots 01/02/03 each contain a white blocky figure. Kill-timeline
reconstruction is unambiguous: shot_01 (KILLS 2) leaves exactly one type-0
alive; shot_02/03 targets are type-0 at dist 1200/151. The white figure IS
the Graytide (type 0). The teal (Drifter, type 2) and tan (Ratline/Harrower)
humanoids in shot_02 render COLORED — Graytide is the only white one.

Diagnosis: editor-side assets read HEALTHY (bestiary_material_probe.json —
5 proper MIC slots, parents on disk, 4 vector params + 1 scalar each).
Bulwark's MIC set — structurally identical, same FBXLegacyPhong parent —
renders colored in the SAME package. Conclusion: the cook-side tint state of
Graytide's specific MIC assets is broken (vector values unreadable via the
parameter API; the scalars are shared defaults across all creatures). This
is the rounds-018-020 failure class ("tint reads back EXACT but renders
WHITE") resurfacing on one creature.

Fix applied (fix_graytide_v2.py, persisted + FRESH-PROCESS verified):
Graytide's 5 slots re-pointed onto the PROVEN Bulwark MIC set
(PLATE/CHITIN/PLATE_OXBLOOD/PLATE_DARK/ACCENT_EMISSIVE). Run-1 of the fix
failed persistence (struct-array writeback no-op — the documented lesson);
run-2 used the density-import pattern (resolved targets + set_material per
slot) and the fresh probe reads Bulwark paths off disk.

Identity cost: Graytide now wears Bulwark's dark-chitin/oxblood palette
instead of its pale-psychic look. Acceptable for tonight (no white
contamination in scored frames); proper Graytide tints = follow-up job.

Run-1 lesson logged: same-session verify after save is cache-stale — ONLY
fresh-process probes count as verification.

## Combat loop

Unchanged: 57/45/8 across waves 1-2, bot dies standing at 18.0s. WIN state
still never exercised — FUN job (bot kiting or difficulty pass) remains open.
Also noted: density mesh carries junk slots (MAT_ground #10,
WorldGridMaterial #11) from the FBX import — no visible grid patches in
shot_00, but worth a cleanup pass before the character's formal Ebert score.

## Next job

pkg30 (Graytide fix cooked in) -> bot30 -> round-026 shots -> confirm no
white figures -> Ebert formal score dispatch (round-024 + 025 + 026 evidence).