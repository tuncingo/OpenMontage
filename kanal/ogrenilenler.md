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
h) **No more than two one-toned (orange/brown) pictures in a row, and something moves in every 5-second window.** Scenes may keep running narration but the PICTURE changes at least every 3-5 s (`visual_beats` in `shorts_plani.json`: several pictures per scene, each with its own slow zoom/pan and a cross-fade); a NASA clip, an animated schematic or a zoom is always on screen. Break up sepia runs with differently looking material: white-blue UV clouds, WISPR night side, Saturn's rings or another comparison, a schematic on a black space ground (short, because it is dark).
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

