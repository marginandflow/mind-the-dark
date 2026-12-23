# Toon: 3D cartoon TikToks

Format (owner, 2026-12-23): second-person drunk-friend comedy, about 1 shot per 1-2 s, one big word on screen, 62-80 s (TikTok only pays for videos over 1 minute). Our own characters, story and drawings: TikTok does not pay for copies.

1. `episodes/<id>.json`: list of `[shot name, text]`. `*word` = yellow word. A sentence may run over several shots.
2. `episodes/<id>.js`: one function per shot (`shots`: place, poses, camera). It may also export `places`, `build` (extra cast and props) and `reset`. `episodes/<id>.mix.py`: melody and effects.
   Shared: `show.js` (main cast, props, helpers), `lib.js` (building blocks), `sets.js` (places), `mix.py` (instruments, effects, final mix).
3. Build in a work directory outside the repo:

```
source pipeline/setup.sh
W=<workdir>; mkdir -p $W; cp toon/package.json $W; (cd $W && npm i)
$PY toon/voice.py toon/episodes/<id>.json $W/out     # voice.wav + timeline.json
$PY toon/episodes/<id>.mix.py $W/out                 # mix.wav
cp toon/episodes/<id>.js $W/out/shots.js
node toon/render.cjs $W --mid                        # one frame per shot: look at all of them first
for i in 0 1 2; do node toon/render.cjs $W --part $i/3 & done; wait   # all frames, about 35 min on 4 cores (drawn at 2160x3840, saved as 1080x1920 PNG, about 4 GB)
ffmpeg -framerate 30 -i $W/frames/f_%05d.png -i $W/out/mix.wav -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset slow -crf 12 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -af loudnorm=I=-14:TP=-1.5 -ar 44100 -movflags +faststart -shortest $W/out/<id>.mp4
```

The voice comes out slightly different on every run (words move by up to 40 ms). To re-render an approved video, keep its `out/` folder, or reuse its audio track and shift `timeline.json` to match.
