import os
import sys

# Ensure UTF-8 output on Windows consoles
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

import torch
from kokoro import KModel, KPipeline
import kokoro.pipeline as _kp

_kp.LANG_CODES["m"] = "mr"
model_dir = "c:/Users/arjav/Desktop/appa_tts/bol_model"

kmodel = KModel(
    config=os.path.join(model_dir, "config.json"),
    model=os.path.join(model_dir, "kokoro-mr-v1_0.pth")
)
pipeline = KPipeline(lang_code="m", model=kmodel)
voice = torch.load(os.path.join(model_dir, "voices", "mm_vivek.pt"), map_location="cpu", weights_only=True)

text = "नमस्कार मी आप्पा आहे"
print("Input text:", text)

for i, (gs, ps, audio) in enumerate(pipeline(text, voice=voice)):
    print(f"Chunk {i}:")
    print(f"  Graphemes: {repr(gs)}")
    print(f"  Phonemes: {repr(ps)}")
    print(f"  Audio len: {len(audio)}, min: {audio.min().item():.3f}, max: {audio.max().item():.3f}")
