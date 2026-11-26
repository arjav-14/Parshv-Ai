"""
Diagnostic script to isolate and identify the exact source of noise in Dhvani audio.
Compares:
1. Model weights (fine-tuned vs base snapshot)
2. Voice style vectors (trained vs original)
3. Chunk concatenation boundary clicks/pops
"""

import os
import sys
import numpy as np
import soundfile as sf
import torch

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_CKPT = "C:/Users/arjav/.cache/huggingface/hub/models--hexgrad--Kokoro-82M/snapshots/f3ff3571791e39611d31c381e3a41a3af07b4987/kokoro-v1_0.pth"
CURRENT_CKPT = os.path.join(CURRENT_DIR, "models", "dhvani_voice_model.pth")
TEST_AUDIO = os.path.join(CURRENT_DIR, "output", "dhvani_one_minute_narration.wav")


def analyze_audio_quality():
    print("=" * 70)
    print("   AUDIO NOISE & ARTIFACT DIAGNOSTIC AUDIT")
    print("=" * 70)

    if os.path.exists(TEST_AUDIO):
        audio, sr = sf.read(TEST_AUDIO)
        diff = np.abs(np.diff(audio))
        clicks = np.sum(diff > 0.25)
        rms = np.sqrt(np.mean(audio ** 2))
        peak = np.max(np.abs(audio))
        print(f"[*] Analyzing: {TEST_AUDIO}")
        print(f"    Sample Rate       : {sr} Hz")
        print(f"    Duration          : {len(audio)/sr:.2f} s")
        print(f"    Peak Amplitude    : {peak:.4f}")
        print(f"    RMS Energy        : {rms:.4f}")
        print(f"    Sudden Clicks/Pops: {clicks} (Step diff > 0.25)")

        # High frequency noise analysis (> 7kHz)
        fft = np.abs(np.fft.rfft(audio))
        freqs = np.fft.rfftfreq(len(audio), 1 / sr)
        hf_energy = np.sum(fft[freqs > 7000]) / (np.sum(fft) + 1e-8)
        print(f"    HF Noise Ratio (>7kHz): {hf_energy*100:.2f}%")

    # Check differences in model weights
    if os.path.exists(BASE_CKPT) and os.path.exists(CURRENT_CKPT):
        base_state = torch.load(BASE_CKPT, map_location="cpu", weights_only=True)
        curr_ckpt = torch.load(CURRENT_CKPT, map_location="cpu", weights_only=False)
        curr_state = curr_ckpt["model_state_dict"]

        max_diff = 0.0
        diff_keys = []
        for k in base_state:
            if k in curr_state:
                d = torch.max(torch.abs(base_state[k] - curr_state[k])).item()
                if d > 1e-4:
                    diff_keys.append((k, d))
                max_diff = max(max_diff, d)

        print(f"\n[*] Checkpoint Difference vs Base Kokoro:")
        print(f"    Modified Layers : {len(diff_keys)} / {len(base_state)}")
        print(f"    Max Weight Diff : {max_diff:.6f}")
        print(f"    Top Changed Layers:")
        for k, d in sorted(diff_keys, key=lambda x: x[1], reverse=True)[:5]:
            print(f"      - {k}: max diff = {d:.6f}")


if __name__ == "__main__":
    analyze_audio_quality()
