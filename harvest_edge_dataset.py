import os
import sys
import io
import asyncio
import zipfile
import soundfile as sf
import edge_tts

# Ensure UTF-8 output on Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(CURRENT_DIR, "dataset")
WAVS_DIR = os.path.join(DATASET_DIR, "edge_train_wavs")
METADATA_CSV = os.path.join(DATASET_DIR, "edge_metadata.csv")
ZIP_OUTPUT = os.path.join(DATASET_DIR, "appa_dataset_24k.zip")

os.makedirs(WAVS_DIR, exist_ok=True)

# 100% Free Edge Neural Voices (Studio 24kHz, Zero API Key)
VOICE_MAP = {
    "en": "en-IN-PrabhatNeural",  # Indian English Natural Male
    "hi": "hi-IN-MadhurNeural",   # Hindi Expressive Natural Male
    "mr": "mr-IN-ManoharNeural",  # Marathi Fluent Natural Male
}

# Carefully curated phonetically diverse sentences across EN, HI, MR
DATASET_ENTRIES = [
    # ================= ENGLISH (Indian Natural) =================
    ("en", "Welcome to Appa voice assistant, your intelligent partner."),
    ("en", "Good morning! The weather today is sunny with a light breeze."),
    ("en", "Please check your notifications for the latest market update."),
    ("en", "Artificial intelligence is transforming how we communicate every day."),
    ("en", "How can I help you today with your schedule and appointments?"),
    ("en", "The conference will start promptly at ten o'clock tomorrow morning."),
    ("en", "Technology should be simple, intuitive, and accessible to everyone."),
    ("en", "Your battery level is currently at eighty-five percent."),
    ("en", "The quick brown fox jumps over the lazy dog near the river bank."),
    ("en", "Let's review the financial report before the executive meeting."),
    ("en", "Success comes from consistent effort, discipline, and dedication."),
    ("en", "Could you please confirm the transaction details before proceeding?"),
    ("en", "India is known for its incredible cultural diversity and vibrant heritage."),
    ("en", "Please remember to drink enough water and stay hydrated throughout the day."),
    ("en", "Our team has successfully completed the milestone ahead of schedule."),
    ("en", "Innovation distinguishes between a leader and a follower in business."),
    ("en", "The agricultural market prices have shown positive growth this week."),
    ("en", "Stay focused on your goals, and keep moving forward with confidence."),
    ("en", "Smart voice assistants are making daily tasks faster and more convenient."),
    ("en", "Thank you for using our service. Have a wonderful and productive day ahead!"),
    ("en", "Can you explain how this new feature works in detail?"),
    ("en", "Please ensure all safety protocols are followed in the workspace."),
    ("en", "The temperature in New Delhi is twenty-eight degrees Celsius."),
    ("en", "Knowledge is power, but practice makes it impactful."),
    ("en", "Voice synthesis technology is evolving at an extraordinary pace."),

    # ================= HINDI (Expressive Natural) =================
    ("hi", "नमस्ते! आप्पा वॉइस असिस्टेंट में आपका हार्दिक स्वागत है।"),
    ("hi", "आज का मौसम बहुत सुहावना है और हल्की हवा चल रही है।"),
    ("hi", "कृषि और व्यापार से जुड़ी हर नई जानकारी के लिए मैं तैयार हूँ।"),
    ("hi", "कड़ी मेहनत और सही दिशा ही सफलता का मूल मंत्र है।"),
    ("hi", "कृपया अपना संदेश बोलें, मैं इसे तुरंत नोट कर लूँगा।"),
    ("hi", "आज के समाचार और ताज़ा जानकारी के लिए आप मुझसे पूछ सकते हैं।"),
    ("hi", "सफलता उन्हीं को मिलती है जो लगातार प्रयास करते रहते हैं।"),
    ("hi", "भारत की संस्कृति और विविधता पूरे विश्व में प्रसिद्ध है।"),
    ("hi", "तकनीक का सही उपयोग हमारे जीवन को बहुत आसान बना देता है।"),
    ("hi", "बाजार में आज गेहूं और सोयाबीन के दामों में स्थिरता देखी गई है।"),
    ("hi", "अपने स्वास्थ्य का ध्यान रखें और भरपूर पानी पिएं।"),
    ("hi", "नया दिन आपके लिए नई ऊर्जा और सफलता लेकर आए।"),
    ("hi", "आर्टिफिशियल इंटेलिजेंस आज हर क्षेत्र में क्रांति ला रहा है।"),
    ("hi", "क्या आप आज के कार्यक्रमों की सूची देखना चाहते हैं?"),
    ("hi", "धैर्य और आत्मविश्वास से हर कठिन काम आसान हो जाता है।"),
    ("hi", "समय बहुत मूल्यवान है, इसका सदुपयोग करना बेहद ज़रूरी है।"),
    ("hi", "आधुनिक तकनीक से अब खेती में अधिक मुनाफा कमाया जा सकता है।"),
    ("hi", "आपके सभी प्रश्नों के उत्तर देने के लिए मैं हमेशा उपस्थित हूँ।"),
    ("hi", "शिक्षा ही वह माध्यम है जिससे समाज में सकारात्मक बदलाव आता है।"),
    ("hi", "धन्यवाद, आपका दिन शुभ और अत्यंत मंगलमय हो।"),
    ("hi", "क्या आप मुझे आज की मुख्य खबरें संक्षेप में बता सकते हैं?"),
    ("hi", "सही समय पर सही निर्णय लेना ही बुद्धिमानी की पहचान है।"),
    ("hi", "प्रकृति के संतुलन को बनाए रखने के लिए पेड़ लगाना आवश्यक है।"),
    ("hi", "डिजिटल युग में नई चीजें सीखना बहुत आसान हो गया है।"),
    ("hi", "मुस्कुराते रहिए और सकारात्मक ऊर्जा के साथ आगे बढ़िए।"),

    # ================= MARATHI (Fluent Natural) =================
    ("mr", "नमस्कार! आप्पा व्हॉइस असिस्टंट मध्ये आपले सहर्ष स्वागत आहे."),
    ("mr", "शुभ सकाळ! आजचे हवामान अतिशय आल्हाददायक आणि शांत आहे."),
    ("mr", "शेती, व्यापार आणि बाजारभावाची अचूक माहिती मिळवण्यासाठी मी सदैव तत्पर आहे."),
    ("mr", "कष्ट आणि योग्य नियोजनाने शेतीत भरघोस यश मिळवता येते."),
    ("mr", "कृपया आपला प्रश्न विचारा, मी नक्कीच आपले योग्य मार्गदर्शन करेन."),
    ("mr", "आजच्या कृषी वार्ता आणि चालू घडामोडींमध्ये आपले स्वागत आहे."),
    ("mr", "सातत्य आणि प्रामाणिक प्रयत्न हेच प्रगतीचे खरे रहस्य आहे."),
    ("mr", "महाराष्ट्राची संस्कृती आणि संतांची परंपरा खूप समृद्ध आहे."),
    ("mr", "आधुनिक तंत्रज्ञानाचा योग्य वापर जीवनाला नवी दिशा देतो."),
    ("mr", "बाजार समितीमध्ये आज सोयाबीन आणि कपाशीचे दर स्थिर आहेत."),
    ("mr", "आपल्या आरोग्याची काळजी घ्या आणि वेळेवर पाणी पिण्याची सवय ठेवा."),
    ("mr", "नवीन दिवस आपल्यासाठी सुख, समृद्धी आणि आनंद घेऊन येवो."),
    ("mr", "कृत्रिम बुद्धिमत्ता आता दैनंदिन कामांमध्ये मोठी मदत करत आहे."),
    ("mr", "आपल्याला आजच्या महत्त्वाच्या कामांची आठवण करून देऊ का?"),
    ("mr", "संयमाने आणि आत्मविश्वासाने कोणत्याही संकटावर मात करता येते."),
    ("mr", "वेळेचे मोल ओळखून कामाचे योग्य नियोजन करणे अत्यंत गरजेचे आहे."),
    ("mr", "ठिबक सिंचन आणि आधुनिक खतांच्या वापरामुळे उत्पादनात मोठी वाढ होते."),
    ("mr", "आपल्या शेताची आणि पिकांची काळजी घेण्यासाठी मी नेहमी आपल्या सोबत आहे."),
    ("mr", "ज्ञानाची भूक आणि शिकण्याची जिद्द आपल्याला नेहमी पुढे नेते."),
    ("mr", "धन्यवाद, आपला आजचा दिवस अतिशय आनंददायी आणि यशस्वी जावो!"),
    ("mr", "आजच्या हवामानाचा अंदाज काय आहे ते कृपया मला सांगा."),
    ("mr", "योग्य वेळी घेतलेला योग्य निर्णय हाच यशाचा खरा मार्ग दाखवतो."),
    ("mr", "जमिनीची सुपीकता टिकवण्यासाठी सेंद्रिय खतांचा वापर वाढवा."),
    ("mr", "स्मार्ट तंत्रज्ञानामुळे आज कामे अधिक जलद आणि सोपी झाली आहेत."),
    ("mr", "आनंदी राहा आणि सकारात्मक विचारांनी नव्या दिवसाची सुरुवात करा.")
]


