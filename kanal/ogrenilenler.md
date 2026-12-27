# Channel lessons (from real Rebel Minds: Cosmos data)

Every board member reads this before working. Update it when new data arrives.
Data as of 1 Dec 2026 (YouTube Studio view counts); section C added with the Venus Shorts data of Dec 2026.

## A) Thumbnails and the first frame of a Short

What won:
- "SOMETHING PUSHED IT." — 1.4K views (Short)
- "STUCK IN A TUBE" — 1.2K (Short)
- "NASA PAUSED ITS MOON STATION" — 680 (Short)
- "SHRINKING" (Mercury) — 629 (Short)
- "LIFE ON MARS?" — 538 (Short)
- Best long video: "We Brought Moon Rocks Home. They Don't Fit the Story" (paradox title)

What lost:
- "DID WE SOLVE THE MOON'S ORIGIN?" — 7
- "COULD THE MOON HAVE STOCKED ITS OWN FREEZER?" — 7
- "IS THE ICE YOUNGER THAN WE THINK?" — 14
- "COULD THE MOON FORM IN HOURS?" — 22
- "A NUCLEAR ROVER IN THE DARK?" — 30
- "WHERE DID THE MOON'S ICE COME FROM?" — 34

Rules:
1. Thumbnail text: 2-4 words, preferably a statement with an action verb (pushed, stuck, paused, shrinking, cracked). Not a long question.
2. A question only if it is 3 words or fewer and the topic is strong ("LIFE ON MARS?").
3. Accuracy still rules: if a claim is unproven, put "may/might" in the title; on the thumbnail pick an action that is true (e.g. "IT CRACKED") instead of an unproven claim, or add a question mark.
4. Never reuse the same main image across the channel (the same Earth globe on three thumbnails got 7 / 22 / 80 views).
5. The FIRST FRAME of every Short follows the same rule as the thumbnail: a giant 2-4 word statement. In the Shorts feed viewers see the first frame, not the thumbnail.
6. Short thumbnails are always vertical 1080x1920: an action scene (cracking, spraying, exploding, flying) + one glowing italic keyword.
7. All text in UPPER CASE written directly as capitals — never rely on a case transform (it produced Turkish dotted "İ" in Canva).
8. Palette for thumbnails: white = information, orange #FF6A00 = the event, teal #22D3EE = direction/arrow, ground #05070C.

Topics:
- Moon Shorts stalled at 7-34 views (fatigue after many Moon episodes). Avoid the Moon for a while.
- Strongest topics so far: interstellar visitors, Mars life clues, "dead world is alive" paradoxes.

## B) The second hook (re-hook) — retention

The hook stops the viewer; around second 3 the brain says "got it" and swipes. The shot right after the hook must add a NEW, concrete detail that raises the stakes.

Shorts:
- 0-2 s: hook — the giant statement.
- 2-5 s: the IMAGE MUST CHANGE (cut, zoom or new clip) and a new surprising detail arrives (a number, a contrast, a "but"). Do not explain the hook here — enlarge it.
- Keep the answer for the end; the last line loops back to the start.

Long videos:
- First 30 s: hook.
- 30-60 s: a second hook ("But that's not the strangest part..." + a new visual).
- Every chapter ends with an open question that the next chapter answers (open loop).

Who checks what:
- hikaye-editoru scores the 2-5 s window (Shorts plan) and the 30-60 s window (long script) separately; a missing second hook is a MAJOR issue.
- yonetmen plans a cut / zoom / new clip at those points; the same shot must not continue through them.
- grafiker builds the Short's first frame and the thumbnails by section A.
- youtube-stratejisti proposes titles and thumbnail text by section A.

## C) Shorts: Venüs verilerinden dersler (lessons from the Venus data)

Real YouTube Studio numbers, December 2026. Same topic, same voice, two very different Shorts:

