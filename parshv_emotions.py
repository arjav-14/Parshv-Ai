"""
Parshv AI Dynamic Emotion & Expressive Prosody Modulation Framework
Commercial-Grade Emotional Steering for Indic and English Neural Speech Synthesis.

Supported Emotion Profiles:
- 'happy' / 'cheerful': Vibrant, upbeat pitch resonance, energetic tempo (1.05x)
- 'empathetic' / 'warm': Softer attacks, warm lower mid-range, gentle tempo (0.90x)
- 'urgent' / 'breaking': Sharp projection, heightened transient energy, rapid tempo (1.12x)
- 'serious' / 'authoritative': Deep chest resonance, measured cadence, formal tempo (0.93x)
- 'whisper' / 'calm': Intimate dynamics, high breathiness, relaxed tempo (0.87x)
- 'neutral': Balanced standard persona baseline (0.95x)
"""

import os
import re
import torch
from typing import Dict, List, Tuple, Optional

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ANCHORS_DIR = "C:/Users/arjav/.cache/huggingface/hub/models--hexgrad--Kokoro-82M/snapshots/f3ff3571791e39611d31c381e3a41a3af07b4987/voices"

# Emotion configuration with acoustic parameters
EMOTION_CONFIGS = {
    "happy": {
        "female_anchor": "af_bella",
        "male_anchor": "am_puck",
        "blend_alpha": 0.28,
        "speed": 1.05,
        "description": "Vibrant, smiling tone with bright upper harmonics."
    },
    "cheerful": {
        "female_anchor": "af_bella",
        "male_anchor": "am_puck",
        "blend_alpha": 0.28,
        "speed": 1.05,
        "description": "Upbeat and joyful conversational tone."
    },
    "empathetic": {
        "female_anchor": "af_sarah",
        "male_anchor": "hm_psi",
        "blend_alpha": 0.26,
        "speed": 0.90,
        "description": "Warm, compassionate, caring voice for sensitive customer support."
    },
    "warm": {
        "female_anchor": "af_heart",
        "male_anchor": "hm_psi",
        "blend_alpha": 0.25,
        "speed": 0.92,
        "description": "Gentle and trustworthy storytelling cadence."
    },
    "urgent": {
        "female_anchor": "af_sky",
        "male_anchor": "am_adam",
        "blend_alpha": 0.30,
        "speed": 1.12,
        "description": "High-alert, punchy, and fast delivery for notifications and emergency alerts."
    },
    "breaking": {
        "female_anchor": "af_sky",
        "male_anchor": "am_adam",
        "blend_alpha": 0.30,
        "speed": 1.12,
        "description": "Live breaking news or sports commentary delivery."
    },
    "serious": {
        "female_anchor": "bf_emma",
        "male_anchor": "bm_george",
        "blend_alpha": 0.25,
        "speed": 0.93,
        "description": "Authoritative, formal, and sober boardroom tone."
    },
    "authoritative": {
        "female_anchor": "bf_emma",
        "male_anchor": "am_fenrir",
        "blend_alpha": 0.27,
        "speed": 0.93,
        "description": "Deep executive tone with formal precision."
    },
    "whisper": {
        "female_anchor": "af_nicole",
        "male_anchor": "am_michael",
        "blend_alpha": 0.32,
        "speed": 0.87,
        "description": "Soft, breathy, intimate delivery for bedtime stories and wellness."
    },
    "calm": {
        "female_anchor": "af_nicole",
        "male_anchor": "hm_psi",
        "blend_alpha": 0.25,
        "speed": 0.88,
        "description": "Peaceful, meditative pacing."
    },
    "neutral": {
        "female_anchor": None,
        "male_anchor": None,
        "blend_alpha": 0.0,
        "speed": 0.95,
        "description": "Balanced studio baseline."
    }
}

