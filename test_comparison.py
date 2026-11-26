import os
import sys

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

import torch
import scipy.io.wavfile
import numpy as np
from transformers import VitsModel, AutoTokenizer

model_id = "facebook/mms-tts-mar"
print(f"[*] Loading model {model_id}...")
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = VitsModel.from_pretrained(model_id)
model.eval()
model.speaking_rate = 0.86
model.noise_scale = 0.35
sr = model.config.sampling_rate

# Test Case: Standard vs Phonetically Segmented Postpositions
raw_text = "आज पुणे बाजार समितीत कांद्याला प्रति क्विंटल अठराशे रुपये भाव मिळाला आहे."
# Phonetically Segmented with rhythmic micro-commas for complete word listening
phonetic_text = "आज, पुणे बाजार समिती त, कांद्या ला, प्रति क्विंटल, अठराशे रुपये, भाव मिळाला आहे."

print(f"[*] Raw Text: {raw_text}")
print(f"[*] Phonetic Text: {phonetic_text}")

# 1. Synthesize Raw
inputs_raw = tokenizer(raw_text, return_tensors="pt")
with torch.no_grad():
    out_raw = model(**inputs_raw).waveform.squeeze().cpu().numpy()
scipy.io.wavfile.write("appa_tts/compare_raw.wav", sr, (np.clip(out_raw, -1.0, 1.0) * 32767).astype(np.int16))

# 2. Synthesize Phonetically Segmented with clause pauses
clauses = [c.strip() for c in phonetic_text.split(",") if c.strip()]
audio_segments = []
gap = np.zeros(int(sr * 0.18), dtype=np.float32) # 180ms natural syllable break

for clause in clauses:
    inputs_c = tokenizer(clause, return_tensors="pt")
    with torch.no_grad():
        out_c = model(**inputs_c).waveform.squeeze().cpu().numpy()
    audio_segments.append(out_c)
    audio_segments.append(gap)

phonetic_audio = np.concatenate(audio_segments)
scipy.io.wavfile.write("appa_tts/compare_phonetic_segmented.wav", sr, (np.clip(phonetic_audio, -1.0, 1.0) * 32767).astype(np.int16))

print(f"\n[OK] Raw Duration: {len(out_raw)/sr:.2f}s -> Saved to appa_tts/compare_raw.wav")
print(f"[OK] Phonetic Segmented Duration: {len(phonetic_audio)/sr:.2f}s -> Saved to appa_tts/compare_phonetic_segmented.wav")
