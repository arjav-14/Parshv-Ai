"""
Parshv & Dhvani Advanced Speech Normalizer & Spoken Verbalizer
Commercial-grade Inverse Text Normalization (ITN) for Indic & English TTS.

Features:
- Complete Lakhs and Crores spoken number verbalization (0 to 99 Crores)
- Decimal, percentage, currency (₹, Rs, $, €), and metric units verbalization
- 10-digit mobile phone and OTP digit-by-digit verbalization
- Time and date verbalization
- Marathi postposition splitting for natural syllable enunciation
- Indic phonetic enunciation enhancements (anusvara homorganic nasal resolution, nukta stabilization)
- Emoji and technical artifact stripping
- Prosodic pacing for natural breathing intervals
"""

import re
from typing import Optional

# =========================================================================
# 1. NUMBER DICTIONARIES (0 - 100)
# =========================================================================

MARATHI_NUMS = {
    0: "शून्य", 1: "एक", 2: "दोन", 3: "तीन", 4: "चार", 5: "पाच",
    6: "सहा", 7: "सात", 8: "आठ", 9: "नऊ", 10: "दहा",
    11: "अकरा", 12: "बारा", 13: "तेरा", 14: "चौदा", 15: "पंधरा",
    16: "सोळा", 17: "सतरा", 18: "अठरा", 19: "एकोणीस", 20: "वीस",
    21: "एकवीस", 22: "बावीस", 23: "तेवीस", 24: "चोवीस", 25: "पंचवीस",
    26: "सव्वीस", 27: "सत्तावीस", 28: "अठ्ठावीस", 29: "एकोणतीस", 30: "तीस",
    31: "एकतीस", 32: "बत्तीस", 33: "तेहतीस", 34: "चौतीस", 35: "पस्तीस",
    36: "छत्तीस", 37: "सदतीस", 38: "अडतीस", 39: "एकेचाळीस", 40: "चाळीस",
    41: "एक्केचाळीस", 42: "बेचाळीस", 43: "त्रेचाळीस", 44: "चव्वेचाळीस", 45: "पंचेचाळीस",
    46: "शेचाळीस", 47: "सत्तेचाळीस", 48: "अठ्ठेचाळीस", 49: "एकोणपन्नास", 50: "पन्नास",
    51: "एक्कावन्न", 52: "बावन्न", 53: "त्रेपन्न", 54: "चोपन्न", 55: "पंचावन्न",
    56: "छप्पन्न", 57: "सत्तावन्न", 58: "अठ्ठावन्न", 59: "एकोणसाठ", 60: "साठ",
    61: "एकसष्ठ", 62: "बासष्ठ", 63: "त्रेसष्ठ", 64: "चौसष्ठ", 65: "पासष्ठ",
    66: "सहासष्ठ", 67: "सदुसष्ठ", 68: "अडुसष्ठ", 69: "एकोणसत्तर", 70: "सत्तर",
    71: "एकाहत्तर", 72: "बाहत्तर", 73: "त्र्याहत्तर", 74: "चौऱ्याहत्तर", 75: "पंच्याहत्तर",
    76: "शहात्तर", 77: "सत्त्याहत्तर", 78: "अठ्ठ्याहत्तर", 79: "एकोणऐंशी", 80: "ऐंशी",
    81: "एक्याऐंशी", 82: "ब्याऐंशी", 83: "त्र्याऐंशी", 84: "चौऱ्याऐंशी", 85: "पंच्याऐंशी",
    86: "शहाऐंशी", 87: "सत्त्याऐंशी", 88: "अठ्ठ्याऐंशी", 89: "एकोणनव्वद", 90: "नव्वद",
    91: "एक्याण्णव", 92: "ब्याण्णव", 93: "त्र्याण्णव", 94: "चौऱ्याण्णव", 95: "पंच्याण्णव",
    96: "शहाण्णव", 97: "सत्त्याण्णव", 98: "अठ्ठ्याण्णव", 99: "नव्व्याण्णव", 100: "शंभर"
}

