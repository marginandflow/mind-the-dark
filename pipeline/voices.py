"""Narrator rotation for short-format videos (README rule 24).

The voice follows a video's place in the upload order: uploaded `_short` ids, then the queue,
then any new id. The pattern M F F M puts each voice in both daily slots (17:00 and 23:00 UTC).
A spec's own "voice" always wins.
Usage: python pipeline/voices.py   # prints the voice of every short video in upload order
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# am_michael: Dyatlov winner, low and steady. af_heart: Kokoro's only A-grade voice.
ROTATION = ["am_michael", "af_heart", "af_heart", "am_michael"]

def upload_order():
    u = json.load(open(f"{ROOT}/uploads.json"))
    ids = [x["id"] for x in u["uploaded"] if x["id"].endswith("_short")] + u["queue"]
    return list(dict.fromkeys(ids))

def voice_for(vid, order=None):
    order = upload_order() if order is None else order
    pos = order.index(vid) if vid in order else len(order)
    return ROTATION[pos % len(ROTATION)]

if __name__ == "__main__":
    order = upload_order()
    for vid in order:
        p = f"{ROOT}/specs/{vid}.json"
        set_v = json.load(open(p)).get("voice") if os.path.exists(p) else None
        print(f"{vid:24} rotation={voice_for(vid, order):11} spec={set_v or '-'}")
    print(f"{'(next new spec)':24} rotation={voice_for(None, order)}")
