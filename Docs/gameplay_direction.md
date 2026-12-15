# GAMEPLAY DIRECTION — Turbo Overkill x H1Z1 x Gillsystems (Job E)

**Directive (Commander 2026-12-14 night):** "Think Turbo Overkill level of quality and
gameplay. I don't want waves of enemies to destroy again, like it's 1992 - I wanted H1Z1
with Turbo Overkill graphics - with our own ideas. Built on top of a realistic map of
Plymouth - not 'an arena'."

## 1. Deconstruct the two references

**Turbo Overkill (what to take):**
- SPEED + AGGRESSION: dash, double-jump, slide; combat rewards momentum.
- OVERPOWERED GUNPLAY: huge weapons, ridiculous feedback, gore, screen shake.
- Short, dense, readable spaces — but connected, not isolated arenas.
- Style points / streak feedback (our own twist below).
- First-person weapon feel. (OPEN QUESTION for Commander: our long-range vision said
  3rd-person + bullettime to show off characters like WRAITH-07. Turbo Overkill is 1st.
  Recommendation: 3rd-person OVER-THE-SHOULDER default with 1st-person ADS toggle —
  shows the armor work AND keeps boomer-shooter gun feel.)

**H1Z1 (what to take — structure, not the BR deathmatch):**
- OPEN WORLD presence: the map is lived-in; enemies exist in the world, not in waves.
- Exploration loop: points of interest (harbor, Burial Hill, waterfront row) with
  risks/rewards (salvage, cache, intel).
- Survival tension: health/armor pickups in the world, no respawn-cheese.
- Dynamic encounters: patrols, faction territory, alert states that escalate.

## 2. OUR OWN IDEAS (the synthesis)
- **Encounter lattice, not wave counters:** the Plymouth district has named POIs;
  enemy factions patrol/hold them; entering a territory raises ALERT (more + tougher
  spawns nearby, decays over time). Clearing a POI = objective complete, loot + story
  beat. No "wave 3 of 3" UI — instead territory control + objective ticker.
- **EDI companion drone** (long-range vision): hover drone over the shoulder — scan
  (highlight enemies/cache), mark, occasional voice lines. Light support, not a cheat.
- **Weapon wheel (Mass Effect style):** 4-5 slots, radial select, bullettime spend on
  wheel confirm — ties the wheel to the slow-mo resource.
- **Bullettime resource:** kills charge it; wheel/dash spend; neon UI feedback.
- **Grace mechanic** (nod to "Grace is still full"): a charged second-wind revive —
  earned by style (streaks, no-damage clears), spent on death instead of restart.
  ONE life per run through the district = H1Z1 tension, Grace = our mercy valve.
- **Story:** Commander (Stephen) handles narrative; system supports POI story beats,
  faction identities (renamed IP: GRAYTIDE/RATLINE/DRIFTER/BULWARK/HARROWER bestiary
  stays as enemy types, reskinned as district factions).

## 3. What stays from the current build (proven code, re-skinned)
- Fire/hit/kill/damage/death loop (rounds 001-010 log-proven).
- Canvas HUD (crosshair/health) — extend with objective ticker + alert state + Grace pip.
- Enemy AI (chase/attack) — retarget from "arena center" to "territory patrol points".
- Wave spawner code — becomes encounter spawner (same spawn ring math, territory radius).
- Bestiary meshes + materials (v4 gen) — faction reskins via material variants.

## 4. Build order after assets/map docs
1. Movement layer: dash/double-jump/slide on existing CharacterMovement (fast, Tuning:
   Turbo Overkill pace).
2. Territory/alert system over the existing GameMode (data-driven POI table).
3. Encounter spawner refactor (waves -> patrols + alert escalation).
4. Weapon wheel + bullettime resource.
5. Grace mechanic + HUD extensions.
6. WRAITH-07 as player character skin (Phase 3-7 pipeline) OR elite enemy — Commander's
   call; reference character reads as PLAYER-class hero.

## LOG
- 2026-12-14 night: direction doc written for Commander review. Open question: POV
  (1st vs 3rd/ADS hybrid) — recommendation above.
