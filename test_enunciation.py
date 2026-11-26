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
sr = model.config.sampling_rate

# Sentences with clear phrase boundaries
phrases = [
    "नमस्कार.",
    "मी आहे आप्पा.",
    "तुमचा कृषी सहाय्यक मित्र.",
    "आज पुणे बाजार समितीत कांद्याला चांगला भाव मिळाला आहे."
]

print("[*] Generating speech with enhanced enunciation and word completion...")
audio_chunks = []
silence_gap = np.zeros(int(sr * 0.25), dtype=np.float32) # 250ms natural pause between clauses

# Set model enunciation attributes
model.speaking_rate = 0.88
model.noise_scale = 0.4

for phrase in phrases:
    inputs = tokenizer(phrase, return_tensors="pt")
    with torch.no_grad():
        output = model(**inputs).waveform
        
    chunk = output.squeeze().cpu().numpy()
    audio_chunks.append(chunk)
    audio_chunks.append(silence_gap)

full_audio = np.concatenate(audio_chunks)
out_path = "c:/Users/arjav/Desktop/appa_tts/appa_production_enunciated.wav"
int16_audio = (np.clip(full_audio, -1.0, 1.0) * 32767).astype(np.int16)
scipy.io.wavfile.write(out_path, sr, int16_audio)

print(f"[SUCCESS] Saved to {out_path}")
print(f"[*] Duration: {len(full_audio)/sr:.2f} seconds")
slices = np.array_split(full_audio, 12)
print("[*] Energy slices:", [round(float(np.sqrt(np.mean(s**2))), 4) for s in slices])