async def synthesize_sentence(idx: int, lang: str, text: str):
    """Synthesizes high-fidelity 24kHz audio via edge-tts (No API Key)."""
    voice = VOICE_MAP[lang]
    wav_filename = f"appa_{lang}_{idx:03d}.wav"
    wav_path = os.path.join(WAVS_DIR, wav_filename)

    # Skip if already exists and valid
    if os.path.exists(wav_path) and os.path.getsize(wav_path) > 10000:
        return wav_filename, lang, text

    comm = edge_tts.Communicate(text, voice)
    mp3_chunks = []
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            mp3_chunks.append(chunk["data"])

    raw_mp3 = b"".join(mp3_chunks)
    if not raw_mp3:
        raise RuntimeError(f"No audio returned for {wav_filename}")

    # Decode and save as pristine 24,000 Hz Mono WAV
    audio_data, sr = sf.read(io.BytesIO(raw_mp3))
    if audio_data.ndim > 1:
        audio_data = audio_data.mean(axis=1)

    # Ensure 24kHz
    if sr != 24000:
        import scipy.signal as sig
        num_target = int(len(audio_data) * 24000 / sr)
        audio_data = sig.resample(audio_data, num_target)
        sr = 24000

    sf.write(wav_path, audio_data.astype("float32"), 24000, subtype="PCM_16")
    return wav_filename, lang, text