| Short | Views | Stayed (did not swipe away) | Average viewed | First frame |
|---|---|---|---|---|
| "Venus spins backwards and has no moon at all" (Short 1) | 11 in 20 h | 41.67 % (channel average 56-60 %) | 48.6 % | dark; the headline came in as a blurred fade-in |
| "A Possible Lava Tube on Venus, Seen Only in Old Radar Data" (Short 4) | 65 in 26 h | 57.41 % | 66.95 % (above the 48-60 % average of the channel's last 10 Shorts) | bright orange Venus; headline readable at once |

What the lava tube Short did right: bright first frame; ~10 s in, a concrete size comparison (Lanzarote's Corona tube, about 28 m, against about 1 km here). What it did wrong: from 14-20 s the narration listed university + data year + journal back to back and viewers dropped; retention fell below 50 % after 50 s; at 59 s it was too long. The channel's best Shorts are about 43-45 s.

Rules. (a) and (c) are measured by tools (`python3 tools/kurul.py shorts-kontrol <kod>`, `python3 tools/kurul_luma.py <short.mp4>`); (b), (d), (e), (f) are judged by the board agents below.

a) **First frame (frame 0) is bright and sharp.** High contrast, a bright picture; a dark, brown, low-brightness picture is never the first frame. The hook text is fully opaque and readable ON frame 0 — no fade-in, no blur, no slide. Template: the hook scrim is light, the first scene's backdrop is only lightly darkened (`RebelShort.tsx`: `BACKDROP_DIM_FIRST`), and `shorts_plani.json` may set `"first_backdrop_scene": <scene id>` to put the brightest real NASA picture of the episode behind a schematic opening scene. Measured automatically: mean luma (BT.709, 0-255) of frame 0 must be at least **52** (`short_first_frame_min_luma` in `kanal/ayarlar.json`). Calibration: the four published Venus Shorts measured 23.4 (Short 1), 21.9 (ring), 9.9 (117 days) and 80.6 (lava tube); the threshold is the midpoint between the brightest failing value and the passing one (52.0).
b) **Credentials are ONE short sentence.** University, journal and data year may take at most one short sentence in a Short's narration; no more than two institutions/dates/journal names in the first 15 seconds. The full citation belongs in the description and the pinned comment.
c) **Length target 40-45 s.** Over 50 s is a `major` issue; over 55 s is not accepted (`short_major_s` 50, `short_max_s` 55 in `kanal/ayarlar.json`).
d) **A concrete size or number comparison at about 10 s** (from human scale against something the viewer knows: "about 28 m against about 1 km").
e) **No dip at 14-20 s.** No credentials or dates in that window: evidence and doubt come early.
f) **On-screen labels are large and high-contrast.** No small text on a busy radar or surface image; nothing that collides with the captions (vertical Shorts hide small diagram labels and set one big headline instead).

Who checks what (in addition to section B):
- hikaye-editoru scores first-frame brightness, the number of credential sentences, length (target 40-45 s) and the ~10 s comparison; a gap is a `major` issue.
- yonetmen opens a Short with the brightest, highest-contrast picture, no fade-in on the first frame, and plans the comparison scene at about 10 s.
- grafiker applies rules (e) and (f) to Short on-screen text and covers.
- `/shorts` runs `shorts-kontrol` (length, brightness of the first scene) and, after rendering, `tools/kurul_luma.py` on every Short.

Second lesson from the Venus Shorts (Dec 2026): the re-render with a bright FIRST frame still looked muddy in the middle — "TORN APART", the "17,000 KM OUT" height map, "117 DAYS APART" and "ABOUT 17,000 KM" were brown-yellow and one-toned. Two causes: (1) every scene's backdrop was darkened to 25 %; (2) the pictures were all Magellan radar maps / 3D renders (sepia). Only the closing Maat Mons landscape and the Saturn ring frame looked good.

