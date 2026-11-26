import os
import sys
import soundfile as sf
import numpy as np
import torch
from transformers import VitsModel, AutoTokenizer

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
model_id = "facebook/mms-tts-mar"

print("[*] Loading base MMS model...")
tokenizer = AutoTokenizer.from_pretrained(model_id, local_files_only=True)
model = VitsModel.from_pretrained(model_id, local_files_only=True)
model.eval()

text = "नमस्कार शेतकरी मित्रांनो, मी आप्पा आहे. आज बाजारात सोयाबीनचे भाव चार हजार आठशे रुपये आहेत."
inputs = tokenizer(text, return_tensors="pt")

# 1. Base model (unmodified)
print("[*] Generating with pure base Meta MMS model (no chunking, default params)...")
with torch.no_grad():
    wav_base = model(**inputs).waveform.squeeze().numpy()
sf.write(os.path.join(CURRENT_DIR, "test_pure_base.wav"), wav_base, 16000)

# 2. Checkpoint model
ckpt_path = os.path.join(CURRENT_DIR, "models", "appa_baritone_vits_decoder.pt")
print(f"[*] Loading fine-tuned decoder from {ckpt_path}...")
ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
print(f"    Checkpoint Epoch: {ckpt.get('epoch')}, Loss: {ckpt.get('loss')}")
model.decoder.load_state_dict(ckpt["decoder_state_dict"])

print("[*] Generating with fine-tuned model (no chunking, default params)...")
with torch.no_grad():
    wav_finetuned = model(**inputs).waveform.squeeze().numpy()
sf.write(os.path.join(CURRENT_DIR, "test_pure_finetuned.wav"), wav_finetuned, 16000)

# 3. Check for differences and anomalies
def analyze_signal(name, data, sr=16000):
    diff = np.abs(np.diff(data))
    clicks = np.sum(diff > 0.15)
    rms = np.sqrt(np.mean(data**2))
    peak = np.max(np.abs(data))
    print(f"\n--- {name} ---")
    print(f"  Duration: {len(data)/sr:.2f}s | Peak: {peak:.3f} | RMS: {rms:.4f}")
    print(f"  Sudden step clicks (>0.15): {clicks}")
    # Frequency spectrum
    spec = np.abs(np.fft.rfft(data))
    freqs = np.fft.rfftfreq(len(data), 1/sr)
    hf_energy = np.sum(spec[freqs > 5000]) / (np.sum(spec) + 1e-8)
    print(f"  High-frequency ratio (>5kHz): {hf_energy*100:.2f}%")

analyze_signal("Live Speech (previous with chunking)", sf.read(os.path.join(CURRENT_DIR, "appa_live_speech.wav"))[0])
analyze_signal("Pure Base Model (no chunking)", wav_base)
analyze_signal("Pure Fine-Tuned Model (no chunking)", wav_finetuned)
