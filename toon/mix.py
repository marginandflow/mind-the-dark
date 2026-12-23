"""Synthesised music (Jingle Bells, public domain) + sound effects + voice. Usage: $PY toon/mix.py <outdir>"""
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
# melody in G as (midi, beats), chord root per bar
A = [(71,1),(71,1),(71,2), (71,1),(71,1),(71,2), (71,1),(74,1),(67,1.5),(69,.5), (71,4), (72,1),(72,1),(72,1.5),(72,.5), (72,1),(71,1),(71,1),(71,.5),(71,.5), (71,1),(69,1),(69,1),(71,1), (69,2),(74,2)]
B = A[:-6] + [(74,1),(74,1),(72,1),(69,1), (67,4)]
VS = [(62,1),(71,1),(69,1),(67,1), (62,3),(62,.5),(62,.5), (62,1),(71,1),(69,1),(67,1), (64,4), (64,1),(72,1),(71,1),(69,1), (66,4), (74,1),(74,1),(72,1),(69,1), (71,4)]
RA, RB, RV = [43,43,43,43,48,43,45,50], [43,43,43,43,48,43,50,43], [43,43,43,48,48,50,50,43]
beat = 60 / 172; music = np.zeros(N); t = 0.0; seq = [(A, RA), (B, RB), (VS, RV)]; i = 0
while t < tl["dur"]:
    notes, roots = seq[i % 3]; u = t
    for m, b in notes: add(music, pluck(m + 12 * (i % 2)), u, .5); u += b * beat
    for k, r0 in enumerate(roots):
        for q in range(4):
            tt = t + (k * 4 + q) * beat
            if q % 2 == 0: add(music, bass(r0 + (7 if q else 0)), tt, .75)
            else:
                for c in (12, 16 if r0 not in (45,) else 15, 19): add(music, pluck(r0 + c, .14), tt, .16)
            add(music, bell(), tt, .10); add(music, bell(), tt + beat / 2, .05)
    t += 32 * beat; i += 1
fx = np.zeros(N)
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
S = {s["name"]: s for s in tl["shots"]}
E = dict(drunk=[(0, boing(), .6)], trash=[(0, pop(300), .8), (.1, thud(), .4)], iamsanta=[(.7, ding(84), .5), (.85, ding(88), .5)], sayno=[(0, buzz(.35), .6)], jump=[(0, slide(300, 1300, .5), .5)], stuck=[(0, boing(), .9), (0, thud(), .6)],
  push=[(.1, slide(300, 1400, .6), .4), (.85, boom(), .9)], genius=[(.1, ding(91), .6)], land=[(.05, thud(), 1), (.2, thud(), .7)], cookies=[(k * .16, chomp(), .9) for k in range(12)], girl=[(.1, ding(86), .35)], giraffewish=[(.1, ding(91), .5)],
  giraffe=[(0, boom(), 1.1)], eattree=[(k * .2, chomp(), 1) for k in range(8)], dad=[(0, boom(), .7)], hug=[(0, scratch(), .9)], cry=[(0, slide(700, 330, .9), .4)], daddrunk=[(0, boing(), .7)], ride=[(k * .17, pop(170), .7) for k in range(8)], drive=[(k * .17, pop(170), .6) for k in range(6)],
  order=[(0, ding(88), .4)], nuggets=[(k * .09, pop(500 + 60 * (k % 4)), .4) for k in range(10)], police=[(0, siren(1.4), 1)], cop1=[(0, siren(.5), .5)], quit=[(.45, slide(900, 250, .5), .4)], floor=[(.38, boom(), 1)], morning=[(k * .52, boom(), .5) for k in range(3)], amazing=[(.1, ding(86), .5), (.7, whoosh(), .8)],
  phone=[(.75, pop(500), .6)], bill=[(.05, kaching(), .9), (.7, boom(), .9)], window=[(.05, slide(260, 700, .4), .5)], congrats=[(0, ding(79), .5), (.1, ding(83), .5), (.2, ding(86), .6), (.32, ding(91), .7)], dadend=[(.7, slide(520, 250, .8), .4)])
assert not set(E) - set(S), set(E) - set(S)
for s in tl["shots"][1:]: add(fx, whoosh(.2), max(0, s["t"] - .08), .55)
for n, L in E.items():
    for dt, x, g in L: add(fx, x, S[n]["t"] + dt, g)
env = lp(np.abs(voice), 4000); duck = 1 - .35 * np.clip(env / (env.max() * .35), 0, 1)
nz = lambda x, p: x / np.abs(x).max() * p
m = nz(voice, .85) + nz(music, .22) * duck + np.tanh(nz(fx, 1.0) * 1.2) * .26; m[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))
m = np.tanh(m * 1.15); sf.write(f"{out}/mix.wav", nz(m, .95), SR); print("mix ok", round(len(m) / SR, 2))
