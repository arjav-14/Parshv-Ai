"""
Parshv & Dhvani Pronunciation Lexicon & Enunciation Normalizer
Commercial-grade pronunciation engine for Indic and English TTS.

Enforces accurate pronunciation for:
- Brand names & Indic loanwords (e.g. 'Parshv' -> 'Paarshv', 'Bharat' -> 'Bhaarat')
- Technical acronyms & initialisms (e.g. 'AI' -> 'A.I.', 'UPI' -> 'U.P.I.')
- Titles & abbreviations (e.g. 'Dr.' -> 'Doctor', 'मा.' -> 'माननीय')
- Numbers, currencies, units, and postpositions via Verbalizer
- Devanagari Unicode-aware word boundary matching
"""

import os
import re
import json

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
RULES_FILE = os.path.join(CURRENT_DIR, "pronunciation_rules.json")

try:
    from verbalizer import verbalize_for_speech
except ImportError:
    verbalize_for_speech = lambda text, lang: text


class ParshvLexicon:
    def __init__(self, rules_file: str = RULES_FILE):
        self.rules_file = rules_file
        self.rules = {"en": {}, "hi": {}, "mr": {}}
        self.load_rules()

    def load_rules(self):
        """Loads pronunciation rules from JSON config."""
        if os.path.exists(self.rules_file):
            try:
                with open(self.rules_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for lang in ["en", "hi", "mr"]:
                        if lang in data:
                            self.rules[lang] = data[lang]
            except Exception as e:
                print(f"[!] Notice loading pronunciation rules: {e}")

    def save_rules(self):
        """Saves current rules back to JSON config."""
        try:
            with open(self.rules_file, "w", encoding="utf-8") as f:
                json.dump(self.rules, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[!] Notice saving pronunciation rules: {e}")

    def add_word(self, word: str, pronunciation: str, lang: str = "en"):
        """Adds a custom pronunciation rule for a word."""
        lang_key = "en" if lang in ["en", "english"] else ("hi" if lang in ["hi", "hindi"] else "mr")
        self.rules[lang_key][word] = pronunciation
        self.save_rules()
        print(f"[+] Added to {lang_key.upper()} Lexicon: '{word}' -> '{pronunciation}'")

    def normalize(self, text: str, lang: str = "en") -> str:
        """
        Normalizes input text by applying:
        1. Spoken verbalizer (numbers, currency, units, phone numbers, decimals, phonetic enunciation)
        2. Pronunciation Lexicon mappings with Unicode & Devanagari boundary awareness
        3. Prosodic punctuation pacing for natural breathing pauses
        """
        if not text:
            return ""

        lang_key = "en" if lang in ["en", "english"] else ("hi" if lang in ["hi", "hindi"] else "mr")

        # Step 1: Verbalize text for speech
        normalized = verbalize_for_speech(text, lang=lang_key)

        # Step 2: Apply Custom Lexicon mappings with Devanagari/Unicode boundary awareness
        lang_dict = self.rules.get(lang_key, {})
        for word, spoken_form in lang_dict.items():
            escaped_word = re.escape(word)
            # Match boundary for both Latin and Devanagari scripts
            pattern = rf'(?<![\u0900-\u097F\w]){escaped_word}(?![\u0900-\u097F\w])'
            normalized = re.sub(pattern, spoken_form, normalized)

        # Step 3: Natural sentence-final prosodic punctuation
        normalized = re.sub(r'[\r\n]+', ' ', normalized)
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        if normalized and not normalized.endswith(('.', '?', '!', '।', '॥', ',')):
            normalized += '।' if lang_key in ['hi', 'mr'] else '.'

        # Step 4: Ensure commas and punctuation have small breathing space
        normalized = re.sub(r'\s*,\s*', ', ', normalized)
        normalized = re.sub(r'\s*\?\s*', '? ', normalized)
        normalized = re.sub(r'\s*!\s*', '! ', normalized)
        normalized = re.sub(r'\s*।\s*', '। ', normalized)
        normalized = re.sub(r'\s*॥\s*', '॥ ', normalized)
        normalized = re.sub(r'\s+', ' ', normalized).strip()

        return normalized


# Global singleton instance
lexicon = ParshvLexicon()
DhvaniLexicon = ParshvLexicon


def normalize_speech_text(text: str, lang: str = "en") -> str:
    """Convenience helper to normalize text for Parshv speech synthesis."""
    return lexicon.normalize(text, lang)
