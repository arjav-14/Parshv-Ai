"""
Automated Bundler for Hugging Face Space
Copies all necessary inference modules and models into deploy/huggingface/
"""

import os
import shutil

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HF_DIR = os.path.join(ROOT_DIR, "deploy", "huggingface")

REQUIRED_FILES = [
    "parshv_engine.py",
    "parshv_core.py",
    "parshv_emotions.py",
    "parshv_hinglish.py",
    "parshv_devanagari_g2p.py",
    "lexicon.py",
]

def bundle():
    print(f"[*] Packaging Hugging Face Space from {ROOT_DIR} -> {HF_DIR}...")
    
    # 1. Copy required python files
    for fname in REQUIRED_FILES:
        src = os.path.join(ROOT_DIR, fname)
        dst = os.path.join(HF_DIR, fname)
        if os.path.exists(src):
            shutil.copy2(src, dst)
            print(f"  + Copied {fname}")
        else:
            print(f"  ! Warning: {fname} not found!")

    # 2. Copy models directory
    src_models = os.path.join(ROOT_DIR, "models")
    dst_models = os.path.join(HF_DIR, "models")
    if os.path.exists(src_models):
        os.makedirs(dst_models, exist_ok=True)
        for item in os.listdir(src_models):
            s = os.path.join(src_models, item)
            d = os.path.join(dst_models, item)
            if os.path.isfile(s):
                shutil.copy2(s, d)
                size_mb = os.path.getsize(s) / (1024 * 1024)
                print(f"  + Copied models/{item} ({size_mb:.1f} MB)")
    
    print("\n[✔] Hugging Face Space package is ready in deploy/huggingface/!")
    print(f"Total files in bundle: {len(os.listdir(HF_DIR))}")

if __name__ == "__main__":
    bundle()