# Auto-sentiment keywords for English, Hindi, and Marathi
SENTIMENT_KEYWORDS = {
    "happy": [
        "congratulations", "hurray", "celebration", "excited", "delighted", "great news", "wonderful",
        "बधाई", "मुबारक", "खुशी", "शानदार", "प्रसन्न", "हर्ष", "आनंद", "अभिनंदन", "कौतुक"
    ],
    "empathetic": [
        "sorry", "apologize", "condolences", "regret", "unfortunate", "sadly", "sympathy",
        "माफ", "खेद", "दुख", "संवेदना", "सहानुभूति", "माफी", "दिलगीर"
    ],
    "urgent": [
        "urgent", "emergency", "warning", "critical", "alert", "immediately", "danger",
        "चेतावनी", "सावधान", "आपातकाल", "तत्काल", "जल्द", "धोका", "तातडीने"
    ],
    "whisper": [
        "whisper", "secret", "sleep well", "goodnight", "breathe", "meditate",
        "रहस्य", "चुपचाप", "धीरे से", "शांत", "ध्यान", "शुभ रात्री"
    ]
}


class EmotionEngine:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(EmotionEngine, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.anchor_cache: Dict[str, torch.Tensor] = {}
        self._load_anchors()
        self._initialized = True

    def _load_anchors(self):
        """Pre-loads anchor tensors for rapid in-memory blending."""
        if not os.path.exists(ANCHORS_DIR):
            return
        for fname in os.listdir(ANCHORS_DIR):
            if fname.endswith(".pt"):
                name = fname[:-3]
                path = os.path.join(ANCHORS_DIR, fname)
                try:
                    self.anchor_cache[name] = torch.load(path, map_location="cpu", weights_only=True)
                except Exception:
                    pass

    def detect_emotion(self, text: str) -> str:
        """Heuristically detects emotion from text if no tags are provided."""
        text_lower = text.lower()
        for emotion, keywords in SENTIMENT_KEYWORDS.items():
            for kw in keywords:
                if re.search(rf'(?<!\w){re.escape(kw)}(?!\w)', text_lower, re.UNICODE):
                    return emotion
        return "neutral"

    def parse_emotion_tags(self, text: str) -> List[Dict[str, str]]:
        """
        Parses inline emotion tags like [happy]...[/happy] or [urgent]...[/urgent].
        Returns a list of structured segments: [{'text': '...', 'emotion': 'happy'}, ...]
        """
        all_tags = "|".join(EMOTION_CONFIGS.keys())
        tag_pattern = rf'\[({all_tags})\](.*?)\[/\1\]'

        segments = []
        last_idx = 0

        for match in re.finditer(tag_pattern, text, re.DOTALL | re.IGNORECASE):
            start, end = match.span()
            # Any preceding text before the tag
            if start > last_idx:
                prefix = text[last_idx:start].strip()
                if prefix:
                    segments.append({"text": prefix, "emotion": "neutral"})

            emotion = match.group(1).lower()
            inner_text = match.group(2).strip()
            if inner_text:
                segments.append({"text": inner_text, "emotion": emotion})

            last_idx = end

        # Trailing text after last tag
        if last_idx < len(text):
            suffix = text[last_idx:].strip()
            if suffix:
                segments.append({"text": suffix, "emotion": "neutral"})

        # If no tags were found, return the full text with auto-detected emotion
        if not segments:
            detected = self.detect_emotion(text)
            segments.append({"text": text.strip(), "emotion": detected})

        return segments

    def modulate_voice(self, base_voice: torch.Tensor, gender: str, emotion: str) -> Tuple[torch.Tensor, float]:
        """
        Applies emotional latent modulation to any base voice tensor.
        Returns: (modulated_voice_tensor, recommended_speed)
        """
        emotion = emotion.lower()
        config = EMOTION_CONFIGS.get(emotion, EMOTION_CONFIGS["neutral"])

        if emotion == "neutral" or config["blend_alpha"] == 0.0:
            return base_voice, config["speed"]

        anchor_key = config["female_anchor"] if gender.lower() == "female" else config["male_anchor"]
        if not anchor_key or anchor_key not in self.anchor_cache:
            return base_voice, config["speed"]

        anchor = self.anchor_cache[anchor_key]
        alpha = config["blend_alpha"]

        # Ensure matching device and dtype
        anchor = anchor.to(base_voice.device, dtype=base_voice.dtype)

        # Blend base voice with emotional anchor in latent space
        modulated = (1.0 - alpha) * base_voice + alpha * anchor

        # Variance normalization to maintain acoustic formant energy
        target_std = base_voice.std()
        modulated = (modulated / (modulated.std() + 1e-8)) * target_std

        return modulated, config["speed"]


# Global instance
emotion_engine = EmotionEngine()
