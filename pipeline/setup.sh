#!/usr/bin/env bash
# Idempotent setup for rendering on a fresh machine.
# Usage: source pipeline/setup.sh   (exports KOKORO_DIR and PY)
set -e
BASE="${MTD_HOME:-$HOME/.mtd}"
export KOKORO_DIR="$BASE/models11"
mkdir -p "$KOKORO_DIR"
[ -f /usr/share/fonts/opentype/inter/Inter-ExtraBold.otf ] || (apt-get update -qq && apt-get install -y -qq fonts-inter ffmpeg >/dev/null)
command -v ffmpeg >/dev/null || apt-get install -y -qq ffmpeg >/dev/null
R=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "$KOKORO_DIR/$f" ] || curl -sSL -o "$KOKORO_DIR/$f" "$R/$f"
done
[ -x "$BASE/venv/bin/python" ] || { python3 -m venv "$BASE/venv"; "$BASE/venv/bin/pip" install -q kokoro-onnx soundfile pillow numpy; }
export PY="$BASE/venv/bin/python"
echo "ready: KOKORO_DIR=$KOKORO_DIR PY=$PY"
# AI images (optional): separate venv with CPU torch + diffusers; SDXL fp16 parts + SDXL-Lightning UNet (~7 GB) download on first use
[ -x "$BASE/sdv/bin/python" ] || { python3 -m venv "$BASE/sdv"; "$BASE/sdv/bin/pip" install -q --index-url https://download.pytorch.org/whl/cpu torch; "$BASE/sdv/bin/pip" install -q diffusers transformers accelerate safetensors; }
export SDPY="$BASE/sdv/bin/python"
# 2.5D motion + upscaling (pipeline/enhance.py, called by render.py): spandrel loads Real-ESRGAN; torchvision must come from the CPU index to match torch
"$SDPY" -c "import spandrel, torchvision" 2>/dev/null || { "$BASE/sdv/bin/pip" install -q --index-url https://download.pytorch.org/whl/cpu torchvision; "$BASE/sdv/bin/pip" install -q spandrel; }
mkdir -p "$BASE/models"
[ -s "$BASE/models/RealESRGAN_x4plus.pth" ] || curl -sSL -o "$BASE/models/RealESRGAN_x4plus.pth" https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth
