# WRAITH-07 // ARC-XCOM — Character Production Design Doc

**Status:** Phase 1-2 written from Commander master prompt (attachment truncated at
Phase 2; phases 3-7 extrapolated to standard AAA pipeline). Reference image:
Commander's `Cyberpunk_Armored_Operative_Showcase.png` (2026-12-14).
**Compute:** HTPC Blender 4.2.23 LTS headless (CPU, 12c). Main is Commander's box — no heavy jobs.

---

## PHASE 1 — CREATIVE DIRECTION AND DESIGN IDENTITY

### 1.1 Core concept
WRAITH-07: a battle-hardened, heavily equipped futuristic combat operative in a hostile
industrial sci-fi environment. Four influences, synthesized into an ORIGINAL design:

- **X-COM tactical military engineering** — recognizable military silhouette, modular armor
  construction, practical equipment placement, military ID markings, functional attachment
  systems, reinforced protection.
- **ARC Raiders industrial scavenger engineering** — salvaged mechanical components,
  improvised repairs, asymmetrical armor (left pauldron heavy/rusted from donor mech,
  right lighter), exposed hardware, mismatched manufacturer parts, weathered paint/corrosion.
- **Cyberpunk advanced technology** — helmet optics, integrated comms, small illuminated
  electronics, exposed circuitry at seams, restrained RED + CYAN illumination, tactical
  computing hardware.
- **Classic boomer shooter identity** — imposing silhouette, heavy protective equipment,
  slightly exaggerated proportions (pauldrons, weapon), brutal industrial design, strong
  material contrast, instantly recognizable and dangerous.

### 1.2 Overall aesthetic
Heavy. Mechanically sophisticated. Battle-worn. Resourceful. Tactical. Intimidating.
Physically believable. Every major component exists for a reason. No generic futuristic
soldier.

### 1.3 Reference decode (from Commander's image — the quality bar)
- **Helmet:** fully enclosed segmented dome; horizontal visor slit glowing RED (HUD);
  angular jaw/mouth guard plate; small antenna + comms node; panel gaps with visible
  underlayer.
- **Torso:** layered chest plate over dark undersuit; abdominal segment plates (3-4
  overlapping bands); yellow/amber backpack module with two cylindrical canisters;
  antenna array; hose runs between backpack and torso.
- **Shoulders:** LEFT heavy layered pauldron, rusted/worn orange-brown metal with chipped
  paint; right lighter plate — deliberate asymmetry (scavenger story).
- **Coat:** tattered trench-coat lower panels + long sleeves' outer layer, dark fabric with
  a RED stripe running down the side; frayed hem geometry.
- **Arms/legs:** forearm and shin plates over undersuit; heavy boots; glove hardware.
- **Weapon:** large industrial rifle, angular, over-sized for the frame (boomer-shooter
  exaggeration).
- **Materials:** PBR — scratched/chipped paint on metal edges, rust blooms, grime in
  recesses, matte fabric vs semi-gloss metal vs emissive visor; wet reflective ground in
  presentation; neon rim light (red/cyan) in presentation renders only — the MODEL must
  read under neutral light.
- **Proportions:** 7.5-8 heads tall, broad shoulders, tapered waist.

## PHASE 2 — BLOCKOUT AND PROPORTIONS
(attachment ends mid-phase; standard continuation applied)

- Hero height 1.85 m; head unit = 0.235 m (≈7.9 heads).
- Modular construction: every piece is a separate named object in a module collection:
  HELMET, VISOR, TORSO_BASE, CHEST_PLATE, ABDOMEN_01..04, BACKPACK, CANISTER_L/R,
  ANTENNA, PAULDRON_L (heavy/rust), PAULDRON_R, COAT_FRONT_L/R, COAT_BACK, COAT_STRIPE,
  ARM_PLATE_L/R, FOREARM_L/R, HAND_L/R, THIGH_PLATE_L/R, SHIN_PLATE_L/R, BOOT_L/R,
  WEAPON, HOSE_01..02, POUCH_01..03.
- Blockout quality bar: readable silhouette from every angle under NEUTRAL light; no
  floating parts; contact points modeled (plate-into-plate overlaps, not gaps).
- Materials: named placeholder slots (MAT_armor_dark, MAT_armor_rust, MAT_coat,
  MAT_stripe_red, MAT_visor_red_emissive, MAT_backpack_yellow, MAT_metal, MAT_hose,
  MAT_undersuit) — swapped for baked PBR in Phase 5.

## PHASES 3-7 — EXTRAPOLATED AAA PIPELINE (standard continuation)
3. **Sculpt/detail:** multires + procedural detail pass — panel line insets, bolt/rivet
   rows, vent grilles, fabric folds on coat, wear shaping (edge chipping via geometry +
   masks).
4. **Hard-surface pass:** bevels everywhere (game-ready edge width), boolean panel cuts,
   greebles from kitbash (canisters, brackets, cables) — "don't make stuff you don't
   need": greebles sourced from CC0 packs where possible.
5. **PBR texturing:** baked ID/color/rough/metal/normal maps; base colors from the
   decoded palette (gunmetal, rust orange-brown, coat charcoal + red stripe, hazard
   yellow); edge wear/chipping/grime masks; emissive visor + small electronics.
   Reference textures: Poly Haven CC0 downloads in Tools/assets/staging/ (metal rust,
   fabric weave) as detail sources.
6. **Bake + game-ready:** high->low poly bake, 4K texture set, UE import path via
   Content/Characters/WRAITH07/ (commandlet, FBX with materials), collision set,
   physics asset placeholder for rig phase.
7. **Rig + cinematic render:** auto-rig (Mixamo humanoid mapping if available free; else
   manual Blender armature), then turnaround + beauty renders under neutral AND neon-rim
   presentation lighting for Ebert scoring.

## ACCEPTANCE (Ebert zero-trust bar ≥ 6.2)
- Reads AAA from EVERY angle under neutral light (no cinematic effects).
- Asymmetry story visible (rusted left pauldron vs clean right).
- Visor red glow + restrained cyan accents; no rainbow sci-fi.
- PBR: edge wear, rust blooms, grime in recesses; fabric vs metal contrast obvious.
- Silhouette recognizable in shadow (boomer-shooter test).

## LOG
- 2026-12-14 night: design doc + blockout script written (Tools/blender/wraith07_blockout.py),
  HTPC headless run pending. Poly Haven CC0 fetch running (16 texture/HDR targets).
