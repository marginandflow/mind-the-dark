"""Mind The Dark short renderer.
Usage: python render.py spec.json
Spec: {id, hook, sentences[], images[{path, pan}], voice?, speed?}
Produces videos/<id>/<id>.mp4 (1080x1920, 30fps) + subtitles.srt
"""
import json, sys, os, re, math, random, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.environ.get("KOKORO_DIR", "/tmp/claude-0/s/687236916520/scratchpad/models11")
FONT_SUB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FONT_HOOK = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
RED = (210, 28, 36)
HIGHLIGHT = (255, 214, 64, 255)  # warm yellow for the word being spoken
GAP = 0.22  # seconds of silence between sentences

PUNCT = ".,!?;:…\"'()"

def year_words(tok):
    """1959 -> nineteen fifty-nine (so years are read naturally)."""
    import re as _re
    m = _re.fullmatch(r"(1[0-9]|20)([0-9]{2})", tok)
    if not m: return None
    ones = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    tens = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
    def two(n):
        if n < 20: return ones[n]
        return tens[n // 10] + ("-" + ones[n % 10] if n % 10 else "")
    a, b = int(m.group(1)), int(m.group(2))
    if a == 20: return "twenty " + (two(b) if b >= 10 else "oh " + ones[b]) if b else "two thousand"
    return two(a) + " " + ("hundred" if b == 0 else (two(b) if b >= 10 else "oh " + ones[b]))

def spoken_form(word, say):
    core = word.strip(PUNCT); pre = word[:len(word) - len(word.lstrip(PUNCT))]; post = word[len(word.rstrip(PUNCT)):]
    rep = say.get(core) or year_words(core)
    return pre + rep + post if rep else word

def align_words(disp, per_word, stream, dur):
    """Map each word to the time span of its phonemes via sequence alignment."""
    import difflib
    ref = "".join(per_word); owner = [i for i, p in enumerate(per_word) for _ in p]
    hyp = "".join(x.phoneme for x in stream)
    spans = [[None, None] for _ in disp]
    for blk in difflib.SequenceMatcher(None, ref, hyp, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            wi = owner[blk.a + k]; tm = stream[blk.b + k]
            if spans[wi][0] is None: spans[wi][0] = tm.start
            spans[wi][1] = tm.end
    # fill words with no matched phonemes by interpolating between neighbours
    a0 = stream[0].start if stream else 0.0; a1 = stream[-1].end if stream else dur
    out = []
    for i, w in enumerate(disp):
        st, en = spans[i]
        if st is None:
            prev = next((spans[j][1] for j in range(i - 1, -1, -1) if spans[j][1] is not None), a0)
            nxt = next((spans[j][0] for j in range(i + 1, len(disp)) if spans[j][0] is not None), a1)
            st, en = prev, max(prev, nxt)
        out.append((st, en, w))
    # keep monotonic
    for i in range(1, len(out)):
        if out[i][0] < out[i - 1][1]:
            out[i] = (out[i - 1][1], max(out[i][1], out[i - 1][1]), out[i][2])
    return out

def tts(sentences, voice, speed, out_wav, say=None):
    """Synthesize sentence by sentence; return per-word timings (start, end, display_word)."""
    from kokoro_onnx import Kokoro
    say = say or {}
    k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin")
    sr = 24000; lead = 0.35
    parts = [np.zeros(int(lead * sr), dtype=np.float32)]; t = lead; words_out = []
    for s in sentences:
        disp = s.split(); spoken = [spoken_form(w, say) for w in disp]
        audio, sr, tim = k.create_timed(" ".join(spoken), voice=voice, speed=speed, lang="en-us")
        # align per-word phonemes to the timed phoneme stream (spaces ignored:
        # the sentence phonemizer merges short words like "was the")
        stream = [x for x in tim if x.phoneme.strip()]
        per_word = [k.tokenizer.phonemize(w, "en-us").replace(" ", "") for w in spoken]
        dur = len(audio) / sr
        words_out += [(t + x0, t + x1, w) for x0, x1, w in align_words(disp, per_word, stream, dur)]
        parts += [audio.astype(np.float32), np.zeros(int(GAP * sr), dtype=np.float32)]
        t += dur + GAP
    parts.append(np.zeros(int(0.6 * sr), dtype=np.float32))
    full = np.concatenate(parts); sf.write(out_wav, full, sr)
    return words_out, len(full) / sr

def chunk_words(sentence, max_words=3, max_chars=18):
    words = sentence.split(); chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or len(" ".join(cur + [w])) > max_chars):
            chunks.append(" ".join(cur)); cur = []
        cur.append(w)
        if re.search(r"[.,!?;:…]$", w) and len(cur) >= 2:
            chunks.append(" ".join(cur)); cur = []
    if cur: chunks.append(" ".join(cur))
    return chunks

def subtitle_events(words, max_words=3, max_chars=18):
    """Group timed words into on-screen chunks: (start, end, [(w0,w1,word),...])."""
    chunks, cur = [], []
    for w in words:
        txt = " ".join(x[2] for x in cur + [w])
        if cur and (len(cur) >= max_words or len(txt) > max_chars):
            chunks.append(cur); cur = []
        cur.append(w)
        if re.search(r"[.,!?;:…]$", w[2]) and len(cur) >= 1 and (len(cur) >= 2 or w[2].endswith((".", "?", "!"))):
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    ev = []
    for i, c in enumerate(chunks):
        a = c[0][0]
        nxt = chunks[i + 1][0][0] if i + 1 < len(chunks) else c[-1][1] + 0.3
        b = min(nxt, c[-1][1] + 0.45)
        ev.append((a, b, c))
    return ev

def srt(ev, path):
    f = lambda x: f"{int(x//3600):02}:{int(x%3600//60):02}:{int(x%60):02},{int(x*1000%1000):03}"
    with open(path, "w") as o:
        for i, (a, b, ws) in enumerate(ev, 1):
            o.write(f"{i}\n{f(a)} --> {f(b)}\n{' '.join(x[2] for x in ws).strip(' ,')}\n\n")

def grade(img):
    img = img.convert("RGB")
    img = ImageEnhance.Color(img).enhance(0.6)
    img = ImageEnhance.Contrast(img).enhance(1.18)
    img = ImageEnhance.Brightness(img).enhance(0.9)
    a = np.asarray(img).astype(np.float32)
    lum = a.mean(axis=2, keepdims=True) / 255
    tint = np.array([1.06, 0.94, 0.94])  # cold-red cast
    a = a * (tint * (1 - lum) + 1.0 * lum)
    return np.clip(a, 0, 255).astype(np.uint8)

def prep_image(path, pan):
    """Returns graded np array sized so 9:16 window can pan across it."""
    im = Image.open(path).convert("RGB")
    if im.height < H:  # upscale small sources once, with good filter
        sc = H / im.height; im = im.resize((int(im.width * sc), H), Image.LANCZOS)
    return grade(im)

def frame_from(src, t01, pan):
    """Crop a moving 9:16 window inside the image; pan: in,out,left,right,up,down."""
    sh, sw = src.shape[:2]
    e = 0.5 - 0.5 * math.cos(math.pi * t01)
    z0, z1 = (1.12, 1.0) if pan == "out" else (1.0, 1.12)
    z = z0 + (z1 - z0) * e
    bw = min(sw, sh * W / H); bh = bw * H / W
    cw, ch = bw / z, bh / z
    mx, my = (sw - cw) / 2, (sh - ch) / 2
    cx, cy = sw / 2, sh / 2
    if pan == "left": cx = sw / 2 + mx * (0.85 - 1.7 * e)
    if pan == "right": cx = sw / 2 - mx * (0.85 - 1.7 * e)
    if pan == "up": cy = sh / 2 + my * (0.85 - 1.7 * e)
    if pan == "down": cy = sh / 2 - my * (0.85 - 1.7 * e)
    x0 = min(max(0, cx - cw / 2), sw - cw); y0 = min(max(0, cy - ch / 2), sh - ch)
    im = Image.fromarray(src).transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)
    return np.asarray(im).astype(np.float32)

