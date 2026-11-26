"""
Parshv AI Commercial Voice Suite Builder
Constructs a complete multi-speaker voice catalog across Male & Female personas
with distinct acoustic tones (Deep Baritone, Expressive Storyteller, Broadcast Narrator, Serene Wellness, etc.)
using latent-space voice interpolation and acoustic formant conditioning.
"""

import os
import sys
import torch
import numpy as np

# Ensure UTF-8 on Windows
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
VOICES_DIR = os.path.join(CURRENT_DIR, "voices")
MODELS_DIR = os.path.join(CURRENT_DIR, "models")
OUTPUT_DIR = os.path.join(CURRENT_DIR, "output")
SNAPSHOT_DIR = "C:/Users/arjav/.cache/huggingface/hub/models--hexgrad--Kokoro-82M/snapshots/f3ff3571791e39611d31c381e3a41a3af07b4987/voices"

os.makedirs(VOICES_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_anchor(name: str) -> torch.Tensor:
    path = os.path.join(SNAPSHOT_DIR, f"{name}.pt")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Anchor voice file not found: {path}")
    return torch.load(path, map_location="cpu", weights_only=True)

def blend(*weighted_pairs) -> torch.Tensor:
    """Blends multiple voice tensors with unit-norm & variance scale preservation."""
    res = torch.zeros_like(weighted_pairs[0][0])
    total_w = sum(w for v, w in weighted_pairs)
    target_std = sum(v.std() * (w / total_w) for v, w in weighted_pairs)
    for v, w in weighted_pairs:
        res += (w / total_w) * v
    res = (res / (res.std() + 1e-8)) * target_std
    return res.float()

def build_voice_suite():
    print("=" * 75)
    print("   PARSHV AI - MULTI-TONE MALE & FEMALE VOICE SUITE BUILDER")
    print("=" * 75)

    print("[*] Loading acoustic anchor tensors from cache...")
    # Female anchors
    hf_alpha = load_anchor("hf_alpha")
    hf_beta  = load_anchor("hf_beta")
    af_heart = load_anchor("af_heart")
    af_bella = load_anchor("af_bella")
    af_nicole= load_anchor("af_nicole")
    af_sarah = load_anchor("af_sarah")
    af_sky   = load_anchor("af_sky")
    bf_emma  = load_anchor("bf_emma")

    # Male anchors
    hm_omega = load_anchor("hm_omega")
    hm_psi   = load_anchor("hm_psi")
    am_adam  = load_anchor("am_adam")
    am_echo  = load_anchor("am_echo")
    am_fenrir= load_anchor("am_fenrir")
    am_michael = load_anchor("am_michael")
    am_onyx  = load_anchor("am_onyx")
    am_puck  = load_anchor("am_puck")
    bm_george= load_anchor("bm_george")

    print("[*] Synthesizing acoustic tone profiles...")

    suite = {
        # =========================================================================
        # ♀️ FEMALE VOICES (7 DISTINCT TONES)
        # =========================================================================
        # 1. Vani: Studio Broadcast Narrator (Balanced, pristine, clear)
        "vani": blend((af_heart, 0.70), (hf_alpha, 0.30)),

        # 2. Kavya: Expressive Storyteller (Warm, emotional, literary cadence)
        "kavya": blend((hf_alpha, 0.70), (af_bella, 0.30)),

        # 3. Swara: Melodic & Sweet Native Conversational (Gentle, friendly)
        "swara": blend((hf_beta, 0.60), (af_bella, 0.40)),

        # 4. Meera: Serene & Spiritual Wellness Guide (Soft, calming, peaceful)
        "meera": blend((af_sky, 0.55), (hf_beta, 0.45)),

        # 5. Isha: Playful & Vibrant Youthful Creator (Upbeat, lively, bright)
        "isha": blend((af_sarah, 0.65), (hf_alpha, 0.35)),

        # 6. Tanvi: Crisp & Formal Academic Anchor (Sharp, precise, authoritative)
        "tanvi": blend((af_nicole, 0.60), (hf_alpha, 0.40)),

        # 7. Riddhi: Empathetic Concierge & Support (Reassuring, professional, warm)
        "riddhi": blend((bf_emma, 0.40), (hf_beta, 0.60)),

        # =========================================================================
        # ♂️ MALE VOICES (7 DISTINCT TONES)
        # =========================================================================
        # 1. Samar: Deep Resonant Baritone (Authentic regional, grounded, advisory)
        "samar": blend((hm_omega, 0.75), (am_onyx, 0.25)),

        # 2. Dev: Executive Corporate Leader (Authoritative, confident boardroom tone)
        "dev": blend((am_adam, 0.60), (hm_omega, 0.40)),

        # 3. Aarav: Urban Conversational & Digital Assistant (Modern, casual, friendly)
        "aarav": blend((hm_psi, 0.65), (am_michael, 0.35)),

        # 4. Kabir: Warm & Reflective Storyteller (Earthy, contemplative, poetic)
        "kabir": blend((hm_omega, 0.50), (hm_psi, 0.30), (bm_george, 0.20)),

        # 5. Rohan: Punchy Commercial & Sports Broadcaster (High-energy, bold)
        "rohan": blend((am_fenrir, 0.60), (hm_psi, 0.40)),

        # 6. Vikram: Deep Cinematic Bass & Veteran Narrator (Deep sub-bass, dramatic)
        "vikram": blend((am_echo, 0.60), (hm_omega, 0.40)),

        # 7. Veer: Inspiring, Youthful & Dynamic Leader (Spirited, clear tenor)
        "veer": blend((am_puck, 0.35), (hm_psi, 0.65)),
    }

    print("\n[*] Saving 14 voice profiles to voices/ directory:")
    for name, tensor in suite.items():
        v_path = os.path.join(VOICES_DIR, f"{name}.pt")
        torch.save(tensor, v_path)
        print(f"    [+] Saved voices/{name}.pt (Shape: {tensor.shape}, Std: {tensor.std():.4f})")

    # Embed into checkpoints
    for fname in ["parshv_voice_model.pth", "dhvani_voice_model.pth"]:
        ckpt_path = os.path.join(MODELS_DIR, fname)
        if os.path.exists(ckpt_path):
            try:
                ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
                ckpt["voices"] = suite
                # Set language defaults
                ckpt["voices"]["en"] = suite["vani"]
                ckpt["voices"]["hi"] = suite["kavya"]
                ckpt["voices"]["mr"] = suite["samar"]
                torch.save(ckpt, ckpt_path)
                print(f"[+] Successfully embedded all {len(suite)} voices into {fname}")
            except Exception as e:
                print(f"[-] Could not update {fname}: {e}")

    print("\n" + "=" * 75)
    print("   ✅ COMPLETED! 14 DISTINCT MALE & FEMALE VOICES ARE NOW READY.")
    print("=" * 75)
    return suite

if __name__ == "__main__":
    build_voice_suite()
