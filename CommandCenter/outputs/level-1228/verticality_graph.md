# Verticality Graph — M_Blockout01 Monolith Traversal
Grounded in: Docs/generated/level_transforms.json (read directly, 62 actors), LEDGER LEVEL-02/03 + EBERT-LEVEL-01, Docs/DESIGN.md (locked rules), nightshift SEED_PROMPT_identity_pass.md (keep+anchor doctrine). INFERRED labeled. Jump budget: **250uu**, implied by the pillar rises 200/190/190uu (LEVEL-02) — treat 250uu as the hard ceiling for any single jump.

## 1. Measured node table (world-space, uu)

| Node | Loc (x,y,z) | Scale | Top/surface z | Group |
|---|---|---|---|---|
| BO_PlayerStart | (0, -1500, 100) | — | 100 | playerstart |
| BO_Floor_N/S/E/W | slabs at z=0 | (40,30.75/4.75,1) etc. | 0 (deck) | floor |
| BO_Pillar_Center | (0, 0, 300) | (4,4,6) | ≈600 | pillar |
| BO_PillarStep_1 | (233.8, 135, 185) | (1.4,1.4,0.3) | 185+ | pillar |
| BO_PillarStep_2 | (-233.8, 135, 375) | (1.4,1.4,0.3) | 375+ | pillar |
| BO_PillarStep_3 | (0, -270, 565) | (1.4,1.4,0.3) | 565+ | pillar |
| PU_KeyGreen_PillarTop | (0, 0, 620) | (40,40,40) | 620 | PU |
| LGT_KeyGreen | (0, 0, 750) | — | — | light |
| BO_Platform_NE | (1200, 1200, 250) | (8,8,5) | **500** (EBERT: deck top z=5.00 m) | platform |
| BO_Ramp_NE | mid (1120, 50, 250), roll −18.435° | (4,15.811,0.5) | ends: low (1120,−700,0) → high (1120,800,500) | ramp |
| PU_Armor_Platform | (1300, 1300, 520) | (1.143³) | 520 | PU |
| BO_PitFloor | (-1200, -1200, -125) | (10,10,0.5) | ≈−100 | pit |
| PU_Health_Pit | (-1150, -1150, -100) | — | −100 | PU |
| PU_KeyRed_Pit | (-1250, -1250, -100) | — | −100 | PU |
| Pit rim W/N/S | (-1500,-1300,0) / (-1200,-1100,0) / (-1200,-1500,0) | — | 0 | pit |
| Pit rim E1/E2 | (-900,-1462.5,0) / (-900,-1137.5,0) | (0.5,1.25,2) | 0 | pit |

## 2. Traversal graph (edges = measured or budget-checked)

```
PLAYERSTART (0,-1500,100)
  ├─ GROUND (floor z=0) ────────────── primary plane
  │    ├─ RAMP_NE low end (1120,-700,0)      [walk-up, slope 18.4° measured]
  │    │    └─ RAMP_NE high end (1120,800,500) [continuous slope, LEVEL-02 verified]
  │    │         └─ PLATFORM_NE deck (z=500, south edge y=800)  [LEVEL-03: high end coincident with deck → reachable]
  │    │              └─ PU_Armor_Platform (1300,1300,520)      [+20uu above deck; walk/step, INFERRED trivial]
  │    ├─ PIT mouth: rim gap E1↔E2, x=-900, y −1450..−1150 (~300uu opening, measured from rim transforms)
  │    │    └─ drop into PIT (floor ≈ −100)                     [drop ≈100uu, no jump needed]
  │    │         ├─ PU_Health_Pit (-1150,-1150,-100)
  │    │         ├─ PU_KeyRed_Pit (-1250,-1250,-100)
  │    │         └─ EXIT: step-up ≈100–125uu through rim gap     [≤250uu budget ✓; LEVEL-02 calls it "pit exit ramp ... flush"]
  │    └─ PILLAR CLIMB (center 0,0):
  │         ground(0) → Step_1 (185)      rise 185 ✓ <250
  │         Step_1 → Step_2 (375)         rise 190 ✓ <250
  │         Step_2 → Step_3 (565)         rise 190 ✓ <250
  │         Step_3 → pillar top (≈600)    rise ≈35 ✓
  │         pillar top → PU_KeyGreen (620) +20 ✓ (pickup floats 20uu above top)
  └─ SPAWN WP (0,-1450,40) — enemy ingress, 50uu from start
```

**Ring geometry (measured):** steps sit 120° apart around the 4m pillar (EBERT-LEVEL-01: "ledges 120° apart around a 4.00m pillar"). Step_1 (233.8,135) / Step_2 (−233.8,135) / Step_3 (0,−270) — horizontal spacing between adjacent steps ≈ 400–470uu (INFERRED from coords: Δ between Step_1↔Step_2 ≈ 468uu, Step_2↔Step_3 ≈ 408uu, Step_3↔Step_1 ≈ 408uu).

