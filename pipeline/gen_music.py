"""Make dark instrumental music beds with ACE-Step 1.5 turbo (MIT), on CPU, without its language model.
Setup (once, ~5 GB): git clone https://github.com/ACE-Step/ACE-Step-1.5 ~/.mtd/ace && cd ~/.mtd/ace && uv sync
Usage: ~/.mtd/ace/.venv/bin/python pipeline/gen_music.py [count=4] [seconds=40] [first_seed=1]
Writes assets/music/bed_ace_<seed>.mp3 and skips seeds that exist. render.py picks a bed per video id from
assets/music/*.mp3. Listen to every new bed before committing it: drop ones with vocals, beats or a bright mood.
"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACE = os.path.expanduser(os.environ.get("ACE_DIR", "~/.mtd/ace"))
CAPTIONS = [  # one per seed, cycled: slow, low, no drums, so the narrator stays on top
    "dark ambient drone, low cello and contrabass, distant choir pad, slow, eerie, cinematic horror underscore, no drums",
    "ominous dark ambient, deep sub bass drone, detuned piano notes, wind texture, tense, mysterious documentary score, no drums",
    "slow haunting ambient, music box melody far away, reverb, low strings, unsettling, cinematic, no drums",
    "dark cinematic tension bed, pulsing low synth, metallic scrapes, cold atmosphere, true crime documentary, no drums",
]

def main(count=4, seconds=40, first=1):
    sys.path.insert(0, ACE); os.chdir(ACE)
    import torch
    torch.set_num_threads(os.cpu_count())
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationParams, GenerationConfig, generate_music
    dit = AceStepHandler()
    msg, ok = dit.initialize_service(project_root=ACE, config_path="acestep-v15-turbo", device="cpu")
    if not ok: sys.exit(f"ACE-Step init failed: {msg}")
    dit._get_auto_decode_chunk_size = lambda: 64  # default chunks run the 15 GB box out of RAM in VAE decode
    out_dir = f"{ROOT}/assets/music"; tmp = f"{ACE}/out_mtd"; os.makedirs(tmp, exist_ok=True)
    for seed in range(first, first + count):
        dst = f"{out_dir}/bed_ace_{seed:02d}.mp3"
        if os.path.exists(dst): continue
        params = GenerationParams(caption=CAPTIONS[(seed - 1) % len(CAPTIONS)], lyrics="[Instrumental]", instrumental=True,
                                  duration=seconds, thinking=False, seed=seed)
        res = generate_music(dit, None, params, GenerationConfig(batch_size=1, audio_format="wav", use_random_seed=False, seeds=[seed]), save_dir=tmp)
        if not res.success: print("failed", seed, res.error, flush=True); continue
        src = res.audios[0]["path"]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", "afade=t=in:d=1.5,loudnorm=I=-20:TP=-2",
                        "-ar", "44100", "-b:a", "160k", dst], check=True)
        print("wrote", dst, flush=True)

if __name__ == "__main__":
    a = [int(x) for x in sys.argv[1:]]
    main(*a)
