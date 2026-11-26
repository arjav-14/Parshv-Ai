"""
Dhvani AI — Generate Complete 16-Voice Showcase Catalog & Manifest in output/
Synthesizes authentic 24kHz HD studio audio samples for all 16 voices + translation demos.
"""

import os
import sys
import json
import torch
import soundfile as sf
import dhvani_engine
from dhvani_translate import translate_engine

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

def main():
    engine = dhvani_engine.DhvaniProductionEngine()
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output')
    os.makedirs(output_dir, exist_ok=True)

    voice_scripts = [
        # Marathi (5 Voices)
        {
            'id': 'samar',
            'num': '01',
            'name': 'Samar (समर)',
            'gender': 'Male',
            'lang': 'mr',
            'category': 'Rural & Advisory',
            'persona': 'Regional Authentic Baritone',
            'text': 'नमस्कार शेतकरी बांधवांनो! आज पुणे आणि नाशिक कृषी उत्पन्न बाजार समितीत कांद्याच्या दरात प्रति क्विंटल दोनशे रुपयांची तेजी नोंदवली गेली आहे.'
        },
        {
            'id': 'swara',
            'num': '02',
            'name': 'Swara (स्वरा)',
            'gender': 'Female',
            'lang': 'mr',
            'category': 'Storytelling & Literature',
            'persona': 'Melodic Marathi Storyteller',
            'text': 'नमस्कार! एका घनदाट जंगलात वाहणाऱ्या झुळझुळ ओढ्याकाठी, पक्ष्यांचा किलबिलाट निसर्गाचे एक अनोखे संगीत निर्माण करत होता.'
        },
        {
            'id': 'tanvi',
            'num': '03',
            'name': 'Tanvi (तन्वी)',
            'gender': 'Female',
            'lang': 'mr',
            'category': 'Formal & Academic',
            'persona': 'Puneri Formal & Academic',
            'text': 'नमस्कार, मी तन्वी. आजच्या महाराष्ट्र राज्य शैक्षणिक संशोधन व प्रशिक्षण परिषदेच्या अधिकृत अहवालामध्ये आपले स्वागत आहे.'
        },
        {
            'id': 'omkar',
            'num': '04',
            'name': 'Omkar (ओंकार)',
            'gender': 'Male',
            'lang': 'mr',
            'category': 'Rural Advisory & Health',
            'persona': 'Earthy & Reassuring Elder',
            'text': 'नमस्कार मित्रांनो, मी ओंकार. बदलत्या हवामानात आपल्या पिकांची आणि स्वतःच्या आरोग्याची कशी काळजी घ्यावी याबद्दल चर्चा करूया.'
        },
        {
            'id': 'vikram',
            'num': '05',
            'name': 'Vikram (विक्रम)',
            'gender': 'Male',
            'lang': 'mr',
            'category': 'Documentary & Epic',
            'persona': 'Dignified Narrative Epic',
            'text': 'सह्याद्रीच्या उत्तुंग कड्यातून गर्जणारा इतिहास, शिवछत्रपतींच्या अफाट शौर्याची आणि स्वराज्याच्या बलिदानाची अमर गाथा सांगतो.'
        },

        # Hindi (6 Voices)
        {
            'id': 'kavya',
            'num': '06',
            'name': 'Kavya (काव्या)',
            'gender': 'Female',
            'lang': 'hi',
            'category': 'Conversational & IVR',
            'persona': 'Warm Conversational Narrator',
            'text': 'नमस्ते! ध्वनि बैंकिंग सेवा में आपका स्वागत है। आपके बचत खाते का विवरण आपके पंजीकृत मोबाइल नंबर पर भेज दिया गया है।'
        },
        {
            'id': 'aarav',
            'num': '07',
            'name': 'Aarav (आरव)',
            'gender': 'Male',
            'lang': 'hi',
            'category': 'Smart Assistant & Tech',
            'persona': 'Dynamic Digital Assistant',
            'text': 'नमस्ते! मैं आरव। आपकी अगली फ्लाइट का समय शाम छह बजकर तीस मिनट पर टर्मिनल तीन से निर्धारित किया गया है।'
        },
        {
            'id': 'meera',
            'num': '08',
            'name': 'Meera (मीरा)',
            'gender': 'Female',
            'lang': 'hi',
            'category': 'Healthcare & Meditation',
            'persona': 'Soft & Empathetic Counselor',
            'text': 'नमस्ते, मैं मीरा। अपनी आँखें धीरे से बंद करें, एक गहरी और शांत सांस लें, और अपने पूरे शरीर को तनाव मुक्त होने दें।'
        },
        {
            'id': 'rohan',
            'num': '09',
            'name': 'Rohan (रोहन)',
            'gender': 'Male',
            'lang': 'hi',
            'category': 'Commercial Advertising & News',
            'persona': 'Authoritative Commercial Voice',
            'text': 'भारत और ऑस्ट्रेलिया के बीच खेले जा रहे फाइनल मुकाबले में भारतीय टीम ने शानदार प्रदर्शन करते हुए जीत हासिल की है!'
        },
        {
            'id': 'isha',
            'num': '10',
            'name': 'Isha (ईशा)',
            'gender': 'Female',
            'lang': 'hi',
            'category': 'Kids & Animation',
            'persona': 'Playful & Vibrant Creator',
            'text': 'अरे वाह दोस्तों! क्या आप जानते हैं कि तारों के पार एक जादुई दुनिया है जहाँ बादलों पर सुंदर परियाँ नाचती हैं?'
        },
        {
            'id': 'pooja',
            'num': '11',
            'name': 'Pooja (पूजा)',
            'gender': 'Female',
            'lang': 'hi',
            'category': 'Telecom & Delivery Alerts',
            'persona': 'Rapid Telecom Concierge',
            'text': 'नमस्ते, मैं पूजा। आपका ऑर्डर सफलतापूर्वक पैक हो चुका है और डिलीवरी पार्टनर पंद्रह मिनट में आपके पते पर पहुँचेगा।'
        },

        # English (5 Voices)
        {
            'id': 'vani',
            'num': '12',
            'name': 'Vani (वाणी)',
            'gender': 'Female',
            'lang': 'en',
            'category': 'Studio Broadcast Narration',
            'persona': 'Studio Broadcast Narrator',
            'text': 'Welcome to Dhvani AI. Delivering authentic studio-grade 24kHz neural speech synthesis for multilingual India.'
        },
        {
            'id': 'dev',
            'num': '13',
            'name': 'Dev (देव)',
            'gender': 'Male',
            'lang': 'en',
            'category': 'Enterprise Executive',
            'persona': 'Executive Corporate Narrator',
            'text': 'Good morning stakeholders. Today we present our fiscal roadmap, showcasing exponential growth in automated voice platforms.'
        },
        {
            'id': 'ananya',
            'num': '14',
            'name': 'Ananya (अनन्या)',
            'gender': 'Female',
            'lang': 'en',
            'category': 'Customer Concierge',
            'persona': 'Empathetic Multilingual Concierge',
            'text': 'Hello! I am Ananya. Whether you need booking assistance, hospitality guidance, or banking support, I am always here to help.'
        },
        {
            'id': 'arjun',
            'num': '15',
            'name': 'Arjun (अर्जुन)',
            'gender': 'Male',
            'lang': 'en',
            'category': 'SaaS & FinTech',
            'persona': 'Corporate Tech & FinTech Leader',
            'text': 'Hey team, Arjun here. Our modern API architecture delivers sub-120 millisecond streaming latency directly to edge microservices.'
        },
        {
            'id': 'rhea',
            'num': '16',
            'name': 'Rhea (रिया)',
            'gender': 'Female',
            'lang': 'en',
            'category': 'Lifestyle & Travel',
            'persona': 'Modern Metro Lifestyle Voice',
            'text': 'Welcome to the vibrant streets of Mumbai! From heritage architecture in Colaba to seaside cafes at Bandra, let us explore.'
        }
    ]

    manifest = []
    print("=" * 70)
    print("   GENERATING 16 PROPRIETARY VOICE SHOWCASES IN output/ DIRECTORY")
    print("=" * 70)

    for item in voice_scripts:
        v_id = item['id']
        v_num = item['num']
        v_lang = item['lang']
        v_text = item['text']

        # 1. Standard showcase filename (loaded by web portal audio tags)
        std_filename = f"dhvani_showcase_{v_id}.wav"
        std_path = os.path.join(output_dir, std_filename)

        # 2. Descriptive filename for clear catalog organization
        safe_cat = item['category'].lower().replace(' ', '_').replace('&', 'and').replace('/', '_')
        desc_filename = f"voice_{v_num}_{v_id}_{v_lang}_{safe_cat}.wav"
        desc_path = os.path.join(output_dir, desc_filename)

        # High-definition 24kHz synthesis directly to file
        res_info = engine.synthesize_to_file(text=v_text, voice=v_id, lang=v_lang, output_path=desc_path, speed=1.0)

        # Also create copy for standard showcase
        import shutil
        shutil.copyfile(desc_path, std_path)

        duration_sec = res_info['duration']
        size_kb = round(os.path.getsize(desc_path) / 1024.0, 1)

        print(f"[{v_num}/16] {v_id.upper()} ({v_lang}) -> {desc_filename} ({duration_sec}s | {size_kb} KB)")

        manifest.append({
            'index': int(v_num),
            'id': v_id,
            'name': item['name'],
            'language': v_lang,
            'gender': item['gender'],
            'category': item['category'],
            'persona': item['persona'],
            'duration_seconds': duration_sec,
            'sample_rate': 24000,
            'channels': 1,
            'format': 'WAV (16-bit PCM)',
            'descriptive_filename': desc_filename,
            'standard_filename': std_filename,
            'sample_text': v_text
        })

    # Generate 2 Translation Round-Trip voice demos
    print("\n[*] Synthesizing Neural Translation round-trip demos in output/...")
    # English -> Marathi -> Spoken by Samar
    en_1 = "Welcome to our agricultural advisory portal. Today we will monitor market commodity prices."
    tr_mr = translate_engine.translate(en_1, source_lang='en', target_lang='mr')
    path_tr_mr = os.path.join(output_dir, "pipeline_translation_en_to_mr_samar.wav")
    engine.synthesize_to_file(text=tr_mr['translated_text'], voice='samar', lang='mr', output_path=path_tr_mr, speed=1.0)
    print(f"[+] pipeline_translation_en_to_mr_samar.wav created")

    # English -> Hindi -> Spoken by Kavya
    en_2 = "Your appointment has been confirmed with our customer support specialist."
    tr_hi = translate_engine.translate(en_2, source_lang='en', target_lang='hi')
    path_tr_hi = os.path.join(output_dir, "pipeline_translation_en_to_hi_kavya.wav")
    engine.synthesize_to_file(text=tr_hi['translated_text'], voice='kavya', lang='hi', output_path=path_tr_hi, speed=1.0)
    print(f"[+] pipeline_translation_en_to_hi_kavya.wav created")

    # Save JSON manifest
    manifest_path = os.path.join(output_dir, 'VOICE_MANIFEST.json')
    with open(manifest_path, 'w', encoding='utf-8') as f:
        json.dump({'total_voices': len(manifest), 'sample_rate': 24000, 'voices': manifest}, f, ensure_ascii=False, indent=2)

    # Save Markdown catalog
    md_path = os.path.join(output_dir, 'VOICE_CATALOG_SUMMARY.md')
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write("# Dhvani AI — Complete 16-Voice Output Catalog\n\n")
        f.write("All audio files are rendered in **24,000 Hz, 16-bit Mono PCM WAV** format.\n\n")
        f.write("| # | Voice Name | Language | Gender | Category | Duration | Filename |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n")
        for m in manifest:
            f.write(f"| {m['index']:02d} | **{m['name']}** | {m['language'].upper()} | {m['gender']} | {m['category']} | {m['duration_seconds']}s | `{m['descriptive_filename']}` |\n")
        f.write("\n### End-to-End Pipeline Demos\n")
        f.write("- `pipeline_translation_en_to_mr_samar.wav`: English text translated to Marathi and spoken by Samar (24kHz).\n")
        f.write("- `pipeline_translation_en_to_hi_kavya.wav`: English text translated to Hindi and spoken by Kavya (24kHz).\n")

    print(f"\n[DONE] Manifests written to:\n - {manifest_path}\n - {md_path}")

if __name__ == '__main__':
    main()