## 3. Jump-budget audit (250uu ceiling)

| Edge | Rise | Verdict |
|---|---|---|
| ground → Step_1 | 185 | ✓ |
| Step_1 → Step_2 | 190 | ✓ |
| Step_2 → Step_3 | 190 | ✓ |
| Step_3 → pillar top | ~35 | ✓ |
| pillar top → keycard | 20 | ✓ |
| ground → pit floor | drop ~100 | ✓ (fall) |
| pit floor → grade (exit) | ~100–125 | ✓ |
| ground → ramp low end | 0 | ✓ (walk) |
| ramp → platform deck | 0 (ramp IS the access) | ✓ |
| deck → armor | 20 | ✓ |

**All measured edges pass.** The 250uu budget is never stressed above 190. EBERT-LEVEL-01's "not traversable" finding was a RENDER read (ledges with no intermediate surface in-frame), not a geometry failure — LEVEL-03 independently proved the level completable from the map.

**Horizontal gap risk (INFERRED):** 400–470uu between steps at 600 UU/s run speed is ~0.7s of air time — fine for the budget, but the ledges are small (scale 1.4 → ~140uu pads). Add half-land steps at ~90–100uu rises mid-arc (see §4) so the climb reads AND is forgiving; keep every new rise ≤250.

## 4. Anchor/support geometry — TONIGHT (keep+anchor doctrine)

Doctrine (SEED_PROMPT_identity_pass.md #2, measured): the monoliths are **intentional climb points**; they read as "floating disconnected monoliths" only because they are untextured with black undersides (NIGHT-042: "floating monoliths overhead remain"; shot_01 black underside, NIGHT-043). **Default = KEEP + ANCHOR. NO deletion.**

Anchor plan per node (all additions, zero removals):

| Node | Anchor/support to add tonight | Material |
|---|---|---|
| BO_Platform_NE (z=500) | 2–4 pier/column supports from grade to deck underside (z=0→500), set back from the south edge so the ramp landing stays clear; skirt/base course at grade | STAGED brick or concrete; rusty_metal columns (Poly Haven staged) |
| BO_PillarStep_1/2/3 | Bracket/corbel geometry under each ledge tying it back to BO_Pillar_Center shaft (the ledge "grows" from the pillar — explains why it's there); optional rock base under Step_3 if it reads floating from ground cams | brick (BO_Pillar_Center already re-textured M_MAT_wall_0 per NIGHT-043 — match it) |
| BO_Pillar_Center | Already anchored to grade (base z=0); add buttress ring at base + the keycard glow fixture so the top reads | M_MAT_wall_0 brick (verified persisted NIGHT-043) |
| PU_Armor_Platform | It sits 20uu above the deck — add a small pedestal/plinth so it reads placed, not hovering | metal_plate (staged) |
| Pit | Rim is real (5 rim actors measured); add rim coping texture + the exit-gap marker light so the hole reads as designed | M_MAT_road asphalt on PitFloor/Rim (verified persisted NIGHT-043) |
| Black undersides | Every monolith underside gets a material with albedo > 0 (the "black triangle" in shot_01 was an unlit underside) — underside mats = dark concrete/rock, never DefaultMaterial | staged rock/concrete |

Support-geometry rules INFERRED:
1. Anchors must not block the ramp landing (keep y>800 south of platform edge clear) or the pit exit gap (x≈−900, y −1450..−1150 clear).
2. Anchors stay inside the floor-slab footprint so they never read as outside-the-world.
3. No anchor may raise any traversal rise above 250uu — re-audit §3 after placement.

## 5. Readability fixes tied to the graph (cross-ref district_level_design.md §5)
- Pillar climb must read in-frame: ground camera at ~(600,−600,eye 170) aimed at (0,0,620); LGT_KeyGreen (0,0,750) in frustum.
- Platform landing: CAM_PLAT eye z=2.40 is BELOW deck z=5.00 (EBERT measured) → raise to ~5.5–6.0 or add mid-slope cam at (1120,50,~2.5).
- Pit exit: render path must draw the floor cut (dead `cut` at render_level.py:1027); rim-gap marker light.

## 6. Verification
- Traversal test: bot/manual run completes ground→pillar top→keycard and ground→pit→exit→ramp→platform→armor without exceeding 250uu jumps (all measured rises ≤190).
- Render test: 9-frame set re-shot; keycard ≥ readable px in ≥5/6 ground frames; ramp landing front-facing; pit samples show G_Pit red (Ebert's 0/1543 fail condition must flip).
- Anchor test: fresh-process readback (NIGHT-043 pattern) confirms supports persisted and no actor deleted (62-actor baseline ± additions only).