g) **Brightness is measured over the whole Short, not just frame 0.** No scene is darkened: backdrops and photos run at full brightness (real NASA pictures may only get a brightness/contrast/saturation grade of at most +15 %). The only darkening allowed is a local, soft scrim behind the text boxes (hook, headline, captions) — never over the whole frame. Schematic lines in Shorts are thick (6 px) and bright with a dark halo. `tools/kurul_luma.py` takes one frame per second and reports mean, minimum and p10 luma; a Short needs a mean luma of at least **60** (`short_mean_luma_min`) and a p10 of at least **25** (`short_p10_luma_min`), on top of the frame-0 threshold of 52.
h) **No more than two one-toned (orange/brown) pictures in a row, and something moves in every 5-second window.** Scenes may keep running narration but the PICTURE changes at least every 3-5 s (`visual_beats` in `shorts_plani.json`: several pictures per scene, each with its own slow zoom/pan and a cross-fade); a NASA clip, an animated schematic or a zoom is always on screen. **Minimum picture length (stated loosening, `gorsel-denetim --shorts`):** a picture lasts 3-5.5 s. The only exceptions are (1) the moving hook clip of the opening, 2.0-3.0 s, and the REAL PHOTO that follows it, 2.5-3.0 s (hook formula, C-a); (2) a scene whose own narration is 3.0 s or shorter keeps ONE picture of at least 2.5 s (the plan lists it as `sahne_anlati_s`). Every other beat of at least 3.0 s; a beat of 2.5 s inside a scene with longer narration is an error. **On-screen labels and cards (Shorts):** (1) EVERY picture that is a model, CGI, animation, simulation or illustration (including artist concepts) carries a visible label from the beat's first frame, in the form `ILLUSTRATION (MODEL OF AN ANCIENT LAKE)` / `ILLUSTRATION (ARTIST CONCEPT)`; moving real clips that are not the subject carry `REAL FOOTAGE · … (NOT THE <SUBJECT>)`. In `shorts_plani.json` the step lists `ekran_etiketi` (and `kaynak_turu`: model / cgi / animasyon / illustrasyon); `gorsel-denetim --shorts` fails when such a step has an empty label. (2) Card text must never overflow: text width + inner padding <= card width, card inside the safe area (x 60..900); large numbers are fitted to the card (`tools/kurul_kart_olcu.py`, also checked by `gorsel-denetim --shorts` and before rendering). (3) A card that is only a plain list is headed `OUR LIST`, not `OUR DIAGRAM`. (4) From episode code 2026-12-12 on, tile photos (REAL PHOTO) carry a short readable `REAL PHOTO` tag (`real_photo_label: true` in the plan; the audit requires it); episodes before that code are exempt. Break up sepia runs with differently looking material: white-blue UV clouds, WISPR night side, Saturn's rings or another comparison, a schematic on a black space ground (short, because it is dark).
i) **For a one-toned target like Venus, combine NASA's different imaging types:** ultraviolet clouds (Mariner 10, Pioneer Venus, Hubble), Parker WISPR night-side views and the clean SVS 14095 animations (`NoText_NoMusic` versions), colour-coded Magellan radar data, MESSENGER's flyby, 3D renders of different regions — and Venera surface photographs ONLY when the narration is about the surface (never show a UV cloud picture as "the surface"). Real NASA material only; mission artwork is labelled "Illustration".

Calibration of the whole-video thresholds (one frame per second; measured 2026-12-06 with `python3 tools/kurul_luma.py --tablo <videos>`):

| Video | Role | frame 0 | mean | min | p10 | one-tone share (info) |
|---|---|---|---|---|---|---|
| merkur_short1_23km ("SHRINKING", ~560-629 views) | good | 114.6 | 89.0 | 27.2 | 43.4 | 0.08 |
| merkur_short3_glitch ("GLITCH", 221-231 views) | good | 102.7 | 73.6 | 22.6 | 28.5 | 0.22 |
| venus_short4_lava_tube (66.95 % avg viewed) | good | 80.6 | 63.5 | 24.1 | 28.0 | 0.56 |
| venus_short1_backwards (41.67 % stayed) | bad | 23.4 | 43.2 | 21.1 | 22.3 | 0.80 |
| venus_short2_ring, first render | bad | 21.9 | 33.3 | 2.2 | 15.5 | 0.78 |
| venus_short3_117days, first render | bad | 9.9 | 22.5 | 10.8 | 11.8 | 0.91 |
| venus_short2_ring, second render (bright frame 0 only) | bad | 95.2 | 48.9 | 2.2 | 15.5 | 0.78 |
| venus_short3_117days, second render (bright frame 0 only) | bad | 107.2 | 56.6 | 21.8 | 22.2 | 0.96 |
| (info) merkur_short2_400streaks | — | 30.3 | 66.0 | 8.3 | 11.2 | 0.21 |

