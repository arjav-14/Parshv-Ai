"""
Synthesizes the 8 Final Curated Parshv AI Showcase Audio Files in 24kHz Studio HD.
Cleanly demonstrates 4 distinct Female tones and 4 distinct Male tones.
"""

import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

# Force UTF-8 on Windows stdout
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from parshv_engine import ParshvProductionEngine

engine = ParshvProductionEngine()

showcases = [
    # =========================================================================
    # ♀️ FEMALE VOICES (4 DISTINCT TONES)
    # =========================================================================
    {
        "gender": "Female",
        "voice": "tara",
        "lang": "en",
        "tone": "Studio HD Broadcast Anchor",
        "text": "Welcome to Parshv AI. Delivering studio-broadcast neural speech synthesis with balanced breathing cadence and pristine acoustic clarity.",
        "file": "output/final_female_tara_broadcast.wav"
    },
    {
        "gender": "Female",
        "voice": "diya",
        "lang": "hi",
        "tone": "Warm & Expressive Storyteller",
        "text": "पहाड़ों की ढलानों पर बहती वो ठंडी हवा, मानो सदियों पुरानी कोई भूली-बिसरी कहानी सुना रही हो।",
        "file": "output/final_female_diya_storyteller.wav"
    },
    {
        "gender": "Female",
        "voice": "anvi",
        "lang": "hi",
        "tone": "Serene & Spiritual Wellness Guide",
        "text": "अपनी आँखें कोमलता से बंद करें, एक गहरी और शांत साँस भीतर लें, और अपने मन के हर तनाव को मुक्त कर दें।",
        "file": "output/final_female_anvi_wellness.wav"
    },
    {
        "gender": "Female",
        "voice": "siya",
        "lang": "mr",
        "tone": "Empathetic Modern Concierge",
        "text": "नमस्कार! पार्श्व डिजिटल ग्राहक सेवेत आपले स्वागत आहे. आज मी आपल्या खात्याविषयी किंवा प्रवासाविषयी कशी मदत करू शकते?",
        "file": "output/final_female_siya_concierge.wav"
    },

    # =========================================================================
    # ♂️ MALE VOICES (3 DISTINCT TONES)
    # =========================================================================
    {
        "gender": "Male",
        "voice": "karan",
        "lang": "hi",
        "tone": "Warm & Conversational Storyteller",
        "text": "जिन्दगी की इस भागदौड़ में, कभी-कभी ठहर कर अपनों के साथ दो पल सुकून के बिताना ही सबसे बड़ी दौलत है।",
        "file": "output/final_male_karan_warm_storyteller.wav"
    },
    {
        "gender": "Male",
        "voice": "daksh",
        "lang": "hi",
        "tone": "Punchy Commercial & Radio Broadcaster",
        "text": "और ये गेंद हवा में, सीधे बाउंड्री के पार छह रन के लिए! स्टेडियम में दर्शकों का ज़बरदस्त रोमांच!",
        "file": "output/final_male_daksh_punchy_commercial.wav"
    },
    {
        "gender": "Male",
        "voice": "reyansh",
        "lang": "en",
        "tone": "Executive Corporate Leader",
        "text": "Good morning. Our third-quarter financial results demonstrate accelerated enterprise adoption and record operating margins.",
        "file": "output/final_male_reyansh_executive_leader.wav"
    }
]

print("\n" + "=" * 80)
print("   SYNTHESIZING FINAL 8 MULTI-TONE SHOWCASE SAMPLES")
print("=" * 80)

for s in showcases:
    g = s["gender"]
    v = s["voice"]
    l = s["lang"]
    tone = s["tone"]
    t = s["text"]
    f = os.path.join(CURRENT_DIR, s["file"])

    icon = "[FEMALE]" if g == "Female" else "[MALE]"
    print(f"\n[*] Generating {icon} {v.upper()} ({tone}) in {l.upper()}...")
    res = engine.synthesize_to_file(text=t, voice=v, lang=l, output_path=f)
    print(f"    [+] Saved -> {s['file']}")
    print(f"    [+] Audio Duration: {res['duration']}s | RTF: {res['real_time_factor']} ({res['speed_multiplier']}x realtime)")

print("\n" + "=" * 80)
print("   FINISHED GENERATING ALL 8 FINAL VOICE SAMPLES!")
print("=" * 80)
