# Toon: 3D cartoon TikToks

Format (owner, 2026-12-23): second-person drunk-friend comedy, about 1 shot per 1-2 s, one big word on screen, 62-80 s (TikTok only pays for videos over 1 minute). Our own characters, story and drawings: TikTok does not pay for copies.

1. `episodes/<id>.json`: list of `[shot name, text]`. `*word` = yellow word. A sentence may run over several shots.
2. `show.js`: one function per shot (set, poses, camera). `lib.js`: characters and props. `sets.js`: places.
3. Build in a work directory outside the repo:

```
source pipeline/setup.sh
W=<workdir>; mkdir -p $W; cp toon/package.json $W; (cd $W && npm i)
$PY toon/voice.py toon/episodes/<id>.json $W/out     # voice.wav + timeline.json
$PY toon/mix.py $W/out                               # mix.wav (effects table is per episode)
node toon/render.cjs $W --mid                        # one frame per shot: look at all of them first
for i in 0 1 2; do node toon/render.cjs $W --part $i/3 & done; wait   # all frames, about 8 min
ffmpeg -framerate 30 -i $W/frames/f_%05d.jpg -i $W/out/mix.wav -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -af loudnorm=I=-14:TP=-1.5 -ar 44100 -movflags +faststart -shortest $W/out/<id>.mp4
```

## Blocktown: blocky-character Shorts (pilot)

Own blocky people and town (square eyes, no Roblox logo, name or avatars), dark-humour stories for teens and up, English, 40-60 s. Kit: `blocktown/kit.js`; episode sets and shots: `blocktown/show.js`; sound: `blocktown/mix.py`. Same steps as above with `toon/episodes/wave_back.json`, `$PY toon/blocktown/mix.py $W/out`, and `--show blocktown/show` on every `render.cjs` call.