Thresholds: mean >= 60 (midpoint between the brightest bad mean, 56.6, and the darkest good mean, 63.5) and p10 >= 25 (midpoint between 22.3 and 28.0). The one-tone share is NOT a pass/fail threshold: the lava tube Short is one-toned (33 of 59 seconds) and still performed well, so it only reports variety (a second counts as one-toned from a share of 0.6; the longest run is reported). Third render of the ring and 117-day Shorts (varied, undarkened): ring first frame 77.8, mean 107.5, p10 43.8, one-tone share 0.29; 117 days first frame 102.9, mean 124.6, p10 64.4, share 0.14.

Third lesson from the Venus Shorts (Dec 2026): after the pictures were brightened and varied, some scenes were still "glassy" — flat white/grey, textureless and without contrast: the Mariner 10 white-light cloud layer (PIA23791), MESSENGER's flyby (PIA10124) and grey WISPR frames (ring Short about 12-15 s and 21-23 s; 117-days Short about 4-6 s and 23-26 s). The brightness check missed them because the frames were bright.

j) **No flat white/grey, textureless ("glass") frames.** Venus is featureless in white light; for texture use UV clouds (Mariner 10, Galileo, Hubble), colour-coded Magellan radar, Galileo NIMS false-colour maps and WISPR/Magellan composites — never the white-light cloud layer on its own. The same picture appears at most twice in one Short. `tools/kurul_luma.py` measures the per-second frame contrast: the luma standard deviation of the whole frame is reported (mean, min, p10), but it cannot decide — a white globe on black space has a high standard deviation, and the calibration set is not separable with it (table below). The decision uses TEXTURE: the mean absolute luma difference between neighbouring pixels inside the picture area (luma >= 30). A second is "glass" when the picture area is at least 40 % of the frame, its mean saturation is below 0.10 (grey/white) and its texture is below **5.4** (`glass_max_texture`); the p10 of the texture of a video's grey/white seconds must be at least **5.1** (`short_p10_gray_texture_min`) and at most **3** glass seconds are allowed (`short_max_glass_seconds`). Saturated smooth frames (the lava tube Short's orange radar images) are not glass; they are reported as "one-tone" for information only.

Calibration of the contrast thresholds (measured 2026-12-07, one frame per second, `python3 tools/kurul_luma.py --tablo <videos>`):

| Video | Role | std p10 (whole frame) | grey/white seconds | texture p10 of those | glass seconds |
|---|---|---|---|---|---|
| merkur_short1_23km | good | 27.5 | 28 | 6.22 | 0 |
| merkur_short3_glitch | good | 16.9 | 8 | 6.46 | 0 |
| venus_short4_lava_tube | good | 17.4 | 0 | - | 0 |
| venus_short1_backwards | bad (dark) | 15.2 | 0 | - | 0 |
| venus_short2_ring, 3rd render (glassy) | bad | 32.1 | 10 | 4.03 | 7 (12-15 s, 21-23 s) |
| venus_short3_117days, 3rd render (glassy) | bad | 39.5 | 9 | 2.54 | 7 (4-6 s, 23-26 s) |
| venus_short2_ring, 2nd render | bad (dark) | 13.1 | 0 | - | 0 |
| venus_short3_117days, 2nd render | bad (dark) | 16.6 | 0 | - | 0 |
| venus_short2_ring, 1st render | bad (dark) | 12.6 | 0 | - | 0 |
| venus_short3_117days, 1st render | bad (dark) | 13.8 | 0 | - | 0 |
| (info) merkur_short2_400streaks | - | 17.3 | 22 | 8.61 | 0 |

Why the whole-frame contrast (the "p10 contrast" asked for) is reported but not used as a pass/fail threshold: the good Shorts have p10 values of 16.9-27.5 and the glassy renders 32.1 and 39.5 — higher than the good ones — so no threshold passes all good and fails all bad videos. The dark old renders (std p10 12.6-16.6) are already caught by the luma checks. Texture of grey/white seconds separates the set: good 6.22-6.46, bad 4.03 and 2.54, so the threshold is the midpoint 5.1; at frame level the flattest glass second measured 5.01 and the flattest textured grey second of a good Short 5.83, so 5.4; glass seconds: good 0, bad 7, so at most 3. Fourth render (varied, textured; ring/117 days): ring first frame 77.8, mean 83.4, p10 48.2, glass seconds 1, grey-second texture p10 6.16; 117 days first frame 102.9, mean 90.4, p10 51.0, glass seconds 0, grey-second texture p10 10.07.