def vignette():
    y, x = np.ogrid[:H, :W]
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return np.clip(1.12 - 0.42 * d ** 2, 0.35, 1.0)[..., None].astype(np.float32)

def draw_text_block(draw, text, font, cx, cy, fill, stroke=6, maxw=900, line_gap=10):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=font) > maxw and cur: lines.append(cur); cur = w
        else: cur = test
    lines.append(cur)
    lh = font.size + line_gap; y = cy - lh * len(lines) / 2; top = y
    for ln in lines:
        x = cx - draw.textlength(ln, font=font) / 2
        draw.text((x, y), ln, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
        y += lh
    return top

def overlay(t, hook, hook_end, ev, fonts):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if t < hook_end:
        a = 1.0 if t < hook_end - 0.3 else (hook_end - t) / 0.3
        # red label bar + hook text, upper third
        hb = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(hb)
        top = draw_text_block(hd, hook.upper(), fonts["hook"], W / 2, 470, (245, 242, 238, 255), stroke=7, maxw=920)
        hd.rectangle([W / 2 - 80, top - 34, W / 2 + 80, top - 22], fill=RED + (255,))
        if a < 1: hb.putalpha(hb.getchannel("A").point(lambda v: int(v * a)))
        lay = Image.alpha_composite(lay, hb); d = ImageDraw.Draw(lay)
    for a, b, ws in ev:
        if a <= t < b:
            f = fonts["sub"] if t - a >= 0.07 else fonts["sub_small"]
            items = [(x[2].strip(" ,;:"), x[0] <= t) for x in ws]
            space = d.textlength(" ", font=f)
            widths = [d.textlength(w, font=f) for w, _ in items]
            x = W / 2 - (sum(widths) + space * (len(items) - 1)) / 2; y = 1300 - f.size / 2
            active = max([i for i, (_, on) in enumerate(items) if on] or [0])
            for i, ((w, _), wd) in enumerate(zip(items, widths)):
                col = HIGHLIGHT if i == active else (255, 255, 255, 255)
                d.text((x, y), w, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
                x += wd + space
            break
    return lay

def ambient(duration, out):
    # dark drone: two detuned low sines + filtered noise; fades in/out
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
        "-f", "lavfi", "-i", f"sine=frequency=55:duration={duration}",
        "-f", "lavfi", "-i", f"sine=frequency=82.4:duration={duration}",
        "-f", "lavfi", "-i", f"anoisesrc=color=brown:duration={duration}:amplitude=0.6",
        "-filter_complex",
        f"[0]volume=0.35[a];[1]volume=0.18,tremolo=f=0.15:d=0.6[b];[2]lowpass=f=300,volume=0.25[c];"
        f"[a][b][c]amix=inputs=3:normalize=0,afade=t=in:d=1.5,afade=t=out:st={duration-1.5}:d=1.5,volume=0.22",
        "-ar", "24000", "-ac", "1", out], check=True)

