# Rebel Minds: Cosmos — Shorts hook rule (permanent)

Added by Tunç. Every Short follows this by default. The Shorts agents (`youtube-stratejisti` in Shorts mode, `basyazar`, `yonetmen`, `grafiker`) apply it when planning, and `son-kontrol-yonetmeni` scores it separately. It sits on top of the Shorts section of `kanal/stil_rehberi.md` and section C of `kanal/ogrenilenler.md`; where they differ on the opening, this file wins.

In the Shorts feed the title is not visible: the hook is carried by the voice and the screen only.

1. **First sentence = the most striking claim.** The most surprising fact or question is spoken in the first 2 seconds, in at most 8-10 words. Context and technical data (rotation period, distance, etc.) come after. Never open with a dry datum such as "X turns once in...".
2. **Title = first sentence.** The claim in the video title is also spoken as the first sentence of the video.
3. **First frame is moving.** There is motion from second 0 (a rotating planet, a fast zoom, a sliding image). No logo, intro, black frame or static still as the opener. (The first frame is still also bright: `short_first_frame_min_luma`.)
4. **Big hook text on screen.** Within the first 2 seconds a summary of the first sentence appears as large, legible text: at most 6 words, inside the vertical 1080x1920 safe area.
5. **The most mysterious fact is not saved for the end.** The most curiosity-provoking fact (e.g. "Venus may have destroyed its own moon") is either asked at the opening or hinted at within the first 5 seconds.
6. **Loop ending.** The last sentence connects naturally to the first, so that when the video restarts it feels like it continues without a break and supports re-watching.
7. **Final check.** For every Short, `son-kontrol` scores "first-2-second hook" as its own item out of 10 (does the first sentence hold the boldest claim, is the opening moving, is big hook text on screen by 2 s, is the mystery up front, does the ending loop back). **Below 7: the Short is not recommended for publishing** — rewrite the opening and render again.

Example (Venus Short), correct opening:
"On Venus, you'd wait 117 days for one sunrise." -> then the 243-day spin and the backwards direction -> ending: "...and it may have destroyed its own moon. Which brings us back to that endless night." (loop)

Wrong opening: "Venus turns once every 243 days." (dry datum first)
