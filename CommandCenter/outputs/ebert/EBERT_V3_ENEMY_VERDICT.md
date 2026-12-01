# EBERT CRITIQUE REPORT — X-COM Enemy Asset Kit (v3 re-score)

**Artifact:** `The_Commander_Boomer_Shooter` X-COM enemy kit v3 — 5 FBX + hero/turn/scale/silh renders per enemy
**Artifact type:** 3D game assets (character models) with lit preview renders (Blender 4.2.23, EEVEE Next)
**Reviewed:** 2026-12-01 · Ebert round 3 (v3 re-score vs round-1 baseline `EBERT_ENEMY_VERDICT.md`) · Rubric: `Agents/Ebert/designs/zero_trust_likert_rubric.md` v1.0
**Generator:** `Tools/blender/bestiary_build.py` (v3, deterministic, hash-verified laptop↔HTPC)
**Build report / manifest:** `Tools/blender/out_bestiary/ENEMY_V2_BUILD_REPORT.md`, `Tools/blender/out_bestiary/bestiary_manifest.json`

**Scope rule applied (per task):** enemies only. The formal 13-criterion lighting-rig bar (`rig_evidence.py`) is **PENDING-RIG** — lighting is observed qualitatively below and is NOT scored in the axes. The level and lighting submissions are separate; not touched.

## EVIDENCE (all viewed with `vision_analyze`, 2026-12-01)

- `BESTIARY_Graytide.png` (720×900) — full view; `BESTIARY_Graytide_turn.png` (2160×900, 3 panels); `BESTIARY_Graytide_scale.png`; `BESTIARY_Graytide_silh.png`
- `BESTIARY_Ratline.png` — full view + two full-res region crops (feet; upper body/arms); `BESTIARY_Ratline_turn.png` — all 3 panels + full-res crop of head-neck junction (side panel)
- `BESTIARY_Drifter.png` — full view + full-res crop of the body's bottom edge; `BESTIARY_Drifter_turn.png` — all 3 panels + side-panel full-res crop; `BESTIARY_Drifter_silh.png`; `BESTIARY_Drifter_scale.png`
- `BESTIARY_Bulwark.png` — full view + full-res crop of feet; `BESTIARY_Bulwark_turn.png` — all 3 panels
- `BESTIARY_Harrower.png` — full view
- `bestiary_manifest.json` + `ENEMY_V2_BUILD_REPORT.md` (claims cross-checked against renders)

Evidence gap (disclosed, reflected in Technical Quality): no UE/in-engine import shot, no console, no topology/wireframe capture, no animation. The v1 gap of "one render per model" is closed — turn, scale and silh plates exist per enemy and were used.

---

## VERDICT

**VERDICT: ITERATE** — weighted total **4.85 / 7.0** against a 6.2 bar. (Round-1 was 3.325 → 3.33; delta **+1.525**.)
No axis is at 1.0, so no categorical fail — but the 6.2 bar is not met. Gap: **1.35 points.**
Two v1 delta asks are FAILED (Ratline head detachment; Drifter underside not clean). A negative result is a valid result; they are named plainly below.

| # | Axis | Weight | Score | Contribution |
|---|------|--------|-------|--------------|
| 1 | Visual Craft | 0.25 | 5.0 | 1.250 |
| 2 | Truthfulness | 0.20 | 4.5 | 0.900 |
| 3 | Clarity & Communication | 0.20 | 5.0 | 1.000 |
| 4 | Technical Quality | 0.15 | 5.0 | 0.750 |
| 5 | Interaction & Depth | 0.10 | 4.5 | 0.450 |
| 6 | Brand Fit | 0.05 | 5.5 | 0.275 |
| 7 | First-Impression Impact | 0.05 | 4.5 | 0.225 |
| | **TOTAL** | **1.00** | | **4.850** |

Threshold 6.2. Gap: **1.35 points.** No rounding applied; 4.85 < 6.2.

---

## 1. PER-AXIS TABLE