## D) Visual standard for ALL videos (long and Shorts)

The Venus Shorts showed what viewers reward: bright, sharp, varied real pictures. This section makes that the standard for every video the channel makes — long episodes as well as Shorts. The Shorts-specific rules and numbers stay in section C; section D applies them to everything.

1. **"Cam gibi" means crystal-clear, bright, sharp, varied, real NASA/ESA pictures** — not darkened and not one-toned. It never means flat white/grey, textureless "glass" frames (that is the opposite; see 3). The real-first, synthetic-second exception is defined in E-j.
2. **No scene is darkened.** Pictures and backdrops run at full brightness; at most a light brightness/contrast/saturation grade, with the same limit as C-g (+15 %). The only darkening allowed is a local, soft scrim behind a text box.
3. **No flat white/grey ("glass") frames** (C-j). Where the target is featureless in white light (Venus), use UV clouds, colour-coded radar, false-colour infrared, WISPR or Galileo/Mariner pictures for texture.
4. **At most two one-toned (orange/brown) pictures in a row.** In a long video the picture changes at least every 6 seconds (a new picture or real movement: a clip, an animated schematic, a zoom); in a Short at least every 3-5 seconds (C-h).
5. **The first frame and the cover/thumbnail are bright and sharp** (C-a; a Short's frame 0 and a long video's frame 0 both need a mean luma of at least 52).
6. **Topic choice:** prefer topics that have plenty of real, sharp, varied pictures. A topic that only has one-toned or smooth material (one mission, one colour) needs a plan for varied imaging types before it is approved.
7. **Measured:** `python3 tools/kurul_luma.py <video.mp4>` after every render (Shorts and long videos). A video longer than `long_video_min_s` (120 s) is sampled every 2 s and judged with the `long_*` thresholds in `kanal/ayarlar.json`; Shorts keep the `short_*` thresholds of section C.

8. **Cosmic interstitials (the channel signature, long videos).** Where a still would sit for more than 4 seconds, cut in a 3-5 second colourful NASA interstitial while the narration runs on (in-scene `inserts`, built from `bolumler/<KOD>/arakare.json` by `tools/kurul_arakare.py`; the narration and total duration never change). Three types, mixed and alternating: (a) distant, slowly rotating colourful planets (NASA SVS, Juno/Cassini/Hubble data visualisations are fine); (b) sharp, bright Hubble/Webb/Spitzer/Chandra colour images (moving video preferred, a still gets a visible slow pan/zoom); (c) a spacecraft or station in the frame (real ISS exterior-camera video, or a MAVEN/MRO animation). Rules: each piece 3-5 s; the same frame never stays on screen longer than 4 s; each interstitial is used once per episode; only NASA / STScI / SVS public-domain sources (never ESA-only material; Webb and Hubble credits are written exactly as the source page gives them, e.g. "NASA, ESA, CSA, STScI"); skip anything whose source page has unclear terms of use; animations and artist's concepts carry an "ILLUSTRATION" label; never a dark or black frame. **Never contradict the narration:** while Gale/Mars evidence is being told, the interstitial is a Mars picture (or the Mars frame stays); non-Mars cosmic pictures go under generic or reasoning sentences only. In the first 50 seconds an interstitial follows a Mars/Curiosity frame or alternates with it. Every interstitial is added to `credits.txt`. The table of time, type, source ID, spoken sentence and licence note goes to Tunç for approval before the single render.

Long-video thresholds: there is no long-video performance data yet, so the long thresholds are the Short thresholds calibrated in section C, applied to long videos — first frame luma >= 52 (`long_first_frame_min_luma`), mean luma >= 60 (`long_mean_luma_min`), p10 luma >= 25 (`long_p10_luma_min`), p10 texture of the grey/white samples >= 5.1 (`long_p10_gray_texture_min`) — plus a PROPORTIONAL glass limit: at most 10 % of the sampled frames may be "glass" (`long_max_glass_share`). The 10 % comes from the same midpoint logic as C-j: the good Shorts had 0 glass seconds, the glassy renders 7 of 33 and 7 of 27 (21-26 %), midpoint about 10.5 %, rounded down. The thresholds are NOT loosened to let a published video pass.

