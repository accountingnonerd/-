#!/usr/bin/env python3
"""Narration for the tutorial videos, made on this computer with Kokoro (open-source, Apache 2.0).

  python3 tts.py lines.json outdir [voice] [speed]

lines.json is a list of strings; writes outdir/vo-00.wav ... and prints their lengths in seconds as JSON.
The model files go in tools/video/models/ (not in the repository; see README.md):
  kokoro-v1.0.onnx and voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0).
"""
import json, os, sys
import soundfile as sf
from kokoro_onnx import Kokoro

here = os.path.dirname(os.path.abspath(__file__))
lines = json.load(open(sys.argv[1]))
out = sys.argv[2]
voice = sys.argv[3] if len(sys.argv) > 3 else "af_heart"
speed = float(sys.argv[4]) if len(sys.argv) > 4 else 0.95
os.makedirs(out, exist_ok=True)
k = Kokoro(os.path.join(here, "models", "kokoro-v1.0.onnx"), os.path.join(here, "models", "voices-v1.0.bin"))
lengths = []
for i, text in enumerate(lines):
    samples, rate = k.create(text, voice=voice, speed=speed, lang="en-us")
    sf.write(os.path.join(out, f"vo-{i:02d}.wav"), samples, rate)
    lengths.append(round(len(samples) / rate, 3))
print(json.dumps({"rate": rate, "lengths": lengths}))