| # | Axis | Score | Evidence (anchored, observed) | What would raise it |
|---|------|-------|-------------------------------|---------------------|
| 1 | **Visual Craft** (25%) | **5.0** | All five renders are now fully framed (v1 cropping: FIXED — no head or appendage is cut in any hero), consistently staged (floor light pool + black void, one 3/4 camera), one disciplined mint/sage/oxblood palette, consistent bevel language. Harrower's low quadruped composition and Graytide's hunched pose are genuinely strong. Remaining finish gaps: shins blown to pure white in every Graytide view (hero + all 3 turn panels); blown-out floor light pools in front of the feet (Graytide, Ratline, Bulwark); Ratline legs read chrome/metallic; Bulwark reads top-heavy — wide slab shoulders over long thin legs and small feet; both weapons read as glowing boxes at 720 px; Harrower's scythes are flat plates, not curved bone blades. | Kill the blown whites (Graytide shins, floor pools) and make the two weapons resolve into their parts at hero resolution. |
| 2 | **Truthfulness** (20%) | **4.5** | Manifest numbers (tris 2184–7308, 65.7–187.0 KB, dimensions) are internally consistent with the report and the render file sizes/dimensions; known limits are honestly disclosed (procedural materials don't survive FBX, no rig/anim, capsule scale stand-in, 3-light rig deviation disclosed). BUT several render-visible claims fail: Drifter "nothing hangs below the body / single continuous swept manta planform, no notches" — a rounded lobe breaks the body's bottom edge in all six views I checked (hero, hero crop, turn P1, turn P2, side crop, silh plate, scale shot) and the outline is a faceted angular polygon with concave corners, not a swept manta; Ratline "six bone teeth in a recessed jaw seam" — no teeth visible in any view (closed tapered snout); Ratline pistol "trigger guard, glowing coil" — never clearly resolved (abstract green slab in hero); Bulwark rifle "stock, grip, foregrip, trigger guard" — only a barrel stub resolves (side panel); Harrower "dorsal ridge of bone spurs" — one flat triangle visible. Contact patches: the report's own probe medians (112.7–129.0) sit within ~10–25 units of the floor mean (93–139), and in the Ratline and Bulwark hero renders no distinct dark patch is visible under either foot. | Fix the two geometry claims (Drifter underside, Ratline teeth) or amend the report; make contact patches actually read in-frame. |
| 3 | **Clarity & Communication** (20%) | **5.0** | The v1 core defect — "five copies of one robot with different helmets" — is fixed. In the hero frames the five are now distinguishable at a glance: Graytide = small hunched gaunt humanoid, oversized cranium, clasped hands (confirmed single connected mass on the silh plate, hands breaking the torso outline); Ratline = tall narrow snouted biped; Drifter = flat hovering manta slab, 0.9 m clearance confirmed in the scale shot; Bulwark = wide slab-shouldered heavy with a horizontal visor slit (v1's white hook mass: GONE, clean slit in hero + turn); Harrower = low wide quadruped, four digitigrade legs + two distinct scythe forelimbs counted in the hero. Residual: Drifter reads as a faceted rhombus slab more than a manta (the silhouette ask is only half-met); Bulwark reads lanky, not tank; Ratline's snout reads as stacked slats/grille, weakly reptilian. | Sweep the Drifter outline into a real manta curve and give the Bulwark a planted heavy stance. |
| 4 | **Technical Quality** (15%) | **5.0** | Exports are lean and consistent (2,184–7,308 tris, 65.7–187.0 KB, per-enemy manifest with dimensions, heights, contact/emissive/weapon flags); no render failures; no z-fighting or broken textures observed in any viewed frame; scale shots are consistent (Graytide 1.39 m vs 1.8 m capsule reads ~77%, correct). BUT: the Ratline's head is NOT joined to the neck — a true geometric gap with the black background visible between head and neck cylinder, in all three turn panels and confirmed by full-res crop (an assembly defect any viewport would show); the Drifter's underside lobe is an unresolved geometry question; and no in-engine import, topology, or console evidence was submitted. | Join the Ratline head to the neck at the source; resolve/remove the Drifter underside lobe; submit an in-engine import + topology capture. |
| 5 | **Interaction & Depth** (10%) | **4.5** | Static assets — scored on inherent depth per rubric §2.5 (substitution noted). Depth is now designed, not accidental: per-enemy turn/scale/silh evidence (27-file kit), face detail on all five (visor slit, mandibles + venom sac, almond eyes, nasal slats), real weapons on Ratline/Bulwark, emissive cores/eyes on all five, a posed hunch on Graytide. Missing: no rig or animation (baked rest pose only — disclosed), no baked texture/wear layer (procedural only, doesn't survive FBX — disclosed), and the weapons don't resolve into parts at hero resolution. | One rigged idle pose per enemy and a baked material break-up layer (decal/wear/roughness) per asset. |
| 6 | **Brand Fit** (5%) | **5.5** | Palette discipline held across the set (mint, sage, forest, off-white, one oxblood accent per enemy, no purple gradients, no emoji, no slop); the silh plates are a restrained shape-language deliverable; the report is direct and unfussy and discloses its own rig deviation instead of hiding it. Minor deduction: the chrome-metallic leg read on the Ratline and the over-lit floor pools push the set from "engineered" toward "uncontrolled render." | Consistent matte value discipline on limbs and floor. |
| 7 | **First-Impression Impact** (5%) | **4.5** | The set now lands as a designed bestiary, not a blockout test: the Graytide's hunch and the Harrower's scythe crouch both have real moments, and the Drifter's hover clearance in the scale shot is a clean signature beat. But no single frame in the kit is hero-grade: the blown shins, the floor pools, the Ratline's floating head, and the Drifter's underside lobe all sit in-frame in the first three seconds. | One framed, unblown, defect-free hero shot per enemy — ideally the Drifter, since its reveal is the game's signature moment. |

**Weakest axes:** Truthfulness (4.5) and Visual Craft (5.0). Same defect seen from two sides this time: the renders show geometry the report claims doesn't exist (and vice versa).

**Strengths, specifically:** the five silhouettes are now five different animals (v1's core failure, fixed); framing is clean across all five; the Bulwark visor slit and Graytide hunch/hands-clasped/no-mouth reads all land; Harrower's quadruped rebuild is the strongest single asset of the round; the manifest/report are honest and internally consistent; the evidence discipline (turn/scale/silh per enemy) is exactly what round 1 asked for.

---

## 2. PER-ENEMY NOTES

**Graytide — best of the five; essentially ready.** Silhouette matches the brief on the silh plate: small, hunched (22° torso pitch reads), gaunt, oversized smooth cranium fused into a continuous nape (no collar — v1's "two displaced parts" fixed), hands clasped forward breaking the torso outline, short bent legs, no mouth (faint dark dash on the lower face is a texture smudge — minor). Eyes: alien almond, both intact, glowing, symmetric. Detached parts: none in any of the four views (hero, 3 turn panels, scale, silh plate) — v1's floating hand: FIXED. Contact shadow: present under both feet but weak — a soft disc washed out by the bright floor pool. Scale shot passes: clearly shorter than the 1.8 m capsule, consistent with 1.39 m. Defects: shins blown to pure white in every view; blown floor spot; soft white bloom at the crotch (lighting artifact, not geometry — verified on the turn); "metallic ankle ball" artifact: gone (only an integrated rounded ankle cap remains).

**Ratline — the weapon and spine are real; the head is floating.** Silhouette: tall, narrow, forward snout present but reads as stacked slats/grille, weakly reptilian (v1's "no snout": FIXED, "ribbed back": FIXED — the five-rib dorsal spine is clearly visible in the side turn panel). Pistol: PRESENT in the right hand; in the side turn panel the barrel, grip and a glowing coil/emitter resolve; trigger guard never clearly resolves; in the hero it reads as an abstract green slab with one glow dot. Teeth: the claimed "six bone teeth in a recessed jaw seam" are not visible in any view — the snout is a closed tapered block. **Defect (v1 ask FAILED):** the head is not joined to the neck. In all three turn panels a band of black background is visible between the underside of the head and the top of the neck cylinder; a full-res crop of the side panel confirms it is a true geometric gap, not a shadowed recess. This is the same failure class v1 named ("zero detached parts") and it is still present. Feet: no distinct dark contact patch under either foot in the hero (feet read slightly floating over the bright floor pool); rounded ankle caps are integrated (v1's metallic ball: gone); legs read chrome/metallic.

**Drifter — the legs are gone; the underside is not clean.** No legs, no rods, no spheres: confirmed in every view — v1's "must be legless" hard requirement and v2's five-rods spider stance: FIXED. Hover: 0.9 m clearance confirmed in the scale shot, with a body-shaped hover ellipse on the floor. Dorsal core: three low segmented glowing segments, intact and clearly emitting in all views. Filaments: a pair exists (two visible in the top-down turn panel; one in most views — acceptable, view-dependent occlusion). **Defect (v1/v3 ask PARTIALLY FAILED):** a rounded lobe breaks the body's bottom edge. Observed in six independent views: hero (left-of-centre underside, "protrudes clearly below the straight bottom edge"), hero full-res crop (rounded dome + a flat fin hanging below the baseline), turn panel 1 (hemisphere below the bottom edge, with a cast shadow on the floor proving it is physically beneath the slab), turn panel 2, side-panel full-res crop (flat side flush against the underside, curved side bulging below the edge line), and the silh plate (bulbous lobe breaking the lower outline). The report's claim "nothing hangs below the body" is not supported by the renders. Even if the lobe is the intended "centred head pod" (report: lowest vertex z=0.902, x=0.000), it is positioned at the centre of the underside — not at the front of the planform where a manta's head sits — and it reads as exactly the "rounded tip" the v3 brief deletes. Secondary: the planform is a faceted angular polygon (10 outline points → straight edges, concave corners, vertical cut at the left tip), not a swept manta curve; the "manta" read is half-met.

**Bulwark — face fixed, weight distribution not.** The v1 face defect is FIXED: a clean horizontal emissive visor slit in a dark recess in the hero and both front-facing turn panels; the white hook/mustache mass is gone. No detached or floating geometry in any view (v1's white shard, green hip block, floating fragments: all gone). Rifle: present, two-handed; the side turn panel resolves a long boxy rifle with a cylindrical muzzle/barrel stub and a green emitter; stock, grip, foregrip and trigger guard never resolve at 720 px — in the hero it reads as a glowing green block. Oxblood chest plate is now the focal point (darker armour, per report). Defects: silhouette reads top-heavy — huge cubic pauldrons over long thin tapered legs and small clawed feet; the side panel is "a thin vertical slab"; the "heavy wide walking tank" read is only half-met (shoulders wide, stance not); feet: no distinct dark contact patch under either foot in the hero — a bright blown floor pool sits in front of the left foot and the feet read light; a slight visual gap between pauldron and upper arm in the front panel; a small extra emissive dot at the neck.

**Harrower — the strongest rebuild of the round.** v1's "low fast silhouette stalker with scythe forelimbs" is now real: a low, wide, forward-pitched quadruped — not a biped. In the hero I counted four digitigrade legs (femur/tibia/tarsus/clawed foot) and two scythe forelimbs clearly distinct from the walking legs, sweeping forward with cutting edges. Head: low, two almond emissive eyes, mandible spikes, mouth seam (faint), glowing venom sac. All four feet show dark contact patches. No detached or floating geometry; fully in frame. Defects: the "dorsal ridge of bone spurs" is under-realised — one flat white triangular spur is visible in the hero, not a ridge; the scythe blades are flat plates rather than curved bone blades; the foreground scythe tip is over-lit (slight bloom); the rear segment's green lighting is a touch strong/uneven.

---

## 3. CATEGORICAL CHECK

| Rule | Result | Finding |
|------|--------|---------|
| Any axis at 1.0? | **NOT TRIGGERED** | Lowest axis is 4.5 (Truthfulness). No catastrophic failure. |
| Fabricated metric / testimonial / citation / result? | **NOT TRIGGERED** | No fabricated numbers, claims, testimonials, or citations presented as results. The manifest reports only measurable quantities (tris, KB, dimensions) and they are internally consistent with the report and the render files. Note: several *descriptive* claims (Drifter underside, Ratline teeth, weapon part detail) are not supported by the renders — that is scored into Truthfulness at 4.5, not a fabrication of metrics, so it does not trigger the 1.0 hard rule. |
| Artifact will not load or render? | **NOT TRIGGERED** | All 20 PNGs exist and render; all 5 FBXs exist per the manifest (binary import not independently verified — no in-engine shot submitted). |
| Fewer than 5 screenshots? | **NOT TRIGGERED** | 20 PNGs submitted, 14 viewed (all five heroes; Graytide turn/scale/silh; Drifter turn/silh/scale; Ratline turn; Bulwark turn). Coverage gap disclosed: no in-engine import, console, or topology capture — reflected in Technical Quality. |

**Categorical result: no automatic ITERATE from a 1.0.** The ITERATE verdict stands on the 4.85 total alone.

**Lighting (qualitative only — formal bar PENDING-RIG):** consistent green-tinted key/rim across the set; single shadow direction visible in the frames; emissives demonstrably glow (eyes/cores read self-lit); but the floor pools over-light the contact zones and the Graytide shins clip to pure white. No lighting-criterion scores issued until the 13-criterion `rig_evidence.py` pass lands; the disclosed 3-light rig deviation will be part of that pass.

---

## 4. V1 DELTA-ASK RECONCILIATION (by name)

| v1 ask (round-1 §5) | v3 status |
|---|---|
| 1. Unmistakable silhouettes per enemy | **MOSTLY FIXED.** All five are now distinct at a glance (hunched gaunt biped / snouted tall biped / legless hovering manta-slab / wide slab-shouldered heavy / low scythe quadruped). Residual: Drifter reads faceted-slab more than manta; Bulwark reads lanky, not tank. |
| 2. Zero detached parts | **NOT FIXED — REGRESSED IN ONE PLACE.** Graytide hand, Drifter boxes, Bulwark shard, Ratline prongs, Harrower hip fragments: all gone. BUT the Ratline's head is not joined to its neck — a true geometric gap, background visible, in all three turn panels (verified by full-res crop). |
| 3. Reveal rig + emissives + ground plane with contact shadow | **EMISSIVES FIXED / RIG PENDING / CONTACT PARTIAL.** Emissive eyes/cores present on all five (verified in-frame). Reveal rig: PENDING-RIG (13-criterion pass on HTPC; rig deviation disclosed in report — no score). Ground plane: present in all frames. Contact shadow: present but weak on Graytide; **not visible in-frame on Ratline or Bulwark** (washed out by the bright floor pool); Harrower's four patches read clearly; Drifter's hover ellipse is correct by design. |
| 4. Reframed/rescaled renders | **FIXED.** No cropped appendages or cut-off heads in any hero; consistent 3/4 camera; scale shots with 1.8 m reference per enemy (Graytide verified consistent at ~1.4 m; Drifter hover height verified). |
| 5. Weapons + second surface-depth layer | **PARTIAL.** Ratline pistol: present (barrel/grip/coil resolve in side turn view; reads as an abstract slab in hero; teeth absent). Bulwark rifle: present (barrel stub resolves; stock/grip/foregrip/trigger guard do not). Turnarounds: delivered (the "turn" ask is met). Rigged/posed variants and a per-asset material break-up layer: still absent (disclosed as outstanding). |

---

## 5. REMAINING DELTA LIST FOR BUILDERS (ranked by points-gained per effort)

1. **Join the Ratline's head to its neck** (or move the head down until the gap closes). Location: `bestiary_enemies` Ratline head/neck assembly. Expected: Visual Craft +0.5, Technical Quality +0.5, Truthfulness +0.5 (the "no detached parts" claim becomes true). Fixed = no background pixel visible between head and neck in any turnaround panel at 720 px.
2. **Resolve the Drifter's underside lobe.** Either re-position it as a real head pod at the FRONT of the planform (in-plane, not centre-underside) or merge it into the planform so the bottom edge is one clean continuous line. Location: Drifter planform/head pod placement. Expected: Truthfulness +1.0, Clarity +0.5, Visual Craft +0.5 — this is the single biggest claim-vs-render gap in the kit, and it is in the game's signature reveal enemy. Fixed = the silh plate shows a single clean underside outline with no lobe below it, and the report's "nothing hangs below the body" survives a side-view crop.
3. **Kill the blown whites.** Graytide shins clip to pure white in every view; the floor light pools over-brighten the foot zone on Graytide/Ratline/Bulwark. Expected: Visual Craft +0.5, Brand Fit +0.5. Fixed = no pixel on any body part at 255, and the foot contact zone is darker than the surrounding floor in every hero.
4. **Make the contact patches read in-frame on Ratline and Bulwark.** The probe values (median ~113–129 vs floor mean ~124–139) are too close to the floor to register at 720 px. Expected: Visual Craft +0.5, Truthfulness +0.5. Fixed = a visibly darker patch under each foot in the hero frame, not just in the probe log.
5. **Give the two weapons readable part structure at hero resolution.** Ratline: make the pistol's barrel/grip/trigger guard/coil resolve at 720 px (currently a green slab with one dot); Bulwark: resolve stock/grip/foregrip (currently a barrel stub). And either model the six snout teeth visibly or amend the report. Expected: Clarity +0.5, Visual Craft +0.5.
6. **Sweep the Drifter outline into a true manta planform** (replace the 10-point faceted polygon with a continuous curve; remove the concave corner notches and the vertical cut at the tip). Expected: Clarity +0.5, Visual Craft +0.5.
7. **Rebalance the Bulwark's stance** — widen the legs/feet or lower the crotch so the side view reads heavy and planted, not a thin slab on sticks. Expected: Clarity +0.5.
8. **Deliver the depth layers the report admits are missing:** one rigged idle pose per enemy (or at minimum one posed variant) and a baked material break-up (decal/wear/roughness) per asset. Expected: Interaction +1.0, Visual Craft +0.5.
9. **In-engine proof:** one UE import screenshot per enemy at 1:1 with the capsule reference, plus a topology/wireframe capture (also closes the manifest-vs-asset verification gap). Expected: Technical Quality +0.5.
10. **Micro-cleanup:** faint mouth smudge on Graytide's lower face; flat-plate Harrower scythes (curve the cutting edge) and single visible dorsal spur (make it a ridge); Bulwark pauldron/arm gap in the front view; Bulwark neck emissive dot; Ratline chrome-metallic leg read. Expected: Visual Craft +0.5 across the set.

**Cheapest path to 6.2:** items 1–4 are geometry-and-exposure fixes on already-existing models — roughly a day of generator work — and land the kit at approximately 5.95 (verified by re-weighting; Visual Craft caps at 7.0 after items 1–4, so later gains land mostly on Truthfulness/Clarity). That still sits below the bar: item 5 (weapon part structure, +0.10 effective after the cap) takes it to ~6.05, and item 8 (rigged pose + baked break-up, +0.10 effective) or item 6 (manta sweep, +0.10 effective after the cap) then takes it to ~6.15 — the set needs at least one more of items 5–9 to clear 6.2 (e.g., items 1–4 + 5 + 6 + 8 → ~6.25). Items 2 and 3 in particular are the difference between "the renders show the design" and "the design exists in the renders."

---

**VERDICT: ITERATE** — weighted total **4.85 / 7.0** (bar 6.2, gap 1.35). No categorical fail. Top 3 deltas: (1) Ratline head-neck gap, (2) Drifter underside lobe, (3) blown whites + invisible contact patches on Ratline/Bulwark.
