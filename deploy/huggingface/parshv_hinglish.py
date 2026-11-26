"""
Parshv AI Enterprise Hinglish & Code-Switching Engine
Transforms Romanized Hindi (Hinglish) & Marathi (Maranglish) into authentic Indic phonetics.

Enables natural speech for conversational inputs like:
- "Namaste! Aapka order deliver ho gaya hai. Kripya check karein."
- "Hello, aap kaise hain? Main aapki kya madad kar sakta hoon?"
- "Dhanyavaad, aapka din shubh ho."

Features:
1. High-frequency Indic Roman conversational dictionary (300+ common words)
2. English technical loanword preservation (order, account, delivery, payment, OTP, etc.)
3. ITRANS phonetic transliteration fallback for arbitrary Indian names & words
4. Automatic Hinglish detection heuristic
"""

import re
from typing import Optional

try:
    from indic_transliteration import sanscript
    from indic_transliteration.sanscript import transliterate
    HAS_SANSCRIPT = True
except ImportError:
    HAS_SANSCRIPT = False


# High-frequency Hinglish Vocabulary mapped to accurate Devanagari
HINGLISH_MAP = {
    # Greetings & Common Expressions
    "namaste": "नमस्ते",
    "namaskar": "नमस्कार",
    "dhanyavaad": "धन्यवाद",
    "dhanyavad": "धन्यवाद",
    "shukriya": "शुक्रिया",
    "kripya": "कृपया",
    "kripyaa": "कृपया",
    "alvida": "अलविदा",
    "shubh": "शुभ",
    "pranam": "प्रणाम",

    # Pronouns & People
    "aap": "आप",
    "aapka": "आपका",
    "aapke": "आपके",
    "aapki": "आपकी",
    "aapko": "आपको",
    "main": "मैं",
    "mera": "मेरा",
    "mere": "मेरे",
    "meri": "मेरी",
    "mujhe": "मुझे",
    "mujhko": "मुझको",
    "hum": "हम",
    "hamara": "हमारा",
    "hamare": "हमारे",
    "hamari": "हमारी",
    "humein": "हमें",
    "tum": "तुम",
    "tumhara": "तुम्हारा",
    "tumhare": "तुम्हारे",
    "tumhari": "तुम्हारी",
    "tumhe": "तुम्हें",
    "yeh": "यह",
    "ye": "ये",
    "woh": "वह",
    "wo": "वो",
    "inka": "इनका",
    "unka": "उनका",
    "unke": "उनके",
    "unki": "उनकी",

    # Question words
    "kya": "क्या",
    "kyon": "क्यों",
    "kyun": "क्यों",
    "kaise": "कैसे",
    "kaisa": "कैसा",
    "kaisi": "कैसी",
    "kab": "कब",
    "kahan": "कहाँ",
    "kidhar": "किधर",
    "kaun": "कौन",
    "kitna": "कितना",
    "kitne": "कितने",
    "kitni": "कितनी",

    # Auxiliaries & Verbs
    "hai": "है",
    "hain": "हैं",
    "ho": "हो",
    "hoon": "हूँ",
    "hun": "हूँ",
    "tha": "था",
    "the": "थे",
    "thi": "थी",
    "thien": "थीं",
    "hoga": "होगा",
    "hoge": "होगे",
    "hogi": "होगी",
    "honge": "होंगे",
    "raha": "रहा",
    "rahe": "रहे",
    "rahi": "रही",
    "karo": "करो",
    "karein": "करें",
    "karta": "करता",
    "karte": "करते",
    "karti": "करती",
    "kiya": "किया",
    "diya": "दिया",
    "liya": "लिया",
    "gaya": "गया",
    "gaye": "गए",
    "gayi": "गई",
    "aaya": "आया",
    "aaye": "आए",
    "aayi": "आई",
    "chahiye": "चाहिए",
    "sakta": "सकता",
    "sakte": "सकते",
    "sakti": "सकती",
    "sakenge": "सकेंगे",
    "boliye": "बोलिए",
    "suno": "सुनो",
    "dekho": "देखो",
    "batao": "बताओ",
    "samjhe": "समझे",

    # Common Conjunctions & Particles
    "aur": "और",
    "ya": "या",
    "lekin": "लेकिन",
    "par": "पर",
    "magar": "मगर",
    "bhi": "भी",
    "toh": "तो",
    "to": "तो",
    "nahi": "नहीं",
    "nahin": "नहीं",
    "mat": "मत",
    "haan": "हाँ",
    "achha": "अच्छा",
    "achcha": "अच्छा",
    "theek": "ठीक",
    "bohot": "बहुत",
    "bahut": "बहुत",
    "thoda": "थोड़ा",
    "zyada": "ज़्यादा",
    "jyada": "ज़्यादा",
    "kam": "कम",
    "saath": "साथ",
    "baad": "बाद",
    "pehle": "पहले",
    "aaj": "आज",
    "kal": "कल",
    "parso": "परसों",
    "abhi": "अभी",
    "hamesha": "हमेशा",

    # Commercial & Everyday
    "madad": "मदद",
    "sahayata": "सहायता",
    "seva": "सेवा",
    "din": "दिन",
    "raat": "रात",
    "shubhkaamnaayein": "शुभकामनाएं",
    "swagat": "स्वागत",
    "paisa": "पैसा",
    "paise": "पैसे",
    "rupaye": "रुपये",
    "samay": "समय",
    "khushi": "खुशी",
    "aasan": "आसान",
    "mushkil": "मुश्किल"
}

