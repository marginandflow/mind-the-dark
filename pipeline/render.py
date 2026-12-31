"""Mind The Dark short renderer.
Usage: python render.py spec.json
Spec: {id, hook, sentences[], images[{path, pan}], voice?, speed?, look?: "footage", music?: path from the repo root}
Produces videos/<id>/<id>.mp4 (1080x1920, 30fps) + subtitles.srt
"""
import json, sys, os, re, math, random, subprocess, hashlib
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.environ.get("KOKORO_DIR", "/tmp/claude-0/s/687236916520/scratchpad/models11")
FONT_SUB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FONT_HOOK = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
RED = (210, 28, 36)
HIGHLIGHT = (255, 214, 64, 255)  # warm yellow for the word being spoken
GAP = 0.14  # seconds of silence between sentences (tight pacing keeps Shorts retention up)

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
    sr = 24000; lead = 0.08  # voice starts at once: dead air in the first second makes viewers swipe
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

CACHE = os.path.join(os.environ.get("MTD_HOME", os.path.expanduser("~/.mtd")), "cache")

def enhanced(path, crop):
    """Upscale / depth files written by pipeline/enhance.py (same key), or None."""
    h = hashlib.sha1(open(path, "rb").read()); h.update(json.dumps(crop).encode())
    k = f"{CACHE}/{h.hexdigest()[:16]}"
    return [f if os.path.exists(f) else None for f in (k + "_up.png", k + "_depth.png")]

def prep_image(path, pan, crop=None, enhance=True):
    """Returns (graded np array sized so 9:16 window can pan across it, depth map 0..1 (1 = near) or None).
    crop: optional [left, top, right, bottom] fractions, for a tight second shot from a large photo."""
    up, dp = enhanced(path, crop) if enhance else (None, None)
    im = Image.open(up or path).convert("RGB")
    if crop and not up: im = im.crop(tuple(int(f * d) for f, d in zip(crop, (im.width, im.height, im.width, im.height))))
    depth = None
    if dp:  # blurred, so depth edges bend the picture instead of tearing it
        d = Image.fromarray((np.asarray(Image.open(dp), np.float32) / 257).astype(np.uint8)).resize(im.size, Image.BILINEAR)
        depth = np.asarray(d.filter(ImageFilter.GaussianBlur(im.width / 150)), np.float32) / 255
    if im.height < H:  # upscale small sources once, with good filter
        sc = H / im.height; im = im.resize((int(im.width * sc), H), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=45, threshold=3))
        if depth is not None: depth = np.asarray(Image.fromarray(depth).resize(im.size, Image.BILINEAR))
    return grade(im), depth

