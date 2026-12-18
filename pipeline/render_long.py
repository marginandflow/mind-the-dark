"""Mind The Dark long-form (16:9) renderer.
Usage: python render_long.py specs/long/<id>.json [presenter_dir]
Spec: {id, title_card, voice?, speed?, bg?, sections[{sentences[], images[{path, pan}], presenter?}]}
Image paths starting with "ai_" resolve to assets/<id>/<name>.jpg.
Step 1 (no presenter_dir): writes voice.wav, sections.json (presenter time spans) and video_only.mp4.
Step 2 (with presenter_dir holding pres_<k>.mp4 per presenter section): overlays the talking presenter and mixes audio.
"""
import json, sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import render as R

R.W, R.H = W, H = 1920, 1080
FPS = 24

def resolve(vid, p):
    return f"{R.ROOT}/assets/{vid}/{p}.jpg" if p.startswith("ai_") else f"{R.ROOT}/{p}"

def subs_overlay(t, ev, font, title, title_font, y):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if title and t < 4.5:
        a = 1.0 if t < 4.0 else (4.5 - t) / 0.5
        tl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(tl)
        top = R.draw_text_block(td, title, title_font, W / 2, 110, (245, 242, 238, 255), stroke=6, maxw=1600)
        td.rectangle([W / 2 - 90, top - 30, W / 2 + 90, top - 20], fill=R.RED + (255,))
        if a < 1: tl.putalpha(tl.getchannel("A").point(lambda v: int(v * a)))
        lay = Image.alpha_composite(lay, tl); d = ImageDraw.Draw(lay)
    for a, b, ws in ev:
        if a <= t < b:
            items = [(x[2].strip(" ,;:"), x[0] <= t) for x in ws]
            sp = d.textlength(" ", font=font); wd = [d.textlength(w, font=font) for w, _ in items]
            x = W / 2 - (sum(wd) + sp * (len(items) - 1)) / 2
            act = max([i for i, (_, on) in enumerate(items) if on] or [0])
            for i, ((w, _), ww) in enumerate(zip(items, wd)):
                d.text((x, y), w, font=font, fill=R.HIGHLIGHT if i == act else (255, 255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
                x += ww + sp
            break
    return lay

def step1(spec, out):
    vid = spec["id"]; secs = spec["sections"]
    sentences = [s for sec in secs for s in sec["sentences"]]
    words, dur = R.tts(sentences, spec.get("voice", "am_michael"), spec.get("speed", 1.0), f"{out}/voice.wav", spec.get("say"))
    # section start = first word of its first sentence
    starts, wi = [], 0
    for sec in secs:
        starts.append(words[wi][0] - 0.2 if wi else 0.0)
        wi += sum(len(s.split()) for s in sec["sentences"])
    ends = starts[1:] + [dur]
    pres = [(k, starts[k], ends[k]) for k, sec in enumerate(secs) if sec.get("presenter")]
    json.dump({"dur": dur, "presenter": pres}, open(f"{out}/sections.json", "w"))
    bg = spec.get("bg", "ai_pass")
    # timeline of (t0, t1, image, pan, blurred)
    tl = []
    for k, sec in enumerate(secs):
        ims = sec["images"] or [{"path": bg, "pan": "in", "blur": True}]
        seg = (ends[k] - starts[k]) / len(ims)
        for j, im in enumerate(ims):
            tl.append((starts[k] + j * seg, starts[k] + (j + 1) * seg, im["path"], im.get("pan", "in"), im.get("blur", False)))
    cache = {}
    def get(p, blur):
        if (p, blur) not in cache:
            a = R.prep_image(resolve(vid, p), "in", enhance=False)[0]
            if blur: a = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(18))) * 0.55
            cache[(p, blur)] = a.astype(np.uint8)
        return cache[(p, blur)]
    ev = R.subtitle_events(words, max_words=7, max_chars=42)
    font = ImageFont.truetype(R.FONT_SUB, 54); tfont = ImageFont.truetype(R.FONT_HOOK, 76)
    vig = R.vignette(); rng = np.random.default_rng(3)
    grains = [np.repeat(np.repeat(rng.normal(0, 4, (H // 2, W // 2, 1)).astype(np.float32), 2, 0), 2, 1) for _ in range(6)]
    in_pres = lambda t: any(a <= t < b for _, a, b in pres)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", f"{out}/video_only.mp4"], stdin=subprocess.PIPE)
    xf = 0.6
    for fi in range(int(math.ceil(dur * FPS))):
        t = fi / FPS
        k = next(i for i, s in enumerate(tl) if t < s[1] or i == len(tl) - 1)
        t0, t1, p, pan, bl = tl[k]
        fr = R.frame_from(get(p, bl), None, min(1, (t - t0) / (t1 - t0 + xf)), pan)
        if k + 1 < len(tl) and t > t1 - xf:
            n = tl[k + 1]; a = (t - (t1 - xf)) / xf
            fr = fr * (1 - a) + R.frame_from(get(n[2], n[4]), None, 0.0, n[3]) * a
        if t < 0.4: fr *= t / 0.4
        fr = np.clip(fr * vig + grains[fi % 6], 0, 255)
        base = Image.fromarray(fr.astype(np.uint8)).convert("RGBA")
        base = Image.alpha_composite(base, subs_overlay(t, ev, font, spec.get("title_card"), tfont, H - 110))
        ff.stdin.write(base.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    cuts = [s[1] for s in tl[:-1]]
    json.dump({"dur": dur, "presenter": pres, "cuts": cuts}, open(f"{out}/sections.json", "w"))
    print(f"step1 {vid}: {dur:.1f}s, presenter sections {pres}")

def step2(spec, out, pdir):
    vid = spec["id"]; meta = json.load(open(f"{out}/sections.json")); dur = meta["dur"]
    R.ambient(dur, f"{out}/amb.wav"); R.sfx(dur, f"{out}/fx.wav")
    ins = ["-i", f"{out}/video_only.mp4", "-i", f"{out}/voice.wav", "-i", f"{out}/amb.wav", "-i", f"{out}/fx.wav"]
    fc, last = [], "0:v"
    S = 760  # presenter size, centered above the subtitles
    for i, (k, a, b) in enumerate(meta["presenter"]):
        ins += ["-i", f"{pdir}/pres_{k}.mp4"]; n = 4 + i
        fc.append(f"[{n}:v]scale={S}:{S},format=yuva420p,fade=t=in:st=0:d=0.4:alpha=1,setpts=PTS-STARTPTS+{a:.3f}/TB[p{i}]")
        fc.append(f"[{last}][p{i}]overlay=x=(W-w)/2:y=40:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[o{i}]"); last = f"o{i}"
    # maxrate keeps ~5 min under 100 MB: Windsor upload and GitHub both cap files at 100 MB
    fc.append("[1]highpass=f=70,acompressor=threshold=-18dB:ratio=3[v];[v][2][3]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]" if last != "0:v" else "0:v", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", "2400k", "-bufsize", "4800k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", f"{out}/{vid}.mp4"], check=True)
    print(f"done {vid}: {dur:.1f}s -> {out}/{vid}.mp4")

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); out = f"{R.ROOT}/videos/{spec['id']}"; os.makedirs(out, exist_ok=True)
    step2(spec, out, sys.argv[2]) if len(sys.argv) > 2 else step1(spec, out)
