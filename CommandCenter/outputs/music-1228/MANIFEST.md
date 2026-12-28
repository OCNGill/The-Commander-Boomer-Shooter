# Music Manifest — music-1228 slot

Staged: 2026-12-28. All tracks CC0 (Creative Commons Zero / public domain dedication). No attribution legally required; author credits recorded here for documentation. Every file verified: magic bytes + header/duration parse (see per-track rows). Sizes are bytes on disk.

Game: The Commander — X-COM-inspired dark boomer shooter, Plymouth MA harbor, Graytide/Ratline/Drifter/Bulwark/Harrower enemies. Mood: industrial dread + coastal night.

## Tracks

### 1. menu_ambient.ogg
- **Title:** Lost in a bad place (horror ambience loop)
- **Author:** congusbongus
- **Source URL:** https://opengameart.org/content/lost-in-a-bad-place-horror-ambience-loop (file: https://opengameart.org/sites/default/files/lost_2.ogg)
- **License:** CC0 1.0 Universal (http://creativecommons.org/publicdomain/zero/1.0/) — verbatim from page: "License(s): CC0"
- **Size:** 2,785,640 bytes | **Format:** Ogg Vorbis, 44.1 kHz stereo
- **Duration:** ~2:15 (134.7 s from OGG granule position)
- **Verification:** PASS — magic bytes `OggS`; vorbis ident parsed; granule-position duration read
- **Suggested use:** Main menu / title screen bed. Dark string pads with distant beacon-like tones; seamless loop, menacing and slow. Fits "coastal night dread" opening.

### 2. combat_loop.ogg
- **Title:** Menacing Synth Track
- **Author:** killerfishred
- **Source URL:** https://opengameart.org/content/menacing-synth-track (file: https://opengameart.org/sites/default/files/menace.ogg — note: the page's 13.3 MB zip is an Audacity project, not usable audio; the standalone OGG preview is the real file)
- **License:** CC0 1.0 Universal — verbatim from page: "License(s): CC0"; author note: "Use it any way you want."
- **Size:** 577,025 bytes | **Format:** Ogg Vorbis, 44.1 kHz stereo
- **Duration:** ~0:41 (41.3 s from OGG granule position)
- **Verification:** PASS — magic bytes `OggS`; vorbis ident parsed; granule-position duration read
- **Suggested use:** Combat loop. Menacing synth; short — loop it in-engine for the 2–3 min combat target. Dark-synth energy suits Graytide/Ratline encounters.

### 3. boss_tension.ogg
- **Title:** Ancient caverns (horror ambient loop)
- **Author:** congusbongus
- **Source URL:** https://opengameart.org/content/ancient-caverns-horror-ambient-loop (file: https://opengameart.org/sites/default/files/caverns_0.ogg)
- **License:** CC0 1.0 Universal — verbatim from page: "License(s): CC0"
- **Size:** 3,328,494 bytes | **Format:** Ogg Vorbis, 44.1 kHz stereo
- **Duration:** ~2:16 (136.3 s from OGG granule position)
- **Verification:** PASS — magic bytes `OggS`; vorbis ident parsed; granule-position duration read
- **Suggested use:** Boss tension / Bulwark or Harrower approach. "Dark brassy pads, for a large forboding space" — dissonant escalating dread, seamless loop, ~2 min matches target.

### 4. victory_sting.wav
- **Title:** Victory Fanfare
- **Author:** ARoachIFoundOnMyPillow
- **Source URL:** https://opengameart.org/content/victory-fanfare (file: https://opengameart.org/sites/default/files/fanfare1.wav)
- **License:** CC0 1.0 Universal — verbatim from page: "License(s): CC0"
- **Size:** 1,814,110 bytes | **Format:** WAV (RIFF), 44.1 kHz, 16-bit stereo (per wave module parse)
- **Duration:** 6.86 s (wave header parse: frames/framerate)
- **Verification:** PASS — magic bytes `RIFF....WAVE`; wave module parsed channels/rate/frames
- **Suggested use:** Mission complete / victory sting. Brief church-organ fanfare — triumphant with a dark, ceremonial (dark-tributary) weight. Under 30 s target met.

### 5. defeat_sting.wav
- **Title:** Lose Game Short Music Clip
- **Author:** Robin Lamb
- **Source URL:** https://opengameart.org/content/lose-game-short-music-clip (file: https://opengameart.org/sites/default/files/losegamemusic.wav)
- **License:** CC0 1.0 Universal — verbatim from page: "License(s): CC0". Page attribution notice: "Robin Lamb" (made with VCSL/VSCO Community Edition public-domain sample libraries). CC0 = no attribution required; notice recorded verbatim anyway.
- **Size:** 1,220,454 bytes | **Format:** WAV (RIFF), 44.1 kHz stereo
- **Duration:** 6.92 s (wave header parse)
- **Verification:** PASS — magic bytes `RIFF....WAVE`; wave module parsed channels/rate/frames
- **Suggested use:** Defeat / squad-wipe sting. Short somber clip; fits under-30s target.

### 6. harbor_ambience.mp3
- **Title:** 05_Ocean_Surf_Chuburna.mp3 (from AustralWaves CC0 Ambience Starter Pack)
- **Author:** yorgen (curator); field recording of rolling ocean waves at Chuburna Islands
- **Source URL:** https://opengameart.org/content/cc0-nature-rain-water-ambiences-11-long-field-recordings-%C2%B7-52-min (file: https://opengameart.org/sites/default/files/australwaves_cc0_ambience_pack.zip → 05_Ocean_Surf_Chuburna.mp3)
- **License:** CC0 / Public Domain — verbatim from page and pack README: "everything here is cc0 / public domain (no attribution needed, safe for commercial and non-commercial projects)" / "LICENSE: 100% CC0 / Public Domain — Free for commercial & non-commercial games, film, and music — No attribution required"
- **Size:** 10,097,725 bytes | **Format:** MP3, stereo
- **Duration:** 7:30 per pack README tracklist (frame-scan parser unreliable on this file; README duration taken as authoritative — flag for audio team to confirm exact loop point)
- **Verification:** PASS (partial) — magic bytes `ID3`/MP3 frame sync confirmed, size > 50 KB; duration from README not header parse
- **Suggested use:** Harbor exterior ambience loop (Plymouth harbor docks, waterfront missions). Rolling ocean surf; longer than the 2–4 min target — trim/loop point to be set in-engine. Pack also contains 06_Cavern_Waves_Pico.mp3 (3:50, sea-cavern waves) as an alternate if a shorter file is preferred.

## License summary
- 6/6 tracks: CC0 1.0 Universal. No CC-BY, no attribution obligations, no login-gated or paid sources used.
- All source pages were fetched anonymously over HTTPS; no accounts, no paywalls.

## Notes for audio team
- combat_loop.ogg (41 s) and victory/defeat stings are short by design; loop/scale in engine.
- harbor_ambience.mp3 duration is README-sourced, not header-parsed — spot-check before shipping.
- Unused extras from the ambience pack (if needed later): 06_Cavern_Waves_Pico.mp3 (3:50), 09_Night_River_Crickets_Frogs.mp3 (2:52).