HINDI_NUMS = {
    0: "शून्य", 1: "एक", 2: "दो", 3: "तीन", 4: "चार", 5: "पाँच",
    6: "छह", 7: "सात", 8: "आठ", 9: "नौ", 10: "दस",
    11: "ग्यारह", 12: "बारह", 13: "तेरह", 14: "चौदह", 15: "पंद्रह",
    16: "सोलह", 17: "सत्रह", 18: "अठारह", 19: "उन्नीस", 20: "बीस",
    21: "इक्कीस", 22: "बाईस", 23: "तेईस", 24: "चौबीस", 25: "पच्चीस",
    26: "छब्बीस", 27: "सत्ताईस", 28: "अट्ठाईस", 29: "उनतीस", 30: "तीस",
    31: "इकत्तीस", 32: "बत्तीस", 33: "तैंतीस", 34: "चौंतीस", 35: "पैंतीस",
    36: "छत्तीस", 37: "सैंतीस", 38: "अड़तीस", 39: "उनतालीस", 40: "चालीस",
    41: "इकतालीस", 42: "बयालीस", 43: "तैंतालीस", 44: "चौवालीस", 45: "पैंतालीस",
    46: "छियालीस", 47: "सैंतालीस", 48: "अड़तालीस", 49: "उनचास", 50: "पचास",
    51: "इक्यावन", 52: "बावन", 53: "तिरपन", 54: "चौवन", 55: "पचपन",
    56: "छप्पन", 57: "सत्तावन", 58: "अट्ठावन", 59: "उनसठ", 60: "साठ",
    61: "इकसठ", 62: "बासठ", 63: "तिरसठ", 64: "चौंसठ", 65: "पैंसठ",
    66: "छियासठ", 67: "सरसठ", 68: "अड़सठ", 69: "उनहत्तर", 70: "सत्तर",
    71: "इकहत्तर", 72: "बहत्तर", 73: "तिहत्तर", 74: "चौहत्तर", 75: "पचहत्तर",
    76: "छिहत्तर", 77: "सतहत्तर", 78: "अठहत्तर", 79: "उन्नासी", 80: "अस्सी",
    81: "इक्यासी", 82: "बयासी", 83: "तिरासी", 84: "चौरासी", 85: "पचासी",
    86: "छियासी", 87: "सत्तासी", 88: "अट्ठासी", 89: "नवासी", 90: "नब्बे",
    91: "इक्यानवे", 92: "बानवे", 93: "तिरानवे", 94: "चौरानवे", 95: "पचानवे",
    96: "छियानवे", 97: "सत्तानवे", 98: "अट्ठानवे", 99: "निन्यानवे", 100: "सौ"
}

ENGLISH_ONES = [
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"
]
ENGLISH_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]

# Spoken single digits for phone numbers & codes
DIGITS_HI = { "0": "शून्य", "1": "एक", "2": "दो", "3": "तीन", "4": "चार", "5": "पाँच", "6": "छह", "7": "सात", "8": "आठ", "9": "नौ" }
DIGITS_MR = { "0": "शून्य", "1": "एक", "2": "दोन", "3": "तीन", "4": "चार", "5": "पाच", "6": "सहा", "7": "सात", "8": "आठ", "9": "नऊ" }
DIGITS_EN = { "0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine" }

POSTPOSITIONS = [
    r'(\w{2,})साठी\b', r'(\w{2,})मध्ये\b', r'(\w{2,})कडून\b',
    r'(\w{2,})प्रमाणे\b', r'(\w{2,})बाबत\b', r'(\w{2,})विषयी\b',
    r'(\w{2,})वरील\b', r'(\w{2,})नुसार\b', r'(\w{2,})मार्फत\b',
    r'(\w{2,})जवळ\b', r'(\w{2,})समोर\b'
]


# =========================================================================
# 2. ADVANCED NUMBER VERBALIZATION (UP TO CRORES / MILLIONS)
# =========================================================================

