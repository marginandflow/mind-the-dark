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
MODELS = os.environ.get("KOKORO_DIR", "/tmp/claude-0/s/687236916520/scratchpad/models")
FONT_SUB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FONT_HOOK = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
RED = (210, 28, 36)
GAP = 0.22  # seconds of silence between sentences

def tts(sentences, voice, speed, out_wav):
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin")
    parts, times, t = [], [], 0.35  # small lead-in
    sr = 24000
    parts.append(np.zeros(int(0.35 * sr), dtype=np.float32))
    for s in sentences:
        a, sr = k.create(s, voice=voice, speed=speed, lang="en-us")
        a = trim(a, sr)
        times.append((t, t + len(a) / sr))
        parts += [a, np.zeros(int(GAP * sr), dtype=np.float32)]
        t += len(a) / sr + GAP
    parts.append(np.zeros(int(0.6 * sr), dtype=np.float32))
    audio = np.concatenate(parts)
    sf.write(out_wav, audio, sr)
    return times, len(audio) / sr

def trim(a, sr, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a
    s = max(0, idx[0] - int(0.02 * sr)); e = min(len(a), idx[-1] + int(0.06 * sr))
    return a[s:e]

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

def subtitle_events(sentences, times):
    ev = []
    for s, (a, b) in zip(sentences, times):
        ch = chunk_words(s)
        weights = [len(re.sub(r"[^\w]", "", c)) + 2 + (3 if re.search(r"[.,!?…]$", c) else 0) for c in ch]
        tot = sum(weights); t = a
        for c, w in zip(ch, weights):
            d = (b - a) * w / tot
            ev.append((t, t + d, c)); t += d
    return ev

def srt(ev, path):
    f = lambda x: f"{int(x//3600):02}:{int(x%3600//60):02}:{int(x%60):02},{int(x*1000%1000):03}"
    with open(path, "w") as o:
        for i, (a, b, t) in enumerate(ev, 1):
            o.write(f"{i}\n{f(a)} --> {f(b)}\n{t.strip(' ,')}\n\n")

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
    for a, b, txt in ev:
        if a <= t < b:
            pop = min(1.0, (t - a) / 0.08)
            f = fonts["sub"] if pop >= 1 else fonts["sub_small"]
            draw_text_block(d, txt.strip(" ,"), f, W / 2, 1300, (255, 255, 255, 255), stroke=8)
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

def main(spec_path):
    spec = json.load(open(spec_path))
    vid = spec["id"]; out_dir = f"{ROOT}/videos/{vid}"; os.makedirs(out_dir, exist_ok=True)
    voice_wav = f"{out_dir}/voice.wav"
    times, dur = tts(spec["sentences"], spec.get("voice", "am_michael"), spec.get("speed", 1.0), voice_wav)
    ev = subtitle_events(spec["sentences"], times); srt(ev, f"{out_dir}/{vid}.srt")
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
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{out_dir}/video_only.mp4", "-i", voice_wav, "-i", amb,
        "-filter_complex", "[1]highpass=f=70,acompressor=threshold=-18dB:ratio=3[v];[v][2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
        f"{out_dir}/{vid}.mp4"], check=True)
    for f in ("video_only.mp4", "amb.wav"): os.remove(f"{out_dir}/{f}")
    print(f"done {vid}: {dur:.1f}s -> {out_dir}/{vid}.mp4")

if __name__ == "__main__":
    main(sys.argv[1])
