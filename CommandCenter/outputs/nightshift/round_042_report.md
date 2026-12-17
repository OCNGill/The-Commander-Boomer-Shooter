# ROUND 042 — Enemy-Pop + Shadow-Floor Verification (pkg46c / bot46)

**Build:** pkg46c (RESULT: PASS) — first package carrying BOTH Ebert round-041
fixes: enemy-pop (#1) + shadow-floor (#2). pkg46/pkg46b FATAL on two C++ type
errors in the practical-light bind (C2440 `GetLightComponent()` returns base
`ULightComponent*`; C2039 `SetAttenuationRadius` lives on `ULocalLightComponent`,
not the base) — fixed by casting to `ULocalLightComponent*` (4bacec1).
**Map:** M_Blockout01 · **Log:** round_042_log.txt · **Shots:** round_042_shots/ (8)

## HEADLINE — 6th CONSECUTIVE WIN
`BOT SUMMARY: elapsed=40.5 shots=131 hits=115 kills=15 wave=3 health=42 won=1 lost=0`
— 87.8% hit rate, full 15/15 clear, 40.5s. Gameplay SOLID through both visual
fixes (wins: 037/038/039/040/041/042).

## ENEMY-POP FIX VERIFIED (#1 — Ebert's capstone weakness)
The 24 bestiary MICs were Interchange `FBXLegacyPhongSurfaceMaterial` with
near-black bodies (DiffuseColor ~0.04), GlobalParameter-locked (unretintable).
Fix = fresh baked `M_ENEMY_<Type>_Body` + `M_ENEMY_<Type>_Glow` assets assigned
to each mesh's body slots, contrast slots kept (subagent deleg_0975f892,
verified status=OK fresh-process probe; committed 6cbb921/95c2f4d, merged 119a0fd).
- **shot_04:** "small vivid orange-red/amber figure … saturated warm tones that
  stand out against the gray fence and blue sky, rather than a dark charcoal
  silhouette." ✅
- **shot_02 (the DARK frame, 44% crushed):** "vivid, saturated GREEN insectoid
  … casts its own shadow … reads clearly, NOT lost in shadow." ✅ Enemy-pop is
  ROBUST in dark framings — enemies pop even where the district is crushed.
- All 5 practical lights live in-log: `Practical light added: CommanderStreetlampE/W/S,
  CommanderHarborFloodNE/NW`.

## SHADOW-FLOOR FIX — PARTIAL (blown ELIMINATED, crushed REMAINS)
SkyLight 1.2->2.0, sun 0.5x, + 5 practical point lights. Pixel A/B (Rec.709
luma 0-255, crushed=<40, blown=>=200) vs round-041:

| Metric            | r041   | r042   | verdict |
|-------------------|--------|--------|---------|
| AGG blown         | 9.6%   | 5.1%   | IMPROVED |
| WORST blown       | 23.9%  | 12.5%  | IMPROVED |
| frames blown>15%  | —      | 0/8    | TARGET MET |
| shot_04 crushed   | 63.8%  | 25.6%  | MAJOR IMPROVE |
| AGG crushed       | 24.6%  | 24.2%  | FLAT |
| frames crush>25%  | —      | 4/8    | TARGET 0/8 MISS |

Per-frame crushed (r041 -> r042): shot_00 7.1->0.2, shot_01 54.1->46.6,
shot_02 6.0->**44.4 (REGRESSED)**, shot_03 17.1->12.1, shot_04 63.8->25.6,
shot_05 17.6->14.0, shot_06 2.9->**19.2 (REGRESSED)**, shot_07 28.3->31.3
(blown 18.9->1.0, dual-clip blown FIXED).
- **Blown-out is SOLVED** (practicals + dimmed sun; 0/8 >15%).
- **Crushed is NOT solved** — 4/8 frames still >25% (shot_01/02/04/07). The
  rebalance is framing-dependent: shot_04 fixed, but shot_02/shot_06 went DARKER
  (practicals are localized; those framings sit outside their reach, and SkyLight
  2.0 alone did not lift them). Vision confirms these frames are still LEGIBLE
  (dark zones retain texture/form) but the crush metric is above Ebert's bar.

## REMAINING WEAKNESSES (ranked, pre-Ebert)
1. **Crushed frames** — 4/8 >25% (shadow floor needs a non-localized lift for
   the dark framings, or the metric target needs revisiting given legibility).
2. **Floating disconnected monoliths/platforms overhead** — vision confirms
   "dark angular floating geometric masses (black monolith-like shapes) hanging
   overhead" + a floating cube (shot_04). Placeholder-geometry cleanup (#3).
3. **Plymouth identity** (#4) — practicals add harbor/street atmosphere, but
   landmarks/signage still thin.

## EBERT RE-SCORE
Dispatched (deleg_e348c321) on the 8 round-042 shots — arbitrates whether the
enemy-pop fix moved Visual Craft / First-Impression and the shadow-floor fix
moved Clarity/crushed, and re-ranks the roadmap toward 6.2.