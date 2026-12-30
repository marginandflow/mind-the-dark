"""Eerie synthesised music box + sound effects + voice for "wave_back". Usage: $PY toon/blocktown/mix.py <outdir>"""
import json, sys
import numpy as np, soundfile as sf
out = sys.argv[1]; SR = 44100; rng = np.random.default_rng(7)
tl = json.load(open(f"{out}/timeline.json")); v, vsr = sf.read(f"{out}/voice.wav"); N = int(tl["dur"] * SR)
voice = np.interp(np.arange(N) / SR, np.arange(len(v)) / vsr, v)
T = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
lp = lambda x, a: np.convolve(x, np.ones(a) / a, "same")
nz = lambda x, p: x / max(1e-9, np.abs(x).max()) * p
S = {s["name"]: s for s in tl["shots"]}

def add(buf, x, t, g=1.0):
    i = max(0, int(t * SR))
    if i < len(buf): x = x[:len(buf) - i]; buf[i:i + len(x)] += g * x
def chime(m): t = T(1.8); return sum(a * np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 2.6), (3.01, .3, 5), (5.4, .12, 9))) * np.minimum(1, t * 500)
def whoosh(d=.22): t = T(d); return lp(rng.normal(size=len(t)), 14) * np.sin(np.pi * t / d) ** 2
def boom(d=1.2): t = T(d); return np.sin(2 * np.pi * (58 * t - 11 * t * t)) * np.exp(-t * 3.2) + lp(rng.normal(size=len(t)), 70) * np.exp(-t * 6)
def sting(d=1.6): t = T(d); return sum(np.sin(2 * np.pi * hz(m) * t + 3 * np.sin(2 * np.pi * 6 * t)) for m in (62, 63, 68, 69, 75)) / 5 * np.exp(-t * 2.2) * np.minimum(1, t * 90)
def creak(d=.8): t = T(d); return np.sign(np.sin(2 * np.pi * np.cumsum(60 + 45 * np.sin(2 * np.pi * 1.1 * t)) / SR)) * np.exp(-((t - d / 2) / .25) ** 2) * .3
def pop(f=420): t = T(.09); return np.sin(2 * np.pi * (f * t + 2600 * t * t)) * np.exp(-t * 38)
def ding(): t = T(1.3); return sum(np.sin(2 * np.pi * hz(93) * k * t) * np.exp(-t * (3 + 2.5 * k)) for k in (1, 2.76, 5.4)) * .6
def click(): t = T(.05); return rng.normal(size=len(t)) * np.exp(-t * 160)
def beat(): t = T(.5); f = lambda q: np.sin(2 * np.pi * 52 * q) * np.exp(-np.maximum(q, 0) * 16) * (q >= 0); return f(t) + .7 * f(t - .2)

# music box in A minor over a low drone; drops out when Dad is in the doorway, returns with the photo
music, gap = np.zeros(N), (S["turn"]["t"], S["photo"]["t"])
tune = [69, 76, 72, 71, 69, 76, 77, 76, 69, 74, 72, 68, 69, 71, 72, 64]
for i in range(int(tl["dur"] / .42)):
    if not gap[0] < i * .42 < gap[1]: add(music, chime(tune[i % 16] + (12 if i // 16 % 2 else 0)), i * .42, .5)
t = np.arange(N) / SR
drone = sum(np.sin(2 * np.pi * hz(m) * t + np.sin(2 * np.pi * r * t)) for m, r in ((33, .13), (45, .11), (52, .17))) / 3
dark = np.interp(t, [gap[0] - .5, gap[0] + .4, gap[1] - .3, gap[1] + .5], [.35, 1, 1, .35])
fx = np.zeros(N); hum = np.sign(np.sin(2 * np.pi * 100 * t)); hum = lp(hum, 90)
E = dict(hook=[(0, boom(), .9)], sign=[(.05, pop(300), .5)], gary=[(.1, pop(420), .4)], gone=[(0, creak(), .8)], car=[(.05, pop(260), .5)], toaster=[(.05, pop(340), .5), (.6, ding(), .18)],
         bed=[(.75, sting(.9), .35)], crying=[(0, boom(), .6)], getout=[(0, sting(.8), .6), (0, boom(), .7)], door=[(0, boom(), 1.3), (0, sting(), 1.0)],
         ask=[(k * .75, beat(), 1.4) for k in range(3)], no=[(k * .55, beat(), 1.4) for k in range(3)], good=[(0, creak(.9), .5), (0, boom(), .8)],
         real=[(0, boom(), .6)], plan=[(k * .5, click(), .12) for k in range(4)], end=[(.95, click(), .4), (.95, ding(), .9)])
assert not set(E) - set(S), set(E) - set(S)
for s in tl["shots"][1:]: add(fx, whoosh(), s["t"] - .08, .5)
for n, L in E.items():
    for dt, x, g in L: add(fx, x, S[n]["t"] + dt, g)
env = lp(np.abs(voice), 4000); duck = 1 - .35 * np.clip(env / (env.max() * .35), 0, 1)
m = nz(voice, .85) + (nz(music, .17) + nz(drone * dark, .13) + .006 * hum) * duck + np.tanh(fx) * .24
f = int(.3 * SR); m[-f:] *= np.linspace(1, 0, f)
sf.write(f"{out}/mix.wav", nz(np.tanh(m * 1.15), .95), SR); print("mix ok", round(N / SR, 2))
