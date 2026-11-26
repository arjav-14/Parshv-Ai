"""
Download Bol-TTS-Marathi local neural weights (312 MB).
100% offline local model based on Kokoro-82M (StyleTTS2 + ISTFTNet).
Zero cloud dependencies.
"""

import os
from huggingface_hub import hf_hub_download

MODEL_REPO = "shreyask/bol-tts-marathi"
TARGET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bol_model")
os.makedirs(TARGET_DIR, exist_ok=True)
os.makedirs(os.path.join(TARGET_DIR, "voices"), exist_ok=True)

def download_model():
    print(f"[*] Downloading Bol-TTS Marathi model weights to: {TARGET_DIR}")
    
    # 1. Config
    print("  -> Downloading config.json...")
    hf_hub_download(repo_id=MODEL_REPO, filename="config.json", local_dir=TARGET_DIR)
    
    # 2. Model weights (312 MB)
    print("  -> Downloading kokoro-mr-v1_0.pth (~312 MB)...")
    hf_hub_download(repo_id=MODEL_REPO, filename="kokoro-mr-v1_0.pth", local_dir=TARGET_DIR)
    
    # 3. Voices
    print("  -> Downloading Marathi speaker voices (Vivek & Asha)...")
    hf_hub_download(repo_id=MODEL_REPO, filename="voices/mm_vivek.pt", local_dir=TARGET_DIR)
    hf_hub_download(repo_id=MODEL_REPO, filename="voices/mf_asha.pt", local_dir=TARGET_DIR)
    
    print("\n[SUCCESS] All model files downloaded successfully!")

if __name__ == "__main__":
    download_model()
