import sys
import os
import time
import requests
import subprocess
import signal

CURRENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from parshv_engine import ParshvProductionEngine

print("=" * 70)
print("RUNNING END-TO-END PRE-FLIGHT VERIFICATION FOR PARSHV AI")
print("=" * 70)

# 1. Direct Engine Verification
print("\n[1/3] Testing Neural Engine Direct Synthesis...")
pe = ParshvProductionEngine()

# Test Hindi with schwa
res_hi = pe.synthesize_to_file("नमस्ते! यह पारश्व एआई का उत्पादन मॉडल है। करवट और सरकार।", voice="diya", lang="hi")
assert os.path.exists(res_hi["output_path"]), "Hindi audio was not generated!"
assert res_hi["duration"] > 0, "Hindi audio duration is 0!"
print(f"  ✓ Hindi Diya: {res_hi['output_path']} ({res_hi['duration']}s, latency: {res_hi['latency_seconds']}s, RTF: {res_hi['real_time_factor']}x)")

# Test English Tara
res_en = pe.synthesize_to_file("Welcome to Parshv AI. Our production speech engine is ready for deployment.", voice="tara", lang="en")
assert os.path.exists(res_en["output_path"]), "English audio was not generated!"
assert res_en["duration"] > 0, "English audio duration is 0!"
print(f"  ✓ English Tara: {res_en['output_path']} ({res_en['duration']}s, latency: {res_en['latency_seconds']}s, RTF: {res_en['real_time_factor']}x)")

# 2. Check Static Voice Sample Files
print("\n[2/3] Verifying Voice Sample Assets in output/...")
voices = ["diya", "tara", "siya", "anvi", "karan", "daksh", "reyansh"]
for v in voices:
    path = os.path.join(CURRENT_DIR, "output", f"sample_{v}.wav")
    assert os.path.exists(path), f"Missing voice sample file: {path}"
    size_kb = os.path.getsize(path) / 1024
    print(f"  ✓ Voice asset 'sample_{v}.wav': {size_kb:.1f} KB")

# 3. Check Frontend Production Assets
print("\n[3/3] Verifying Frontend Production Build...")
dist_index = os.path.join(CURRENT_DIR, "frontend", "dist", "index.html")
assert os.path.exists(dist_index), "frontend/dist/index.html is missing!"
with open(dist_index, "r", encoding="utf-8") as f:
    content = f.read()
assert "assets/index-" in content, "Missing bundled assets in index.html!"
print("  ✓ frontend/dist/index.html is built and verified.")

print("\n" + "=" * 70)
print("ALL SYSTEM CHECKS PASSED WITH 100% SUCCESS!")
print("=" * 70)
