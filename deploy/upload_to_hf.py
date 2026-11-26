"""
Uploads the local deploy/huggingface/ bundle directly to Hugging Face Spaces.
Handles the 316MB model checkpoint automatically using Hugging Face's built-in LFS.
"""

import os
import sys
from huggingface_hub import HfApi

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
FOLDER_PATH = os.path.join(CURRENT_DIR, "huggingface")
REPO_ID = "arjav9028/Parshv_ai"

def upload(token: str):
    if not token or not token.strip():
        print("[-] Error: Hugging Face Access Token is required.")
        return False

    token_clean = token.strip()
    print(f"[*] Authenticating with Hugging Face as owner of '{REPO_ID}'...")
    api = HfApi(token=token_clean)

    print(f"[*] Uploading files from {FOLDER_PATH} -> {REPO_ID} (Space)...")
    print("    (This will upload the code and the 316 MB model checkpoint)")

    try:
        api.upload_folder(
            folder_path=FOLDER_PATH,
            repo_id=REPO_ID,
            repo_type="space",
            commit_message="Deploy Parshv 24kHz Neural Engine with ZeroGPU acceleration"
        )
        print("\n[✔] SUCCESS: All files and model checkpoints uploaded successfully!")
        print(f"[✔] Your Space is building at: https://huggingface.co/spaces/{REPO_ID}")
        print(f"[✔] Your direct API URL for Render: https://arjav9028-parshv-ai.hf.space")
        return True
    except Exception as e:
        print(f"[-] Upload failed: {e}")
        return False

if __name__ == "__main__":
    t = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("HF_TOKEN", "")
    upload(t)
