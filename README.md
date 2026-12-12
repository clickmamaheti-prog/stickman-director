# Stickman Director

Turn a topic into a finished vertical stickman video, rendered 100% locally.
No video model credits. No SaaS subscription. One Python file, Pillow, and FFmpeg.

Built for faceless short-form content: YouTube Shorts, TikTok, and Facebook Reels.

## What it does

- Draws a whiteboard-style stickman animation procedurally in code, stroke by stroke
- Four built-in scenes: sleeping owner, agent at a laptop, checklist with a clock, rising bar chart
- Scene texts come from a small JSON config, so a new video is a new config, not new code
- Optional voiceover audio is padded and muxed in automatically
- Output: 1080x1920 MP4, H.264 + AAC, ready to upload

## Requirements

- Python 3.10+
- Pillow (`pip install pillow`)
- FFmpeg and FFprobe on PATH
- A bold sans font (defaults to Noto Sans Bold)

## Quick start

```bash
pip install pillow
python3 stickman/render.py --config examples/agen-kerja.json --audio voiceover.mp3 --out video.mp4
```

Without `--audio` you get a silent video. Add narration with any TTS you like,
then pass the file in. Keep narration near 16 seconds for a 20 second video so
the ending chart can land.

## Config

```json
{
  "scene1_title": "SEMALAM GUA TIDUR",
  "scene1_caption": "agen AI gua?",
  "scene2_title": "AGEN TETAP KERJA",
  "scene2_caption": "klaim job, kirim laporan",
  "scene3_title": "PANTAU TIAP 2 MENIT",
  "scene3_caption": "nonstop, tanpa diem",
  "checklist": ["KLAIM", "LAPOR", "PANTAU", "ULANGI"],
  "scene4_title": "KOMISI NAIK SENDIRI",
  "scene4_amount": "Rp11.540",
  "scene4_caption": "bukan sulap. agen kerja."
}
```

Every key is optional. Missing keys fall back to the example above.

## For AI agents

`SKILL.md` in this repo tells an agent how to produce a video end to end:
write the script, synthesize narration, fill the config, render, verify frames,
and deliver the MP4. Point your agent at this repo and ask for a 20 second video.

## Roadmap

- More scene types (tutorial steps, before/after, versus, countdown)
- More styles (retro TV, pixel theater, minimal line art)
- Word-timed captions from narration
- Background music and sound effects mixing
- Landscape 16:9 output

## License

MIT. Use it, fork it, ship daily.
