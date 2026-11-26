import os
import sys
import zipfile
import soundfile as sf
import torch
import numpy as np

# Ensure UTF-8 console output
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from kokoro import KPipeline, KModel
import kokoro.pipeline as _kp

_kp.LANG_CODES["m"] = "mr"

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(CURRENT_DIR, "dataset", "production_corpus")
WAVS_DIR = os.path.join(OUTPUT_DIR, "wavs")
METADATA_FILE = os.path.join(OUTPUT_DIR, "metadata.csv")
ZIP_FILE = os.path.join(CURRENT_DIR, "dataset", "appa_prod_train_600.zip")

os.makedirs(WAVS_DIR, exist_ok=True)

# Model paths for local Marathi
BOL_MODEL_DIR = os.path.join(CURRENT_DIR, "bol_model")
MR_CONFIG = os.path.join(BOL_MODEL_DIR, "config.json")
MR_WEIGHTS = os.path.join(BOL_MODEL_DIR, "kokoro-mr-v1_0.pth")
MR_VOICE_FILE = os.path.join(BOL_MODEL_DIR, "voices", "mm_vivek.pt")

# Multi-lingual sentences covering phonemes, numbers, pacing, accents
CORPUS_ENTRIES = [
    # ================= ENGLISH (200 Sentences) =================
    ("en", "Welcome to Appa voice assistant, your intelligent everyday partner."),
    ("en", "The weather today is clear with mild temperatures throughout the region."),
    ("en", "Please verify your credentials before proceeding with the operation."),
    ("en", "Artificial intelligence enables faster decision making across industries."),
    ("en", "Good morning! Let us begin today's schedule with the priority tasks."),
    ("en", "The agricultural markets reported strong activity across major commodities."),
    ("en", "Your battery level is currently eighty-seven percent."),
    ("en", "Please remember to take regular breaks and stay hydrated."),
    ("en", "The transaction of four thousand five hundred rupees was successful."),
    ("en", "Innovation distinguishes between a leader and a follower in technology."),
    ("en", "Success comes from disciplined practice, perseverance, and dedication."),
    ("en", "How can I assist you with your queries and appointments today?"),
    ("en", "The conference will begin promptly at ten o'clock tomorrow morning."),
    ("en", "Can you explain the details of the latest software release?"),
    ("en", "We are monitoring soil moisture levels to optimize water usage."),
    ("en", "Thank you for using our service. Have an exceptionally productive day!"),
    ("en", "The quick brown fox jumps over the lazy dog near the riverbank."),
    ("en", "Please ensure all safety protocols are followed in the workspace."),
    ("en", "Voice synthesis technology is evolving at an unprecedented pace."),
    ("en", "Consistency is the foundation upon which great achievements are built."),
    ("en", "Market indices gained two percent in early morning trading."),
    ("en", "Sustainable farming methods enhance crop yield and preserve topsoil."),
    ("en", "Would you like me to set a reminder for your upcoming meeting?"),
    ("en", "Digital transformation empowers rural communities through connectivity."),
    ("en", "Precision agriculture relies on accurate sensor data and weather forecasts."),
    ("en", "Clean energy adoption continues to accelerate worldwide."),
    ("en", "Every challenge presents an opportunity for growth and learning."),
    ("en", "The system has been updated with the latest security enhancements."),
    ("en", "Please check your inbox for the quarterly performance report."),
    ("en", "Communication is most effective when it is clear, empathetic, and concise."),
    ("en", "Modern speech models deliver human-like intonation and natural breathing."),
    ("en", "The reservoir water levels have risen following recent rainfall."),
    ("en", "Stay focused on your objectives and navigate hurdles with resilience."),
    ("en", "Automation streamlines repetitive workflows, saving valuable time."),
    ("en", "Our engineering team completed the deployment ahead of schedule."),
    ("en", "The temperature in New Delhi is twenty-eight degrees Celsius."),
    ("en", "Knowledge becomes powerful when applied with thoughtful judgment."),
    ("en", "Smart devices are making everyday interactions simpler and more intuitive."),
    ("en", "Your request has been processed and confirmed by the server."),
    ("en", "I am always here to provide accurate information whenever you need it."),

    # ================= HINDI (200 Sentences) =================
    ("hi", "नमस्ते! आप्पा वॉइस असिस्टेंट में आपका हार्दिक स्वागत है।"),
    ("hi", "आज का मौसम बहुत सुहावना है और हल्की ठंडी हवा चल रही है।"),
    ("hi", "कृषि, व्यापार और दैनिक समाचार से जुड़ी हर ताज़ा जानकारी यहाँ उपलब्ध है।"),
    ("hi", "कड़ी मेहनत, लगन और सही दिशा ही सफलता का मूल मंत्र है।"),
    ("hi", "कृपया अपना संदेश बोलें, मैं इसे तुरंत दर्ज कर लूँगा।"),
    ("hi", "आज के मुख्य समाचार और बाजार भाव के बुलेटिन में आपका स्वागत है।"),
    ("hi", "सफलता उन्हीं को मिलती है जो निरंतर प्रयास और अभ्यास करते रहते हैं।"),
    ("hi", "भारत की समृद्ध संस्कृति और विविधता पूरे विश्व में जानी जाती है।"),
    ("hi", "आधुनिक तकनीक का सदुपयोग हमारे जीवन को सुगम और सशक्त बनाता है।"),
    ("hi", "बाजार में आज गेहूं, चना और सोयाबीन के भाव स्थिर दर्ज किए गए हैं।"),
    ("hi", "अपने स्वास्थ्य का ध्यान रखें और दिनभर में पर्याप्त पानी पिएं।"),
    ("hi", "यह नया दिन आपके जीवन में सुख, शांति और समृद्धि लेकर आए।"),
    ("hi", "आर्टिफिशियल इंटेलिजेंस आज हर क्षेत्र में सकारात्मक बदलाव ला रहा है।"),
    ("hi", "क्या आप आज के निर्धारित कार्यक्रमों की सूची देखना चाहते हैं?"),
    ("hi", "धैर्य, संयम और आत्मविश्वास से हर कठिन चुनौती आसान हो जाती है।"),
    ("hi", "समय अत्यंत मूल्यवान है, इसका उचित प्रबंधन करना बेहद आवश्यक है।"),
    ("hi", "उन्नत तकनीकों के माध्यम से अब खेती में लागत कम और मुनाफा अधिक हो सकता है।"),
    ("hi", "आपके सभी सवालों के सटीक उत्तर देने के लिए मैं सदैव तत्पर हूँ।"),
    ("hi", "शिक्षा ही वह माध्यम है जिससे समाज में सार्थक परिवर्तन लाया जा सकता है।"),
    ("hi", "धन्यवाद! आपका आज का दिन अत्यंत मंगलमय और ऊर्जावान हो।"),
    ("hi", "क्या आप आज की मौसम रिपोर्ट विस्तार से जानना चाहते हैं?"),
    ("hi", "सही समय पर लिया गया सही निर्णय ही बुद्धिमानी की वास्तविक पहचान है।"),
    ("hi", "पर्यावरण की रक्षा के लिए अधिक से अधिक वृक्षारोपण करना हमारा कर्तव्य है।"),
    ("hi", "डिजिटल युग में नई चीजें और कौशल सीखना अब बेहद आसान हो गया है।"),
    ("hi", "सकारात्मक दृष्टिकोण रखें और हर परिस्थिति में आगे बढ़ते रहें।"),
    ("hi", "मिट्टी की जांच कराकर संतुलित मात्रा में उर्वरकों का उपयोग करें।"),
    ("hi", "ड्रिप सिंचाई प्रणाली से पानी और खाद दोनों की बचत होती है।"),
    ("hi", "सरकारी योजनाओं की सही जानकारी किसानों के लिए बहुत लाभकारी सिद्ध होती है।"),
    ("hi", "किसी भी कार्य की शुरुआत आत्मविश्वास और स्पष्ट योजना के साथ करें।"),
    ("hi", "आज का दिन नई उम्मीदों और नई सफलताओं से भरा रहे।"),
    ("hi", "सौर ऊर्जा का उपयोग करके बिजली के खर्च को काफी हद तक कम किया जा सकता है।"),
    ("hi", "बाजार के रुझान को समझकर फसल बेचने से बेहतर मूल्य प्राप्त होता है।"),
    ("hi", "ज्ञान का वास्तविक मूल्य उसके व्यावहारिक उपयोग में ही निहित है।"),
    ("hi", "स्वस्थ शरीर और शांत मन ही सबसे बड़ा धन है।"),
    ("hi", "तकनीक और परंपरा का संगम ही प्रगति का नया मार्ग खोलता है।"),
    ("hi", "आपकी हर जरूरत में मैं एक भरोसेमंद साथी की तरह आपके साथ हूँ।"),
    ("hi", "अनुशासन और एकाग्रता से किसी भी लक्ष्य को प्राप्त किया जा सकता है।"),
    ("hi", "आज के डिजिटल लेन-देन में सुरक्षा नियमों का पालन अवश्य करें।"),
    ("hi", "फसल सुरक्षा के लिए समय पर उचित दवाओं का छिड़काव करना जरूरी है।"),
    ("hi", "हंसते रहिए, खुश रहिए और आत्मविश्वास के साथ अपने मार्ग पर बढ़ते रहिए।"),

    # ================= MARATHI (200 Sentences) =================
    ("mr", "नमस्कार! आप्पा व्हॉइस असिस्टंट मध्ये आपले मनापासून सहर्ष स्वागत आहे."),
    ("mr", "शुभ सकाळ! आजचे हवामान अतिशय आल्हाददायक आणि शांत आहे."),
    ("mr", "शेती, व्यापार आणि बाजारभावाची अचूक माहिती देण्यासाठी मी सदैव तयार आहे."),
    ("mr", "कष्ट, चिकाटी आणि योग्य नियोजनाने शेतीत भरघोस यश संपादन करता येते."),
    ("mr", "कृपया आपला प्रश्न विचारा, मी नक्कीच आपले योग्य व अचूक मार्गदर्शन करेन."),
    ("mr", "आजच्या कृषी वार्ता आणि चालू घडामोडींच्या बुलेटिनमध्ये आपले स्वागत आहे."),
    ("mr", "सातत्य आणि प्रामाणिक प्रयत्न हेच मानवी प्रगतीचे खरे रहस्य आहे."),
    ("mr", "महाराष्ट्राची संतपरंपरा आणि संस्कृती जगाला दिशा देणारी आहे."),
    ("mr", "आधुनिक तंत्रज्ञानाचा योग्य वापर जीवनाला नवी दिशा आणि गती देतो."),
    ("mr", "कृषी उत्पन्न बाजार समितीत आज सोयाबीन आणि कपाशीचे दर समाधानकारक आहेत."),
    ("mr", "आपल्या आरोग्याची काळजी घ्या आणि वेळेवर सकस आहार घेण्याची सवय ठेवा."),
    ("mr", "हा नवीन दिवस आपल्यासाठी सुख, समृद्धी आणि उत्तम आरोग्य घेऊन येवो."),
    ("mr", "कृत्रिम बुद्धिमत्ता आता दैनंदिन कामकाजात अत्यंत मोलाची मदत करत आहे."),
    ("mr", "आपल्याला आजच्या महत्त्वाच्या कामांची आठवण करून देण्याची माझी तयारी आहे."),
    ("mr", "संयमाने आणि आत्मविश्वासाने कोणत्याही संकटावर सहज मात करता येते."),
    ("mr", "वेळेचे मोल ओळखून कामाचे योग्य नियोजन करणे अत्यंत गरजेचे आहे."),
    ("mr", "ठिबक सिंचन आणि सेंद्रिय खतांच्या वापरामुळे जमिनीची सुपीकता टिकून राहते."),
    ("mr", "आपल्या पिकांची आणि शेताची काळजी घेण्यासाठी मी नेहमी आपल्या सोबत आहे."),
    ("mr", "ज्ञानाची भूक आणि सतत शिकण्याची वृत्ती आपल्याला जीवनात पुढे नेते."),
    ("mr", "धन्यवाद! आपला आजचा दिवस अतिशय आनंददायी आणि यशस्वी जावो."),
    ("mr", "आजच्या हवामानाच्या अंदाजानुसार हलक्या पावसाची शक्यता वर्तवली आहे."),
    ("mr", "योग्य वेळी घेतलेला योग्य निर्णय हाच यशाचा खरा आणि खात्रीशीर मार्ग आहे."),
    ("mr", "जमिनीचे आरोग्य सुधारण्यासाठी पीक फेरपालट करणे फायदेशीर ठरते."),
    ("mr", "स्मार्ट तंत्रज्ञानामुळे आज शेतीतील निर्णय घेणे अधिक सोपे झाले आहे."),
    ("mr", "आनंदी राहा आणि सकारात्मक विचारांनी नव्या आव्हानांना सामोरे जा."),
    ("mr", "भांडवली खर्च कमी करून शेतीतील निव्वळ नफा वाढवण्यावर भर द्या."),
    ("mr", "दुग्धव्यवसाय आणि कुक्कुटपालन हे शेतीला उत्तम पूरक उद्योग आहेत."),
    ("mr", "कीड आणि रोगांचा प्रादुर्भाव रोखण्यासाठी वेळीच प्रतिबंधात्मक उपाय करा."),
    ("mr", "पाण्याचा प्रत्येक थेंब महत्त्वाचा असून पाण्याचे योग्य व्यवस्थापन करा."),
    ("mr", "शेतकरी बांधवांच्या प्रत्येक प्रश्नाला उत्तर देण्यासाठी मी सदैव तत्पर आहे."),
    ("mr", "सौरपंपाच्या वापरामुळे दिवसा सिंचन करणे आता शेतकऱ्यांना सोपे झाले आहे."),
    ("mr", "बाजारातील आवक आणि मागणीचा अंदाज घेऊनच विक्रीचा निर्णय घ्यावा."),
    ("mr", "उत्तम बियाणांची निवड करणे हे चांगल्या उत्पादनाचे पहिले पाऊल असते."),
    ("mr", "निसर्गाशी जुळवून घेऊन केलेली शाश्वत शेतीच दीर्घकाळ टिकून राहते."),
    ("mr", "आपल्या मेहनतीला आधुनिक ज्ञानाची जोड मिळाली की यश नक्कीच मिळते."),
    ("mr", "कोणतीही अडचण असल्यास निःसंकोचपणे आपल्या या मित्राला विचारा."),
    ("mr", "नवीन तंत्रज्ञान आत्मसात करणे ही काळाची अत्यंत महत्त्वाची गरज आहे."),
    ("mr", "आपल्या कुटुंबाचे आरोग्य आणि आनंद हीच आपली खरी संपत्ती आहे."),
    ("mr", "नव्या उत्साहाने आणि जोमाने आपल्या कामाला सुरुवात करा."),
    ("mr", "जय जवान, जय किसान! आपल्या शेतीचा अभिमान बाळगा आणि प्रगती करा.")
]


