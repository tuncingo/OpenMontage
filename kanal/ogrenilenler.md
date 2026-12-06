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