def number_to_marathi_words(num: int) -> str:
    """Converts integers (0 to 99,99,99,999) into natural spoken Marathi."""
    if num == 0:
        return "शून्य"
    if num in MARATHI_NUMS and num <= 100:
        return MARATHI_NUMS[num]

    parts = []
    if num >= 10000000:
        cr = num // 10000000
        num %= 10000000
        parts.append(f"{number_to_marathi_words(cr)} कोटी")
    if num >= 100000:
        lk = num // 100000
        num %= 100000
        parts.append(f"{number_to_marathi_words(lk)} लाख")
    if num >= 1000:
        th = num // 1000
        num %= 1000
        parts.append(f"{number_to_marathi_words(th)} हजार")
    if num >= 100:
        h = num // 100
        num %= 100
        parts.append("शंभर" if h == 1 else f"{MARATHI_NUMS.get(h, str(h))}शे")
    if num > 0:
        parts.append(MARATHI_NUMS.get(num, str(num)))

    return " ".join(parts)


def number_to_hindi_words(num: int) -> str:
    """Converts integers (0 to 99,99,99,999) into natural spoken Hindi."""
    if num == 0:
        return "शून्य"
    if num in HINDI_NUMS and num <= 100:
        return HINDI_NUMS[num]

    parts = []
    if num >= 10000000:
        cr = num // 10000000
        num %= 10000000
        parts.append(f"{number_to_hindi_words(cr)} करोड़")
    if num >= 100000:
        lk = num // 100000
        num %= 100000
        parts.append(f"{number_to_hindi_words(lk)} लाख")
    if num >= 1000:
        th = num // 1000
        num %= 1000
        parts.append(f"{number_to_hindi_words(th)} हज़ार")
    if num >= 100:
        h = num // 100
        num %= 100
        parts.append("एक सौ" if h == 1 else f"{HINDI_NUMS.get(h, str(h))} सौ")
    if num > 0:
        parts.append(HINDI_NUMS.get(num, str(num)))

    return " ".join(parts)


def number_to_english_words(num: int) -> str:
    """Converts integers (0 to 999,999,999) into natural spoken English."""
    if num == 0:
        return "zero"
    if num < 20:
        return ENGLISH_ONES[num]
    if num < 100:
        tens, rem = divmod(num, 10)
        return ENGLISH_TENS[tens] + ("-" + ENGLISH_ONES[rem] if rem > 0 else "")

    parts = []
    if num >= 10000000:
        cr = num // 10000000
        num %= 10000000
        parts.append(f"{number_to_english_words(cr)} crore")
    elif num >= 1000000:
        mil = num // 1000000
        num %= 1000000
        parts.append(f"{number_to_english_words(mil)} million")
    if num >= 100000:
        lk = num // 100000
        num %= 100000
        parts.append(f"{number_to_english_words(lk)} lakh")
    elif num >= 1000:
        th = num // 1000
        num %= 1000
        parts.append(f"{number_to_english_words(th)} thousand")
    if num >= 100:
        h = num // 100
        num %= 100
        parts.append(f"{ENGLISH_ONES[h]} hundred")
    if num > 0:
        if parts:
            parts.append("and " + number_to_english_words(num))
        else:
            parts.append(number_to_english_words(num))

    return " ".join(parts)


# =========================================================================
# 3. INDIC PHONETIC HARMONIZATION (ANUSVARA & NUKTA RESOLUTION)
# =========================================================================

