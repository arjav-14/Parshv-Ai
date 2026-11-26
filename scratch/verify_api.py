import sys
import os
import time

CURRENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from parshv_engine import ParshvProductionEngine

print("Initializing Engine...")
engine = ParshvProductionEngine()

print("Testing Tara (English Female)...")
res_tara = engine.synthesize_to_file("Hello, I am Tara, testing English voice synthesis.", voice="tara", lang="en")
print(f"Tara output: {res_tara['output_path']}, duration={res_tara['duration']}s, latency={res_tara['latency_seconds']}s")

print("Testing Diya (Hindi Female)...")
res_diya = engine.synthesize_to_file("नमस्ते, मैं दीया हूँ।", voice="diya", lang="hi")
print(f"Diya output: {res_diya['output_path']}, duration={res_diya['duration']}s, latency={res_diya['latency_seconds']}s")

print("All tests passed!")
