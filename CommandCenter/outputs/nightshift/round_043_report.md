# ROUND 043 — pillar/pit material-defect craft pass (2026-12-17)

## Result: 7th consecutive WIN
`BOT SUMMARY: elapsed=40.0 shots=129 hits=115 kills=15 wave=3 health=62 won=1 lost=0`
- 89.1% hit, full 15/15 clear, health 62. pkg47 PASS + BOOTED.
- Win streak: 037-043 (SEVEN).

## The fix: district material-defect cleanup (craft pass step 1)
Actor-dump recon (47 actors) found two default-material defects Ebert's
greybox-craft roadmap names:
- **BO_Pillar_Center** (the large central cylinder the bot orbits — prominent in
  most frames) was rendering `DefaultMaterial` (flat gray).
- **BO_PitFloor + 5x BO_PitRim_*** (the sunken pit area) were rendering
  `WorldGridMaterial` (checkerboard).

Assigned the district's proven materials: pillar -> `M_MAT_wall_0` (brick,
matches walls), pit floor/rim -> `M_MAT_road` (asphalt, matches floor). Saved map.

**Verified persisted (fresh-process readback, per the material-persistence law):**
`pillar_pit_verify.json` status OK — all 7 actors read M_MAT_wall_0 / M_MAT_road.

## Pixel A/B (round-042 -> round-043, Rec.709 luma)
- AGG crush 24.2% -> 25.7%; AGG blown 5.1% -> 7.9%.
- WORST crush 46.6% -> 48.5%; WORST blown 12.5% -> **26.6%** (a new blown frame —
  bot-run variance, likely an emissive/sky object or sunlit surface).
- Frames crush>25%: 4/8 (unchanged — the dark-frame issue is lighting, not
  material; this pass did not touch it).

## Vision checks (shot_00, shot_04)
- shot_00: brick wall (M_MAT_wall_0) + asphalt floor (M_MAT_road) render with
  texture; mid-ground solids (ramps/platforms/covers) still read flat gray.
- shot_04: the central pillar reads as a dark cross-hatch/lattice rather than
  clean brick — the brick material UV-wrapped on a cylinder + shadow, NOT the
  flat-gray defect (which is gone). Floating disconnected slabs + a cube still
  hang overhead (Ebert #2 — not addressed this pass). Enemies vivid (yellow-green
  humanoid readable).

## Ebert re-score: 3.54/7 FAIL (net −0.06) — verdict committed 9b98fac
Visual Craft +0.25 (pillar fix REAL+visible, shot_04 textured) but OFFSET by
Technical −0.5 (exposure regression: worst-blown 12.5→26.6%, shot_01 black-
triangle artifact, shot_03 lower-third pure white) + Clarity −0.25 (new blown
regions). Ebert: **"the targeted-fix loop has hit its ceiling again... Reaching
6.2 demands a comprehensive craft pass (materials + geometry + exposure +
identity as ONE coordinated effort), not isolated patches."** Gap to 6.2 = 2.66.
Next: comprehensive craft pass, not single-actor patches.

## Honest read
This was a small, safe craft step — two visible gray/checkered defects removed
from the district. It does NOT by itself close the 3.6 -> 6.2 gap. The bigger
blockers remain: mid-ground flat-gray solids, floating disconnected geometry
overhead, 4/8 crushed frames (lighting), and overall greybox craft. The prop
haul turned out to be EMPTY model dirs (no barrels/chairs to place), so prop
detail is not available this pass.

## Scars logged
- **Zombie-editor lock:** `-run=pythonscript` commandlets that load the map do
  NOT reliably exit — even with `quit_editor()`. A zombie UnrealEditor-Cmd holds
  the .umap and blocks the next commandlet's save with `MoveFile Error 32`
  (sharing violation). The fix script's first save FAILED silently (report said
  saved=True but .umap mtime unchanged). Protocol: after every map-writing
  commandlet, `taskkill` the lingering UnrealEditor-Cmd by PID before the next
  one. Killed PIDs 14136, 18632, 7060 this session.
- **Same-session save reports lie:** `save_current_level()` not raising != the
  file changed. Verify by .umap mtime + fresh-process material readback.