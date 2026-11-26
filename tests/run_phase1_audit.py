import os
import sys
import csv
import json
import time

CURRENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

import torch
import torch.nn.functional as F
import soundfile as sf
import numpy as np
import whisper
from parshv_engine import ParshvProductionEngine
from parshv_devanagari_g2p import devanagari_phonemizer

# 1. Load config vocab
with open("models/config.json", "r", encoding="utf-8") as f:
    cfg = json.load(f)
vocab_set = set(cfg["vocab"].keys())

# 2. Load Whisper on CUDA
user_profile = os.environ.get('USERPROFILE', '')
whisper_path = os.path.join(user_profile, '.cache', 'whisper', 'base.pt')
print(f"[*] Pre-loading Whisper ASR from: {whisper_path}...", flush=True)
asr_model = whisper.load_model(whisper_path, device='cuda')

# 3. Load Parshv Engine
print("[*] Pre-loading Parshv Production Speech Engine...", flush=True)
engine = ParshvProductionEngine()

csv_in = "tests/pronunciation_set.csv"
results_out = "tests/phase1_pronunciation_results.csv"

with open(csv_in, "r", encoding="utf-8") as f:
    reader = list(csv.DictReader(f))

def compute_cer(ref, hyp):
    ref_chars = list(ref.replace(" ", ""))
    hyp_chars = list(hyp.replace(" ", ""))
    if not ref_chars:
        return 0.0 if not hyp_chars else 1.0
    d = np.zeros((len(ref_chars) + 1, len(hyp_chars) + 1))
    for i in range(len(ref_chars) + 1): d[i, 0] = i
    for j in range(len(hyp_chars) + 1): d[0, j] = j
    for i in range(1, len(ref_chars) + 1):
        for j in range(1, len(hyp_chars) + 1):
            cost = 0 if ref_chars[i-1] == hyp_chars[j-1] else 1
            d[i, j] = min(d[i-1, j] + 1, d[i, j-1] + 1, d[i-1, j-1] + cost)
    return round(float(d[len(ref_chars), len(hyp_chars)] / len(ref_chars)), 4)

def compute_wer(ref, hyp):
    ref_words = ref.strip().split()
    hyp_words = hyp.strip().split()
    if not ref_words:
        return 0.0 if not hyp_words else 1.0
    d = np.zeros((len(ref_words) + 1, len(hyp_words) + 1))
    for i in range(len(ref_words) + 1): d[i, 0] = i
    for j in range(len(hyp_words) + 1): d[0, j] = j
    for i in range(1, len(ref_words) + 1):
        for j in range(1, len(hyp_words) + 1):
            cost = 0 if ref_words[i-1] == hyp_words[j-1] else 1
            d[i, j] = min(d[i-1, j] + 1, d[i, j-1] + 1, d[i-1, j-1] + cost)
    return round(float(d[len(ref_words), len(hyp_words)] / len(ref_words)), 4)

def transcribe_audio_cuda(wav_path, lang):
    try:
        data, sr = sf.read(wav_path)
        if len(data) == 0:
            return ""
        t_data = torch.from_numpy(data.astype(np.float32)).unsqueeze(0).unsqueeze(0)
        resampled = F.interpolate(t_data, size=int(len(data)*16000/sr), mode='linear', align_corners=False).squeeze()
        padded = whisper.pad_or_trim(resampled)
        mel = whisper.log_mel_spectrogram(padded).to('cuda')
        opt_lang = lang if lang in ['hi', 'mr', 'en'] else 'hi'
        options = whisper.DecodingOptions(language=opt_lang, fp16=True)
        res = whisper.decode(asr_model, mel, options)
        return res.text.strip().lower()
    except Exception as e:
        return f"ASR_ERROR: {str(e)}"

results = []
category_stats = {}

print(f"[*] Executing Phase 1: Full Synthesis + CUDA ASR on {len(reader)} sentences...", flush=True)

