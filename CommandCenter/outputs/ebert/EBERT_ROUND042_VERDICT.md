# EBERT ROUND-042 VERDICT — 3.6/7 FAIL (enemy-pop VERIFIED; craft/geometry now the wall)

**Delegation:** deleg_e348c321 (leaf, 832.7s, completed 12:46:16). Scored the 8
round-042 shots with independent vision passes + pixel measurement (pixels
authoritative for exposure, vision for content/enemy readability).

## SCORE
| | r040 | r041 | **r042** | move |
|---|---|---|---|---|
| **OVERALL** | 3.45 | 3.575 | **3.6** | +0.025 |
| Visual Craft | 2.5 | 3.0 | **3.5** | +0.5 |
| Truthfulness | 4.0 | 4.0 | 4.0 | — |
| Clarity | 3.5 | 3.5 | 3.5 | — |
| Technical | 4.0 | 4.0 | 4.0 | — |
| Interaction | 4.0 | 4.0 | **3.0** | **−1.0** |
| Brand | 4.0 | 4.0 | **3.0** | **−1.0** |
| First-Impression | 2.5 | 2.5 | **3.5** | **+1.0** |

Weighted: 3.5·.25 + 4.0·.20 + 3.5·.20 + 4.0·.15 + 3.0·.10 + 3.0·.05 + 3.5·.05
= **3.60 vs 6.2 gate — FAIL**, no axis at 1.0.

## ENEMY-POP (#1 FIX) — VERIFIED, REAL, VISIBLE
Ebert (verbatim, truncated in log): *"YES — the fix is real and visible.
Independent vision passes on shots 01/02/03/05/06/07 all report vividly colored
enemies (saturated green quadrupeds, orange/tan crouching figures, pink/yellow
humanoids) that read clearly against the ground even in dark frames; no
charcoal-blend defect remains in any shot. This moved Visual Craft and
First-Impression upward (~+0.5 each vs round-041)."*
- **First-Impression +1.0 (2.5→3.5)** and **Visual Craft +0.5 (3.0→3.5)** — the
  baked M_ENEMY material fix is the single biggest axis mover yet. CONFIRMED.

## THE OFFSET — why the score barely moved (+0.025)
Ebert: *"Score barely exceeds round-041's 3.575 because the two targeted fixes
landed (enemy pop fully, blown exposure fully, shot_04 crushed partially) while
the PRE-EXISTING greybox craft, floating-geometry, and dark-frame defects —
which no one targeted — [hold it down]."*
- **Interaction 4.0→3.0 and Brand 4.0→3.0 (−1.0 each)** cancel the enemy-pop
  gains. Brand drop = the district still does not read as Plymouth (no
  landmarks/signage). Interaction drop + the brand drop are the NEW wall now
  that enemies pop. (Full per-axis reasoning is in the completion message; the
  log truncates it.)
- **shot_05 p99 = 255.0** — fully-clipped highlights present, likely an EMISSIVE
  sky object. New exposure defect to hunt.

## SHADOW-FLOOR (#2 FIX) — blown ELIMINATED, crushed PARTIAL
My pixel A/B (Rec.709 luma, crush<40/blow>=200), Ebert treating pixels as
authoritative: blown agg 9.6→5.1%, worst 23.9→12.5%, **0/8 frames >15% blown
(target MET)**; shot_04 crush 63.8→25.6%. BUT agg crushed FLAT (24.6→24.2%) and
**4/8 frames still >25% crushed** (shot_01 46.6, shot_02 44.4, shot_04 25.6,
shot_07 31.3; shot_02/06 REGRESSED darker). Practical lights are LOCALIZED —
dark framings outside their reach didn't lift.

