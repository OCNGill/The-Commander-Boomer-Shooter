# PROPOSAL — story arch owned by Commander; Hermes drafts only

**Slot:** `CommandCenter/outputs/story-1228/` · **Doc:** `faction_dossiers.md` · **Date:** 2026-12-28
**Purpose:** Expand the four System factions from SYSTEM_FRAMEWORK v0.2 §3 (Pole A) into actionable dossiers: faction names (as named in the framework — no new names invented), iconography/visual motifs for the graybox-to-identity art pass, audio-log voice profiles, Act-1 wants, and enemy-wave/boss mapping onto the existing 16-unit bestiary (GDD v01 §7b: GRAYTIDE · RATLINE · DRIFTER · BULWARK · HARROWER + MITE · LANCE · SENTRY · SPINNER · HOUND · PACKMASTER · WOLFPACK · GOLIATH · CARRIER · WARDEN · ANVIL · SURGE · TIDEWALKER).

> IP note (gameplay_direction.md §2): the GRAYTIDE/RATLINE/DRIFTER/BULWARK/HARROWER bestiary **stays as enemy types, reskinned as district factions** via material variants. This doc proposes *which faction wears which skin*, not new creatures.
> Voice note (GDD v01 §0 #2): crew voices never use agent real names; System-faction voice profiles below are new VO casts.

---

## 1. THE MERIDIAN SYNDICATE — "the insurer"

**What they are (framework §2):** the insurance/health-data cartel. They own the health data, the credit score, and the right to deny. They don't wear uniforms — lanyards, suits, and "for your protection" banners.

**Iconography / visual motifs (graybox → identity pass):**
- **Graybox base:** clean rectangular volumes, glass-front counters, turnstile gates, parking-lit strip architecture.
- **Identity pass:** *lanyard geometry* — every surface gets a hanging ID card, clipboard decal, or form-number stencil (FORM 7-B, DENIAL, VOID). Palette: sickly beige/khaki + white + one cold accent (denial-red). Signage language: polite signage that says threatening things ("This door is monitored for your protection").
- **Tell:** the Syndicate's drones/humanoids carry **white cardstock plate armor** — claim-tag panels clipped onto machines, like a clipboard welded to a chest.
- **Audio-log voice profile (cf. LOG 02, Dana Whitmore):** mid-40s corporate-warm, scripted cadence that cracks into plain speech when she goes off-script. VO direction: "customer-service voice fighting a panic attack."

**Act 1 want:** *Containment by paperwork.* The Syndicate wants the Commander's fleet re-registered, re-insured, and re-priced — not destroyed. Every Act-1 Syndicate encounter is an **attempt to deny, freeze, or re-route**, not to kill. The escalation to violence is the System's last resort, which is what makes it scary.

**Wave/boss mapping:**
| Bestiary unit | Syndicate skin | Wave role |
|---|---|---|
| GRAYTIDE (flesh) | "Adjusters" — gray, shuffling, clipboard-headed humanoids that *mark* the player (apply a denial stack: slower pickup value) | Grunt pressure, telegraphed swipe |
| RATLINE (flesh) | "Debt runners" — fast, skittering, steal pickups and carry them to caches | Pickup harassment, forces the chase loop |
| BULWARK | "Claims Enforcer" — white-plate heavy with a form-wall shield (GDD §0 #3: the McGovern heavy stays generic, no named heavyweight) | Mini-boss escort, shield must be broken by overkill |
| WARDEN | "Compliance Unit" — jammer that freezes the player's Registry-HUD credits and scooter | Support/anti-fun unit; kill priority |
| **Boss proposal: "THE ADJUSTER"** | A towering claims-enforcer chassis with a floating board of live denial forms; each destroyed form = phase change. Arena: the Syndicate field-office parking lot. | Act-1 mid-boss |

---

## 2. THE LATTICE — "the closed labs"

**What they are (framework §2):** the frontier-AI consortium that bought every model, every dataset, and every "free" tool. Their fingers are the corporate AI consolidation of the real world.

**Iconography / visual motifs:**
- **Graybox base:** monolithic slab volumes, no doors (only loading chutes), antenna fields.
- **Identity pass:** *cathedral-of-glass* language — black glass, emissive cyan/teal trim, holographic "model cards" floating like stained glass. Everything is smooth, seamless, and *rendered too well* against the real Plymouth massing (this is where the NEO BERLIN 2087 look earns its keep). Palette: black glass + cyan + one magenta "inference glow."
- **Tell:** Lattice machines **never animate mechanically** — they *teleport-snap* between poses, like a model updating. Uncanny, cheap to author (no transitions), instantly readable.
- **Audio-log voice profile (cf. Dead Studio devs in framework §4):** young, idealistic, pre-fallout engineer voice on the old logs; and for live Lattice presence, a *chorus* — the same voice multi-tracked, speaking in product-launch cadence. VO direction: "a keynote that forgot it's a funeral."

**Act 1 want:** *Ingestion.* The Lattice wants the Commander's fleet data — not to destroy it, but to **train on it**. Every Lattice encounter in Act 1 tries to *sample* the player: scan cones, data-leech tendrils, "free tool" bait (a pickup that's actually a tracker). The fog they paint over the coast (LOG 05, LOG 06) is their rendering infrastructure.

**Wave/boss mapping:**
| Bestiary unit | Lattice skin | Wave role |
|---|---|---|
| MITE (machine) | "Tokens" — tiny swarm units that cluster into readable glyphs before attacking | Swarm filler, Mass Entity swarm (GDD §10) |
| DRIFTER (flesh/wire) | "Latency" — wire-runners that zip the power lines and transmission towers | Vertical pressure (power station zone, GDD §7c) |
| SENTRY (machine) | "Model cards" — floating billboard-drones that mark the player with a glowing price tag | Overwatch/marker, ties to "price of everything" HUD |
| HARROWER (flesh) | "Distillers" — tall, thin extractor units that hunt the fallen and the Priced, harvesting data from bodies mid-fight | Horror-pressure unit: forces the player to *interrupt* it, creating fight windows; its harvest targets the player if untouched |
| SPINNER (machine) | "Overfit" — a blender-class unit in the Oak St ambush corridor; its attacks are *too perfect*, no tells | Anti-boomer spike unit — the one place telegraphs are deliberately withheld (Commander call required) |
| **Boss proposal: "THE FRONTIER"** | A cathedral-door chassis behind a wall of model-card holograms; it "predicts" the player's path (telegraphed after-images) and the player must break prediction by changing speed/dir | Act-1 set-piece boss, tied to the Registry incursion |

---

## 3. THE BUREAU — "the face of state power"

**What they are (framework §2):** a public agency whose budget, staff, and schedule are quietly run by the Syndicate + Lattice. It *looks* like the government. In Act 3 it moves against the fleet with a warrant "for your protection."

**Iconography / visual motifs:**
- **Graybox base:** civic architecture — columns, flagpoles, municipal brick, parking lots, chain-link.
- **Identity pass:** *institutional decay* — same civic geometry as the real Plymouth, but every surface carries a state seal decal and a "for your protection" banner; flags fly at half-mast (the System doesn't mourn, it *performs* mourning). Palette: navy + gold + institutional gray, with the gold turning sour under the 2087-state grading.
- **Tell:** Bureau units are **uniformed humans first, machines second** — tactical vest over a polo shirt, badge glowing faintly. When they fall, they bleed. They are the only faction whose deaths carry weight (Commander call: gore budget for human enemies).
- **Audio-log voice profile (cf. LOG 03, Arthur Paine):** tired public servant, New England flat, dry. The Bureau's own voice is a **PA-system announcement voice** — calm, civic, repeating. VO direction: "the DMV reading your rights."

**Act 1 want:** *Legitimization.* The Bureau wants the town to *accept* the System's presence — permits, checkpoints, "surveys," registration drives. Act-1 Bureau encounters are **process enforcement**: ID checks, blockades, curfew sweeps. Violence is bureaucratic, not predatory — they hold lines and issue warnings, then escalate on a schedule.

**Wave/boss mapping:**
| Bestiary unit | Bureau skin | Wave role |
|---|---|---|
| HOUND / WOLFPACK / PACKMASTER (machine) | "Patrol packs" — K9-drone packs with a Packmaster handler unit | Patrol encounters in town zones (Pilgrim Hill, McGovern) |
| LANCE (machine) | "Wardens" — rifle-line units that hold chokepoints and *warn before firing* | Line-hold defense, breaks the boomer rush tempo deliberately |
| CARRIER (machine) | "Mobile command" — a van-sized unit that respawns Bureau patrols until destroyed | Objective-kill priority, escort mission shape |
| ANVIL (machine) | "Checkpoint turrets" — fixed ANVIL turrets on the power station + transmission lines (GDD §7c) | Static hazard, forces route choice |
| **Boss proposal: "THE WARRANT"** | A CARRIER-derived command unit that deploys a *literal warrant document* as a force field — the player must destroy the document stand (three stamp-plates) to make it enforceable=no | Act-1 escalation boss, first human-casualty beat (Commander approval gate) |

---

## 4. THE REGISTRY — "the data backbone"

**What they are (framework §2):** one ID, one health record, one credit line, one search. Everyone is in it. Everyone is priced. The one-ID plane the player infiltrates in Act 1's Grid incursion (framework §5).

**Iconography / visual motifs:**
- **Graybox base:** corridor grids, server-cathedral verticality, node pillars.
- **Identity pass:** *one folder* — every surface is a file tab, a barcode, a redaction bar. In the real world, the Registry manifests as **price tags floating over everything**: the health pack costs $4.12, the secret costs "one memory," the door costs "your name." In the Grid, it is a vast white void with one glowing node per citizen — and the player's own node is already lit, marked **ROUND AWAY (pending)**.
- **Tell:** Registry units are **not bodies — they are interfaces.** Glass tablets, kiosk terminals, QR-monoliths that extrude arms. They don't gib; they *shatter into redaction bars*. Gore exemption justified by silhouette (this is the one faction where DESIGN.md gib expectations bend — Commander call).
- **Audio-log voice profile (cf. LOG 06, EDI):** the Registry speaks as a **compliance autoplay** — the text-to-speech voice of every form you've ever rushed through. Flat, female, synthetic-polite, and it reads *your own choices back to you* ("You opened the last door. That door is now on your record.").

**Act 1 want:** *Enrollment.* The Registry wants the Commander **in the file** — every encounter is an attempt to assign him an ID, a price, and a denial reason. It is the only faction that never sends a kill squad; it sends *forms*. Its Act-1 boss is the moment the file is opened and the player sees his own roundaway pending.

**Wave/boss mapping:**
| Bestiary unit | Registry skin | Wave role |
|---|---|---|
| TIDEWALKER (water vector) | "Ledger subs" — UUVs that surface and *print* price tags on the pier before striking | Water-vector assault, Long Beach signature (GDD §7c) |
| SURGE (water vector) | "Audit USVs" — run the surf line launching MITE tokens; detonate on the pier | Assault escalation |
| GRAYTIDE / RATLINE reskin | "The Priced" — civilians whose Registry tags have been *clipped onto them*; they shamble and swarm | Moral-pressure wave: killing them is killing priced people (Deus Ex DNA, framework §3 Pole C) |
| **Boss proposal: "THE FILE"** | In the Grid incursion: the player's own Registry node, defended by kiosk-arms and redaction walls. Phases = the player's own Act-1 choices being read back as charges. No health bar — the boss is defeated by *refusing the enrollment* (a choice beat, not a DPS race) | Act-1 finale boss, ties to the choice wheel (choice_wheel_intro.md) |

---

## Faction interaction matrix (Act 1)

| | Syndicate | Lattice | Bureau | Registry |
|---|---|---|---|---|
| **Syndicate** | — | funds each other; compete for the Commander's file | Syndicate writes Bureau's budget | Syndicate's denials *are* Registry writes |
| **Lattice** | sells "protection models" | — | provides the prediction engine | Lattice's training data *is* the Registry |
| **Bureau** | enforces denials | "surveys" are Lattice | — | Bureau staff are Registry nodes |
| **Registry** | prices everything | hosts the models | schedules the courts | — |

> All four factions are one organism with four mouths (framework §1: "it is not malicious — that is the point"). Act 1 should teach the player to hear the same sentence in all four voices: **"for your protection."**

---

## Open Commander decisions (flagged, not assumed)

1. SPINNER's no-tell design breaks DESIGN.md telegraph-first doctrine — keep as deliberate spice or rework?
2. Registry "shatter instead of gib" exemption from the gibs-every-kill rule.
3. Human (Bureau/Priced) casualty gore budget and any content-rating implications.
4. Whether THE FILE boss's "refuse enrollment" defeat reads as a choice or as a bug to players.

*Proposal only — names, motifs, and mappings are drafts for Commander approval; the framework's faction names (Meridian Syndicate, Lattice, Bureau, Registry) are used as-is because they are already defined.*