def load_clip(path, natural=False):
    """Decode a short .mp4 to 1080x1920 uint8 frames (cover-crop), graded unless natural, for a moving shot."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf",
        f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return list(frames) if natural else [grade(Image.fromarray(f)) for f in frames]

def shot(img, local_t, t01):
    """Frame of one shot: a clip plays from its start (holding its last frame); a still gets Ken Burns."""
    src, pan = img
    if isinstance(src, list): return src[min(len(src) - 1, int(local_t * FPS))].astype(np.float32)
    return frame_from(*src, t01, pan)

def frame_from(src, depth, t01, pan):
    """Crop a moving 9:16 window inside the image; pan: in,out,left,right,up,down.
    With a depth map the move is 2.5D: near things shift and grow more than far ones."""
    sh, sw = src.shape[:2]
    e = 0.5 - 0.5 * math.cos(math.pi * t01)
    z0, z1 = (1.12, 1.0) if pan == "out" else (1.0, 1.12)
    if depth is not None: z0, z1 = z0 + 0.05, z1 + 0.05  # margin so parallax never samples past the edge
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
    if depth is not None: return parallax(src, depth, x0, y0, cw, ch, e, pan)
    im = Image.fromarray(src).transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)
    return np.asarray(im).astype(np.float32)

_GRID = {}
def parallax(src, depth, x0, y0, cw, ch, e, pan):
    """Backward warp of the window: per-pixel zoom and shift scaled by depth (bilinear sampling)."""
    if "g" not in _GRID: _GRID["g"] = np.mgrid[0:H, 0:W].astype(np.float32)
    gy, gx = _GRID["g"]
    sh, sw = src.shape[:2]
    x = x0 + (gx + 0.5) * (cw / W); y = y0 + (gy + 0.5) * (ch / H)
    dn = depth[np.clip(y.astype(np.int32), 0, sh - 1), np.clip(x.astype(np.int32), 0, sw - 1)] - 0.5
    zp = 0.07 * ((1 - e) if pan == "out" else e)          # depth-dependent zoom (dolly feel)
    mx, my = x0 + cw / 2, y0 + ch / 2
    s = 1 + zp * dn
    x = mx + (x - mx) / s; y = my + (y - my) / s
    sx = {"left": 1, "right": -1}.get(pan, 0.5); sy = {"up": 1, "down": -1}.get(pan, 0)
    x = x - sx * 0.04 * cw * (2 * e - 1) * dn              # near layers slide past far ones
    y = y - sy * 0.04 * ch * (2 * e - 1) * dn
    x = np.clip(x - 0.5, 0, sw - 1.001); y = np.clip(y - 0.5, 0, sh - 1.001)
    xi = x.astype(np.int32); yi = y.astype(np.int32); fx = (x - xi)[..., None]; fy = (y - yi)[..., None]
    a = src[yi, xi].astype(np.float32); b = src[yi, xi + 1]; c = src[yi + 1, xi]; d = src[yi + 1, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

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

def sfx(dur, out_wav, sr=48000):
    """Low boom on the hook only (owner rejected whoosh sounds on cuts, 2026-12-10)."""
    import soundfile as sf
    a = np.zeros(int(dur * sr) + sr, np.float32)
    t = np.arange(int(1.4 * sr)) / sr
    a[:len(t)] += 0.35 * np.sin(2 * np.pi * (55 - 20 * t) * t) * np.exp(-3.2 * t)
    sf.write(out_wav, a[:int(dur * sr)], sr)

MUSIC_DIR = f"{ROOT}/assets/music"

def music_bed(vid, duration, out, bed=None):
    """Slice of a music bed: the given file, else one from assets/music/*.mp3 picked by video id. False if none."""
    import glob, zlib
    beds = [f"{ROOT}/{bed}"] if bed else sorted(glob.glob(f"{MUSIC_DIR}/*.mp3"))
    if not beds: return False
    h = zlib.crc32(vid.encode()); src = beds[h % len(beds)]
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                                 capture_output=True, text=True, check=True).stdout)
    # shortcut: no looping, so a bed must be longer than the video (beds are ~90 s, Shorts <= 32 s)
    if total < duration + 1: return False
    off = (h >> 8) % max(1, int(total - duration - 1))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(off), "-t", f"{duration:.3f}", "-i", src,
        "-af", f"afade=t=in:d=0.3,afade=t=out:st={max(0.0, duration - 1.2):.3f}:d=1.2", "-ar", "24000", "-ac", "1", out], check=True)
    return True

def image_bounds(images, starts, dur):
    """Edges of each image's segment. Images follow sentences: an image's "s" field names its sentence,
    else images map 1:1 to sentences when the counts match, else they split the video evenly.
    A sentence with several images splits its span evenly; cuts land where a sentence starts."""
    n = len(images)
    if not any("s" in i for i in images) and n != len(starts):
        return [dur * k / n for k in range(n + 1)]
    sid = [i.get("s", k) for k, i in enumerate(images)]
    ends = starts[1:] + [dur]; b = []
    for k, si in enumerate(sid):
        group = [j for j in range(n) if sid[j] == si]
        a0 = 0.0 if si == 0 else starts[si]
        b.append(a0 + (ends[si] - a0) * group.index(k) / len(group))
    b.append(dur)
    assert all(x < y for x, y in zip(b, b[1:])), f"images out of sentence order: {sid}"
    return b

def main(spec_path):
    spec = json.load(open(spec_path))
    vid = spec["id"]; out_dir = f"{ROOT}/videos/{vid}"; os.makedirs(out_dir, exist_ok=True)
    voice_wav = f"{out_dir}/voice.wav"
    words, dur = tts(spec["sentences"], spec.get("voice", "am_michael"), spec.get("speed", 1.0), voice_wav, spec.get("say"))
    # each sentence starts at its first spoken word, so cuts and caption changes land together
    assert len(words) == sum(len(x.split()) for x in spec["sentences"]), "one timing per display word expected"
    firsts = [words[sum(len(x.split()) for x in spec["sentences"][:i])][0] for i in range(len(spec["sentences"]))]
    ev = subtitle_events(words); srt(ev, f"{out_dir}/{vid}.srt")
    fonts = {"sub": ImageFont.truetype(FONT_SUB, 78), "sub_small": ImageFont.truetype(FONT_SUB, 70),
             "hook": ImageFont.truetype(FONT_HOOK, 84)}
    sdpy = os.environ.get("SDPY")
    if sdpy and not spec.get("flat"):  # upscale small stills + depth maps for 2.5D motion (cached); "flat": true = old Ken Burns
        subprocess.run([sdpy, f"{ROOT}/pipeline/enhance.py", spec_path], check=True)
    footage = spec.get("look") == "footage"  # real clips: natural colour, hard cuts, no vignette or grain
    imgs = [(load_clip(i["path"], footage) if i["path"].endswith(".mp4") else prep_image(i["path"], i.get("pan", "in"), i.get("crop"), not spec.get("flat")),
             i.get("pan", "in")) for i in spec["images"]]
    n = len(imgs); b = image_bounds(spec["images"], firsts, dur); xf = 1e-6 if footage else 0.25
    vig = vignette(); rng = np.random.default_rng(3)
    grains = [rng.normal(0, 5, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]
    hook_end = spec.get("hook_seconds", 3.2)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", "8M", "-bufsize", "16M",
        "-pix_fmt", "yuv420p", f"{out_dir}/video_only.mp4"], stdin=subprocess.PIPE)
    total = int(math.ceil(dur * FPS))
    for fi in range(total):
        t = fi / FPS; k = max(j for j in range(n) if b[j] <= t)
        local = (t - b[k]) / (b[k + 1] - b[k] + xf)
        fr = shot(imgs[k], t - b[k], min(1, local))
        if k + 1 < n and t > b[k + 1] - xf:
            a = (t - (b[k + 1] - xf)) / xf
            nxt = shot(imgs[k + 1], 0.0, 0.0)
            fr = fr * (1 - a) + nxt * a
        g = grains[fi % 6]
        g = np.repeat(np.repeat(g, 2, 0), 2, 1)
        if not footage: fr = np.clip(fr * vig + g, 0, 255)
        base = Image.fromarray(fr.astype(np.uint8)).convert("RGBA")
        base = Image.alpha_composite(base, overlay(t, spec["hook"], hook_end, ev, fonts))
        ff.stdin.write(base.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    amb = f"{out_dir}/amb.wav"
    if not music_bed(vid, dur, amb, spec.get("music")): ambient(dur, amb)
    fx = f"{out_dir}/fx.wav"; sfx(dur, fx)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{out_dir}/video_only.mp4", "-i", voice_wav, "-i", amb, "-i", fx,
        "-filter_complex", "[1]highpass=f=70,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16:TP=-2,aresample=48000,asplit=2[v][vs];"
        "[2]loudnorm=I=-26:TP=-8,aresample=48000[m0];[m0][vs]sidechaincompress=threshold=0.1:ratio=2:attack=30:release=400[m];"
        "[v][m][3]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
        f"{out_dir}/{vid}.mp4"], check=True)
    for f in ("video_only.mp4", "amb.wav", "fx.wav"): os.remove(f"{out_dir}/{f}")
    print(f"done {vid}: {dur:.1f}s -> {out_dir}/{vid}.mp4")

if __name__ == "__main__":
    main(sys.argv[1])
