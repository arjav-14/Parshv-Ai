"""
Script to evaluate and generate enhanced pronunciation samples for Parshv TTS.
Evaluates English, Hindi, and Marathi enunciation on difficult phonetic tokens.
"""

import os
import sys

# Ensure UTF-8 output on Windows consoles
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from parshv_engine import ParshvProductionEngine


def run_evaluation():
    print("=" * 70)
    print("  PARSHV AI - ENHANCED PRONUNCIATION BENCHMARK EVALUATION")
    print("=" * 70)

    engine = ParshvProductionEngine()

    test_cases = [
        {
            "lang": "en",
            "text": "Hello, welcome to Dhvani AI. Our neural TTS and API platform processes payments of ₹1,500 via UPI with 99.8% accuracy in Bengaluru and Pune.",
            "output_path": os.path.join(CURRENT_DIR, "output", "dhvani_enunciated_english.wav"),
            "speed": 0.94
        },
        {
            "lang": "hi",
            "text": "नमस्ते, ध्वनि एआई में आपका स्वागत है। हमारा नया टीटीएस मॉडल डॉ. शर्मा के लिए ₹2,500 का यूपीआई पेमेंट सफलतापूर्वक पूरा करता है।",
            "output_path": os.path.join(CURRENT_DIR, "output", "dhvani_enunciated_hindi.wav"),
            "speed": 0.94
        },
        {
            "lang": "mr",
            "text": "नमस्कार, मी ध्वनि एआय आहे. शेतकऱ्यांसाठी कांद्याला प्रति क्विंटल ₹2,800 हमीभाव आणि 100% अचूक हवामान अंदाज उपलब्ध आहे.",
            "output_path": os.path.join(CURRENT_DIR, "output", "dhvani_enunciated_marathi.wav"),
            "speed": 0.93
        }
    ]

    for tc in test_cases:
        print(f"\n[*] Synthesizing [{tc['lang'].upper()}]: \"{tc['text']}\"")
        res = engine.synthesize_to_file(
            text=tc["text"],
            lang=tc["lang"],
            output_path=tc["output_path"],
            speed=tc["speed"]
        )
        print(f"    [+] Saved to: {res['output_path']}")
        print(f"    [+] Spoken Text: {res['spoken_text']}")
        print(f"    [+] Duration: {res['duration']}s | Latency: {res['latency_seconds']}s | RTF: {res['real_time_factor']}")


if __name__ == "__main__":
    run_evaluation()
