"""Cut the real-footage shots of a spec to vertical clips.
Usage: python cut_clips.py specs/<id>.json <folder with the source films>
Images with a "cut" field are (re)made at their "path":
{"src": film file, "t": start s, "d": length s (default 3), "cx": crop centre 0-1 (default 0.5), "speed": playback factor,
 "box": [x, y, w, h] pixels of the usable picture (skips black bars), "text": big number burned in}
"""
import json, os, subprocess, sys

FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"

def crop_filter(w, h, cx, box=None):
    """9:16 crop of the full height, centred on cx and kept inside the picture."""
    x0, y0, bw, bh = box or (0, 0, w, h)
    cw = min(bw, int(bh * 9 / 16) // 2 * 2)
    x = int(min(max(x0 + bw * cx - cw / 2, x0), x0 + bw - cw))
    return f"crop={cw}:{bh // 2 * 2}:{x}:{y0}"

def cut(src, out, t, d=3, cx=0.5, speed=1, box=None, text=None):
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
        "-of", "csv=p=0", src], capture_output=True, text=True, check=True).stdout.strip().strip(",").split(","))
    vf = f"{crop_filter(w, h, cx, box)},setpts=PTS/{speed},hqdn3d=1.5:1.5:3:3,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,fps=30"
    if text:
        size = min(230, int(1500 / len(text)))
        vf += (f",drawtext=fontfile={FONT}:text='{text}':expansion=none:fontsize={size}:fontcolor=0xFFD23F:borderw=12:bordercolor=black"
               ":x=(w-tw)/2:y=420")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-t", str(d * speed), "-i", src, "-vf", vf, "-an",
        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], check=True)

if __name__ == "__main__":
    assert crop_filter(1280, 720, 1.0) == "crop=404:720:876:0" and crop_filter(1280, 720, 0) == "crop=404:720:0:0"
    spec, films = json.load(open(sys.argv[1])), sys.argv[2]
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for i in spec["images"]:
        if "cut" in i:
            c = dict(i["cut"]); cut(os.path.join(films, c.pop("src")), os.path.join(root, i["path"]), **c)
