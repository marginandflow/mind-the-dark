"""Refine a rough paint-over with SDXL-Lightning img2img (README rule 9: for a key detail text prompts miss).
Usage: <sd venv python> pipeline/refine_image.py <in.png> <out_prefix> "<prompt>" [strengths=0.5,0.75] [seeds=2]
Writes <out_prefix>_s<strength*100>_<seed>.png. With 4 steps strength acts in quarters: 0.5 redraws 2 steps, 0.75 redraws 3."""
import sys, os, time, torch
from PIL import Image
from diffusers import StableDiffusionXLImg2ImgPipeline
from gen_images import load, STYLE

src = Image.open(sys.argv[1]).convert("RGB")
strengths = [float(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "0.5,0.75").split(",")]
seeds = int(sys.argv[5]) if len(sys.argv) > 5 else 2
pipe = StableDiffusionXLImg2ImgPipeline(**load().components)
for st in strengths:
    for seed in range(1, seeds + 1):
        t = time.time()
        with torch.inference_mode():
            im = pipe(prompt=sys.argv[3] + STYLE, image=src, strength=st, num_inference_steps=4, guidance_scale=0.0,
                      generator=torch.Generator().manual_seed(seed)).images[0]
        f = f"{sys.argv[2]}_s{round(st * 100)}_{seed}.png"; im.save(f); print(f, f"{time.time() - t:.0f}s", flush=True)
print("DONE", flush=True)