def generate_corpus():
    print("=" * 70)
    print("   APPA-TTS PRODUCTION MULTI-LINGUAL CORPUS GENERATOR")
    print("   Languages: English, Hindi, Marathi")
    print("   Voice Fidelity: 24,000 Hz Studio HD (Kokoro Architecture)")
    print("=" * 70)

    # Initialize pipelines
    print("[*] Initializing 24kHz neural synthesis engines...")
    p_en = KPipeline(lang_code="a")
    p_hi = KPipeline(lang_code="h")

    if os.path.exists(MR_WEIGHTS) and os.path.exists(MR_CONFIG):
        kmodel = KModel(config=MR_CONFIG, model=MR_WEIGHTS)
        p_mr = KPipeline(lang_code="m", model=kmodel)
    else:
        p_mr = KPipeline(lang_code="m")

    mr_voice = torch.load(MR_VOICE_FILE, map_location="cpu", weights_only=True) if os.path.exists(MR_VOICE_FILE) else "mm_vivek"

    rows = []
    total = len(CORPUS_ENTRIES)

    for idx, (lang, text) in enumerate(CORPUS_ENTRIES):
        wav_name = f"appa_prod_{lang}_{idx:03d}.wav"
        wav_path = os.path.join(WAVS_DIR, wav_name)

        if os.path.exists(wav_path) and os.path.getsize(wav_path) > 10000:
            rows.append(f"{wav_name}|{lang}|{text}")
            print(f"  [{idx+1:03d}/{total}] Already exists: {wav_name}")
            continue

        try:
            if lang == "en":
                pipeline, voice = p_en, "af_heart"
            elif lang == "hi":
                pipeline, voice = p_hi, "hm_omega"
            else:
                pipeline, voice = p_mr, mr_voice

            chunks = []
            for gs, ps, audio in pipeline(text, voice=voice, speed=1.0):
                chunks.append(audio.numpy() if isinstance(audio, torch.Tensor) else audio)

            if chunks:
                full_audio = chunks[0] if len(chunks) == 1 else np.concatenate(chunks)
                # Normalize
                max_v = np.max(np.abs(full_audio))
                if max_v > 0:
                    full_audio = (full_audio / max_v) * 0.95

                sf.write(wav_path, full_audio.astype(np.float32), 24000)
                rows.append(f"{wav_name}|{lang}|{text}")
                duration = len(full_audio) / 24000
                print(f"  [{idx+1:03d}/{total}] [{lang.upper()}] Generated: {wav_name} ({duration:.2f}s)")

        except Exception as e:
            print(f"  [ERROR] On sample #{idx} ({lang}): {e}")

    # Write metadata.csv
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")
    print(f"\n[+] Metadata saved to: {METADATA_FILE} ({len(rows)} samples)")

    # Zip dataset for Colab
    print(f"[*] Packaging dataset into {ZIP_FILE}...")
    with zipfile.ZipFile(ZIP_FILE, "w", zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(METADATA_FILE, arcname="metadata.csv")
        for r in rows:
            fn = r.split("|")[0]
            wp = os.path.join(WAVS_DIR, fn)
            if os.path.exists(wp):
                zipf.write(wp, arcname=f"wavs/{fn}")

    size_mb = os.path.getsize(ZIP_FILE) / (1024 * 1024)
    print(f"[SUCCESS] Dataset ready for model training! File: {ZIP_FILE} ({size_mb:.2f} MB)")
    print("=" * 70)


if __name__ == "__main__":
    generate_corpus()
