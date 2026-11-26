"""
Extract real human Indic speech samples from IIT Madras IndicTTS (SPRINGLab Marathi).
Downloads genuine human studio voice recordings and generates training dataset.
"""

import os
import sys
import io

# Fix windows console encoding
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from datasets import load_dataset, Audio

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(CURRENT_DIR, "dataset")
WAVS_DIR = os.path.join(DATASET_DIR, "wavs")
METADATA_FILE = os.path.join(DATASET_DIR, "metadata.csv")

os.makedirs(WAVS_DIR, exist_ok=True)

def extract_samples(target_count=40):
    print(f"[*] Connecting to IIT Madras IndicTTS Marathi dataset on Hugging Face...")
    ds = load_dataset("SPRINGLab/IndicTTS_Marathi", split="train", streaming=True)
    # decode=False gives us raw wav audio bytes directly without requiring external decoders
    ds = ds.cast_column("audio", Audio(decode=False))

    count = 0
    records = []

    print(f"[*] Extracting {target_count} real human voice samples...")
    for item in ds:
        audio_dict = item.get("audio", {})
        wav_bytes = audio_dict.get("bytes")
        
        # Get text transcript
        text = item.get("sentence") or item.get("text") or item.get("transcription")
        if not text or not wav_bytes:
            continue
        
        text = text.strip()
        filename = f"indictts_mr_{count+1:03d}.wav"
        target_path = os.path.join(WAVS_DIR, filename)

        with open(target_path, "wb") as f:
            f.write(wav_bytes)

        records.append((filename, text))
        count += 1
        print(f"  [{count}/{target_count}] Extracted: {filename} -> {text[:45]}... ({len(wav_bytes)} bytes)")

        if count >= target_count:
            break

    # Save to metadata.csv
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        for fname, txt in records:
            f.write(f"{fname}|{txt}\n")

    print(f"\n[SUCCESS] Successfully saved {len(records)} genuine human voice clips to {WAVS_DIR}")
    print(f"[SUCCESS] Updated {METADATA_FILE}")

if __name__ == "__main__":
    extract_samples(target_count=40)