t_start = time.time()
for idx, row in enumerate(reader):
    sid = row["id"]
    lang = row["lang"]
    cat = row["category"]
    text = row["text"]
    ref = row["expected_spoken_form"]

    if lang == "mr":
        voice = "siya"
    elif lang == "en":
        voice = "tara"
    else:
        voice = "diya"

    # Step a: Normalize & Phonemize
    if not text.strip():
        results.append({
            "id": sid, "category": cat, "lang": lang, "text": text,
            "phonemes": "", "missing_vocab_count": 0, "missing_tokens": "",
            "wav_path": "", "asr_transcript": "", "wer": 1.0, "cer": 1.0,
            "status": "REJECTED_EMPTY", "native_review_needed": False
        })
        continue

    if any('\u0900' <= c <= '\u097f' for c in text):
        raw_phonemes = devanagari_phonemizer.phonemize_sentence(text, lang=lang)
    else:
        raw_phonemes = text

    # Step b: Token Vocabulary check
    missing_tokens = [c for c in raw_phonemes if c not in vocab_set and c not in ' \n\t']
    missing_count = len(missing_tokens)

    # Step c: Synthesize WAV
    wav_path = f"tests/audio/{sid}_{voice}_{lang}.wav"
    try:
        synth_res = engine.synthesize_to_file(
            text=text,
            voice=voice,
            lang=lang,
            output_path=wav_path
        )
    except Exception as e:
        results.append({
            "id": sid, "category": cat, "lang": lang, "text": text,
            "phonemes": raw_phonemes, "missing_vocab_count": missing_count,
            "missing_tokens": "".join(set(missing_tokens)),
            "wav_path": "", "asr_transcript": f"SYNTH_ERROR: {str(e)}",
            "wer": 1.0, "cer": 1.0, "status": "FAIL", "native_review_needed": True
        })
        continue

    # Step d: Transcribe with CUDA Whisper
    asr_text = transcribe_audio_cuda(wav_path, lang)
    wer = compute_wer(ref.lower(), asr_text)
    cer = compute_cer(ref.lower(), asr_text)

    needs_review = (wer > 0.45) or (missing_count > 0) or ("ASR_ERROR" in asr_text)

    res_item = {
        "id": sid,
        "category": cat,
        "lang": lang,
        "text": text,
        "phonemes": raw_phonemes,
        "missing_vocab_count": missing_count,
        "missing_tokens": "".join(set(missing_tokens)),
        "wav_path": wav_path,
        "asr_transcript": asr_text,
        "wer": wer,
        "cer": cer,
        "status": "PASS" if wer <= 0.45 and missing_count == 0 else "FLAGGED",
        "native_review_needed": needs_review
    }
    results.append(res_item)

    if cat not in category_stats:
        category_stats[cat] = {"wers": [], "cers": [], "count": 0}
    category_stats[cat]["wers"].append(wer)
    category_stats[cat]["cers"].append(cer)
    category_stats[cat]["count"] += 1

    if (idx + 1) % 50 == 0 or (idx + 1) == len(reader):
        elapsed = time.time() - t_start
        print(f"[*] Processed {idx + 1}/{len(reader)} sentences ({elapsed:.1f}s elapsed)...", flush=True)

# Write output CSV
fieldnames = [
    "id", "category", "lang", "text", "phonemes", 
    "missing_vocab_count", "missing_tokens", "wav_path", 
    "asr_transcript", "wer", "cer", "status", "native_review_needed"
]
with open(results_out, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)

# Export Native Speaker Review Sheet
review_out = "tests/native_speaker_review.csv"
review_rows = [r for r in results if r["native_review_needed"]]
with open(review_out, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(review_rows)

print("\n=== PHASE 1 AUDIT: PER-CATEGORY WER/CER SUMMARY ===", flush=True)
print(f"{'Category':<25} | {'Count':<6} | {'Mean WER':<10} | {'Mean CER':<10}", flush=True)
print("-" * 60, flush=True)
for cat, stats in sorted(category_stats.items()):
    mean_w = np.mean(stats["wers"]) if stats["wers"] else 0
    mean_c = np.mean(stats["cers"]) if stats["cers"] else 0
    print(f"{cat:<25} | {stats['count']:<6} | {mean_w:<10.3f} | {mean_c:<10.3f}", flush=True)

print(f"\n[+] Total Sentences Audited: {len(results)}", flush=True)
print(f"[+] Total Flagged for Native Speaker Listening: {len(review_rows)}", flush=True)
print(f"[+] Audit Results Saved: {results_out}", flush=True)
print(f"[+] Native Speaker Review Exported: {review_out}", flush=True)
