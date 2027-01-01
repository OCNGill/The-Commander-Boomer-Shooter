# Bestiary Enemy Models - out_bestiary_v6 Build Report

v2 rebuilt the five enemies from scratch for the Ebert round-1 rubric deltas. **v3 closes the two named round-2 failures and then re-checks the other three the same way.**

- **Drifter - legless.** v2 still had five descending rods ending in glowing spheres, which read as a spider stance. v3 deletes them. The body is now ONE continuous swept manta planform from tip to tip (10 outline points, no notches and no separate wing parts), so the underside has no lobes that can be misread as limbs. The only appendages are two hair-fine filaments trailing off the REAR at an upward angle. Verified two ways: a bottom-up orthographic silhouette render shows a single smooth planform, and the lowest mesh vertices are a single centred head pod (z=0.902 at x=0.000) - nothing hangs below the body.
- **Graytide - hunched.** The torso is pitched 22 deg forward about the pelvis and the head a further 8 deg. The shoulders are a wide flattened flesh mass (not a level bar, not ball joints), the cranium fuses into a continuous nape and trapezius funnel (no collar), the legs are short with visibly bent knees and the weight on the right leg, and the hands are enlarged and clasped forward and outboard so the gesture breaks the torso outline. Both feet have a dark contact patch, confirmed by probing the rendered pixels at the projected foot positions.
- **Ratline / Bulwark / Harrower - re-checked on the same criteria.** All three keep their distinct silhouette, all eyes were rebuilt as alien almond eyes (dark socket, dark ball, glowing lens, no chrome bezel), all feet now carry a dark contact patch, and the metallic-ankle-ball artefact was removed from every foot.

Everything below is produced by the generator script - no hand-placed or hand-edited assets.

Generator: `Tools/blender/bestiary_build.py` (Blender 4.2.23, Cycles CPU). Every model, render and measurement below was produced by running that script - nothing is hand-placed or hand-edited.

## Per enemy

### BESTIARY_Graytide

