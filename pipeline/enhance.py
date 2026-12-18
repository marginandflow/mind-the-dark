"""Pre-render image enhancement, cached per source image (run with $SDPY: needs torch, spandrel, transformers).
Usage: $SDPY pipeline/enhance.py specs/<id>.json
For every still in the spec (after its "crop"):
  - sources under UPSCALE_BELOW px tall get Real-ESRGAN x4 (BSD-3), saved at HEIGHT px tall;
  - a Depth Anything V2 Small (Apache-2.0) depth map, used by render.py for 2.5D parallax.
Results go to $MTD_HOME/cache (default ~/.mtd/cache); render.py picks them up by the same key.
"""
import hashlib, json, os, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get("MTD_HOME", os.path.expanduser("~/.mtd"))
CACHE = f"{BASE}/cache"
ESRGAN = f"{BASE}/models/RealESRGAN_x4plus.pth"
UPSCALE_BELOW = 1280  # Lanczos is fine from 1280 px up (render.py); below that ESRGAN keeps edges sharp
HEIGHT = 2304         # 1.2x the 1920 frame, leaves room for the camera move
TILE, PAD = 256, 16

def key(path, crop):
    """Same key in render.py: file bytes + crop."""
    h = hashlib.sha1(open(path, "rb").read())
    h.update(json.dumps(crop).encode())
    return h.hexdigest()[:16]

def cropped(path, crop):
    im = Image.open(path).convert("RGB")
    if crop: im = im.crop(tuple(int(f * d) for f, d in zip(crop, (im.width, im.height, im.width, im.height))))
    return im

def esrgan(im, model):
    """x4 upscale in overlapping tiles (bounded memory on CPU)."""
    import torch
    a = torch.from_numpy(np.asarray(im, np.float32) / 255).permute(2, 0, 1)[None]
    _, _, h, w = a.shape
    out = torch.zeros(1, 3, h * 4, w * 4)
    with torch.inference_mode():
        for y in range(0, h, TILE):
            for x in range(0, w, TILE):
                y0, x0 = max(0, y - PAD), max(0, x - PAD)
                y1, x1 = min(h, y + TILE + PAD), min(w, x + TILE + PAD)
                t = model(a[:, :, y0:y1, x0:x1])
                ty, tx = (y - y0) * 4, (x - x0) * 4
                hh, ww = (min(h, y + TILE) - y) * 4, (min(w, x + TILE) - x) * 4
                out[:, :, y * 4:y * 4 + hh, x * 4:x * 4 + ww] = t[:, :, ty:ty + hh, tx:tx + ww]
    o = (out[0].clamp(0, 1).permute(1, 2, 0).numpy() * 255).round().astype(np.uint8)
    return Image.fromarray(o)

def main(spec_path):
    spec = json.load(open(spec_path))
    os.makedirs(CACHE, exist_ok=True)
    stills = [i for i in spec["images"] if not i["path"].endswith(".mp4")]
    up_model = depth = None
    for i in stills:
        path = os.path.join(ROOT, i["path"]); k = key(path, i.get("crop"))
        up, dp = f"{CACHE}/{k}_up.png", f"{CACHE}/{k}_depth.png"
        im = cropped(path, i.get("crop"))
        if im.height < UPSCALE_BELOW:
            if not os.path.exists(up):
                if up_model is None:
                    import spandrel, torch
                    torch.set_num_threads(os.cpu_count())
                    up_model = spandrel.ModelLoader().load_from_file(ESRGAN).eval()
                big = esrgan(im, up_model)
                big.resize((round(big.width * HEIGHT / big.height), HEIGHT), Image.LANCZOS).save(up)
                print(f"upscaled {i['path']} {im.width}x{im.height}")
            im = Image.open(up)
        if not os.path.exists(dp):
            if depth is None:
                from transformers import pipeline
                depth = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
            d = np.asarray(depth(im)["predicted_depth"].squeeze(), np.float32)  # relative inverse depth: larger = nearer
            d = (d - d.min()) / max(1e-6, d.max() - d.min())
            Image.fromarray((d * 65535).astype(np.uint16)).save(dp)
            print(f"depth {i['path']}")

if __name__ == "__main__":
    main(sys.argv[1])
