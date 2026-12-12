# Stickman Director Skill

Produce a finished 20 second vertical stickman video locally. No video model
credits are spent; rendering is procedural code plus FFmpeg.

## Workflow

1. Confirm the topic, language, and call to action with the user. Default to a
   20 second vertical video when unspecified.
2. Write a narration script of about 45 to 55 words. Spoken numbers must be
   written as words. One idea per sentence, hook in the first sentence.
3. Synthesize narration PER SCENE, one clip per scene, so text and voice stay
   in sync. Measure each clip with ffprobe, speed up with atempo if needed,
   join with 0.25 second gaps, and set scene_bounds in the config to the
   cumulative clip boundaries. Never stretch one long narration over fixed
   scene timings; that is what makes text lag behind the voice.
4. Fill a config JSON based on `examples/agen-kerja.json`. Titles stay under
   22 characters so they fit one line. The amount line carries the payoff number.
5. Render:
   `python3 stickman/render.py --config <config.json> --audio <narration.mp3> --out <video.mp4>`
6. Verify before delivering: ffprobe duration and resolution, extract frames
   near seconds 2, 7, 12, and 18, and look at them. Text must be fully drawn
   by the end of each scene and nothing may overlap.
7. Deliver the MP4 with a one line summary and a suggested caption. Never
   upload or post without the user's explicit go ahead.

## Rules

- Never claim a render succeeded without ffprobe and frame evidence.
- Keep keys and credentials out of configs, scripts, and commits.
- If narration runs long, shorten the script and re-synthesize instead of
  stretching the video.
