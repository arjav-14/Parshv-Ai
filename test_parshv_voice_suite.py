"""
Test script to generate showcase audio files for Parshv AI commercial voices.
Outputs verified 24kHz HD WAV samples to output/
"""

import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from parshv_engine import ParshvProductionEngine

# Ensure console UTF-8 encoding
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

engine = ParshvProductionEngine()

showcase_script = [
    {
        "voice": "vani",
        "lang": "en",
        "text": "Welcome to Parshv AI. Delivering broadcast-grade neural voice intelligence with natural human breathing and studio precision.",
        "file": "output/parshv_showcase_vani.wav"
    },
    {
        "voice": "dev",
        "lang": "en",
        "text": "Good afternoon. Welcome to our quarterly executive briefing, rendered with Parshv AI's corporate speech synthesis engine.",
        "file": "output/parshv_showcase_dev.wav"
    },
    {
        "voice": "kavya",
        "lang": "hi",
        "text": "नमस्ते! पार्श्व एआई में आपका स्वागत है। हम आपकी हर बातचीत को बेहद जीवंत और प्राकृतिक आवाज़ प्रदान करते हैं।",
        "file": "output/parshv_showcase_kavya.wav"
    },
    {
        "voice": "aarav",
        "lang": "hi",
        "text": "नमस्ते दोस्तों! पार्श्व एआई के नए सुपरफास्ट वॉइस मॉडल के साथ आपका डिजिटल अनुभव अब और भी शानदार होगा।",
        "file": "output/parshv_showcase_aarav.wav"
    },
    {
        "voice": "samar",
        "lang": "mr",
        "text": "नमस्कार शेतकरी बांधवांनो! आजच्या बाजारभावाची आणि हवामानाची ताजी माहिती पार्श्व एआय कडून थेट तुमच्या सेवेत.",
        "file": "output/parshv_showcase_samar.wav"
    },
    {
        "voice": "swara",
        "lang": "mr",
        "text": "नमस्कार! पार्श्व एआय च्या या सुमधुर आणि अस्सल मराठी आवाजात तुमचे मनापासून स्वागत आहे.",
        "file": "output/parshv_showcase_swara.wav"
    },
    {
        "voice": "ananya",
        "lang": "en",
        "text": "Hello! I am Ananya from Parshv AI customer concierge. How may I assist you with your booking today?",
        "file": "output/parshv_showcase_ananya.wav"
    }
]

print("\n" + "=" * 70)
print("   GENERATING PARSHV AI COMMERCIAL SHOWCASE VOICES (24 kHz HD)")
print("=" * 70)

for item in showcase_script:
    v = item["voice"]
    l = item["lang"]
    t = item["text"]
    f = os.path.join(CURRENT_DIR, item["file"])

    print(f"\n[*] Synthesizing [{v.upper()} - {l.upper()}] -> {item['file']}")
    res = engine.synthesize_to_file(text=t, voice=v, lang=l, output_path=f)
    print(f"    [+] Duration: {res['duration']}s | RTF: {res['real_time_factor']} ({res['speed_multiplier']}x realtime)")

print("\n" + "=" * 70)
print("   ✅ ALL PARSHV SHOWCASE VOICES GENERATED SUCCESSFULLY!")
print("=" * 70)
