# EP01A Nvidia 60s pilot

Zero-cost Python + FFmpeg pipeline. Output: `output/EP01A_Nvidia_60s_Pilot_FINAL.mp4`.

```bash
pip install -r requirements.txt
```

```bash
python3 build.py
```

- `python3 build.py --regen-voice` calls edge-tts again; otherwise the saved
  `audio/voiceover.mp3` and `audio/subtitles.srt` are reused.
- The voiceover step needs network access to `speech.platform.bing.com`.
- Optional real footage in `clips/`: `clip_01_datacenter.mp4`,
  `clip_02_boardroom.mp4`, `clip_03_gpu_macro.mp4`. Missing clips are replaced
  by generated animations. Short clips loop.
- Needs `ffmpeg` with libx264 and libass. Fonts: Inter, falling back to DejaVu.