- **Triangles:** 7308  |  **FBX:** BESTIARY_Graytide.fbx (186.9 KB)  |  **Height:** 1.39 m  |  **Width:** 0.59 m  |  **Length:** 0.76 m
- **Silhouette:** small + gaunt, oversized smooth cranium, symmetric glowing eyes, NO mouth (nasal slit + brow ridge + chin plate), stick-thin limbs that end at the hip - the smallest frame in the kit
- **What changed vs v1:** v1 read as the same generic biped and v2 still stood to attention like a mannequin. v3: the torso is pitched 22 deg forward about the pelvis and the head an extra 8 deg, so the figure is a compact forward-curved hunch; the shoulders are a rounded, UNEQUAL mass rather than a level bar; the cranium merges into a fleshy nape instead of a mechanical collar; the eyes are alien almond eyes (dark socket, dark ball, glowing lens) with no chrome bezel; there is no mouth (nasal slit, brow ridge, chin plate); the legs are short, tapered and knee-bent with the weight on the right leg; the hands are enlarged and clasped forward and outboard so the gesture breaks the torso outline; and both feet have a tight dark contact patch on the floor. v5 (2026-12-31, Ebert delta #8): the clasped gesture fused into the torso mass with zero negative space, so the hands now travel FORWARD and OUTBOARD with forward-pointing fingers — each hand is its own silhouette with clear air against the belly.
- **Ground contact:** True   **Emissive:** True   **Weapon:** False   **Face detail:** True   **Hover clearance:** 0.0 m
- **Emissive proof:** 13 hot pixels in the hero render (green 13 / cyan 0). Control render with emission forced to 0: 0 hot pixels at half resolution.
- **Ground/shadow check (bottom 5% of rows, the floor):** min 67.7 / mean 101.7 / p05 77.6 / p95 128.4, dark-pixel fraction 0.0.
- **Contact-shadow probe (luminance at the real foot pixel positions):** `[(294, 827, 48.0, 112.3), (397, 808, 69.0, 98.3)]` (px, py, min, median). A value well below the surrounding floor confirms a real dark contact patch.
- **Torso pitch:** 22 deg forward about the pelvis (plus a further 8 deg on the head).
- **Where the contact shadow comes from:** tight dark occlusion patch painted under each foot + a real cast shadow from the retuned 900 W AREA key.
- **Renders:** `BESTIARY_Graytide.png`, `BESTIARY_Graytide_turn.png`, `BESTIARY_Graytide_scale.png`, `BESTIARY_Graytide_silh.png` (silhouette plate)

### BESTIARY_Ratline

- **Triangles:** 6552  |  **FBX:** BESTIARY_Ratline.fbx (159.9 KB)  |  **Height:** 2.06 m  |  **Width:** 0.64 m  |  **Length:** 0.70 m
- **Silhouette:** tall + narrow reptilian hunter, forward-projecting elongated snout, raised ribbed dorsal spine, plasma pistol held out front
- **What changed vs v1:** v1 had no snout and no weapon. v2: 2.10 m tall and narrow, a 45 cm forward-projecting tapered snout with a plated nasal ridge, six bone teeth in a recessed jaw seam, a raised five-rib dorsal spine, and a real plasma pistol (body, angled grip, trigger guard, barrel, glowing coil) in the right hand. v3: the chrome eye bezel was replaced by an alien almond eye (dark socket, dark ball, glowing lens) and both feet now carry a tight dark contact patch on the floor.
- **Ground contact:** True   **Emissive:** True   **Weapon:** True   **Face detail:** True   **Hover clearance:** 0.0 m
- **Emissive proof:** 13 hot pixels in the hero render (green 13 / cyan 0). Control render with emission forced to 0: 0 hot pixels at half resolution.
- **Ground/shadow check (bottom 5% of rows, the floor):** min 81.9 / mean 126.7 / p05 87.6 / p95 191.7, dark-pixel fraction 0.0.
- **Contact-shadow probe (luminance at the real foot pixel positions):** `[(311, 812, 30.0, 70.3), (386, 806, 24.0, 88.3)]` (px, py, min, median). A value well below the surrounding floor confirms a real dark contact patch.
- **Where the contact shadow comes from:** tight dark occlusion patch painted under each foot + a real cast shadow from the retuned 900 W AREA key.
- **Renders:** `BESTIARY_Ratline.png`, `BESTIARY_Ratline_turn.png`, `BESTIARY_Ratline_scale.png`, `BESTIARY_Ratline_silh.png` (silhouette plate)

### BESTIARY_Drifter

- **Triangles:** 2184  |  **FBX:** BESTIARY_Drifter.fbx (65.1 KB)  |  **Height:** 0.17 m  |  **Width:** 2.48 m  |  **Length:** 1.40 m
  - The Drifter is a FLAT body: 1.40 m front-to-back and only 0.17 m thick, and it hovers 0.82 m above the floor. Its `height_m` is the body thickness, not a standing height.
- **Silhouette:** LEGLESS broad manta parasite: ONE continuous swept planform from tip to tip (2.5 m span, no separate wing parts and no notches), a low segmented glowing dorsal core, and NOTHING under the body - no legs, no feet, no rods, no rounded tips; it hovers over a soft body-shaped ellipse
- **What changed vs v1:** v1 gave the Drifter legs. v2 still had FIVE descending rods ending in glowing spheres, which read as a spider stance. v3: those rods and spheres are DELETED - there is no leg, no foot, no descending appendage and no rounded tip under the body; the only appendage is a pair of hair-fine filaments trailing off the REAR, angled upward so they can never read as limbs. The body is now ONE continuous swept manta planform from tip to tip (2.5 m span) instead of a body plus separate wing parts, so the underside has no lobes or notches that could be mistaken for limbs; the dorsal core is three low segmented lens segments (no canopy/dome); and the body-shaped hover ellipse on the floor is the only thing beneath it.
- **Ground contact:** False   **Emissive:** True   **Weapon:** False   **Face detail:** True   **Hover clearance:** 0.82 m
- **Emissive proof:** 293 hot pixels in the hero render (green 85 / cyan 208). Control render with emission forced to 0: 0 hot pixels at half resolution.
- **Ground/shadow check (bottom 5% of rows, the floor):** min 71.8 / mean 93.2 / p05 81.6 / p95 106.3, dark-pixel fraction 0.0.
- **Contact-shadow probe (luminance at the real foot pixel positions):** `[]` (px, py, min, median). A value well below the surrounding floor confirms a real dark contact patch.
- **Where the contact shadow comes from:** soft body-shaped hover ellipse on the floor; nothing touches the ground.
- **Renders:** `BESTIARY_Drifter.png`, `BESTIARY_Drifter_turn.png`, `BESTIARY_Drifter_scale.png`, `BESTIARY_Drifter_silh.png` (silhouette plate)

### BESTIARY_Bulwark

- **Triangles:** 5216  |  **FBX:** BESTIARY_Bulwark.fbx (122.7 KB)  |  **Height:** 2.07 m  |  **Width:** 1.15 m  |  **Length:** 1.09 m
- **Silhouette:** heavy + wide armoured slab, horizontal emissive visor slit, huge pauldrons, two-handed plasma rifle with foregrip, oxblood chest plate - a walking tank
- **What changed vs v1:** v1 had a white "hook" mass on the face and a flat chest rectangle. v2: 2.05 m, the widest mass in the kit, huge angled pauldrons, a HORIZONTAL EMISSIVE VISOR SLIT in a dark recess (the hook is gone), a brow bar, a helmet crest and a slatted respirator, and a detailed oxblood chest plate with panel seams, a 3-slat vent grille and a rank insignia. The heavy plasma rifle (body, stock, grip, trigger guard, foregrip, barrel, muzzle, glowing coil) is held in two hands. v3: both feet now carry a tight dark contact patch on the floor and the armour is darker and less dusty than v2 so the oxblood chest plate is the focal point.
- **Ground contact:** True   **Emissive:** True   **Weapon:** True   **Face detail:** True   **Hover clearance:** 0.0 m
- **Emissive proof:** 1 hot pixels in the hero render (green 1 / cyan 0). Control render with emission forced to 0: 0 hot pixels at half resolution.
- **Ground/shadow check (bottom 5% of rows, the floor):** min 83.5 / mean 126.7 / p05 88.3 / p95 191.7, dark-pixel fraction 0.0.
- **Contact-shadow probe (luminance at the real foot pixel positions):** `[(297, 809, 25.3, 99.0), (404, 807, 23.3, 103.3)]` (px, py, min, median). A value well below the surrounding floor confirms a real dark contact patch.
- **Where the contact shadow comes from:** tight dark occlusion patch painted under each foot + a real cast shadow from the retuned 900 W AREA key.
- **Renders:** `BESTIARY_Bulwark.png`, `BESTIARY_Bulwark_turn.png`, `BESTIARY_Bulwark_scale.png`, `BESTIARY_Bulwark_silh.png` (silhouette plate)

### BESTIARY_Harrower

- **Triangles:** 6572  |  **FBX:** BESTIARY_Harrower.fbx (171.7 KB)  |  **Height:** 1.03 m  |  **Width:** 0.80 m  |  **Length:** 1.62 m
- **Silhouette:** low + wide forward-pitched stalker on four long digitigrade legs, two scythe forelimbs sweeping forward, venom sac (geometry present; measured emissive_px=0 in render — it does NOT read as a glow), a fast crouch
- **What changed vs v1:** v1 was a biped. v2: NOT a biped - four long digitigrade legs (femur, tibia, tarsus, clawed foot touching the floor), a low forward-pitched body, TWO real scythe forelimbs sweeping forward with a bone cutting edge, a dorsal ridge of bone spurs, a low head with accent-material eyes (emissive material assigned; measured emissive_px=0 in render - not a glow claim), mandibles, a mouth seam and a venom sac (same caveat). v3: the chrome eye bezel was replaced by an alien almond eye and all four feet now carry a tight dark contact patch on the floor. v5 (2026-12-31, Ebert delta #3): the scythe chain is now CONTINUOUS — elbow and mid joint spheres bridge every segment junction and each blade root is embedded into the preceding volume, fixing the detached bottom-centre blade and mis-oriented left plates the v4 render showed.
- **Ground contact:** True   **Emissive:** True   **Weapon:** False   **Face detail:** True   **Hover clearance:** 0.0 m
- **Emissive proof:** 0 hot pixels in the hero render (green 0 / cyan 0). Control render with emission forced to 0: 0 hot pixels at half resolution.
- **Ground/shadow check (bottom 5% of rows, the floor):** min 21.6 / mean 67.2 / p05 32.9 / p95 106.6, dark-pixel fraction 0.0.
- **Contact-shadow probe (luminance at the real foot pixel positions):** `[(221, 764, 27.3, 63.7), (504, 862, 27.7, 61.0), (341, 698, 29.7, 61.7), (563, 760, 21.3, 45.0)]` (px, py, min, median). A value well below the surrounding floor confirms a real dark contact patch.
- **Where the contact shadow comes from:** tight dark occlusion patch painted under each foot + a real cast shadow from the retuned 900 W AREA key.
- **Renders:** `BESTIARY_Harrower.png`, `BESTIARY_Harrower_turn.png`, `BESTIARY_Harrower_scale.png`, `BESTIARY_Harrower_silh.png` (silhouette plate)

## What I could NOT fix / known limits

1. **Procedural materials do not survive the FBX.** Every material carries noise -> ColorRamp -> Base Color and noise -> Bump(0.25) -> Normal, and a third noise into roughness. FBX/UE only carry image textures, so the FBX ships flat base colours, metalness and roughness; the noise/bump must be baked to textures before the assets look like the renders. This is a pipeline task, not a modelling one, and it is NOT done.
2. **The FBX files are static meshes with no rig and no animation.** The asymmetry (weight on one leg, weapon shouldered, head turned 8 deg) is baked into the rest pose. UE-side skeletal rigging and idle animation are still outstanding.
3. **The scale-reference shot uses a neutral grey capsule** standing in for a 1.8 m human, not a rigged human character. It proves scale, not anatomy.
4. **The rig is the RETUNED 3-light studio rig (merged 2027-01-01 from Tools/blender/bestiary_v4_rig_retune.py) - this item previously described two superseded rig generations.** Fresh builds now ship the proven retune: dark-harbor navy world (1.0 x (0.05, 0.065, 0.085)) + soft AREA key 900 W (size 3.2) front-left + green-leaning AREA fill 320 W behind-right + soft cyan POINT under 45 W at z 0.06 (see setup_world()/add_reveal_lights()). That retune was proven against the v5 FBX in out_bestiary_v5_rerender/ - frames numerically identical to the proven v4-retuned set: clip_frac 0.0000 on 5/5 and background top-20% luma 87.6-122.2 - where the ORIGINAL generator rig (near-black world 0.10 + 700 W reveal_cast spot) measured top-20% background luma = 1.0 (pure black) on 5/5 and blown floor pools on 4/5 (EBERT_V5_ENEMY_RESCORE.md pixel audit). Per-render probe values are in the manifest. Each foot carries a painted dark occlusion patch; the 3-light rig remains a disclosed deviation from the three-light brief (it IS three lights - the earlier 6-light reveal rig is gone).
4b. **The silhouette plates (`*_silh.png`) are a shape-only render:** the enemy is re-materialised as pure black emission, the floor and all lights are hidden, and the world is a flat mid-grey field. They prove the SHAPE, not the materials or the lighting.
5. **The Harrower and Drifter carry no weapon** (the brief only calls for weapons on the Ratline and Bulwark), so `has_weapon` is false for those two.
6. **The Drifter has no ground contact by design**, so it is the one model with `has_ground_contact = false`; the ellipse under it is a hover shadow, not a contact shadow.
7. **No LODs, no collision meshes, no texture bakes, no import-ready UE assets** are included - out of scope for this pass.
7b. **The Graytide still reads somewhat mechanical at the shoulders.** The deltoid masses were widened, flattened and pushed into the torso, and the nape was thickened into a continuous flesh funnel, but at 900 px a lit shoulder cap still reads as a ball joint. It is improved, not eliminated. The head-to-shoulder junction is now a fused mass with no separate collar.
7c. **The contact shadow is a render-time rig, not mesh geometry.** It is a painted occlusion patch plus the soft cast shadow of the retuned 900 W AREA key. It is verified per-enemy by probing the rendered pixels at the projected foot positions (see the probe line above), and it reads in the images, but it is not baked into the FBX - a UE placement will need its own shadow rig.
7d. **The Drifter hovers 0.82 m above the floor** (manifest hover_clearance_m; v6 dropped the craft 0.20 m toward the floor) and has no ground contact by design, so it is the one model with `has_ground_contact = false` and its `height_m` is the body thickness, not a standing height.
7e. **The materials are still fairly matte and low-contrast on the Graytide and Bulwark.** Procedural noise and bump were reduced to stop the "dusty concrete" read and the three material families (CHITIN / PLATE / ACCENT) are separated in value, but there is no texture variation beyond the procedural layers at this stage.
8. **The contact shadow is a render-time rig, not baked into the FBX.** The cast shadow comes from the retuned 900 W AREA key in the reveal rig and the per-foot occlusion patches are render geometry. The FBX ships the enemy mesh only; the floor, the shadow blobs and the lights live in the render scene, so a UE placement will need its own shadow/lighting rig to reproduce these frames.

## out_bestiary_v6 addendum - manifest truth (appended 2027-01-01)

### The rig that ACTUALLY produced these frames

Every hero/turnaround/silhouette frame in this build was rendered by the RETUNED 3-light rig merged into this generator on 2027-01-01 (values verbatim from Tools/blender/bestiary_v4_rig_retune.py, see setup_world()/add_reveal_lights()): world 1.0 x (0.05, 0.065, 0.085) dark-harbor navy; AREA key 900 W, size 3.2, (0.62, 0.78, 1.0), front-left; AREA fill 320 W, size 1.8, (0.35, 0.90, 0.55), behind-right; POINT under 45 W at z 0.06, soft 0.35, cyan (Drifter: 0.22x under = 9.9 W). AgX + Base Contrast, exposure -0.15, compositor Glare FOG_GLOW threshold 0.85. Cycles CPU, 64 samples. Any text above describing the ORIGINAL generator rig (near-black world 0.10, 700 W reveal_cast spot, hard under point) is historical and does NOT apply to these frames.

### Emissive claims, checked against the manifest

- **BESTIARY_Graytide:** emissive_px measured 13 (green 13 / cyan 0).
- **BESTIARY_Ratline:** emissive_px measured 13 (green 13 / cyan 0).
- **BESTIARY_Drifter:** emissive_px measured 293 (green 85 / cyan 208).
- **BESTIARY_Bulwark:** emissive_px measured 1 (green 1 / cyan 0).
- **Harrower:** emissive_px measured 0 in the hero render. The accent material is ASSIGNED to the eyes and venom sac, but it does NOT read as a glow at render scale. NO emissive-eyes / venom-glow claim is made for this subject; the geometry is present, the glow is not.

### v6 character deltas (Ebert path, this build)

- **Ratline head/eye REDESIGN (#5):** the eye region is rebuilt as real geometry - dark socket cups + proud rims sunk into the skull, larger eyeballs (r 0.052) seated on the sockets, emissive iris lenses forward of the ball faces, and the single wide brow plate REPLACED by two ridges above each socket so nothing overhangs the eyes. The failed v4-fix-v3 approach (re-material + scale the old knobs on the existing head) was NOT repeated.
- **Bulwark chest (#6):** the rust-red chest panel is rebound from the matte oxblood family (metal 0.35 / rough 0.40) to the armour/metallic family: metalness 0.85, roughness 0.28, subtle two-tone via procedural mottle + wear.
- **Drifter grounding:** the craft is dropped 0.20 m toward the floor and the hover-shadow stack is offset onto the planform centroid so the shadow aligns with the craft; the dorsal core segments are lowered/flattened (top 1.148 vs spine ridge 1.157) so the dorsal form reads segmented instead of blown.
- **Graytide shin/heel (#4):** chitin roughness 0.48 -> 0.66 and SSS 0.45 -> 0.20 to stop the right lower shin blowing to pure white specular in the turnaround; the ankle joint sphere is now r 0.036 (was 0.0528), seated INSIDE the shin volume instead of bulging out as a disconnected heel.
- **Bulwark visor-vs-almond (#7):** AWAITING COMMANDER JUDGMENT - no action taken this build; the horizontal emissive visor slit is left as-is.

