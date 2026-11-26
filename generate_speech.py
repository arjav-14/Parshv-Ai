import os
import sys
import re
import argparse
import soundfile as sf
import torch

# Ensure UTF-8 on Windows
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from parshv_core import ParshvModel, ParshvPipeline, ParshvModel, ParshvPipeline
from lexicon import normalize_speech_text

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(CURRENT_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)


class ParshvTTS:
    def __init__(self):
        print("=" * 70)
        print("   PARSHV-TTS MULTI-LINGUAL NEURAL ENGINE (24 kHz HD)")
        print("   Proprietary Checkpoint: models/parshv_voice_model.pth")
        print("=" * 70)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"[+] Hardware acceleration: {self.device}")

        # Model checkpoint
        self.custom_model_path = os.path.join(CURRENT_DIR, "models", "parshv_voice_model.pth")
        if not os.path.exists(self.custom_model_path):
            raise FileNotFoundError(f"[ERROR] Proprietary model not found at: {self.custom_model_path}")

        print(f"[*] Loading Parshv neural weights: {self.custom_model_path}")
        ckpt = torch.load(self.custom_model_path, map_location=self.device, weights_only=False)
        self.custom_model = ParshvModel().to(self.device)
        self.custom_model.load_state_dict(ckpt["model_state_dict"])
        self.custom_model.eval()

        self.custom_voices = ckpt.get("voices", {})
        if not self.custom_voices:
            raise RuntimeError("[ERROR] No proprietary Parshv voice profiles found in checkpoint!")

        print(f"[+] Active Parshv voice profiles inside checkpoint: {list(self.custom_voices.keys())}")

        self.pipeline_en = None
        self.pipeline_hi = None
        self.pipeline_mr = None

    def get_pipeline(self, lang: str):
        if lang in ["en", "english"]:
            if self.pipeline_en is None:
                print("[*] Loading Parshv English Voice from checkpoint...")
                self.pipeline_en = ParshvPipeline(lang_code="en", model=self.custom_model)
            voice = self.custom_voices["en"].cpu()
            return self.pipeline_en, voice

        elif lang in ["hi", "hindi"]:
            if self.pipeline_hi is None:
                print("[*] Loading Parshv Hindi Voice from checkpoint...")
                self.pipeline_hi = ParshvPipeline(lang_code="hi", model=self.custom_model)
            voice = self.custom_voices["hi"].cpu()
            return self.pipeline_hi, voice

        elif lang in ["mr", "marathi"]:
            if self.pipeline_mr is None:
                print("[*] Loading Parshv Marathi Voice from checkpoint...")
                self.pipeline_mr = ParshvPipeline(lang_code="mr", model=self.custom_model)
            voice = self.custom_voices["mr"].cpu()
            return self.pipeline_mr, voice

        else:
            raise ValueError(f"Unsupported language code: {lang}. Choose 'en', 'hi', or 'mr'.")

    def synthesize(self, text: str, lang: str = "en", output_path: str = None):
        pipeline, voice = self.get_pipeline(lang)
        print(f"\n[*] Synthesizing [{lang.upper()}]: \"{text}\"")

        # Commercial Lexicon Normalization (Brand, Acronyms, Currencies, Titles)
        spoken_text = normalize_speech_text(text, lang=lang)
        if spoken_text != text:
            print(f"[+] Lexicon Pronunciation Form: \"{spoken_text}\"")

        audio_chunks = []
        for gs, ps, audio in pipeline(spoken_text, voice=voice, speed=1.0):
            audio_chunks.append(audio.numpy() if isinstance(audio, torch.Tensor) else audio)

        if not audio_chunks:
            raise RuntimeError("Synthesis produced no audio.")

        full_audio = audio_chunks[0] if len(audio_chunks) == 1 else np.concatenate(audio_chunks)

        if output_path is None:
            output_path = os.path.join(OUTPUT_DIR, f"parshv_{lang}_speech.wav")

        sf.write(output_path, full_audio, 24000)
        duration = len(full_audio) / 24000
        print(f"[SUCCESS] Saved to: {output_path}")
        print(f"  Duration: {duration:.2f}s | Sample Rate: 24,000 Hz | Quality: Studio Neural HD")
        return output_path


def main():
    parser = argparse.ArgumentParser(description="Parshv-TTS Studio Neural Speech Synthesis")
    parser.add_argument("--text", type=str, default="नमस्ते! ध्वनि वॉइस असिस्टेंट में आपका स्वागत है।", help="Text to speak")
    parser.add_argument("--lang", type=str, default="hi", choices=["en", "hi", "mr"], help="Language: en, hi, or mr")
    parser.add_argument("--out", type=str, default=None, help="Output wav path")

    args = parser.parse_args()

    engine = ParshvTTS()
    engine.synthesize(args.text, lang=args.lang, output_path=args.out)


if __name__ == "__main__":
    main()


DhvaniTTS = ParshvTTS
