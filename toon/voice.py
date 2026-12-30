"""Voice + per-word timing for a toon episode. Usage: $PY toon/voice.py <episode.json> <outdir>"""
import json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pipeline"))
import render as R

ep, out = json.load(open(sys.argv[1])), sys.argv[2]
os.makedirs(out, exist_ok=True)
R.GAP = ep.get("gap", 0.05)  # the drunk-friend format has no pauses
shots = ep["shots"]
sents, cur = [], []  # speak whole sentences; shots only cut inside them
for _, txt in shots:
    cur.append(txt.replace("*", ""))
    if txt[-1] in ".?!": sents.append(" ".join(cur)); cur = []
words, dur = R.tts(sents, ep["voice"], ep["speed"], f"{out}/voice.wav", ep.get("say"))
marks = [(w, i) for i, (_, t) in enumerate(shots) for w in t.split()]
assert len(marks) == len(words), (len(marks), len(words))
W = [dict(t=a, e=b, w=m.strip("*.,?!").replace("*", "").upper().replace("FUCK", "F*CK"), hi=m.startswith("*"), s=i)
     for (a, b, _), (m, i) in zip(words, marks)]
S = []
for i, (name, _) in enumerate(shots):
    t = next(w["t"] for w in W if w["s"] == i)
    S.append(dict(name=name, t=0 if i == 0 else round(max(0, t - 0.04), 3)))
for a, b in zip(S, S[1:] + [dict(t=dur)]): a["e"] = b["t"]
json.dump(dict(id=ep["id"], dur=dur, words=W, shots=S), open(f"{out}/timeline.json", "w"), indent=1)
print(f"{dur:.1f}s, {len(W)} words, {len(S)} shots, longest shot {max(s['e'] - s['t'] for s in S):.2f}s")