Calibration table for long videos (measured 2026-12-08 with `python3 tools/kurul_luma.py --tablo <video>`, one frame every 2 s; no re-render was made):

| Video | Frames | Frame 0 | Mean | Min | p10 | Glass share | Grey/white samples (texture p10) | One-tone share | Longest one-tone run |
|---|---|---|---|---|---|---|---|---|---|
| venus_final.mp4 (7:42, published 3 Dec 2026) | 231 | 27.3 | 45.8 | 7.3 | 12.8 | 1.3 % (3) | 5 (2.25) | 0.80 | 100 s |
| merkur_final.mp4 (published) | 236 | 49.6 | 64.1 | 5.5 | 6.8 | 0.4 % (1) | 79 (6.80) | 0.22 | 14 s |
| Competitor Venus documentary (comparison, 28:50; numbers only, no frames) | — | 109.8 | 88.0 | — | — | — | — | 0.37 | 26 s |

Competitor row note: measured once for comparison; about 472 hard cuts (approximate, one per ~3.7 s); no frame, clip or text of it is stored. It is the reference behind the E-h warning values.

Result against the thresholds (honest, no correction render): `venus_final.mp4` does NOT pass — frame 0 (27.3 < 52), mean (45.8 < 60), p10 (12.8 < 25) and the texture of its grey/white samples (2.25 < 5.1) fail; it is also one-toned in 80 % of the samples, with a 100-second run. Its glass share (1.3 %) is within the limit. `merkur_final.mp4` does NOT pass either: frame 0 (49.6 < 52, close) and p10 (6.8 < 25) fail; mean, glass share and texture pass, and it is varied (one-tone share 0.22). Both episodes were made before this standard; both have large schematic scenes on a near-black ground that drive the p10 down. New long videos are measured after rendering (`/gorsel-kurul`, `/son-kontrol`): a warning means up to two correction rounds (brighter, more varied pictures — never darkening), then stop and report.

Who applies section D: `yonetmen`, `gorsel-secici`, `grafiker`, `hikaye-editoru` and `son-kontrol-yonetmeni` each carry a short line that points here; `/gorsel-kurul` and `/son-kontrol` run `tools/kurul_luma.py` on the rendered long video.

## E) Görsel yöntem (tüm videolar) — Visual method for ALL videos (long and Shorts)

Added after comparing the channel's Venus video with a competing Venus documentary (method only: no frame, clip or text of that channel is stored in this repo, which is public). Section D says what a picture must look like; section E says how pictures are CHOSEN AND ORDERED so that a video never feels like one subject in one colour. It applies to long videos and Shorts. Enforced by `python3 tools/kurul.py gorsel-denetim <kod>` (before approval), `tools/kurul_luma.py` and `son-kontrol-yonetmeni` (after rendering).

