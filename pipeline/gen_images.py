"""Draw candidate AI images: SDXL base + SDXL-Lightning 4-step UNet, bf16 on CPU (about 1-2 min per image on 4 cores with AMX).
Usage: <sd venv python> pipeline/gen_images.py <outdir> <prompts.json> [seeds=4] [people_seeds=8]
prompts.json: {"name": "prompt", ..., "_people": ["name", ...]}. Writes <outdir>/<name>_<seed>.png and skips files that exist.
Guidance is 0, so negative prompts do nothing: say what must be in the picture, first.
Pick the best seed at full size (README rule 9) and save it as assets/<topic>/<name>.jpg."""
import sys, json, os, time, torch
from diffusers import StableDiffusionXLPipeline, UNet2DConditionModel, EulerDiscreteScheduler
from safetensors.torch import load_file
from huggingface_hub import snapshot_download, hf_hub_download

STYLE = ", cinematic photograph, 35mm film, dark moody lighting, film grain, highly detailed, sharp focus"

def load():
    """SDXL text-to-image pipeline with the Lightning UNet (also used by refine_image.py)."""
    torch.set_num_threads(os.cpu_count())
    # only the fp16 parts we load (~2 GB); the Lightning UNet (5 GB) replaces the base UNet
    base = snapshot_download("stabilityai/stable-diffusion-xl-base-1.0", allow_patterns=[
        "model_index.json", "scheduler/*", "tokenizer/*", "tokenizer_2/*", "unet/config.json",
        "text_encoder/config.json", "text_encoder/model.fp16.safetensors",
        "text_encoder_2/config.json", "text_encoder_2/model.fp16.safetensors",
        "vae/config.json", "vae/diffusion_pytorch_model.fp16.safetensors"])
    with torch.device("meta"):  # an fp32 init would need ~10 GB of RAM
        unet = UNet2DConditionModel.from_config(UNet2DConditionModel.load_config(base, subfolder="unet"))
    sd = load_file(hf_hub_download("ByteDance/SDXL-Lightning", "sdxl_lightning_4step_unet.safetensors"))
    for k in list(sd): sd[k] = sd.pop(k).to(torch.bfloat16)
    unet.load_state_dict(sd, assign=True); del sd
    pipe = StableDiffusionXLPipeline.from_pretrained(base, unet=unet, torch_dtype=torch.bfloat16, variant="fp16")
    pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
    return pipe

if __name__ == "__main__":
    out, prompts = sys.argv[1], json.load(open(sys.argv[2]))
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    n_people = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    people = set(prompts.pop("_people", []))
    pipe = load()
    os.makedirs(out, exist_ok=True)
    for name, p in prompts.items():
        for seed in range(1, (n_people if name in people else n) + 1):
            f = f"{out}/{name}_{seed}.png"
            if os.path.exists(f): continue
            t = time.time()
            with torch.inference_mode():
                im = pipe(prompt=p + STYLE, num_inference_steps=4, guidance_scale=0.0, width=768, height=1344,
                          generator=torch.Generator().manual_seed(seed)).images[0]
            im.save(f); print(f, f"{time.time() - t:.0f}s", flush=True)
    print("DONE", flush=True)
