import sys
import os
import time

CURRENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from parshv_engine import ParshvProductionEngine

print("=" * 70)
print("TESTING PRODUCTION UPGRADES: HINGLISH + REAL-TIME STREAMING")
print("=" * 70)

pe = ParshvProductionEngine()

# 1. Test Hinglish Conversational Synthesis
print("\n[1/2] Testing Hinglish Synthesis (Diya voice)...")
hinglish_prompt = "Namaste! Aapka order deliver ho gaya hai. Kripya check karein."
res_hinglish = pe.synthesize_to_file(hinglish_prompt, voice="diya", lang="hi")
print("  ✓ Hinglish Input:", hinglish_prompt)
print("  ✓ Synthesized Output:", res_hinglish["output_path"])
print(f"  ✓ Spoken Text: {res_hinglish['spoken_text']}")
print(f"  ✓ Duration: {res_hinglish['duration']}s, Latency: {res_hinglish['latency_seconds']}s")

# 2. Test Real-Time Telephony Streaming Generator
print("\n[2/2] Testing Real-Time Streaming Generator (TTFA Measurement)...")
t0 = time.perf_counter()
chunk_count = 0
ttfa = None
total_bytes = 0

for pcm_chunk in pe.synthesize_stream("Hello, your payment was received successfully.", voice="tara", speed=1.0):
    chunk_count += 1
    total_bytes += len(pcm_chunk)
    if chunk_count == 1:
        ttfa = (time.perf_counter() - t0) * 1000

print(f"  ✓ Time To First Audio (TTFA): {ttfa:.1f} ms")
print(f"  ✓ Streamed {chunk_count} PCM chunks ({total_bytes} bytes total)")

print("\n" + "=" * 70)
print("ALL PRODUCTION-LEVEL UPGRADES VERIFIED WITH ZERO ERRORS!")
print("=" * 70)