async def main():
    print("=" * 70)
    print("   APPA-TTS MULTI-LINGUAL DATASET HARVESTER (ZERO API KEY)")
    print("   Languages: English (en), Hindi (hi), Marathi (mr)")
    print("   Target Quality: 24,000 Hz Studio Mono WAV")
    print("=" * 70)

    rows = []
    total = len(DATASET_ENTRIES)
    print(f"[*] Starting synthesis for {total} rich multi-lingual sentences...")

    for i, (lang, text) in enumerate(DATASET_ENTRIES):
        try:
            fn, l, t = await synthesize_sentence(i, lang, text)
            rows.append(f"{fn}|{l}|{t}")
            print(f"  [{i+1:03d}/{total}] [{l.upper()}] Generated: {fn}")
        except Exception as e:
            print(f"  [ERROR] Failed on #{i} ({lang}): {e}")

    # Write metadata.csv
    with open(METADATA_CSV, "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")
    print(f"\n[+] Metadata written to: {METADATA_CSV} ({len(rows)} samples)")

    # Zip dataset for Google Drive
    print(f"[*] Packaging dataset into {ZIP_OUTPUT} for Google Drive...")
    with zipfile.ZipFile(ZIP_OUTPUT, "w", zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(METADATA_CSV, arcname="metadata.csv")
        for fn, _, _ in [r.split("|") for r in rows]:
            wp = os.path.join(WAVS_DIR, fn)
            if os.path.exists(wp):
                zipf.write(wp, arcname=f"wavs/{fn}")

    size_mb = os.path.getsize(ZIP_OUTPUT) / (1024 * 1024)
    print(f"[SUCCESS] Dataset ready! File: {ZIP_OUTPUT} ({size_mb:.2f} MB)")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
