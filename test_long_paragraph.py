"""
Long-Form 1-Minute Speech Synthesis Test for Dhvani AI
Demonstrates continuous broadcast narration, prosody, breathing cadence, and enunciation.
"""

import os
import sys
import time

# Ensure UTF-8 on Windows
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from dhvani_engine import DhvaniProductionEngine


def test_one_minute_speech():
    print("=" * 75)
    print("   DHVANI AI - LONG-FORM 1-MINUTE BROADCAST NARRATION TEST")
    print("=" * 75)

    paragraph = (
        "Welcome to Dhvani AI, the next-generation voice intelligence platform engineered right here in India. "
        "From Bengaluru to Pune and across Maharashtra, our mission is to deliver authentic, studio-grade speech "
        "that sounds truly human. Whether you are building real-time conversational agents, generating audiobooks, "
        "or automating customer support, Dhvani transforms written text into lifelike speech with natural breathing "
        "intervals and crystal-clear articulation. Our platform seamlessly handles complex financial transactions, "
        "processing payments of ₹10,000 via UPI with 99.9% accuracy, while maintaining ultra-low latency for developers "
        "through our high-performance API. By training directly on native linguistic nuances and vocal resonances, "
        "Dhvani sets a brand new benchmark for speech synthesis across the world. Thank you for choosing Dhvani AI, "
        "and welcome to the future of voice technology."
    )

    out_path = os.path.join(CURRENT_DIR, "output", "dhvani_one_minute_narration.wav")

    engine = DhvaniProductionEngine()

    print("\n[*] Input Paragraph:")
    print(f"    Words: {len(paragraph.split())} words")
    print(f"    Text: {paragraph}")

    print("\n[*] Synthesizing 1-minute continuous broadcast audio...")
    start_time = time.perf_counter()

    result = engine.synthesize_to_file(
        text=paragraph,
        lang="en",
        output_path=out_path,
        speed=0.94
    )

    elapsed = time.perf_counter() - start_time

    print("\n" + "=" * 75)
    print("   SYNTHESIS SUCCESSFUL!")
    print("=" * 75)
    print(f"  [+] Output Audio File  : {result['output_path']}")
    print(f"  [+] Total Audio Length : {result['duration']} seconds ({result['duration']/60:.2f} minutes)")
    print(f"  [+] Inference Latency  : {result['latency_seconds']} seconds")
    print(f"  [+] Real-Time Factor   : {result['real_time_factor']} ({result['speed_multiplier']}x faster than real-time)")
    print(f"  [+] Sample Rate        : {result['sample_rate']} Hz Studio HD")
    print(f"  [+] Normalized Spoken  :\n      {result['spoken_text']}")
    print("=" * 75)


if __name__ == "__main__":
    test_one_minute_speech()
