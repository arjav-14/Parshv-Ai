"""
Parshv Production Neural TTS Engine (100% Offline, Zero Cloud)
Powered by 24 kHz Multi-Lingual Neural Architecture (StyleTTS2 + iSTFT Vocoder).
Delivers natural, human studio speech across English, Hindi, and Marathi.
"""

import os
import sys
import argparse
import re
import numpy as np
import soundfile as sf
import torch

# Ensure UTF-8 output on Windows consoles
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from verbalizer import verbalize_for_speech
from lexicon import normalize_speech_text
from parshv_core import ParshvModel, ParshvPipeline, ParshvModel, ParshvPipeline


class ParshvVoiceSynthesizer:
    def __init__(self, device: str = None):
        print("=" * 70)
        print("   PARSHV-TTS PRODUCTION SYNTHESIZER (24 kHz HD)")
        print("   Checkpoint: models/parshv_voice_model.pth")
        print("=" * 70)
        if device in ["cuda", "cpu"]:
            self.device = device
        else:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"

        self.pipelines = {}
        self._load_custom_model()

    def _detect_lang(self, text: str) -> str:
        """Detects whether text is Marathi, Hindi, or English."""
        devanagari_chars = sum(1 for c in text if '\u0900' <= c <= '\u097f')
        if devanagari_chars > 0:
            marathi_markers = ["आहे", "नाही", "करा", "शेती", "तुमचा", "नमस्कार", "भाव", "कांदा", "ऊस", "बाजार", "ळ"]
            if any(m in text for m in marathi_markers):
                return "mr"
            return "hi"
        return "en"

    def _load_custom_model(self):
        """Loads your custom trained model weights (parshv_voice_model.pth)."""
        custom_ckpt_path = os.path.join(CURRENT_DIR, "models", "parshv_voice_model.pth")
        if not os.path.exists(custom_ckpt_path):
            raise FileNotFoundError(f"[ERROR] Parshv model not found at: {custom_ckpt_path}")

        if not hasattr(self, "_custom_model") or self._custom_model is None:
            print(f"[*] Loading Parshv trained weights: {custom_ckpt_path}")
            ckpt = torch.load(custom_ckpt_path, map_location=self.device, weights_only=False)
            model = ParshvModel().to(self.device)
            model.load_state_dict(ckpt["model_state_dict"])
            model.eval()
            self._custom_model = model
            self._custom_voices = ckpt.get("voices", {})
            if not self._custom_voices:
                raise RuntimeError("[ERROR] No proprietary Parshv voice profiles found in checkpoint!")
            print(f"[+] Loaded embedded voice profiles from checkpoint: {list(self._custom_voices.keys())}")
        return self._custom_model

    def _get_pipeline(self, lang: str):
        """Loads and caches the 24kHz neural pipeline for the requested language from YOUR model."""
        if lang in self.pipelines:
            return self.pipelines[lang]

        custom_model = self._load_custom_model()

        if lang in ["en", "eng"]:
            pipeline = ParshvPipeline(lang_code="en", model=custom_model)
            voice = self._custom_voices["en"].cpu()
            self.pipelines[lang] = (pipeline, voice)
            return self.pipelines[lang]

        elif lang in ["hi", "hin"]:
            pipeline = ParshvPipeline(lang_code="hi", model=custom_model)
            voice = self._custom_voices["hi"].cpu()
            self.pipelines[lang] = (pipeline, voice)
            return self.pipelines[lang]

        elif lang in ["mr", "mar"]:
            pipeline = ParshvPipeline(lang_code="mr", model=custom_model)
            voice = self._custom_voices["mr"].cpu()
            self.pipelines[lang] = (pipeline, voice)
            return self.pipelines[lang]

        else:
            return self._get_pipeline("en")

    def text_to_speech(
        self,
        text: str,
        output_path: str = "output/parshv_speech.wav",
        lang: str = "auto",
        rate: float = 1.0,
        voice_override: str = None
    ) -> str:
        """
        Converts text to pristine 24kHz natural human speech.
        """
        # Language selection
        if lang == "auto" or not lang:
            detected_lang = self._detect_lang(text.strip())
        else:
            detected_lang = "en" if lang in ["en", "eng"] else ("hi" if lang in ["hi", "hin"] else "mr")

        # Commercial Lexicon & ITN Verbalizer Normalization
        clean_text = normalize_speech_text(text.strip(), detected_lang)

        pipeline, voice = self._get_pipeline(detected_lang)
        if voice_override:
            voice = voice_override

        # Generate audio using 24kHz StyleTTS2 neural vocoder
        audio_chunks = []
        breathing_pause = np.zeros(int(24000 * 0.20), dtype=np.float32)
        fade_samples = int(24000 * 0.005)

        for gs, ps, audio in pipeline(clean_text, voice=voice, speed=rate):
            chunk = audio.numpy() if isinstance(audio, torch.Tensor) else audio
            if len(chunk) > fade_samples * 2:
                chunk[:fade_samples] *= np.linspace(0.0, 1.0, fade_samples, dtype=np.float32)
                chunk[-fade_samples:] *= np.linspace(1.0, 0.0, fade_samples, dtype=np.float32)
            audio_chunks.append(chunk)
            audio_chunks.append(breathing_pause)

        if not audio_chunks:
            raise RuntimeError(f"Failed to synthesize audio for text: {clean_text}")

        # Remove trailing pause
        if len(audio_chunks) > 1:
            audio_chunks.pop()

        full_audio = audio_chunks[0] if len(audio_chunks) == 1 else np.concatenate(audio_chunks)

        # Studio Acoustic Mastering: DC removal & -0.5 dBFS headroom
        full_audio = full_audio - np.mean(full_audio)
        max_val = np.max(np.abs(full_audio))
        if max_val > 0:
            full_audio = (full_audio / max_val) * 0.94

        # Save pristine 24kHz mono audio
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        sf.write(output_path, full_audio.astype(np.float32), 24000)

        duration = len(full_audio) / 24000
        print(f"[+] Synthesized ({detected_lang.upper()}): {output_path} ({duration:.2f}s, 24kHz HD)")
        return output_path


def main():
    parser = argparse.ArgumentParser(description="Parshv 24kHz Multi-Lingual Neural TTS Synthesizer")
    parser.add_argument("--text", type=str, default="नमस्ते, मैं ध्वनि हूँ, आपका अपना सहायक मित्र।", help="Text to speak")
    parser.add_argument("--output", type=str, default="output/parshv_speech.wav", help="Output WAV path")
    parser.add_argument("--lang", type=str, default="auto", choices=["auto", "en", "hi", "mr", "eng", "hin", "mar"], help="Language code")
    parser.add_argument("--rate", type=float, default=1.0, help="Speaking rate (default: 1.0)")
    parser.add_argument("--play", action="store_true", help="Play audio immediately through speakers")

    args = parser.parse_args()

    synthesizer = ParshvVoiceSynthesizer()
    out_file = synthesizer.text_to_speech(args.text, args.output, lang=args.lang, rate=args.rate)

    if args.play and os.path.exists(out_file):
        try:
            import winsound
            print("[*] Playing audio...")
            winsound.PlaySound(out_file, winsound.SND_FILENAME)
        except Exception as e:
            print(f"[!] Playback notice: {e}")


if __name__ == "__main__":
    main()


DhvaniVoiceSynthesizer = ParshvVoiceSynthesizer