def sfx(dur, cuts, out_wav, sr=48000):
    """Low boom on the hook + soft whoosh on every image cut (keeps attention, stays under the voice)."""
    import soundfile as sf
    rng = np.random.default_rng(5); a = np.zeros(int(dur * sr) + sr, np.float32)
    t = np.arange(int(1.4 * sr)) / sr  # boom
    a[:len(t)] += 0.5 * np.sin(2 * np.pi * (55 - 20 * t) * t) * np.exp(-3.2 * t)
    n = int(0.7 * sr); env = np.sin(np.linspace(0, np.pi, n)) ** 2
    for c in cuts:  # whoosh: noise smoothed with a moving average whose width sweeps
        x = rng.normal(0, 1, n); k = 24
        w = np.convolve(x, np.ones(k) / k, "same") * env * 0.22
        i = max(0, int((c - 0.35) * sr)); a[i:i + n] += w[:len(a) - i]
    sf.write(out_wav, a[:int(dur * sr)], sr)

def main(spec_path):
    spec = json.load(open(spec_path))
    vid = spec["id"]; out_dir = f"{ROOT}/videos/{vid}"; os.makedirs(out_dir, exist_ok=True)
    voice_wav = f"{out_dir}/voice.wav"
    words, dur = tts(spec["sentences"], spec.get("voice", "am_michael"), spec.get("speed", 1.0), voice_wav, spec.get("say"))
    ev = subtitle_events(words); srt(ev, f"{out_dir}/{vid}.srt")
    fonts = {"sub": ImageFont.truetype(FONT_SUB, 78), "sub_small": ImageFont.truetype(FONT_SUB, 70),
             "hook": ImageFont.truetype(FONT_HOOK, 84)}
    imgs = [(prep_image(i["path"], i.get("pan", "in")), i.get("pan", "in")) for i in spec["images"]]
    n = len(imgs); seg = dur / n; xf = 0.45
    vig = vignette(); rng = np.random.default_rng(3)
    grains = [rng.normal(0, 5, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]
    hook_end = spec.get("hook_seconds", 3.2)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", "8M", "-bufsize", "16M",
        "-pix_fmt", "yuv420p", f"{out_dir}/video_only.mp4"], stdin=subprocess.PIPE)
    total = int(math.ceil(dur * FPS))
    for fi in range(total):
        t = fi / FPS; k = min(n - 1, int(t / seg))
        local = (t - k * seg) / (seg + xf)
        fr = frame_from(imgs[k][0], min(1, local), imgs[k][1])
        if k + 1 < n and t > (k + 1) * seg - xf:
            a = (t - ((k + 1) * seg - xf)) / xf
            nxt = frame_from(imgs[k + 1][0], 0.0, imgs[k + 1][1])
            fr = fr * (1 - a) + nxt * a
        if t < 0.25: fr *= t / 0.25
        g = grains[fi % 6]
        g = np.repeat(np.repeat(g, 2, 0), 2, 1)
        fr = np.clip(fr * vig + g, 0, 255)
        base = Image.fromarray(fr.astype(np.uint8)).convert("RGBA")
        base = Image.alpha_composite(base, overlay(t, spec["hook"], hook_end, ev, fonts))
        ff.stdin.write(base.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    amb = f"{out_dir}/amb.wav"; ambient(dur, amb)
    fx = f"{out_dir}/fx.wav"; sfx(dur, [(k + 1) * seg - xf / 2 for k in range(n - 1)], fx)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{out_dir}/video_only.mp4", "-i", voice_wav, "-i", amb, "-i", fx,
        "-filter_complex", "[1]highpass=f=70,acompressor=threshold=-18dB:ratio=3[v];[v][2][3]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
        f"{out_dir}/{vid}.mp4"], check=True)
    for f in ("video_only.mp4", "amb.wav", "fx.wav"): os.remove(f"{out_dir}/{f}")
    print(f"done {vid}: {dur:.1f}s -> {out_dir}/{vid}.mp4")

if __name__ == "__main__":
    main(sys.argv[1])
