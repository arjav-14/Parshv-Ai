import os
import sys
import time
import torch
import numpy as np
import scipy.io.wavfile
from transformers import VitsModel, AutoTokenizer

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from verbalizer import verbalize_for_speech

def test():
    device = "cpu"
    print("[*] Testing Local Fine-Tuned Offline Inference on CPU...")
    t0 = time.time()
    
    tokenizer = AutoTokenizer.from_pretrained("facebook/mms-tts-mar", local_files_only=True)
    model = VitsModel.from_pretrained("facebook/mms-tts-mar", local_files_only=True).to(device)
    model.eval()
    print(f"[*] Base model loaded in {time.time() - t0:.2f}s")
    
    ckpt_path = os.path.join(CURRENT_DIR, "models", "appa_sarvam_vits_decoder.pt")
    if not os.path.exists(ckpt_path):
        ckpt_path = os.path.join(CURRENT_DIR, "models", "appa_baritone_vits_decoder.pt")
    if os.path.exists(ckpt_path):
        ckpt = torch.load(ckpt_path, map_location=device, weights_only=False)
        model.decoder.load_state_dict(ckpt["decoder_state_dict"])
        print(f"[*] Successfully loaded Fine-Tuned HiFi-GAN Decoder ({os.path.basename(ckpt_path)}, Epoch {ckpt.get('epoch')}, Loss: {ckpt.get('loss', 0):.4f})")
    
    text = "नमस्कार शेतकरी मित्रांनो, मी आप्पा आहे. आज बाजारात सोयाबीनचे भाव चार हजार आठशे रुपये आहेत."
    clean_text = verbalize_for_speech(text, lang="mar")
    print(f"[*] Verbalized text: {clean_text}")
    
    model.speaking_rate = 0.88
    model.noise_scale = 0.35
    
    t_inf = time.time()
    inputs = tokenizer(clean_text, return_tensors="pt").to(device)
    with torch.no_grad():
        waveform = model(**inputs).waveform.squeeze().cpu().numpy()
    
    sr = model.config.sampling_rate
    print(f"[*] Synthesis finished in {time.time() - t_inf:.2f}s | Sample rate: {sr} | Duration: {len(waveform)/sr:.2f}s")
    
    # High-pass filter & master
    import scipy.signal
    b, a = scipy.signal.butter(4, 75 / (sr / 2), btype='highpass')
    mastered = scipy.signal.filtfilt(b, a, waveform)
    max_amp = np.max(np.abs(mastered))
    if max_amp > 0:
        mastered = (mastered / max_amp) * 0.92
    
    out_wav = os.path.join(CURRENT_DIR, "appa_offline_test.wav")
    scipy.io.wavfile.write(out_wav, sr, (mastered * 32767).astype(np.int16))
    print(f"[SUCCESS] Audio written to: {out_wav}")

if __name__ == "__main__":
    test()
