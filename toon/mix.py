"""Toolkit: synthesised instruments, sound effects and the final mix. Run an episode's own <id>.mix.py <outdir>, which imports this."""
import json, sys
import numpy as np, soundfile as sf
out = sys.argv[1]; SR = 44100; rng = np.random.default_rng(4)
tl = json.load(open(f"{out}/timeline.json")); v, vsr = sf.read(f"{out}/voice.wav"); N = int(tl["dur"] * SR)
voice = np.interp(np.arange(N) / SR, np.arange(len(v)) / vsr, v)
T = lambda d: np.arange(int(d * SR)) / SR
def add(buf, x, t, g=1.0):
    i = int(t * SR)
    if 0 <= i < len(buf): x = x[:len(buf) - i]; buf[i:i + len(x)] += g * x
def lp(x, a):  # moving-average low-pass
    return np.convolve(x, np.ones(a) / a, "same")
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(m, d=.38):
    t = T(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (9 + 5 * k)) / k for k in (1, 2, 3, 4, 5)) * np.minimum(1, t * 400)
def bass(m, d=.3):
    t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 7) * np.minimum(1, t * 200)
def bell():
    t = T(.09); return np.diff(rng.normal(size=len(t) + 1)) * np.exp(-t * 55)
def whoosh(d=.28): t = T(d); n = rng.normal(size=len(t)); return (n - lp(n, 24)) * 0 + lp(n, 14) * np.sin(np.pi * t / d) ** 2 * 1.6
def pop(f=420): t = T(.09); return np.sin(2 * np.pi * (f * t + 2600 * t * t)) * np.exp(-t * 38)
def thud(): t = T(.45); return np.sin(2 * np.pi * (95 * t - 55 * t * t)) * np.exp(-t * 9) * 1.3 + lp(rng.normal(size=len(t)), 40) * np.exp(-t * 22) * 2.2
def boom(): t = T(.9); return np.sin(2 * np.pi * (62 * t - 14 * t * t)) * np.exp(-t * 4) * 1.4 + lp(rng.normal(size=len(t)), 70) * np.exp(-t * 6) * 2.5
def slide(a, b, d): t = T(d); f = a * (b / a) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.minimum(1, t / d)) ** .4 * .5
def boing(): t = T(.5); return np.sin(2 * np.pi * np.cumsum(190 + 90 * np.sin(2 * np.pi * 11 * t) * np.exp(-t * 4)) / SR) * np.exp(-t * 6) * .8
def ding(m=88): t = T(1.1); return sum(np.sin(2 * np.pi * hz(m) * k * t) * np.exp(-t * (3 + 2.5 * k)) for k in (1, 2.76, 5.4)) * .4
def chomp(): t = T(.07); return lp(rng.normal(size=len(t)), 5) * np.exp(-t * 45) * 1.4
def siren(d): t = T(d); return np.sign(np.sin(2 * np.pi * np.cumsum(np.where((t * 3.2) % 1 < .5, 760, 570)) / SR)) * .16 * np.minimum(1, (d - t) * 8)
def buzz(d=.5): t = T(d); return np.sign(np.sin(2 * np.pi * 98 * t)) * .22 * np.minimum(1, (d - t) * 20)
def scratch(): t = T(.3); return lp(rng.normal(size=len(t)), 6) * np.sin(2 * np.pi * (18 * t - 20 * t * t)) * np.exp(-t * 5) * 1.6
def kaching(): return np.concatenate([chomp(), np.zeros(1500), ding(93)])
def finish(music, E):  # E: shot name -> [(seconds into the shot, sound, gain)]
    fx = np.zeros(N); S = {s["name"]: s for s in tl["shots"]}
    assert not set(E) - set(S), set(E) - set(S)
    for s in tl["shots"][1:]: add(fx, whoosh(.2), max(0, s["t"] - .08), .55)
    for n, L in E.items():
        for dt, x, g in L: add(fx, x, S[n]["t"] + dt, g)
    env = lp(np.abs(voice), 4000); duck = 1 - .35 * np.clip(env / (env.max() * .35), 0, 1)
    nz = lambda x, p: x / np.abs(x).max() * p
    m = nz(voice, .85) + nz(music, .22) * duck + np.tanh(nz(fx, 1.0) * 1.2) * .26; m[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))
    m = np.tanh(m * 1.15); sf.write(f"{out}/mix.wav", nz(m, .95), SR); print("mix ok", round(len(m) / SR, 2))