a) **ANCHOR.** If the topic has a public-domain "you are there" picture (for example NASA Goddard Conceptual Image Lab animations of the surface or clouds), use it 3-5 times in a long video, 4-6 s each, as section openers and closers — do not repeat it 25 times. In a Short it may be the first frame.
b) **PALETTE OF VISUAL TYPES.** Every scene gets exactly one type (field `tur` in `sahne_plani.json`): `capa` (anchor), `misyon` (mission animation), `gercek_veri` (real data / photograph), `dunya_benzetmesi` (Earth analogue: NASA Earth Observatory, ISS photograph), `diyagram` (our own diagram), `kanit_karti` (evidence card), `olcek` (scale comparison), `sayi` (number animation), `metafor` (metaphor frame), `renkli_ara` (colourful cosmic intermission picture, see D) item 8, "Cosmic interstitials"). Two consecutive scenes never have the same type. For long videos, at least one "visual event" (cut, zoom, overlay, diagram step, counter) every 6-8 s: a scene longer than 8 s lists its events in `gorsel_olay`. For Shorts the 3-5 s picture-change rule of C-h applies instead.
c) **MECHANISM = ONE DIAGRAM, BUILT STEP BY STEP.** When the narration explains a process, do not escape to other pictures: build a single diagram progressively (scene fields `mekanizma` = group name, `diyagram_adim` = 1..n; all scenes of the group are `diyagram`).
d) **DIAGRAM STANDARD.** Full screen, bright, undarkened, one consistent visual language (fixed colour palette), one idea per diagram, large labels. Never a small schematic on a darkened ground. `schematic_brief` in `sahne_plani.json` carries this brief.
e) **EVIDENCE CARD.** Paper title, journal, date and a one-sentence finding — WE design the card. Never use a journal figure, a researcher portrait or anybody else's screenshot.
f) **METAPHOR FRAME.** For an abstract idea (wave = water rings, time = clock) use free-for-commercial-use stock (Pexels/Pixabay; record the licence of every clip; stock clips must contain no recognisable human faces and no brand or logo, and a licence record is kept per clip) or an AI image. It must never present the topic as if it were real footage.
g) **NUMBER ANIMATION.** Important numbers are shown big, in motion, on screen (scene type `sayi`).
h) **COLOUR BALANCE (WARNING, NOT A BLOCKER).** One-toned sample share <= 50 %, longest one-tone run <= 30 s, mean luma >= 80, first frame >= 100 (`method_*` keys in `kanal/ayarlar.json`; `tools/kurul_luma.py` prints `YÖNTEM-UYARISI` lines and never changes its exit code). These thresholds are NOT yet validated with audience data — they are a starting point from one competitor comparison; warn, never block a render. The mean was lowered from 90 to 80 because the measured competitor video has 88.0. The D thresholds trigger correction rounds; E-h is a warning only. Stricter blocking thresholds from sections C and D stay as they are.
i) **SOURCE AND LICENCE POLICY.** Default: NASA public domain (Goddard CIL, SVS, JPL, Earth Observatory, NASA image and video library). ESA, JAXA, Rocket Lab, Wikimedia and stock: only with the note "lisans: koşullu", a licence proof (`lisans_kaniti`) and an attribution line; a video is not published until the attribution is in the description. Forbidden: journal-article figures, map-provider imagery (Microsoft/Google etc.), portraits of people, content from other YouTube channels. For every paid or conditional item keep an explicit licence record. D-8 (colourful interstitials) stays NASA/STScI/SVS public domain; ESA-only material cannot be used as an interstitial. The conditional list above is for other scene types.
j) **REAL FIRST, SYNTHETIC SECOND.** An AI image is used only when real NASA/ESA material could not be found; the episode folder then gets `gercek_arama.md` (queries tried, sources checked, why nothing fit — per scene id). An AI image carries the on-screen label "AI ILLUSTRATION"; it appears only in "imagine / feel" moments, openings and transitions — NEVER at an evidence moment; each clip has a one-line `bilimsel_dogruluk` note checked against the research notes (light colour, haze, temperature, atmosphere ...); in a long video all AI scenes together stay below about 25 % of the running time (`method_ai_max_share`, tuned by experience); the YouTube "altered or synthetic content" setting is Yes; the notes of the AI images are written into the description under "AI NOTES" (showing them in the video is not required).
k) **LABELS.** The existing "ILLUSTRATION (...)" and "REAL PHOTO" system stays. Every CGI, animation or synthetic image carries its label AND a source line on screen.

Enforcement (who does what):
- `/gorsel-kurul` produces the plan table (scene, type, source, licence, label) BEFORE approval: `python3 tools/kurul.py gorsel-denetim <kod>` → `gorsel_plan_tablosu.md` and a "Görsel plan denetimi (E)" section in `kurul_raporu.md`. It checks consecutive types, anchor count (3-5 in a long video, 4-6 s each), progressive builds, empty or conditional licences, and `gercek_arama.md` for AI scenes. A plan with gaps is not approved. A plan without `tur` fields is skipped only for episodes older than 2026-12-12; for episode code 2026-12-12 or later it fails (exit code 1).
- `/son-kontrol` (and `son-kontrol-yonetmeni`) after rendering: (1) a label on every CGI/animation/AI frame, (2) `credits.txt` agrees with the sources and licences shown on screen, (3) one-tone share, longest one-tone run, mean and first-frame luma (warnings), (4) the same picture for more than 4 s and consecutive scenes of the same type, (5) the AI share of the running time. Results go into `son_kontrol_raporu.md`.
- Agents: `yonetmen` (type assignment, no consecutive same type), `grafiker` (diagram language, evidence card, number animation), `gorsel-secici` (licence field, ESA/JAXA conditional note), `hikaye-editoru` (progressive build for mechanisms), `youtube-stratejisti` (attribution and AI NOTES in the description), `son-kontrol-yonetmeni` (the checks above).

