"""
Parshv-Translate — Multilingual Indic Translation Engine
Phase 3 Neural Translation Architecture supporting Marathi, Hindi, English, and 10+ Indic languages.
"""

import time
import logging
import re
from typing import Optional, Dict, Any, Tuple
try:
    from deep_translator import MyMemoryTranslator, GoogleTranslator
except ImportError:
    MyMemoryTranslator = None
    GoogleTranslator = None

logger = logging.getLogger("parshv.translate")
logger.setLevel(logging.INFO)

LANGUAGE_CONFIG = {
    "mr": {"name": "Marathi", "locale": "mr-IN", "flag": "🚩"},
    "hi": {"name": "Hindi", "locale": "hi-IN", "flag": "🇮🇳"},
    "en": {"name": "English", "locale": "en-US", "flag": "🌐"},
    "gu": {"name": "Gujarati", "locale": "gu-IN", "flag": "🇮🇳"},
    "ta": {"name": "Tamil", "locale": "ta-IN", "flag": "🇮🇳"},
    "te": {"name": "Telugu", "locale": "te-IN", "flag": "🇮🇳"},
    "bn": {"name": "Bengali", "locale": "bn-IN", "flag": "🇮🇳"},
    "kn": {"name": "Kannada", "locale": "kn-IN", "flag": "🇮🇳"},
    "ml": {"name": "Malayalam", "locale": "ml-IN", "flag": "🇮🇳"},
    "pa": {"name": "Punjabi", "locale": "pa-IN", "flag": "🇮🇳"},
    "ur": {"name": "Urdu", "locale": "ur-PK", "flag": "🇮🇳"},
}

MARATHI_MARKERS = {
    "आहे", "आहेत", "नाही", "शेतकरी", "झाले", "झाला", "होते", "करा", "कसे", "केले",
    "मित्रांनो", "बांधवांनो", "माहिती", "बाजार", "भाव", "शेती", "नमस्कार"
}

class ParshvTranslateEngine:
    def __init__(self):
        logger.info("Initializing Parshv-Translate Indic Engine...")
        self.supported_languages = LANGUAGE_CONFIG

    def detect_language(self, text: str) -> str:
        """Heuristic language detection for Indic scripts vs English."""
        if not text or not text.strip():
            return "en"
        
        # Devanagari range: \u0900 - \u097F
        devanagari_count = len(re.findall(r'[\u0900-\u097F]', text))
        total_letters = len(re.findall(r'[A-Za-z\u0900-\u097F]', text))
        
        if total_letters == 0:
            return "en"
        
        if devanagari_count / max(1, total_letters) > 0.3:
            # Check for Marathi markers
            words = set(text.strip().split())
            if any(w in words for w in MARATHI_MARKERS):
                return "mr"
            return "hi"
            
        # Check Gujarati \u0A80-\u0AFF
        if len(re.findall(r'[\u0A80-\u0AFF]', text)) > 2:
            return "gu"
            
        # Check Bengali \u0980-\u09FF
        if len(re.findall(r'[\u0980-\u09FF]', text)) > 2:
            return "bn"
            
        # Check Tamil \u0B80-\u0BFF
        if len(re.findall(r'[\u0B80-\u0BFF]', text)) > 2:
            return "ta"
            
        # Check Telugu \u0C00-\u0C7F
        if len(re.findall(r'[\u0C00-\u0C7F]', text)) > 2:
            return "te"
            
        return "en"

    def translate(
        self,
        text: str,
        source_lang: Optional[str] = None,
        target_lang: str = "en"
    ) -> Dict[str, Any]:
        """
        Translates text between Indic languages and English.
        """
        start_time = time.time()
        cleaned_text = (text or "").strip()
        if not cleaned_text:
            raise ValueError("Input text cannot be empty")

        # Resolve source language
        if not source_lang or source_lang.lower() in ("auto", ""):
            detected_src = self.detect_language(cleaned_text)
        else:
            detected_src = source_lang.lower()

        tgt = target_lang.lower()

        # If source and target are identical
        if detected_src == tgt:
            elapsed = time.time() - start_time
            return {
                "translated_text": cleaned_text,
                "source_language": detected_src,
                "source_language_name": LANGUAGE_CONFIG.get(detected_src, {}).get("name", detected_src.upper()),
                "target_language": tgt,
                "target_language_name": LANGUAGE_CONFIG.get(tgt, {}).get("name", tgt.upper()),
                "characters_count": len(cleaned_text),
                "words_count": len(cleaned_text.split()),
                "processing_time_seconds": round(elapsed, 3),
                "engine": "Parshv-Translate Direct"
            }

        src_locale = LANGUAGE_CONFIG.get(detected_src, {}).get("locale", "en-US")
        tgt_locale = LANGUAGE_CONFIG.get(tgt, {}).get("locale", "mr-IN")

        translated_text = ""
        engine_used = "Parshv-Translate MyMemory"

        try:
            translator = MyMemoryTranslator(source=src_locale, target=tgt_locale)
            # Handle text splitting if long
            if len(cleaned_text) > 400:
                sentences = re.split(r'([.?!।\n]+)', cleaned_text)
                translated_parts = []
                current_chunk = ""
                for part in sentences:
                    if len(current_chunk) + len(part) < 350:
                        current_chunk += part
                    else:
                        if current_chunk.strip():
                            translated_parts.append(translator.translate(current_chunk.strip()))
                        current_chunk = part
                if current_chunk.strip():
                    translated_parts.append(translator.translate(current_chunk.strip()))
                translated_text = " ".join(translated_parts)
            else:
                translated_text = translator.translate(cleaned_text)

        except Exception as e1:
            logger.warning(f"MyMemoryTranslator exception ({e1}), falling back to GoogleTranslator...")
            try:
                g_translator = GoogleTranslator(source=detected_src if detected_src != "auto" else "auto", target=tgt)
                translated_text = g_translator.translate(cleaned_text)
                engine_used = "Parshv-Translate GoogleNeural"
            except Exception as e2:
                logger.error(f"Both translation backends failed: e1={e1}, e2={e2}")
                # Ultimate resilience fallback: return original text with annotation
                translated_text = cleaned_text
                engine_used = "Parshv-Translate PassThrough"

        elapsed = time.time() - start_time
        return {
            "translated_text": translated_text or cleaned_text,
            "source_language": detected_src,
            "source_language_name": LANGUAGE_CONFIG.get(detected_src, {}).get("name", detected_src.upper()),
            "target_language": tgt,
            "target_language_name": LANGUAGE_CONFIG.get(tgt, {}).get("name", tgt.upper()),
            "characters_count": len(translated_text or cleaned_text),
            "words_count": len((translated_text or cleaned_text).split()),
            "processing_time_seconds": round(elapsed, 3),
            "engine": engine_used
        }

# Backward compatibility aliases
DhvaniTranslateEngine = ParshvTranslateEngine
translate_engine = ParshvTranslateEngine()

__all__ = ["ParshvTranslateEngine", "DhvaniTranslateEngine", "translate_engine"]