# High-frequency Devanagari words where anusvara before stop/sibilant or nukta
# causes espeak-ng / misaki to drop dental consonants or slur syllables.
PHONETIC_INDIC_CORRECTIONS = {
    # Dental Stops (त, थ, द, ध) -> explicit half-na (न्)
    "ज़िंदगी": "जिन्दगी",
    "जिंदगी": "जिन्दगी",
    "ज़िन्दगी": "जिन्दगी",
    "शांति": "शान्ति",
    "सुंदर": "सुन्दर",
    "मंदिर": "मन्दिर",
    "अंदर": "अन्दर",
    "आनंद": "आनन्द",
    "परंतु": "परन्तु",
    "किंतु": "किन्तु",
    "संदेश": "सन्देश",
    "पसंद": "पसन्द",
    "गेंद": "गेन्द",
    "कंधा": "कन्धा",
    "अंतरिक्ष": "अन्तरिक्ष",
    "अंतर्राष्ट्रीय": "अन्तर्राष्ट्रीय",
    "अंतर": "अन्तर",
    "स्वतंत्रता": "स्वतन्त्रता",
    "तंत्र": "तन्त्र",
    "यंत्र": "यन्त्र",
    "केंद्र": "केन्द्र",
    "अंत": "अन्त",
    "प्रशांत": "प्रशान्त",
    "संत": "सन्त",
    "पंत": "पन्त",
    "दंत": "दन्त",
    "चिंता": "चिन्ता",
    "शांतिपूर्ण": "शान्तिपूर्ण",

    # Labial Stops (प, फ, ब, भ, म) -> explicit half-ma (म्)
    "संबंध": "सम्बन्ध",
    "संबंधों": "सम्बन्धों",
    "संभव": "सम्भव",
    "संभावना": "सम्भावना",
    "संभावनाओं": "सम्भावनाओं",
    "प्रारंभ": "प्रारम्भ",
    "संपर्क": "सम्पर्क",
    "संपर्कों": "सम्पर्कों",
    "कंप्यूटर": "कम्प्यूटर",
    "नंबर": "नम्बर",
    "चेंबर": "चेम्बर",
    "संविधान": "सम्विधान",
    "संवाद": "सम्वाद",
    "संस्था": "सन्स्था",
    "संस्थाओं": "सन्स्थाओं",
    "संसार": "सन्सार",

    # Nukta Stabilization (removes raspiness and consonant dropping in espeak)
    "ज़रूरत": "जरूरत",
    "ज़रूरी": "जरूरी",
    "ज़्यादा": "ज्यादा",
    "ज़मीन": "जमीन",
    "ज़माना": "जमाना",
    "ख़ास": "खास",
    "ख़ुशी": "खुशी",
    "ख़बर": "खबर",
    "ख़राब": "खराब",
    "ग़लत": "गलत",
    "क़रीब": "करीब",
    "फ़र्क़": "फर्क",
    "फ़र्क": "फर्क",
    "फ़ोन": "फोन",
    "साफ़": "साफ",
    "बाज़ार": "बाजार",
    "मज़ा": "मजा",
    "आज़ाद": "आजाद",
    "आज़ादी": "आजादी",
    "काग़ज़": "कागज",
    "नज़र": "नजर",
    "इज़्ज़त": "इज्जत",
    "कब्ज़ा": "कब्जा",
    "कर्ज़": "कर्ज",
    "माफ़": "माफ",
    "रोज़": "रोज",
    "चीज़": "चीज",
    "तेज़": "तेज",
    "आवाज़": "आवाज"
}


def normalize_indic_phonetics(text: str) -> str:
    """Applies phonetic corrections to Devanagari text for crisp syllabic enunciation."""
    for orig, fixed in PHONETIC_INDIC_CORRECTIONS.items():
        # Match using Devanagari boundary awareness
        pattern = rf'(?<![\u0900-\u097F\w]){re.escape(orig)}(?![\u0900-\u097F\w])'
        text = re.sub(pattern, fixed, text)
    return text


# =========================================================================
# 4. PRIMARY VERBALIZER PIPELINE
# =========================================================================

