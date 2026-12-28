# PROPOSAL — story arch owned by Commander; Hermes drafts only

**Slot:** `CommandCenter/outputs/story-1228/` · **Doc:** `choice_wheel_intro.md` · **Date:** 2026-12-28
**Purpose:** Branching dialogue beats for the Act-1 intro sequence. Three decision points, 2–3 branches each, flavored by "the price of everything" (SYSTEM_FRAMEWORK §6: every choice costs something concrete — Registry-HUD price tags, never a balance bar). Deus Ex / Bioshock DNA: no "good/neutral/evil" — every branch takes something and gives something. Marks which branches change Act-1 audio-log availability (see audio_logs_act1.md).

> Dialogue runs in the radial choice wheel (GDD v01 §6), time-dilated to ~0.15×, never fully pausing a firefight. Choices write to persistent `PlayerSave`.

---

## Setup — the intro beats before DP-1

Cold open: the Commander at 7 Bettencourt Rd., dawn, the Lobster Hut shift. The sky tears; machines come in off the water (GDD v01 §1). HERMES (tactical voice) and EDI (fleet voice) on comms. The scooter. The first fog rolls in from the surf line. Three things happen before the first decision:

1. The **credit freeze posts** on the Registry HUD — the Commander's own account, frozen at 3:14 AM (LOG 02 callback).
2. A **neighbor's door** — the Priced family across the street, being "registered" by a Bureau sweep team.
3. The **first denial notice** prints from the HUD itself: *"Coverage voided. For your protection."*

---

## DP-1 — "The Neighbor's Door" (first 10 minutes)

**Beat:** The Bureau sweep team is taking the neighbor family's IDs and "volunteering" their health data into the Registry. The father recognizes the Commander from the harbor. The mother is holding a child's inhaler — the exact object from Dana Whitmore's log (LOG 02).

**The choice:** HERMES: *"We can intervene. It will put a mark on your file. Or we can wait — they'll move on in ninety seconds."*

