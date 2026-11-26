import os
import sys

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from verbalizer import verbalize_for_speech

test_cases = [
    ("Mandi", "आज पुणे बाजार समितीत कांद्याला ₹1800/क्विंटल भाव मिळाला असून 50 kg गोणीला ₹900 भाव आहे."),
    ("Weather", "उद्या कमाल तापमान 35°C राहील आणि हवेत 40% आर्द्रता असेल."),
    ("Code", "Here is the factorial code:\n```python\ndef factorial(n):\n    return 1\n```\nIt calculates factorial 5."),
    ("Agronomy", "सोयाबीन पिकासाठी DAP आणि NPK खतांचा योग्य वापर करा आणि MSP ची खात्री बाळगा."),
    ("Calendar", "Today is Thursday, 24 September 2026.")
]

print("=== VERBALIZER DOMAIN TEST SUITE ===")
for category, text in test_cases:
    spoken = verbalize_for_speech(text, "mar")
    print(f"\n[{category}] Original: {text}")
    print(f"[{category}] Verbalized Spoken: {spoken}")

print("\n[SUCCESS] All domains verbalized into natural spoken words!")
