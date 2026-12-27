"""Draw candidate AI images with FLUX.2 klein 4B (Apache-2.0, 4 steps), bf16 on CPU.
Usage: $SDPY pipeline/gen_images_flux.py <outdir> <prompts.json> [seeds=4] [people_seeds=8]
Same prompts.json and output naming as gen_images.py (SDXL-Lightning), which stays as the fallback.
Better anatomy and prompt following than SDXL; write prompts as plain sentences, key detail first.
To fit 15 GB of RAM, all prompts are encoded first, then the text encoder (Qwen3 4B) is freed before the
transformer runs. Only the 4B model: FLUX.2 klein 9B is non-commercial.
Pick the best seed at full size (README rule 9) and save it as assets/<topic>/<name>.jpg."""
import gc, json, os, sys, time
import torch
from diffusers import Flux2KleinPipeline

MODEL = "black-forest-labs/FLUX.2-klein-4B"
STYLE = " Cinematic photograph, 35mm film, dark moody lighting, film grain, highly detailed, sharp focus."
W, H = 768, 1344

def float32_compute(pipe):
    """Without AMX, bf16 math is about 6x slower than float32: keep the weights in bf16 (RAM), compute in float32."""
    if "amx_bf16" in open("/proc/cpuinfo").read(): return
    pipe.transformer.enable_layerwise_casting(storage_dtype=torch.bfloat16, compute_dtype=torch.float32)
    for m in pipe.transformer.modules():
        if not list(m.children()) and not hasattr(m, "_diffusers_hook"): m.float()
    pipe.vae.float()

def main(out, prompts, n=4, n_people=8):
    torch.set_num_threads(os.cpu_count())
    people = set(prompts.pop("_people", []))
    os.makedirs(out, exist_ok=True)
    todo = {k: p for k, p in prompts.items()
            if not all(os.path.exists(f"{out}/{k}_{s}.png") for s in range(1, (n_people if k in people else n) + 1))}
    if not todo: print("DONE", flush=True); return
    pipe = Flux2KleinPipeline.from_pretrained(MODEL, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    with torch.inference_mode():
        emb = {k: pipe.encode_prompt(prompt=p + STYLE)[0] for k, p in todo.items()}
    del pipe; gc.collect()
    pipe = Flux2KleinPipeline.from_pretrained(MODEL, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    float32_compute(pipe)
    for name, e in emb.items():
        for seed in range(1, (n_people if name in people else n) + 1):
            f = f"{out}/{name}_{seed}.png"
            if os.path.exists(f): continue
            t = time.time()
            with torch.inference_mode():
                im = pipe(prompt_embeds=e.to(pipe.transformer.dtype), num_inference_steps=4, guidance_scale=1.0, width=W, height=H,
                          generator=torch.Generator().manual_seed(seed)).images[0]
            im.save(f); print(f, f"{time.time() - t:.0f}s", flush=True)
    print("DONE", flush=True)

if __name__ == "__main__":
    a = sys.argv
    main(a[1], json.load(open(a[2])), int(a[3]) if len(a) > 3 else 4, int(a[4]) if len(a) > 4 else 8)
