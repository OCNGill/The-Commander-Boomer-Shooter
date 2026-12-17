# EBERT CRITIQUE REPORT — The Commander Boomer Shooter, ROUND 040 (night-lane)

**Artifact:** `The_Commander_Boomer_Shooter` UE 5.8 Plymouth boomer shooter — round-040
packaged build (pkg44), bot playtest evidence: 8 in-game screenshots + bot run log.
**Reviewed:** 2026-12-17 · Ebert zero-trust pass on the night-lane round-040 evidence ·
Rubric: `Agents/Ebert/designs/zero_trust_likert_rubric.md` v1.0
**Method disclosure (Ebert's own):** the vision-model endpoint REJECTED all image input
during this review (external outage, 8 attempts; browser-vision fallback also down). Every
number below is grounded in QUANTITATIVE PIXEL ANALYSIS of the 8 required screenshots
(luma histograms, saturation, entropy, block-variance) plus the bot log — not vision-model
description, not vibes, not the builder's verbal claims. No score was issued on either.

## SCORE: 3.45 / 7.0 — **FAIL** (bar 6.2) · no categorical fail (no axis = 1.0)

| Axis | Weight | Score | Note (abridged) |
|---|---|---|---|
| Visual Craft | 25% | **2.5** | Black/gray dominant in 6/8 frames; saturation 0.25-0.33; blown highlights (27.2% >=200 luma) co-occur with crushed shadows (63.7% <40) in shot_07/04 — one harsh sun, zero ambient fill. Floor block-variance 274 = flat textures. |
| Truthfulness | 20% | 4.0 | No fabricated data; bot log corroborates the win EXACTLY (138 shots/115 hits/83.3%/15 kills/42.2s/won=1). Docked: "realistic Plymouth" premise not yet representable — generic olive/brown/gray blockout, no Plymouth identity. |
| Clarity | 20% | 3.5 | HUD legible; but world communicates nothing — stranger can't tell it's Plymouth, can't read threats (dark-gray enemies on dark drab district). |
| Technical Quality | 15% | 4.0 | Runs clean to a win; D3D12 SM6, FSR, graceful exit. Real defect: enemy stuck-on-geometry (StaticMeshActor_45, 464-489 events, ~4s parked while shot). |
| Interaction & Depth | 10% | 4.0 | Gameplay loop works end-to-end (move/aim/fire/waves/kills/win). Rough edges: stuck enemy, sparse world depth. |
| Brand Fit | 5% | 4.0 | Concept on-brand; restraint reads as unfinished (low saturation), not deliberate. |
| First-Impression | 5% | **2.5** | shot_01 50.4% near-black, shot_04 63.7% near-black (entropy 3.66). Best frames (shot_06) are flattest. No "someone cared" moment. |

## RANKED WEAKNESS ROADMAP (Ebert's order — shortest path per round)

1. **LIGHTING (highest points-per-effort by far).** One harsh directional sun, zero
   ambient: shot_07 = 27.2% blown + 21.8% crushed SIMULTANEOUSLY; shot_03 = 18.8%/22.2%.
   Caps Visual Craft + Clarity + First-Impression at once. FIX: SkyLight/hemisphere
   ambient (cool sky tint, ~0.3-0.5) + cut directional ~30% + larger source angle.
   TARGET: no frame >25% pixels <40 luma AND >15% >=200 luma in the same shot.
2. **ENEMY POP.** Dark-gray blobs; black/gray dominant in 6/8 frames, dark fraction to
   63.7% — threats don't separate from the drab district. FIX: distinct silhouette +
   high-contrast treatment (emissive accent strips / vivid accent on dark chassis); enemy
   albedo+luminance clearly above environment band; verify a 20m enemy is identifiable <1s.
3. **MATERIAL DETAIL.** Flat/weak despite PBR+UV work: saturation 0.25-0.33, floor
   block-variance 274, mid-band 360-454 — low-frequency, low-contrast. FIX: normal-map
   detail + baked AO + grunge/dirt masks + decal/vertex-color variation + raise contrast.
4. **TWO UNREADABLE FRAMES.** shot_01 50.4% near-black, shot_04 63.7% (flattest). FIX:
   raise ambient floor (#1) + add 3-5 practicals (streetlamps, window glow, harbor
   floods) so every frame keeps shadow detail; re-capture, confirm <~25% <40 luma.
5. **NO PLACE IDENTITY.** Generic olive/brown/gray blockout — nothing reads as Plymouth.
   FIX: 2-3 recognizable Plymouth landmark silhouettes (Smeaton's Tower, Barbican, Sound
   approaches) + signage/architecture decals; first-time viewer names the location <5s.

SECONDARY: fix the stuck-enemy movement defect (StaticMeshActor_45 parking, 464+ events)
to protect Technical Quality.

## WHAT CLOSES THE GAP (3.45 -> 6.2)

"A finish gap, not a systems gap — the game runs, wins, and the numbers are honest."
Three clustered passes: (1) **lighting rig** (Visual Craft 2.5->4.5-5.0, First-Impression
2.5->4.0 by killing crushed-black frames); (2) **enemy pop pass** (Clarity ->4.5-5.0);
(3) **material detail pass** (Visual Craft further, Brand Fit ->5.0). Then a Plymouth
identity pass (Truthfulness/Clarity visible). **Do not spend effort on new geometry or
new systems until the existing district survives the lighting pass.** Realistically a
2-3 round arc; shortest path per round = lighting first, then enemies, then materials.

## ACTION TAKEN (night-lane, same session)
- **Fix #1 SHIPPED** (commit c4ad220): CommanderLevelFixSubsystem rebalance — SkyLight
  0.55->1.2 (ambient up; old fill tuned against WHITE graybox, district now DARK textured
  so ambient can rise without re-blowing), directional sun 0.7x->0.5x dim (10->5; pull
  blown ceiling under 15%), SourceAngle 1.0 deg (soften razor shadows). pkg45 -> round-041
  -> Ebert re-score.
- Fix #2 (enemy pop) + #3 (material detail) queued next per Ebert's order.
- Stuck-enemy defect: root-caused (engine LogCharacterMovement notify; enemy capsule at
  Z=72, feet ~16uu BELOW floor top, pinned on StaticMeshActor_45, downward normal, 475+
  events) — queued as secondary.