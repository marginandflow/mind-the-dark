# Mind The Dark — Shorts production

Faceless YouTube Shorts channel: real, fact-checked dark facts and mysteries (20–30 s each).

## Layout
- `specs/` — one JSON per video: on-screen hook, narration sentences, images + camera move
- `pipeline/render.py` — builds the 1080x1920 video: Kokoro TTS voice with word-level timings (karaoke subtitles; years read naturally, per-spec "say" overrides for pronunciation), 2.5D parallax motion (depth map: near things move more than far ones; spec `"flat": true` falls back to plain Ken Burns), dark grade, burned-in subtitles, -14 LUFS. Cuts land on sentence starts (image field `"s"`: sentence index; `"crop"`: [l,t,r,b] fractions for a tight second shot of a large photo). Music bed from `assets/music/*.mp3` (track and offset picked from the video id, ~12 dB under the voice, ducked while it speaks); falls back to a synthetic drone. New beds: `~/.mtd/ace/.venv/bin/python pipeline/gen_music.py [count] [seconds] [first_seed]` (ACE-Step 1.5 turbo, MIT, ~1 min per 40 s bed on CPU; setup line in the script). Listen before committing a bed: no vocals, no drums, nothing bright. ONE BED (owner, 2026-12-19): only `bed_ace_01.mp3` is in rotation (the owner's pick); other beds wait in `assets/music/unused/`, which render.py ignores unless a spec names one (`"music": "assets/music/unused/<file>.mp3"`). For real cut footage set `"look": "footage"`: natural colour, hard cuts, no vignette or grain (example: `specs/nasa_crash.json`). Give each image a `cut` field and run `pipeline/cut_clips.py specs/<id>.json <films folder>` to cut the vertical clips and burn in big numbers (example: `specs/penny.json`)
- `pipeline/enhance.py` — run by render.py with `$SDPY`: Real-ESRGAN x4 (BSD-3) for stills under 1280 px tall and Depth Anything V2 Small (Apache-2.0) depth maps, cached in `~/.mtd/cache` (~2 min per upscaled image, ~10 s per depth map)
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
8. Pace: a new shot every 2-4 s, cut on sentence starts; give a long sentence two images (`"s"` field) or a `"crop"` of a large photo as its second shot. Voice starts at once (no black or silent first frame). A low boom on the hook only; NO whoosh or other sound on cuts (owner rejected it). The first shot shows the hook's subject itself (the zombie ant, the dancers, the bone chandelier), never a generic establishing shot. Photos need at least ~700 px of width inside the 9:16 crop; smaller ones look blurry on phones, so find a larger file.
9. Fill scenes real photos cannot show with local AI images: FLUX.2 klein 4B (Apache-2.0; never the non-commercial 9B), `$SDPY pipeline/gen_images_flux.py <outdir> <prompts.json>` (768x1344, bf16 on CPU, ~1.5 min per image (6-8 min when the machine has no AMX) after a ~2 min load; first run downloads ~15 GB), 4 seeds per prompt. Write the prompt as plain sentences, key detail first. Its anatomy and prompt following beat SDXL; `pipeline/gen_images.py` (SDXL + SDXL-Lightning) stays as the fallback and for `refine_image.py`. If a key detail never appears (e.g. a sheet over a mirror), paint a rough version of it over the best seed and refine with `pipeline/refine_image.py` (img2img; strength 0.5 or 0.75). QUALITY RULE (owner, 2026-12-12): people, faces, hands, feet and animals ARE wanted in AI scenes, but every one must be anatomically correct. Open EVERY AI pick at full resolution and reject any with merged or extra limbs (e.g. two feet fused into one), wrong finger/toe counts, distorted faces, warped objects, garbled text or impossible geometry. For scenes with people make 8 seeds instead of 4 to have enough clean picks; if none is clean, change the composition (wider shot, silhouette, different angle) rather than use a flawed one. After rendering, inspect frames from every image segment of the final video before it is queued or uploaded. Add "Some scenes are AI-generated illustrations." to the description.

## Rule 0 (owner, 2026-12-10): never a day without a video

Every day must have one YouTube Short scheduled. Never unschedule or replace a scheduled video unless its replacement is already uploaded for the same slot (YouTube free plan allows only 1 upload per day). If an upload fails, keep or reschedule an existing video into the slot and tell the owner at once. Keep at least 3 videos in the queue.

## Growth rules (owner, 2026-12-10)

10. Titles are questions ("Why…?", "What…?", "Where…?"): they performed best (Dyatlov).
11. Last sentence is a voiced CTA that starts "Subscribe and follow for ..." and fits the story ("Subscribe and follow for part 2: ...", "Subscribe and follow for more unsolved mysteries.") (owner, 2026-12-17). The two extra words may push the script to ~72 words; keep the render within 30 s.
12. Two-part series: about every third topic is split into Part 1 (ends on a cliffhanger, CTA "Subscribe and follow for part 2") and Part 2 (uploaded next slot). Titles end with "(Part 1)"/"(Part 2)".
13. Each video gets a `pin_comment` question in publishing.json; the daily report gives it to the owner to post and pin (the API cannot pin).
14. Weekly (Sundays): a 5–8 min vertical compilation of that week's Shorts as a regular video, title "X Dark Facts That Will Keep You Up at Night", with chapters.
15. LENGTH (2026-12-15, Studio data: avg view 0:17, best Short Dyatlov 29 s): keep Shorts 20-30 s (max 32 s). Trim sentences before rendering; re-render anything longer. End with a concrete reason to subscribe tied to the topic (e.g. "Follow, part 2 drops tomorrow").
16. HOOK-FIRST SCRIPT (2026-12-15, retention data: Dyatlov 50% stayed / 79% watched, Sentinel 101%; Darvaza and jellyfish lost half the viewers by the middle; science topics Tunguska, Bronze Age, sleep paralysis got under 50 views):
    - Sentence 1 is the spoken hook: at most 9 words, the most shocking concrete claim, the same idea as the on-screen hook and the first image. Never open with a date or a place.
    - Every next sentence adds a stranger detail or raises the stakes; no sentence that is only background. Short sentences.
    - Keep the answer or twist for the last one or two sentences, then the CTA (rule 15).
    - 55-70 words at speed 1.1 (22-27 s).
    - Topic priority: dark human stories (murders, obsessions, disappearances, creepy hospitals and places, bones) first; nature and space facts only with a human or creepy angle, and never two in a row.

## Short format (owner, 2026-12-18)

Views fell with the 20-30 s slideshow format; the old 8-13 s Shorts held 100-250% average view. These rules replace rule 8's pace, rule 12 (no more Part series), rule 14 (Sunday compilation paused), and the lengths in rules 11, 15 and 16.

17. Length 8-13 s (max 14 s), 18-26 words at speed 1.1: hook sentence (max 9 words), one payoff sentence (max 14 words), then the CTA "Subscribe and follow for more."
18. Full-screen raw photos only, never a blurred copy behind a smaller image. Sources at least 1280 px tall are best; 720-1280 px tall are allowed because enhance.py upscales them with Real-ESRGAN, but check faces in the render for a waxy, over-smoothed look and use a larger file if they have it; fetch 1920 px Commons thumbnails through the web-fetch agent (local downloads get 429). Use `"crop"` for close-ups, but only where the crop keeps at least ~700 px of width.
19. 5-8 shots, one every 1.5-2 s. The strongest, creepiest image comes first. `"hook_seconds": 2.2`; on-screen hook max 5 words.
20. The QUALITY RULE (rule 9) still applies to every AI shot. When in doubt, use a real photo.
21. Topic priority from the channel's data: death mysteries (Dyatlov), bones and skulls (Capuchin, Sedlec), forbidden or creepy places (Sentinel). Re-cut a winning topic into a new short angle after 3 days.
22. Spec ids end in `_short`; old long-format renders stay in the repo but are not queued.
23. Weekly: compare views and engagedViews/views of short-format videos with the old format, and report it to the owner.
24. ONE VOICE (owner, 2026-12-19): every Short uses `am_michael` (the Dyatlov winner), so the channel has one recognisable narrator. The A/B with `af_heart` (rule of 2026-12-18) is stopped; set `"voice": "am_michael"` in every spec.

## Story format (owner, 2026-12-23): 10-video test

Short-format videos stalled at 2-4 views, while growing small channels in the niche mostly tell longer stories. For the next 10 videos these rules replace the pace, length, script and CTA parts of rules 8, 11, 15, 16, 17, 19, 21 and 22, and the two uploads a day. Rule 0, the QUALITY RULE (9), 18, 20 and 24 still apply. Example: `specs/darvaza_story.json`.

25. ONE video a day, at 23:00 UTC. Spec ids end in `_story`. Never upload a short-format video next to a story.
26. Length 35-60 s at speed 1.1 (about 90-150 words). One true story with a question raised in the first sentence, 2-3 turns that change what the viewer believes, and the answer or twist at the very end.
27. No spoken "Subscribe and follow". The last line closes the story and leads back into the first one. The description keeps the follow line.
28. Write 5 different opening lines and 2 full drafts, pick the strongest, and cut every sentence that only gives background. Do not reuse the previous story's sentence structure.
29. Check every claim against at least two sources, including whether it is still true today. Hedge what is disputed ("The story goes...").
30. A new shot every 2-3 s. Use no picture more than twice, and the second time only with a clearly different crop. The last picture must match the last line. The first picture must leave the hook text readable.
31. `reserve_short` in uploads.json is only for a day when no story is ready (rule 0). After 10 stories compare them with the older videos and report to the owner. If fewer than 3 of the 10 reach 500 views, propose a new topic or a new channel.
