"""
Parshv AI Dynamic Emotion & Expressive Prosody Showcase
Synthesizes speech demonstrating emotional agility across Hindi, Marathi, and English.
"""

import os
import sys
import time

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from parshv_engine import ParshvProductionEngine

def run_emotion_showcases():
    sys.stdout.reconfigure(encoding='utf-8')
    print("=" * 80)
    print("   PARSHV-TTS DYNAMIC EMOTION & PROSODY SHOWCASE")
    print("=" * 80)

    engine = ParshvProductionEngine()

    showcase_items = [
        {
            "title": "Hindi Dynamic Emotion Shift (Neutral -> Happy -> Whisper)",
            "voice": "karan",
            "lang": "hi",
            "text": "जिन्दगी के इस सफर में, [happy] जब सफलता आपके कदम चूमती है तो दिल खुशी से भर जाता है! [/happy] [whisper] लेकिन याद रखना, सच्ची शान्ति केवल अपनों के साथ ही मिलती है। [/whisper]",
            "file": "output/emotion_karan_journey.wav"
        },
        {
            "title": "Hindi Empathetic Support to Urgent Alert",
            "voice": "diya",
            "lang": "hi",
            "text": "[empathetic] हमें बेहद खेद है कि आपको इस असुविधा का सामना करना पड़ा। [/empathetic] [urgent] हमारी साइबर सुरक्षा टीम ने तत्काल आपका खाता सुरक्षित कर दिया है! [/urgent]",
            "file": "output/emotion_diya_banking_support.wav"
        },
        {
            "title": "Marathi Cheerful Welcome to Compassionate Care",
            "voice": "siya",
            "lang": "mr",
            "text": "[cheerful] नमस्कार! पार्श्व डिजिटल सेवेत आपले मनापासून स्वागत आहे! [/cheerful] [empathetic] आपल्या प्रत्येक समस्येचे आम्ही लवकरात लवकर निवारण करू. [/empathetic]",
            "file": "output/emotion_siya_concierge_care.wav"
        },
        {
            "title": "English Serious Corporate Briefing to Upbeat Triumph",
            "voice": "tara",
            "lang": "en",
            "text": "[serious] Over the past quarter, enterprise infrastructure faced unprecedented cyber incidents. [/serious] [happy] However, our autonomous defense platform achieved one hundred percent interception with record uptime! [/happy]",
            "file": "output/emotion_tara_corporate_shift.wav"
        }
    ]

    for item in showcase_items:
        print(f"\n[*] Generating: {item['title']}")
        print(f"    Voice: {item['voice'].upper()} | Lang: {item['lang'].upper()}")
        print(f"    Tagged Text: \"{item['text']}\"")
        
        t0 = time.perf_counter()
        res = engine.synthesize_to_file(
            text=item["text"],
            voice=item["voice"],
            lang=item["lang"],
            output_path=item["file"]
        )
        print(f"    [+] Saved -> {res['output_path']}")
        print(f"    [+] Duration: {res['duration']}s | RTF: {res['real_time_factor']} ({res['speed_multiplier']}x realtime)")

    print("\n" + "=" * 80)
    print("   ALL EMOTION SHOWCASE AUDIO FILES GENERATED SUCCESSFULLY!")
    print("=" * 80)

if __name__ == "__main__":
    run_emotion_showcases()