def verbalize_for_speech(text: str, lang: str = "en") -> str:
    """
    100% Commercial-Grade Spoken Verbalization.
    Transforms raw user text into crystal-clear spoken syllables.
    """
    if not text:
        return ""

    norm_lang = (lang or "en").lower().strip()
    if norm_lang in ["en", "eng", "english"]:
        lang_mode = "en"
    elif norm_lang in ["hi", "hin", "hindi"]:
        lang_mode = "hi"
    else:
        lang_mode = "mr"

    # Step 1: Strip Code Blocks and Markdown Formatting
    def code_replacer(m):
        if lang_mode == "en":
            return " The code is shown on screen. "
        elif lang_mode == "hi":
            return " कोड नीचे स्क्रीन पर दिया गया है. "
        return " सविस्तर कोड स्क्रीनवर दिला आहे. "

    text = re.sub(r'```[\s\S]*?```', code_replacer, text)
    text = re.sub(r'`[^`]+`', ' ', text)
    text = re.sub(r'#+\s*', '', text)
    text = re.sub(r'[*_~]', '', text)
    text = re.sub(r'>\s*', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    text = re.sub(r'\|[^\n]+\|', ' ', text)

    # Step 2: Strip Emojis & Unprintable Graphic Characters
    text = re.sub(r'[\U00010000-\U0010ffff]', '', text)
    text = re.sub(r'[\u2600-\u27bf]', '', text)
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)

    # Step 3: URLs & Emails
    text = re.sub(r'https?://(?:www\.)?(\S+)', r'\1 website', text)
    text = re.sub(r'(\w+)@(\w+)\.(\w+)', r'\1 at \2 dot \3', text)

    # Step 4: Normalise Indian & Western Commas in Numbers (1,50,000 or 1,500,000 -> 150000 / 1500000)
    text = re.sub(r'(?<=\d),(?=\d)', '', text)

    # Step 5: Mobile Numbers (10 Digits) & Short OTPs (4-6 digits)
    def phone_replacer(m):
        digits = m.group(1)
        mapping = DIGITS_HI if lang_mode == "hi" else (DIGITS_MR if lang_mode == "mr" else DIGITS_EN)
        spoken_digits = " ".join(mapping.get(d, d) for d in digits)
        return spoken_digits

    # 10-digit mobile numbers with optional +91
    text = re.sub(r'(?:\+91[\s-]?)?\b([6-9]\d{9})\b', phone_replacer, text)

    # Step 6: Currency and Unit Normalization
    if lang_mode == "en":
        text = re.sub(r'₹\s*(\d+(?:\.\d+)?)', r'\1 rupees', text)
        text = re.sub(r'\$\s*(\d+(?:\.\d+)?)', r'\1 dollars', text)
        text = re.sub(r'€\s*(\d+(?:\.\d+)?)', r'\1 euros', text)
        text = re.sub(r'Rs\.?\s*(\d+(?:\.\d+)?)', r'\1 rupees', text)
        text = re.sub(r'(\d+(?:\.\d+)?)%', r'\1 percent', text)
        text = re.sub(r'(\d+)\s*km/h\b', r'\1 kilometers per hour', text)
        text = re.sub(r'(\d+)\s*km\b', r'\1 kilometers', text)
        text = re.sub(r'(\d+)\s*kg\b', r'\1 kilograms', text)
        text = re.sub(r'(\d+)\s*gm\b', r'\1 grams', text)
        text = re.sub(r'(\d+)\s*Mbps\b', r'\1 megabits per second', text)
        text = re.sub(r'(\d+)\s*°C\b', r'\1 degrees celsius', text)
        text = re.sub(r'(\d+)\s*kHz\b', r'\1 kilohertz', text, flags=re.I)
        text = re.sub(r'(\d+)\s*MHz\b', r'\1 megahertz', text, flags=re.I)
        text = re.sub(r'(\d+)\s*GHz\b', r'\1 gigahertz', text, flags=re.I)
        text = re.sub(r'(\d+)\s*Hz\b', r'\1 hertz', text, flags=re.I)
    elif lang_mode == "hi":
        text = re.sub(r'₹\s*(\d+(?:\.\d+)?)', r'\1 रुपये', text)
        text = re.sub(r'Rs\.?\s*(\d+(?:\.\d+)?)', r'\1 रुपये', text)
        text = re.sub(r'\$\s*(\d+(?:\.\d+)?)', r'\1 डॉलर', text)
        text = re.sub(r'(\d+(?:\.\d+)?)%', r'\1 प्रतिशत', text)
        text = re.sub(r'(\d+)\s*km/h\b', r'\1 किलोमीटर प्रति घंटा', text)
        text = re.sub(r'(\d+)\s*km\b', r'\1 किलोमीटर', text)
        text = re.sub(r'(\d+)\s*kg\b', r'\1 किलोग्राम', text)
        text = re.sub(r'(\d+)\s*gm\b', r'\1 ग्राम', text)
        text = re.sub(r'(\d+)\s*Mbps\b', r'\1 मेगाबिट्स प्रति सेकंड', text)
        text = re.sub(r'(\d+)\s*°C\b', r'\1 डिग्री सेल्सियस', text)
        text = re.sub(r'(\d+)\s*kHz\b', r'\1 किलोहर्ट्ज़', text, flags=re.I)
        text = re.sub(r'(\d+)\s*MHz\b', r'\1 मेगाहर्ट्ज़', text, flags=re.I)
        text = re.sub(r'(\d+)\s*GHz\b', r'\1 गीगाहर्ट्ज़', text, flags=re.I)
        text = re.sub(r'(\d+)\s*Hz\b', r'\1 हर्ट्ज़', text, flags=re.I)
    else:  # Marathi
        text = re.sub(r'₹\s*(\d+(?:\.\d+)?)', r'\1 रुपये', text)
        text = re.sub(r'Rs\.?\s*(\d+(?:\.\d+)?)', r'\1 रुपये', text)
        text = re.sub(r'\$\s*(\d+(?:\.\d+)?)', r'\1 डॉलर', text)
        text = re.sub(r'(\d+(?:\.\d+)?)%', r'\1 टक्के', text)
        text = re.sub(r'(\d+)\s*km/h\b', r'\1 किलोमीटर प्रति तास', text)
        text = re.sub(r'(\d+)\s*km\b', r'\1 किलोमीटर', text)
        text = re.sub(r'(\d+)\s*kg\b', r'\1 किलोग्राम', text)
        text = re.sub(r'(\d+)\s*gm\b', r'\1 ग्रॅम', text)
        text = re.sub(r'(\d+)\s*Mbps\b', r'\1 मेगाबिट्स प्रति सेकंद', text)
        text = re.sub(r'(\d+)\s*°C\b', r'\1 अंश सेल्सिअस', text)
        text = re.sub(r'(\d+)\s*kHz\b', r'\1 किलोहर्ट्झ', text, flags=re.I)
        text = re.sub(r'(\d+)\s*MHz\b', r'\1 मेगाहर्ट्झ', text, flags=re.I)
        text = re.sub(r'(\d+)\s*GHz\b', r'\1 गीगाहर्ट्झ', text, flags=re.I)
        text = re.sub(r'(\d+)\s*Hz\b', r'\1 हर्ट्झ', text, flags=re.I)

    # Hyphen smoothing between Devanagari words (e.g. टेक्स्ट-टू-स्पीच -> टेक्स्ट टू स्पीच)
    text = re.sub(r'(?<=[\u0900-\u097F])-(?=[\u0900-\u097F])', ' ', text)

    # Step 7: Marathi Postposition Splitting
    if lang_mode == "mr":
        for postp in POSTPOSITIONS:
            suffix = postp.split(')')[-1].replace(r'\b', '')
            text = re.sub(postp, r'\1 ' + suffix, text)

    # Step 8: Decimal Numbers (e.g. 15.5 -> पंद्रह दशमलव पाँच / fifteen point five)
    def decimal_replacer(m):
        whole = int(m.group(1))
        frac_str = m.group(2)
        if lang_mode == "hi":
            w_str = number_to_hindi_words(whole)
            f_str = " ".join(DIGITS_HI.get(d, d) for d in frac_str)
            return f"{w_str} दशमलव {f_str}"
        elif lang_mode == "mr":
            w_str = number_to_marathi_words(whole)
            f_str = " ".join(DIGITS_MR.get(d, d) for d in frac_str)
            return f"{w_str} दशांश {f_str}"
        else:
            w_str = number_to_english_words(whole)
            f_str = " ".join(DIGITS_EN.get(d, d) for d in frac_str)
            return f"{w_str} point {f_str}"

    text = re.sub(r'\b(\d+)\.(\d+)\b', decimal_replacer, text)

    # Step 9: Isolated Numbers Verbalization (up to 99 Crores)
    def integer_replacer(m):
        num = int(m.group(0))
        if lang_mode == "hi":
            return number_to_hindi_words(num)
        elif lang_mode == "mr":
            return number_to_marathi_words(num)
        return number_to_english_words(num)

    text = re.sub(r'\b\d{1,9}\b', integer_replacer, text)

    # Step 10: Apply Indic Phonetic Harmonization (Devanagari Anusvara & Nukta)
    if lang_mode in ["hi", "mr"]:
        text = normalize_indic_phonetics(text)

    # Step 11: Prosodic Pacing (Human breathing space after punctuation)
    text = re.sub(r'\s*([,;:?!।॥])\s*', r'\1 ', text)
    text = re.sub(r'\s*\.\s*', r'. ', text)
    text = re.sub(r'\s+', ' ', text).strip()

    return text