## F) Hareket ve görsel öncelik (27 Aralık 2026'dan itibaren; uzun video ve Shorts)

Yeni bölümler için geçerlidir; yayınlanmış videolar ve hazır Roman Short'ları yeniden yapılmaz. Bu bölüm D ve E ile çelişirse bu bölüm geçerlidir.

a) **Öncelik sırası:** (1) gerçek NASA/ESA/ESO fotoğraf ve videosu; (2) NASA'nın resmi animasyonları (SVS, JPL Eyes); (3) kendi 3B görselleştirmemiz (gerçek veriye dayalı); (4) AI üretim video, yalnızca 1-3 bulunamazsa (E-j şartlarıyla). "Gerçek önce" ilkesi "hareket önce" ilkesiyle birlikte geçerlidir: fotoğraf + kaydırma tek başına yetmez. ESA/ESO malzemesinde E-i ve F-g lisans şartları uygulanır; D-8 ara sahneleri NASA/STScI/SVS kamu malı kalır.

b) **Kendi 3B görselleştirmelerimizde dürüstlük:**
- Ekranda 0. saniyeden itibaren tam opak "3D VISUALIZATION (based on NASA data)" ya da "ILLUSTRATION" etiketi.
- Şekil, ölçü ve yörünge gerçek kaynaktan gelir (NASA 3D Resources modelleri, yörünge verisi). Bizim eklediğimiz temsili ayrıntı (ör. küçük kayalar, doku) ekranda ya da açıklamada belirtilir. Temsili ayrıntı varsa etiket ILLUSTRATION sözünü de taşıyabilir.
- Açıklamaya şu satır girer: "visuals include our own 3D visualizations based on NASA data".
- Sahne gerçekçi görünüyorsa yayın paketine not: YouTube "değiştirilmiş veya sentetik içerik" sorusu = **Evet**.

c) **Hareket oranı.** "Hareketli" = gerçek video, NASA animasyonu ya da kendi 3B sahnemiz. Fotoğraf + kaydırma/zoom, kart ve çizgi grafik **sabit** sayılır.
- Uzun bölümde sürenin en az %45'i hareketli.
- İlk 30 saniye yalnızca hareketli.
- Shorts'ta ilk 3 saniye hareketli.
- Hiçbir klip tek başına 8 saniyeden uzun kullanılmaz.
Ölçüm: `python3 tools/kurul.py gorsel-denetim <kod>` (şimdilik yalnızca UYARI).

d) **Parlaklık 3B sahnelerde de geçerli:** Shorts ilk kare luma >= 52, uzun videoda ortalama >= 60 (eşikler değişmedi). Tek ışık kaynaklı karanlık sahne yetmez; kadrajın odağı parlak olur.

e) **AI payı (<= 0.25, `method_ai_max_share`) yalnızca AI üretim video ve görsel içindir.** Kendi 3B sahnelerimiz AI sayılmaz; planda `uc_boyut: true` alanıyla işaretlenir ve payı ayrı raporlanır.

f) **Konu onayından önce malzeme kapısı:** araştırmacı kullanılabilir hareketli malzemeyi listeler (başlık, URL, süre, çözünürlük, lisans/kredi). Gerçek hareketli malzeme yetmiyorsa konu "3B ile tamamlanabilir mi?" diye işaretlenir.

g) **Klip lisansı ve çözünürlüğü:** ESA/ESO kredi satırındaki lisansa uyulur (CC BY ya da CC BY-SA ise kredi şarttır). Lisansı belirsiz klip kullanılmaz. 720p altı klip tam ekranda kullanılmaz.

**3B araç notu (27 Aralık 2026 denemesi, GPU yok):** Three.js + Chromium (SwiftShader) 1080p'de 2 çekirdekte kare başı yaklaşık 1,5 sn; `tools/3d/klip.sh` örnek sahnedir. Blender (bpy, Cycles CPU, 16 örnek) kare başı yaklaşık 53 sn: yalnızca kısa, özel sahneler için.
