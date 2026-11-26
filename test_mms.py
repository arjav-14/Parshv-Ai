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
print(f"[*] Loading MMS VITS model: {model_id}...")

tokenizer = AutoTokenizer.from_pretrained(model_id)
model = VitsModel.from_pretrained(model_id)
model.eval()

text = "नमस्कार, मी आप्पा आहे, तुमचा कृषी सहाय्यक."
print(f"[*] Synthesizing text: {text}")

inputs = tokenizer(text, return_tensors="pt")

with torch.no_grad():
    output = model(**inputs).waveform

audio_data = output.squeeze().cpu().numpy()
sr = model.config.sampling_rate

print(f"[*] Sampling rate: {sr} Hz")
print(f"[*] Audio length: {len(audio_data)} samples ({len(audio_data)/sr:.2f} seconds)")
print(f"[*] Audio min/max: {audio_data.min():.4f} / {audio_data.max():.4f}")

# Energy check across slices to guarantee real speech
slices = np.array_split(audio_data, 10)
rms_values = [round(float(np.sqrt(np.mean(s**2))), 4) for s in slices]
print(f"[*] RMS energy across slices: {rms_values}")

out_path = "c:/Users/arjav/Desktop/appa_tts/appa_mms_marathi_clean.wav"
# Save as 16-bit PCM WAV
int16_audio = (np.clip(audio_data, -1.0, 1.0) * 32767).astype(np.int16)
scipy.io.wavfile.write(out_path, sr, int16_audio)
print(f"[SUCCESS] Audio saved to: {out_path} (Size: {os.path.getsize(out_path)} bytes)")
