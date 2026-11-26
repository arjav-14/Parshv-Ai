"""
Generate audio showcases comparing distinct Male and Female voice tones in Parshv AI.
Outputs high-fidelity 24kHz HD studio WAV files to output/
"""

import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

# UTF-8 encoding for console output on Windows
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from parshv_engine import ParshvProductionEngine

engine = ParshvProductionEngine()

showcase_suite = [
    # -------------------------------------------------------------
    # ♀️ FEMALE VOICES (7 DISTINCT TONES)
    # -------------------------------------------------------------
    {
        "gender": "Female",
        "voice": "vani",
        "lang": "en",
        "tone": "Studio Broadcast HD Narrator",
        "text": "Welcome to Parshv AI. Delivering studio broadcast voice intelligence with pristine acoustic clarity.",
        "file": "output/female_vani_studio_broadcast.wav"
    },
    {
        "gender": "Female",
        "voice": "kavya",
        "lang": "hi",
        "tone": "Warm & Expressive Storyteller",
        "text": "एक समय की बात है, पहाड़ों के बीच एक सुंदर सा गाँव बसा हुआ था, जहाँ हर शाम कहानियों की महफ़िल सजती थी।",
        "file": "output/female_kavya_warm_storyteller.wav"
    },
    {
        "gender": "Female",
        "voice": "swara",
        "lang": "mr",
        "tone": "Melodic & Sweet Native",
        "text": "सह्याद्रीच्या कुशीत वसलेलं सुंदर गाव, आणि तिथे वाहणाऱ्या स्वच्छ पाण्याच्या पाटाची ही मनमोहक गोष्ट.",
        "file": "output/female_swara_melodic_native.wav"
    },
    {
        "gender": "Female",
        "voice": "meera",
        "lang": "hi",
        "tone": "Serene & Spiritual Wellness",
        "text": "अपनी आँखें धीरे से बंद करें, एक गहरी और शांत साँस लें, और अपने मन को पूरी तरह शांत होने दें।",
        "file": "output/female_meera_serene_wellness.wav"
    },
    {
        "gender": "Female",
        "voice": "isha",
        "lang": "hi",
        "tone": "Playful & Vibrant Creator",
        "text": "अरे वाह! आज का दिन तो बहुत ही मज़ेदार होने वाला है, चलो मिलकर कुछ नया और रोमांचक करते हैं!",
        "file": "output/female_isha_playful_vibrant.wav"
    },
    {
        "gender": "Female",
        "voice": "tanvi",
        "lang": "mr",
        "tone": "Crisp & Formal Academic",
        "text": "पुणे विद्यापीठाच्या नवीन शैक्षणिक धोरणानुसार, विज्ञान व तंत्रज्ञानाचा अभ्यासक्रम आधुनिक स्वरूपात उपलब्ध आहे.",
        "file": "output/female_tanvi_formal_academic.wav"
    },
    {
        "gender": "Female",
        "voice": "riddhi",
        "lang": "en",
        "tone": "Empathetic Corporate Concierge",
        "text": "Thank you for calling Parshv Wealth Management. I will be delighted to guide you through your account portfolio.",
        "file": "output/female_riddhi_empathetic_concierge.wav"
    },

    # -------------------------------------------------------------
    # ♂️ MALE VOICES (7 DISTINCT TONES)
    # -------------------------------------------------------------
    {
        "gender": "Male",
        "voice": "samar",
        "lang": "mr",
        "tone": "Deep Resonant Baritone & Regional Authority",
        "text": "नमस्कार शेतकरी बांधवांनो! आजच्या बाजारभावाची आणि हवामानाची ताजी माहिती थेट तुमच्या सेवेत.",
        "file": "output/male_samar_deep_baritone.wav"
    },
    {
        "gender": "Male",
        "voice": "dev",
        "lang": "en",
        "tone": "Executive Corporate Leader",
        "text": "Good morning. Our annual growth numbers reflect strong enterprise adoption and accelerated revenue across all sectors.",
        "file": "output/male_dev_executive_leader.wav"
    },
    {
        "gender": "Male",
        "voice": "aarav",
        "lang": "hi",
        "tone": "Urban Conversational Assistant",
        "text": "नमस्ते! मैं आपका डिजिटल वॉइस असिस्टेंट हूँ। बताइए, आज मैं आपके कौन से काम आसान कर सकता हूँ?",
        "file": "output/male_aarav_conversational_assistant.wav"
    },
    {
        "gender": "Male",
        "voice": "kabir",
        "lang": "hi",
        "tone": "Warm & Reflective Literary Storyteller",
        "text": "ज़िंदगी की इस भागदौड़ में, कभी-कभी ठहर कर अपनों के साथ दो पल सुकून के बिताना ही सबसे बड़ी दौलत है।",
        "file": "output/male_kabir_warm_reflective.wav"
    },
    {
        "gender": "Male",
        "voice": "rohan",
        "lang": "hi",
        "tone": "Punchy Commercial & Sports Broadcaster",
        "text": "और ये शानदार छक्का! दर्शकों में ज़बरदस्त उत्साह, मैच अब अपने सबसे रोमांचक मोड़ पर पहुँच चुका है!",
        "file": "output/male_rohan_punchy_commercial.wav"
    },
    {
        "gender": "Male",
        "voice": "vikram",
        "lang": "mr",
        "tone": "Deep Cinematic Bass & Veteran Narrator",
        "text": "सह्याद्रीचे उत्तुंग कडे आणि छत्रपती शिवरायांचा देदिप्यमान इतिहास, महाराष्ट्राची अजरामर यशोगाथा सांगतो.",
        "file": "output/male_vikram_cinematic_bass.wav"
    },
    {
        "gender": "Male",
        "voice": "veer",
        "lang": "hi",
        "tone": "Inspiring & Dynamic Youthful Leader",
        "text": "सपनों को सच करने के लिए सिर्फ़ उम्मीद नहीं, अटूट हौसले और कड़ी मेहनत की ज़रूरत होती है। आगे बढ़ो!",
        "file": "output/male_veer_inspiring_leader.wav"
    }
]

print("\n" + "=" * 80)
print("   GENERATING 14 DISTINCT MALE & FEMALE TONE SHOWCASE SAMPLES")
print("=" * 80)

for item in showcase_suite:
    g = item["gender"]
    v = item["voice"]
    l = item["lang"]
    tone = item["tone"]
    t = item["text"]
    f = os.path.join(CURRENT_DIR, item["file"])

    icon = "♀️" if g == "Female" else "♂️"
    print(f"\n[*] Synthesizing [{icon} {g.upper()} | {v.upper()} ({tone}) - {l.upper()}]")
    res = engine.synthesize_to_file(text=t, voice=v, lang=l, output_path=f)
    print(f"    [+] Saved -> {item['file']}")
    print(f"    [+] Duration: {res['duration']}s | RTF: {res['real_time_factor']} ({res['speed_multiplier']}x realtime)")

print("\n" + "=" * 80)
print("   ✅ ALL 14 DISTINCT TONE SHOWCASE SAMPLES GENERATED SUCCESSFULLY!")
print("=" * 80)
