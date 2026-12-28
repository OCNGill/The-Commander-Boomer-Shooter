# Sources Notes — music-1228

Every source tried, in order, with outcome.

## 1. FreePD.com — FAILED (dead)
- https://freepd.com/ returns a closure notice: "FreePD.com - Site Closed ... 2008-2025". https://freepd.com/music/ → HTTP 404.
- No downloads attempted. Public domain music previously hosted there is no longer available from the site.

## 2. Kenney.nl — TRIED, NOT SUITABLE for music tracks
- Confirmed via web search: Kenney audio packs (Interface Sounds, UI Audio, Digital Audio, Music Jingles) are all CC0 with direct zip URLs (e.g. https://kenney.nl/media/pages/assets/interface-sounds/fa43c1dd4d-1677589452/kenney_interface-sounds.zip).
- However these packs contain SFX and 1–3 s jingles only — no long-form ambient/combat/boss music tracks. Not downloaded; would not satisfy the 2–4 min loop targets. (Kenney Music Jingles could still serve as fallback stings if needed later.)

## 3. OpenGameArt.org — WORKED (primary source, all 6 tracks)
Pages fetched anonymously (plain HTTP GET with browser User-Agent; no login, no scraping of paywalled content):
- https://opengameart.org/content/lost-in-a-bad-place-horror-ambience-loop → menu_ambient.ogg (CC0) ✓
- https://opengameart.org/content/menacing-synth-track → combat_loop.ogg (CC0) ✓
  - Dead end inside: the page's 13.3 MB attachment `menace-audacity.zip` is an Audacity project (contains .aup + .au fragment files, no playable audio). The real file is the standalone `menace.ogg` exposed as the page's audio preview (https://opengameart.org/sites/default/files/menace.ogg). Downloaded that instead.
- https://opengameart.org/content/ancient-caverns-horror-ambient-loop → boss_tension.ogg (CC0) ✓
- https://opengameart.org/content/victory-fanfare → victory_sting.wav (CC0) ✓
- https://opengameart.org/content/lose-game-short-music-clip → defeat_sting.wav (CC0) ✓
- https://opengameart.org/content/cc0-nature-rain-water-ambiences-11-long-field-recordings-%C2%B7-52-min → harbor_ambience.mp3 (CC0, 81.6 MB zip; used 05_Ocean_Surf_Chuburna.mp3) ✓

Other OGA candidates found but not used (kept as backups):
- https://opengameart.org/content/hard-boss-battle-1 (CC0, loopable boss battle, mp3+ogg) — alternative boss/combat track
- https://opengameart.org/content/hard-boss-battle-1 sibling "Boss Battle (loop)" (CC0)
- https://opengameart.org/content/game-over-sad-short-music-clips (CC0, Robin Lamb) — alternate defeat sting
- https://opengameart.org/content/dark-ambience-loop (qubodup) — CC0 but page carries an attribution instruction line; skipped in favor of unambiguous CC0 items
- https://opengameart.org/content/horror-atmosphere (Juhani Junkala, 5:23 loop) — good candidate, not needed

## 4. Pixabay music — NOT TRIED
- Skipped: OGA supplied all six tracks under unambiguous CC0 with direct anonymous downloads, so no need to evaluate Pixabay's ToS (which restricts standalone redistribution of audio). Would require login for downloads in any case.

## 5. itch.io "Sea Night Ambience Loops" (anchorlightstudio) — REJECTED
- Found via search; matches harbor-night mood perfectly BUT is paid ($2 minimum) → violates license rules. Not downloaded.

## Download/verification method
- All downloads via Python urllib with browser User-Agent, direct file URLs from OGA pages.
- Verification: file size > 50 KB; magic bytes checked (RIFF/WAVE, OggS, ID3/MP3 sync); WAV durations via Python `wave` module header parse; OGG durations via vorbis ident + last-page granule position; MP3 duration for harbor_ambience taken from pack README (frame-scan parser unreliable — flagged in manifest).
- SHA-256 of every staged file recorded in MANIFEST.md.
