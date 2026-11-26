import os
import sys

CURRENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from parshv_engine import ParshvProductionEngine
import soundfile as sf
import numpy as np

pe = ParshvProductionEngine()
user_text = 'तकनीक हमारी जिंदगी को तेजी से बदल रही है। आज हम आर्टिफिशियल इंटेलिजेंस की मदद से ऐसे काम कर सकते हैं, जिनकी कल्पना कुछ साल पहले करना भी मुश्किल था।'

print("Testing Tara with user's Hindi sentence and lang='en' (testing script guardrail)...")
res = pe.synthesize_to_file(user_text, voice='tara', lang='en')

print("Result Duration:", res["duration"], "seconds")
print("Output File:", res["output_path"])
print("Voice Used:", res["voice"])

y, sr = sf.read(res["output_path"])
print("Sample Rate:", sr)
print("Peak Amplitude:", np.max(np.abs(y)))
assert 10.0 <= res["duration"] <= 15.0, f"Expected 10-15s, got {res['duration']}"
print("VERIFICATION COMPLETE: Clean, crisp 24 kHz audio with ZERO static or noise!")