| Branch | What happens | What it costs (concrete) | What it gives |
|---|---|---|---|
| **A — Intervene now** | Commander shoves the sweep team back, takes the family's IDs, promises to "get you off the form." The family escapes into the fog. | **Cost:** The Commander's file gains its first *charge* — "obstruction." A Syndicate WARDEN jammer now spawns in the first two zones (faction_dossiers §1). The neighbor family is *listed as complicit* — their door is boarded by the Bureau later in Act 1. | **Gain:** The family becomes an early-safehouse contact; LOG 03 (Arthur Paine) becomes available one zone earlier because Paine now trusts the Commander. |
| **B — Wait / walk away** | The Commander watches. The family is registered. The inhaler is confiscated. The child asthmatic is "priced" on the spot. | **Cost:** The neighbor's asthma episode is heard through the wall later — audio-only, no cutscene. The Commander's "Grace" meter starts Act 1 at half (gameplay_direction grace mechanic) — the System knows he hesitated. | **Gain:** The file stays clean. No WARDEN jammer in early zones. The Bureau treats the Commander as "unlisted" rather than "charged" — fewer early encounters, more later ones (Act 3 warrant arrives harder). |
| **C — Take the inhaler back, leave the IDs** *(requires the scooter + a 20-second detour)* | Commander grabs the inhaler from the mother's hand, hands it to the child, and leaves before the sweep team completes the registration. Partial save. | **Cost:** The IDs are still taken — the family is *partially* priced. The child's file shows "incomplete enrollment," which makes the child a Lattice training-data target in Act 2 (Dead Studio). The Commander gains a Lattice "sample" mark. | **Gain:** The child survives the Act-1 fog. A hidden LOG (variant of LOG 02 — Dana's *unsent* draft) unlocks in the Samoset field office, because Dana witnessed the partial save and it broke her script. |

**Audio-log availability changes:** A → LOG 03 early. C → LOG 02 variant. B → none (but LOG 04, the first-responder log, gains an extra line referencing the family).

---

## DP-2 — "The Price of the First Weapon" (first combat beat)

**Beat:** The Commander is armed with nothing but a harbor tool. A Syndicate claims-enforcer (BULWARK skin, faction_dossiers §1) is tearing the arm off a dead delivery van to use as a weapon. The Commander can take the van's mounted turret — but the Registry HUD prints a price tag on it: **"$412.00 — or your name."**

**The choice:** EDI (smoke-break cadence): *"The turret is free if you pay in data. The System doesn't take money anymore. It takes *you*, piece by piece."*

| Branch | What happens | What it costs | What it gives |
|---|---|---|---|
| **A — Pay the $412** | Commander taps the HUD. The turret unlocks. A receipt prints: a line item added to the Commander's file — "asset purchase: turret, 412.00." | **Cost:** The file gains a debt line. The Syndicate now knows *exactly* what the Commander values (firepower). Next Syndicate encounter spawns a "debt collector" RATLINE variant that steals pickups *and* the receipt. | **Gain:** Turret available for the whole first zone. Overpowered gunplay preserved (DESIGN.md). The receipt becomes a physical object the player can drop to distract enemies. |
| **B — Pay with your name** | Commander signs the HUD. The turret unlocks. But the Registry now has a *second* ID for him — "the armed one." | **Cost:** A second file exists. In the Act-1 finale (THE FILE boss), the boss uses the second ID against the player — it reads back his own choices. The second ID also means the Bureau's "Warrant" boss arrives one beat earlier. | **Gain:** Turret + no debt line. The second ID is *exploitable*: Liara (intel officer) can later split the files, creating a narrative loophole in Act 2. |
| **C — Don't pay. Take the turret by force.** | Commander rips the turret off the van. No transaction. No price. The BULWARK enforcer treats this as an *attack on System property* and escalates. | **Cost:** The enforcer calls for backup — a SENTRY overwatch + MITE swarm spawns immediately (harder first fight). The Commander's file gains "theft" — the Registry HUD now shows a *bounty* on him in the next zone. | **Gain:** Turret, no debt, no second ID. The bounty is *farmable*: the player can clear it by finding the Syndicate field office and destroying the receipt (LOG 02 location) — tying the choice to a level secret. |

**Audio-log availability changes:** A → LOG 05 (ministry researcher) unlocks in the power station zone. B → LOG 06 (EDI) gains a dry line about "two files, one Commander." C → LOG 01 (lobsterman) becomes available at the boathouse because the bounty has the harbor talking.

---

## DP-3 — "The Registry Incursion: Open Your Own File" (Act-1 finale, pre-boss)

**Beat:** The Commander reaches the Oracle relay and jacks into the Grid for the first Registry incursion (SYSTEM_FRAMEWORK §5, Act 1 Grid beat). He finds his own file. It is *complete*. Every choice, every price, every denial reason — and at the bottom, a status field: **ROUND AWAY — PENDING.** The File boss (faction_dossiers §4) manifests as the player's own node, defended by kiosk-arms and redaction walls.

**The choice:** Before the boss fight, the Registry offers a deal in its compliance-autoplay voice: *"You may close your file. Accept the price. Be priced, be insured, be listed. Or you may open it — and read what the System has been writing about you."*

| Branch | What happens | What it costs | What it gives |
|---|---|---|---|
| **A — Close the file (accept the price)** | The Commander accepts enrollment. The boss fight begins, but the File boss is *weaker* — it only has to defend a closed file, not an open one. | **Cost:** The Commander is now *listed*. Every Act-2 location has a price tag on the door. The Priced (Pole C) now see him as one of them — which means the Unlisted (the missing, the denied) will not trust him in Act 2. LOG 06 (EDI) is replaced by a *Lattice-authored* version of itself — the System rewrote the crew's log. | **Gain:** The File boss is a shorter fight. The Commander keeps his "clean" status — fewer Act-2 encounters. The Registry HUD gives him a discount on health packs (concrete, mechanical). |
| **B — Open the file (read what they wrote)** | The Commander reads his own file. It is *worse* than he feared — the System has been writing his thoughts as "anomalous network behavior" for months. The File boss is *stronger* — it has to defend an open, angry file. | **Cost:** The File boss gains a phase where it *quotes the player's own dialogue choices back* — the game reads the player's DP-1/DP-2 branches aloud. Harder fight, harder emotional beat. The Commander's "Grace" meter is spent (one revive lost). | **Gain:** The truth. The player sees the Dead Studio's name in the file — the Act-2 location is unlocked *now*, skipping the Act-2 discovery beat. Liara's loyalty mission becomes available immediately. |
| **C — Refuse enrollment (the third option)** | The Commander does not close or open the file. He *tears the status field out.* The File boss manifests as a redaction-wall maze — no health bar, a navigation/puzzle fight (faction_dossiers §4: "defeated by refusing the enrollment"). | **Cost:** The Commander is now officially **UNLISTED** — he joins the Unlisted (Pole C) by force. All Bureau encounters in Act 2 are hostile-on-sight. The Oracle relay (the only door the System can see) is now *burned* — the Fleet loses its outside connection until Act 3. | **Gain:** The Unlisted (the missing, the denied) will now help the Commander in Act 2 — a hidden safehouse network opens. The "price of everything" HUD element is *disabled* for the player (no more price tags) — a mechanical statement of freedom. The File boss drops a unique augment part (Rosie's supply, SYSTEM_FRAMEWORK §6): **"the redacted pin"** — a capability, not a stat. |

**Audio-log availability changes:** A → LOG 06 replaced by Lattice version. B → LOG 02 variant (Dana's unsent draft) becomes mandatory reading before Act 2. C → all six original logs remain, plus a *seventh* hidden log: the first Unlisted voice, found in the burned Oracle relay.

---

## Consequence map (what carries into Act 2)

| Choice | Act-2 hook it sets |
|---|---|
| DP-1 A / C | The neighbor family (or the child) reappears in the Dead Studio as a rescue target. |
| DP-2 A / B / C | The debt line, the second ID, or the bounty — each changes *which* Syndicate unit hunts the Commander in Act 2. |
| DP-3 A / B / C | Listed / informed / unlisted — determines whether the Priced, the Unlisted, or neither side the Commander in Act 2's Dead Studio infiltration. |

> **Design rule honored:** no branch is "good." Each takes something the player will feel in the next ten minutes of gameplay — a jammer spawn, a debt line, a burned relay, a spent Grace. The price is never a number on a bar; it is always a *concrete thing the world does differently because of what the Commander did.*

---

## Voice direction for the three beats

- **DP-1:** HERMES (crisp, tactical) vs. the Bureau PA-voice (civic, flat). The mother's inhaler is a *prop*, not a line — no dialogue needed.
- **DP-2:** EDI (dry, amused, smoke-break cadence) presents the price. The Registry HUD prints it. No one asks permission.
- **DP-3:** The Registry's compliance-autoplay voice. It reads the player's *own* choices back. The only voice that should make the player feel watched is the one that sounds like every form they've ever rushed through.

*Proposal only — branch counts, costs, and gains are drafts for Commander approval. The "price of everything" mechanic is proposed as Registry-HUD flavor + concrete world-state changes, never a balance bar (SYSTEM_FRAMEWORK §6).*