## RANKED ROADMAP (Ebert's named bottlenecks → the wall between 3.6 and 6.2)
1. **GREYBOX CRAFT / material detail** — the district is flat low-poly with
   low-detail textures (round-040: "the gap is NOT graph plumbing; it's flat
   low-contrast textures + harsh lighting + blocky geometry"). Biggest lever.
   Per Commander: realistic PBR, GRAB FREE ASSETS (don't author what exists).
2. **FLOATING DISCONNECTED GEOMETRY** — "dark angular floating geometric masses
   (black monolith-like shapes) hanging overhead" + floating cubes (vision,
   shot_02/04). Placeholder-geometry cleanup: remove or ground them.
3. **DARK FRAMES (crushed 4/8)** — shadow floor needs a NON-localized lift for
   the dark framings (more practicals covering them, or a careful ambient
   bump that does NOT re-blow lit frames — round-041 flattening warning).
4. **PLYMOUTH IDENTITY (brand 3.0)** — landmarks/signage (harbor, period
   buildings) so the district reads as Plymouth, not a generic graybox arena.
5. **INTERACTION DEPTH (3.0)** — dropped; investigate (HUD/gameplay readability)
   once the craft wall moves.

## STRATEGIC READ
The targeted-fix loop (fix one defect → re-score) has hit its ceiling: enemy
pop + blown exposure both landed and the score moved +0.025 because the
FOUNDATIONAL craft (greybox district, floating geometry, dark frames) was never
targeted. Reaching 6.2 requires a CRAFT PASS (material/texture detail + geometry
cleanup + Plymouth identity), not more single-defect patches. This is the
big-work item for the remaining night window.

---

## ADDENDUM (late full-verdict delivery — corrects the record above)

The complete Ebert verdict arrived after this doc was committed. Two corrections,
recorded for honesty + to keep the next craft lever aimed correctly:

**1. The shadow-floor fix's practical lights were INVISIBLE, not merely localized.**
My line above ("practical lights are LOCALIZED — dark framings outside their reach
didn't lift") UNDERSTATES the finding. Ebert's actual words: **"NO shot shows any
of the 5 new practical lights (3 streetlamps, 2 harbor floods) — vision passes
across all 8 frames report ZERO visible fixtures or glow. The harbor-identity half
of the fix has no evidence in this set; the lights are either out of frame, not
firing, or too dim to register."** And the capstone: **"A fix that produces zero
visible evidence in the evidence set is not a fix."** The lights were spawned
(confirmed in-log) but produced no visible evidence — so the localized-fill AND
harbor-identity halves of that fix both landed on the floor.

**2. Ebert's RANKED roadmap (his actual order — my ranking above mis-ordered it).**
I put GREYBOX CRAFT at #1; Ebert's #1 was the dark frames + invisible practicals:
- **#1 Crushed dark frames + invisible practicals** — 4/8 >25% crushed (shot_01
  46.6%, shot_02 44.4%), aggregate crushed UNCHANGED at 24.2% despite the dedicated
  fix, AND the 5 point lights appear in NONE of the 8 shots. His fix directive:
  **"Re-shoot with the streetlamps/harbor floods actually inside camera frustum,
  and lift shadow-floor response (ambient/skylight floor or per-light attenuation)
  until no frame exceeds ~20% crushed."** — i.e. the lever is light VISIBILITY +
  placement (get them in frustum, make them register), NOT a blind ambient bump.
- **#2 Floating disconnected monoliths/platforms overhead** — "every shot carries
  unsupported floating slabs, cubes, spires, or overhang masses that read as
  pure-black voids (shot_01's slab swallows a large share of frame; shot_05's
  glowing hex-prism floats unattached; shot_04's isolated dark cube). Anchor or
  remove them — they are now the SINGLE MOST FRAME-DAMAGING craft defect."
- **#3 Material detail / greybox placeholder cleanup** — untextured flat walls,
  single tiling textures, plain ground planes, low-poly blob enemy meshes (vivid
  now but shapeless; "enemy silhouettes need real bestiary forms, not recolored
  capsules").
- **#4 Plymouth harbor identity** — nothing reads as Plymouth harbor; once #1's
  lights are in frame, extend identity into set dressing (dock geometry, signage,
  harbor silhouettes).

**Net:** the score (3.6) and the enemy-pop/shadow-floor verdicts stand, but the
#1 lever is light visibility + placement and floating-geometry anchoring/removal —
NOT the greybox-craft material pass I had ranked first. Round-043 (pillar/pit
material fix) addressed a #3-class defect; the #1/#2 items remain untouched.

Verse: Matthew 5:15 (ESV) — "Neither do people light a lamp and put it under a
bowl. Instead they put it on its stand, and it gives light to everyone in the
house." Chosen because this addendum corrects the record on five lamps that were
lit but hidden under a bowl (out of frustum / too dim / zero visible evidence):
the way forward is to set them on their stand — inside the camera frame, bright
enough to register — so they actually give light to the crushed frames instead of
producing a fix with no evidence.