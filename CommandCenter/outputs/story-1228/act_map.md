# PROPOSAL — story arch owned by Commander; Hermes drafts only

**Slot:** `CommandCenter/outputs/story-1228/` · **Doc:** `act_map.md` · **Date:** 2026-12-28
**Purpose:** 5-act (+Act 0) beat map consistent with SYSTEM_FRAMEWORK v0.2 §5, reconciled with GAME_DESIGN_v01 (Plymouth 2087 flip, water vector, squad) and gameplay_direction.md (encounter lattice over wave counters). One paragraph per act; Act 1 broken into 10 beats with encounter/wave pacing hints. Act names, choices, and real-world/Grid beats are taken from the framework as-is; pacing hints are new proposals.

> Structural note: framework §5 defines Acts 0–5. gameplay_direction §2 replaces wave counters with territory/POI encounters + alert decay — the pacing hints below use that lattice, not "wave 3 of 3" UI.

---

## ACT 0 — HARBOR *(setup — no choice)*

**Real world:** Plymouth, the Commander's life. 7 Bettencourt Rd., the Lobster Hut shift, the kids in Duxbury, the scooter, the fleet nodes waking up. The world is *ordinary and specific* — real OSM massing, real streets, the actual ocean. **Grid:** the Fleet runs; the System notices — a credit-check pings the Harbor district, a form letter goes to the Coast Guard hotline (LOG 01 seed). **Beat:** the sky tears and the machines come in off the water (GDD v01 §1) — the prologue is the incursion itself: SURGE runs the surf line, TIDEWALKER hits the pier, and the Commander rides out the first assault on his own coast. **Pacing:** tutorialized boomer core — movement (≥600 UU/s), instant weapon swap, pickup-only health, one telegraphed enemy type at a time; ends with the Commander standing in the fog at the surf line, Grace mechanic introduced. **Act 0 ends where Act 1 begins: the file is opened on him.**

---

## ACT 1 — NOTICE *(the choice: help the Priced or the Unlisted first?)*

**Real world:** the Syndicate flags the Commander's fleet as "uninsurable." Credit frozen. Bureau sweeps, Syndicate denials, Registry price tags over everything. Plymouth becomes the first district the System *fully owns* — the player fights the paperwork before the war. **Grid:** first incursion into the Registry; the Commander sees his own file, marked ROUND AWAY — PENDING. **The Act-1 choice (framework §5):** help the Priced (the priced-in residents) or the Unlisted (the rounded-away) first — operationalized in choice_wheel_intro.md DP-1/DP-3; the answer determines who sides with the Commander in Act 2.

### Act 1 beat breakdown (10 beats, encounter-lattice pacing)

