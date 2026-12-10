"""Draw AI images for spec entries that have a "prompt" and no file yet (SD-Turbo, CPU).
Usage: <sd venv python> pipeline/gen_images.py specs/<id>.json  (HF cache: $HF_HOME)"""
import sys, json, os, torch
from PIL import Image, ImageFilter
from diffusers import AutoPipelineForText2Image
spec = json.load(open(sys.argv[1])); todo = [i for i in spec["images"] if i.get("prompt") and not os.path.exists(i["path"])]
if todo:
    torch.set_num_threads(os.cpu_count())
    pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sd-turbo", torch_dtype=torch.float32)
    style = ", cinematic, photorealistic, dark moody lighting, highly detailed, sharp focus"
    for i in todo:
        im = pipe(prompt=i["prompt"] + style, num_inference_steps=2, guidance_scale=0.0, width=512, height=768,
                  generator=torch.Generator().manual_seed(i.get("seed", 7))).images[0]
        # shortcut: plain Lanczos upscale + light sharpen; swap for a real upscaler if softness shows
        im = im.resize((1280, 1920), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
        os.makedirs(os.path.dirname(i["path"]), exist_ok=True); im.save(i["path"], quality=92); print("made", i["path"])