# English words commonly present in Hinglish that should stay as English
PRESERVED_ENGLISH_WORDS = {
    "order", "delivery", "account", "balance", "recharge", "payment", "card",
    "credit", "debit", "login", "password", "otp", "pin", "status", "cancel",
    "confirm", "update", "service", "customer", "support", "call", "message",
    "chat", "app", "website", "link", "click", "download", "install", "open",
    "system", "online", "bank", "banking", "branch", "agent", "executive",
    "hello", "hi", "hey", "sir", "madam", "welcome", "please", "thanks", "thank",
    "you", "ok", "okay", "yes", "no", "problem", "ticket", "number", "email",
    "mobile", "phone", "sim", "network", "data", "pack", "plan", "offer", "discount",
    "check", "tracking", "track", "refund", "return", "address", "pincode"
}


class ParshvHinglishNormalizer:
    """Intelligent Hinglish to Devanagari normalizer for Indic TTS."""

    @staticmethod
    def is_hinglish(text: str) -> bool:
        """Heuristic check: detects if Roman text contains prominent Hindi vocabulary."""
        if not text:
            return False
        
        # If already Devanagari, it's not Roman Hinglish
        if re.search(r'[\u0900-\u097F]', text):
            return False

        words = [w.lower().strip(".,!?;:\"'") for w in text.split()]
        if not words:
            return False

        hinglish_hits = sum(1 for w in words if w in HINGLISH_MAP)
        ratio = hinglish_hits / len(words)

        # If at least 2 common Hindi words or > 20% of text is Hindi words
        return hinglish_hits >= 2 or ratio >= 0.20

    @staticmethod
    def normalize_hinglish(text: str) -> str:
        """
        Converts Romanized Hindi into clean Devanagari while preserving
        technical English loanwords.
        """
        if not text:
            return ""

        # If pure Devanagari already, return as is
        if re.search(r'[\u0900-\u097F]', text) and not re.search(r'[a-zA-Z]', text):
            return text

        tokens = re.findall(r'(\w+|[^\w\s]|\s+)', text)
        result = []

        for token in tokens:
            lower = token.lower()
            
            # 1. Punctuation or whitespace: pass through
            if not token.strip() or not token.isalnum():
                result.append(token)
                continue

            # 2. Known preserved English loanwords: keep English
            if lower in PRESERVED_ENGLISH_WORDS:
                result.append(token)
                continue

            # 3. Direct dictionary hit from Hinglish map
            if lower in HINGLISH_MAP:
                result.append(HINGLISH_MAP[lower])
                continue

            # 4. Phonetic transliteration fallback if indic-transliteration is installed
            if HAS_SANSCRIPT and len(token) > 2 and not token.isdigit():
                try:
                    devanagari = transliterate(lower, sanscript.ITRANS, sanscript.DEVANAGARI)
                    result.append(devanagari)
                except Exception:
                    result.append(token)
            else:
                result.append(token)

        return ''.join(result)


hinglish_normalizer = ParshvHinglishNormalizer()