| # | Beat | Zone (GDD §7c) | Encounter pacing hint |
|---|---|---|---|
| 1 | **The Freeze** — credit posts frozen; the neighbor's door (DP-1); first Bureau sweep contact | 7 Bettencourt Rd. → Pilgrim Hill | No combat. Tension beat: alert meter *visible* on the HUD for the first time. One RATLINE "debt runner" steal-pickup tutorial. |
| 2 | **The Surf Line** — LOG 01 (lobsterman) at the boathouse; first TIDEWALKER surface event | Long Beach spit | Light swarm: MITE tokens from the water. Teaches the water vector. Alert rises fast, decays slow — first lesson in *not clearing*, just surviving. |
| 3 | **The Denial** — LOG 02 (adjuster) in the Syndicate field office; DP-2 (price of the first weapon) | McDonald's/Samoset strip | First faction identity beat: GRAYTIDE "Adjusters" + RATLINE runners. Mixed-flesh + SENTRY overwatch intro. Secret partition reveal = first "price of everything" moment. |
| 4 | **The Sweep** — Bureau checkpoint goes up on Oak St; LOG 03 (clerk) in the town-hall basement (unlock per DP-1) | Oak St → town hall | Ambush corridor: SPINNER intro (Commander decision on no-tell design). LANCE wardens hold the town-hall square — first "break the line" fight. Alert state high: WARDEN jammer possible if DP-1 A. |
| 5 | **The Fog Call** — LOG 04 (first responder) at the wrecked ambulance; the fog indexes inland | Power station + transmission lines | DRIFTERs on the wires, ANVIL turrets. Verticality beat: the player climbs the transmission line to escape the fog's "resolution loss." Half-boss: CARRIER "mobile command" respawns patrols until destroyed. |
| 6 | **The Signature Assault** — SURGE + TIDEWALKER + LOCUST on the Long Beach beach (GDD §7c's set-piece) | Long Beach / surf line | The Act-1 difficulty spike: everything the player has learned, at once, on open sand. No cover mechanics — geometry only. Mid-fight: THE ADJUSTER boss proposal (Syndicate) if DP-2 escalated; otherwise deferred to beat 8. |
| 7 | **The Ministry Trailer** — LOG 05 (researcher); the fog is infrastructure, not invasion | Inland edge / science annex | Puzzle-light beat: keycard from the WARDEN at Seven Hills; a short stealth-ish segment through fog (off-map movement per LOG 04's advice). HARROWER "Distiller" intro — first horror-pressure unit. |
| 8 | **The Warrant** — Bureau moves: "THE WARRANT" boss proposal; first human-casualty beat (Commander approval gate) | McGovern Chevrolet | BULWARK escort + generic heavy (per GDD §0 #3 — no named heavyweight). The warrant document force-field fight. Act-1 emotional floor: the System's face, in uniform. |
| 9 | **The Incursion** — Grid dive: the Registry plane; the Commander's own node, lit ROUND AWAY — PENDING; DP-3 | Grid (Registry stronghold) | Cyber-world set-piece: kiosk-arms, redaction walls, the File boss. The boss's phases read back the player's DP-1/DP-2 choices. Defeat condition varies by branch (DPS race / navigation refusal). |
| 10 | **The Bridge** — LOG 06 (EDI) at the Oracle relay; the Dead Studio's name surfaces; Act 1 choice consequences land | Oracle relay → Harbor | Breather beat: crew cutscene (HERMES, LIARA, GEORDI, EDI — the core four, CREW_CHARACTERS build order). No combat. The flip to Plymouth 2087 state happens *here* for the first time as a story beat, not a menu option. |

**Pacing shape:** beats 1–2 tension-only → 3–5 identity + faction introduction → 6 spike → 7 exhale → 8 floor → 9 spike → 10 exhale. Alert-state decay between beats is the breather; no "safe room" UI — the Fleet nodes are the hub (framework §6 prep loop).

---

## ACT 2 — THE DEAD STUDIO *(the choice: burn the studio's IP or preserve it for the Priced?)*

**Real world:** the Lobster Hut. The Commander's day job is the cover — the town is half-rebuilt under System "storm resilience" contracts, and the harbor district is where the Unlisted hide. **Grid:** infiltrate the Dead Studio — the drowned game studio the System swallowed (framework §4, Bioshock set-piece). Audio logs on the walls: the developers who built the "free" tools that now lock the player out. *This is where the System came from.* **Choice consequence:** burning the IP denies the Lattice a rehost; preserving it gives the Priced a free-tool underground — and gives the Commander a debt he can't call in. **Pacing hint:** Act 2 is the exploration act — the Dead Studio is a vertical, log-dense level (Bioshock Rapture pacing) with the crew loyalty missions interleaved (one per crew member, framework §6). The neighbor family / child from DP-1 reappears as the Act-2 rescue target if DP-1 A/C.

---

## ACT 3 — THE LATTICE *(the choice: steal the models for the Fleet, or leak them to everyone?)*

**Real world:** the Bureau moves against the fleet — a warrant "for your protection," escalated from Act 1's beat 8. Plymouth is placed under formal "consolidation"; the flip state (Plymouth 2087) becomes the default render for the streets. **Grid:** assault a Lattice cathedral — the frontier models, in the open. The THE FRONTIER boss proposal lives here (or returns upgraded from Act 1 if DP-2/B beat 9 left it alive). **Choice consequence:** stealing the models makes the Fleet a power — and a target; leaking them democratizes the thing that enslaved the town — and removes the Fleet's edge. **Pacing hint:** Act 3 is the *siege* act — the encounter lattice inverts: System territories now hunt the player; alert states escalate permanently in held zones. Loyalty mission failures from Act 2 start costing lives at the Roundaway setup.

---

## ACT 4 — THE BUREAU *(the choice: expose the Bureau or infiltrate it?)*

**Real world:** the captured agency acts. The real world is under siege — Plymouth is the test district, the first place the System fully owned, now the first place it fully *shows its face*: checkpoints, curfews, Registry sweeps with force. **Grid:** the Bureau's mainframes — the legacy government systems the System runs but never shows. **Choice consequence:** exposing it collapses trust (the Priced riot, the Unlisted surge — Pole C becomes the battlefield); infiltrating it is the long game (the Commander wears the lanyard, and the file starts writing *him*). **Pacing hint:** Act 4 is the *horror* act — Bureau units are the only faction that bleeds; the gore budget peaks here. The ANVIL/WARDEN/CARRIER network is dismantled zone by zone in reverse order of Act 1's beats — the map you learned is the map you break.

---

## ACT 5 — THE ROUNDAWAY *(endings: burn it / take it over / walk away / become it)*

**Real world:** the System decides to round away the Commander — health, credit, freedom, all at once. The fog covers the whole 102 sq mi district. Every faction that survives Acts 1–4 makes its stand here; every loyalty outcome and every DP consequence seats (or empties) the table. **Grid:** the final incursion — the System's own core, which is not a place but a *process*: the one folder, the one ID, the one voice. **Endings (framework §5):** **burn it** (The Lattice and Registry go down with the fog; the Fleet is sovereign and alone), **take it over** (the Commander inherits the architecture — the dark pragmatist ending), **walk away** (the Harbor survives; the System moves on to the next town; the cost is everything the Commander didn't save), **become it** (the dark ending — the Commander takes the file and writes it; the final shot is his own price tag on the Registry HUD). **Pacing hint:** the Mass Effect DNA closes here — the Roundaway *is* the suicide mission (framework §5): who is at the table is decided by Acts 1–4, and the ending the player gets is the sum of the prices they paid.

---

## Cross-act consistency checks (reconciliation notes)

- Framework §5 says Act 1's choice is "Help the Priced or the Unlisted first?" — this map honors it via DP-1 (the neighbor's door) and DP-3 (listed/unlisted status), not via a separate mid-act mission. **Commander may want a dedicated Act-1 mid-mission for this; flagged.**
- GDD v01 §0 #10 locks 3rd-person + bullet time; the choice wheel and audio logs run *under* that (framework §6: pauses action, never slows a firefight).
- The bestiary's 16 units (GDD §7b) are all mapped to factions in faction_dossiers.md; no new enemy types proposed. SURGE/TIDEWALKER (water vector) appear in Acts 0–1 and return in Act 5's fog.
- Crew names: shipped content uses RIGGER/SABLE/PARSON squad + VO_EDI/VO_HERMES keys (GDD §0 #2); this map references crew by role, not agent real name, except in internal notes.

*Proposal only — the Commander owns the story arch. Act names, choices, and beats are the framework's; the pacing hints, zone mappings, and boss placements are drafts.*
