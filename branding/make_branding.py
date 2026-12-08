"""Generates Mind The Dark avatar (800x800) and banner (2560x1440)."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

OUT = "/home/user/mind-the-dark/branding"
BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
RED = (200, 24, 32)

def radial_bg(w, h, center, inner, outer, radius):
    img = Image.new("RGB", (w, h), outer)
    px = img.load()
    cx, cy = center
    for y in range(h):
        for x in range(w):
            d = min(1.0, math.hypot(x - cx, y - cy) / radius)
            t = d ** 1.4
            px[x, y] = tuple(int(inner[i] * (1 - t) + outer[i] * t) for i in range(3))
    return img

def grain(img, amount=10, seed=1):
    random.seed(seed)
    n = Image.effect_noise(img.size, 40).convert("RGB")
    return Image.blend(img, ImageChops.add(img, n, 2.0, -64), amount / 100)

def keyhole(size, color):
    """Keyhole silhouette on transparent layer."""
    lay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r = size * 0.20
    cx, cy = size / 2, size * 0.40
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    d.polygon([(cx - r * 0.45, cy + r * 0.5), (cx + r * 0.45, cy + r * 0.5),
               (cx + r * 0.85, size * 0.80), (cx - r * 0.85, size * 0.80)], fill=color)
    return lay

def glow(layer, radius, strength=2):
    g = layer.filter(ImageFilter.GaussianBlur(radius))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    for _ in range(strength):
        out = Image.alpha_composite(out, g)
    return out

# ---------- Avatar ----------
S = 800
av = radial_bg(S, S, (S // 2, S // 2), (34, 6, 10), (4, 4, 6), S * 0.62).convert("RGBA")
kh = keyhole(S, RED + (255,))
av = Image.alpha_composite(av, glow(kh, 38, 3))
av = Image.alpha_composite(av, kh)
# dark core inside keyhole: looks like light leaking through
inner = keyhole(S, (0, 0, 0, 0))
core = Image.new("RGBA", (S, S), (0, 0, 0, 0))
cd = ImageDraw.Draw(core)
r = S * 0.20 * 0.55
cx, cy = S / 2, S * 0.40
cd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(8, 6, 8, 255))
cd.polygon([(cx - r * 0.42, cy + r * 0.5), (cx + r * 0.42, cy + r * 0.5),
            (cx + r * 0.78, S * 0.74), (cx - r * 0.78, S * 0.74)], fill=(8, 6, 8, 255))
av = Image.alpha_composite(av, core)
av = grain(av.convert("RGB"), 6)
av.save(f"{OUT}/avatar_800.png")

# ---------- Banner ----------
W, H = 2560, 1440
bn = radial_bg(W // 4, H // 4, (W // 8, H // 8), (40, 8, 12), (3, 3, 5), W * 0.16)
bn = bn.resize((W, H), Image.BICUBIC).convert("RGBA")
# fog bands
fog = Image.new("RGBA", (W, H), (0, 0, 0, 0))
fd = ImageDraw.Draw(fog)
random.seed(7)
for _ in range(60):
    x = random.randint(-300, W); y = random.randint(int(H * 0.55), H)
    w = random.randint(300, 900); h = random.randint(40, 120)
    fd.ellipse([x, y, x + w, y + h], fill=(120, 120, 130, 10))
bn = Image.alpha_composite(bn, fog.filter(ImageFilter.GaussianBlur(40)))
d = ImageDraw.Draw(bn)
# Safe area (all devices): 1546 x 423 centered
title = "MIND THE DARK"
f = ImageFont.truetype(XB, 150)
tw = d.textlength(title, font=f, )
# letter spacing
spacing = 18
total = sum(d.textlength(c, font=f) for c in title) + spacing * (len(title) - 1)
x = (W - total) / 2; y = H / 2 - 125
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(txt)
for c in title:
    col = RED + (255,) if title.index(c) >= 0 and False else (236, 232, 228, 255)
    td.text((x, y), c, font=f, fill=col); x += td.textlength(c, font=f) + spacing
# red underline accent
lw = 220
td.rectangle([(W - lw) / 2, H / 2 + 50, (W + lw) / 2, H / 2 + 58], fill=RED + (255,))
bn = Image.alpha_composite(bn, glow(txt, 18, 1))
bn = Image.alpha_composite(bn, txt)
d = ImageDraw.Draw(bn)
tag = "Real facts. Darker than fiction."
f2 = ImageFont.truetype(MED, 54)
d.text(((W - d.textlength(tag, font=f2)) / 2, H / 2 + 84), tag, font=f2, fill=(170, 166, 166))
bn = grain(bn.convert("RGB"), 5)
bn.save(f"{OUT}/banner_2560x1440.png")
print("ok")
