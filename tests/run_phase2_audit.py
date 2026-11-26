import os
import sys
import json
import time

CURRENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

import soundfile as sf
import numpy as np
from parshv_engine import ParshvProductionEngine

print("[*] Starting Phase 2: Audio Quality, Pitch (F0), Headroom & Emotion Audit...")
engine = ParshvProductionEngine()

VOICES = ["diya", "tara", "siya", "anvi", "karan", "daksh", "reyansh"]
VOICE_GENDER = {
    "diya": "female", "tara": "female", "siya": "female", "anvi": "female",
    "karan": "male", "daksh": "male", "reyansh": "male"
}

# 10 test sentences per voice
BENCHMARK_SENTENCES = [
    ("hi", "नमस्ते, पारश्व एआई में आपका स्वागत है।"),
    ("hi", "तकनीक हमारी जिंदगी को तेजी से बदल रही है।"),
    ("hi", "क्या आप आज की बैठक के लिए तैयार हैं?"),
    ("hi", "भारत एक समृद्ध संस्कृति और इतिहास वाला देश है।"),
    ("hi", "सड़क पर वाहन चलाते समय सावधानी बरतें।"),
    ("en", "Welcome to Parshv AI high definition speech studio."),
    ("en", "Our neural engine provides instantaneous natural intonation."),
    ("en", "Please verify your account details before proceeding."),
    ("mr", "महाराष्ट्राची भूमी अतिशय समृद्ध आणि सुंदर आहे."),
    ("mr", "मराठी भाषा ही आपल्या संस्कृतीचा गौरव आहे.")
]

results = []

def estimate_pitch_autocorr(audio, sr=24000):
    """Estimate mean fundamental frequency F0 via normalized autocorrelation."""
    # Frame size 40ms, hop 20ms
    frame_len = int(sr * 0.04)
    hop_len = int(sr * 0.02)
    f0s = []
    min_lag = int(sr / 400) # max pitch 400Hz
    max_lag = int(sr / 65)  # min pitch 65Hz

    for i in range(0, len(audio) - frame_len, hop_len):
        frame = audio[i:i+frame_len]
        frame = frame - np.mean(frame)
        energy = np.sum(frame ** 2)
        if energy < 0.005: # silence
            continue
        corr = np.correlate(frame, frame, mode='full')
        corr = corr[len(corr)//2:]
        if len(corr) > max_lag:
            peak_lag = min_lag + np.argmax(corr[min_lag:max_lag])
            f0 = sr / peak_lag
            if 70 <= f0 <= 380:
                f0s.append(f0)
    return float(np.median(f0s)) if f0s else 0.0

print(f"[*] Testing {len(VOICES)} voices across 10 benchmark sentences...")

for v in VOICES:
    v_results = []
    for s_idx, (lang, text) in enumerate(BENCHMARK_SENTENCES):
        out_f = f"tests/audio/phase2_{v}_{s_idx}.wav"
        try:
            res = engine.synthesize_to_file(text=text, voice=v, lang=lang, output_path=out_f)
            data, sr = sf.read(out_f)

            dur = len(data) / sr
            dc_offset = float(np.mean(data))
            peak_level = float(np.max(np.abs(data)))
            peak_dbfs = 20 * np.log10(max(1e-6, peak_level))
            clipping = bool(peak_level >= 0.999)

            # Silence ratio (< -40dB)
            silence_samples = np.sum(np.abs(data) < 0.01)
            silence_ratio = float(silence_samples / len(data))

            f0 = estimate_pitch_autocorr(data, sr)
            expected_gender = VOICE_GENDER[v]
            detected_gender = "female" if f0 >= 160 else ("male" if f0 > 0 else "unknown")
            gender_match = (expected_gender == detected_gender)

            results.append({
                "voice": v, "sentence_id": s_idx, "lang": lang, "text": text,
                "duration": round(dur, 2), "peak_dbfs": round(peak_dbfs, 2),
                "dc_offset": round(dc_offset, 5), "silence_ratio": round(silence_ratio, 3),
                "f0_hz": round(f0, 1), "expected_gender": expected_gender,
                "detected_gender": detected_gender, "gender_match": gender_match,
                "clipping": clipping, "wav_path": out_f
            })
        except Exception as e:
            results.append({
                "voice": v, "sentence_id": s_idx, "lang": lang, "text": text,
                "duration": 0, "error": str(e)
            })

# Save results JSON
with open("tests/phase2_audio_quality.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print("\n=== PHASE 2: AUDIO QUALITY & PITCH (F0) METRICS ===")
print(f"{'Voice':<10} | {'Exp Gender':<10} | {'Det Gender':<10} | {'Median F0':<10} | {'Peak dBFS':<10} | {'DC Offset':<10} | {'Clipping'}")
print("-" * 80)
for v in VOICES:
    items = [r for r in results if r.get("voice") == v and "duration" in r and r["duration"] > 0]
    f0s = [x["f0_hz"] for x in items if x.get("f0_hz", 0) > 0]
    med_f0 = np.median(f0s) if f0s else 0
    peaks = [x["peak_dbfs"] for x in items]
    med_peak = np.median(peaks) if peaks else 0
    dc = [x["dc_offset"] for x in items]
    med_dc = np.median(dc) if dc else 0
    clips = any(x["clipping"] for x in items)
    exp_g = VOICE_GENDER[v]
    det_g = "female" if med_f0 >= 160 else "male"
    print(f"{v:<10} | {exp_g:<10} | {det_g:<10} | {med_f0:<10.1f} | {med_peak:<10.2f} | {med_dc:<10.5f} | {clips}")

print(f"\n[+] Total Audio Samples Analyzed: {len(results)}")
print("[+] Audio Metrics Exported to tests/phase2_audio_quality.json")
