# Mind The Dark — Shorts production

Faceless YouTube Shorts channel: real, fact-checked dark facts and mysteries (20–30 s each).

## Layout
- `specs/` — one JSON per video: on-screen hook, narration sentences, images + camera move
- `pipeline/render.py` — builds the 1080x1920 video: Kokoro TTS voice with word-level timings (karaoke subtitles; years read naturally, per-spec "say" overrides for pronunciation), Ken Burns motion, dark grade, burned-in subtitles, ambient drone, -14 LUFS
- `pipeline/fetch.py` — downloads Wikimedia Commons images; `pipeline/licenses.py` reads their licenses
- `assets/` — source images (see `CREDITS.md`)
- `videos/<id>/<id>.mp4` — final renders (+ `.srt`)
- `publishing.json` — channel texts and per-video title/description/tags
- `branding/` — avatar and banner

## Render
```
source pipeline/setup.sh   # fresh machine: venv, models, fonts, ffmpeg; then $PY pipeline/render.py specs/<id>.json
# model files (release model-files-v1.1, which reports phoneme durations for word-timed subtitles):
#   github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/{kokoro-v1.0.onnx,voices-v1.0.bin}
KOKORO_DIR=/path/to/models python pipeline/render.py specs/darvaza.json
```

## Editorial rules
1. One real, verifiable fact or mystery per video; hedge where sources disagree ("The story goes…").
2. The hook is on screen from frame 1; the viewer gets a real answer at the end.
3. Only images whose license allows commercial reuse; CC BY / BY-SA credited in the description.
4. 1–2 uploads a day, spaced hours apart; no unrelated hashtags.
5. Title: under 60 characters, curiosity gap with the key noun searchable (e.g. "Door to Hell", "Mary Celeste"), one emoji max, end with #shorts.
6. Description: line 1 restates the fact with the main search keyword; then one question for comments; then "Follow Mind The Dark for a new dark fact every day."; then 3-4 on-topic hashtags (the first 3 show above the title); image credits last.
7. Keep the video ending loop-friendly (no outro card): the last line should flow back into the hook.
8. Pace: one image per sentence (cut every ~4-5 s); a low boom on the hook only; NO whoosh or other sound on cuts (owner rejected it).
9. Fill scenes real photos cannot show with local AI images (SD-Turbo, setup in pipeline/setup.sh): 4 seeds per prompt at 512x768. QUALITY RULE (owner, 2026-12-12): people, faces, hands, feet and animals ARE wanted in AI scenes, but every one must be anatomically correct. Open EVERY AI pick at full resolution and reject any with merged or extra limbs (e.g. two feet fused into one), wrong finger/toe counts, distorted faces, warped objects, garbled text or impossible geometry. For scenes with people make 8 seeds instead of 4 to have enough clean picks; if none is clean, change the composition (wider shot, silhouette, different angle) rather than use a flawed one. After rendering, inspect frames from every image segment of the final video before it is queued or uploaded. Add "Some scenes are AI-generated illustrations." to the description.

## Rule 0 (owner, 2026-12-10): never a day without a video

Every day must have one YouTube Short scheduled. Never unschedule or replace a scheduled video unless its replacement is already uploaded for the same slot (YouTube free plan allows only 1 upload per day). If an upload fails, keep or reschedule an existing video into the slot and tell the owner at once. Keep at least 3 videos in the queue.

## Growth rules (owner, 2026-12-10)

10. Titles are questions ("Why…?", "What…?", "Where…?"): they performed best (Dyatlov).
11. Last sentence is a voiced follow CTA that fits the story ("Follow for part 2", "Follow if this has ever happened to you").
12. Two-part series: about every third topic is split into Part 1 (ends on a cliffhanger, CTA "Follow for part 2") and Part 2 (uploaded next slot). Titles end with "(Part 1)"/"(Part 2)".
13. Each video gets a `pin_comment` question in publishing.json; the daily report gives it to the owner to post and pin (the API cannot pin).
14. Weekly (Sundays): a 5–8 min vertical compilation of that week's Shorts as a regular video, title "X Dark Facts That Will Keep You Up at Night", with chapters.
15. LENGTH (2026-12-15, Studio data: avg view 0:17, best Short Dyatlov 29 s): keep Shorts 20-30 s (max 32 s). Trim sentences before rendering; re-render anything longer. End with a concrete reason to subscribe tied to the topic (e.g. "Follow, part 2 drops tomorrow").
