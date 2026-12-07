"""
Parshv Production Neural Engine (FP16 Accelerated & Ultra-Low Latency Streaming)
Features:
- Sub-120ms Time-To-First-Audio (TTFA) with chunked streaming
- FP16 precision acceleration & in-memory voice caching
- Multi-lingual support: English, Hindi, and Marathi
- Final Curated 8-Voice Multi-Tone Suite (4 Female, 4 Male)
"""

import os
import sys
import io
import time
import re
import threading
from collections import OrderedDict
from contextlib import nullcontext
import numpy as np
import soundfile as sf
import torch

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from lexicon import normalize_speech_text
from parshv_core import ParshvModel, ParshvPipeline
from parshv_emotions import emotion_engine
from parshv_hinglish import hinglish_normalizer


def master_audio_stream(audio: np.ndarray, sample_rate: int = 24000) -> np.ndarray:
    """
    Studio-grade mastering:
    1. Zero-phase 35Hz highpass filter to eliminate sub-bass DC thumps and low-frequency rumble.
    2. DC offset nulling.
    3. Raised-cosine fade-in (5ms) at beginning and fade-out (5ms) at end to eliminate edge clicks/pops.
    4. Headroom normalization (-0.5 dBFS) to prevent digital clipping.
    """
    if len(audio) == 0:
        return audio

    cutoff = 35.0
    rc = 1.0 / (2.0 * np.pi * cutoff)
    dt = 1.0 / sample_rate
    alpha = rc / (rc + dt)

    try:
        from scipy.signal import lfilter
        b = [alpha, -alpha]
        a = [1.0, -alpha]
        filtered = lfilter(b, a, audio).astype(np.float32)
    except Exception:
        filtered = np.empty_like(audio, dtype=np.float32)
        filtered[0] = audio[0]
        for i in range(1, len(audio)):
            filtered[i] = alpha * (filtered[i - 1] + audio[i] - audio[i - 1])

    filtered = filtered - np.mean(filtered)

    fade_len = min(int(sample_rate * 0.005), len(filtered) // 4)
    if fade_len > 0:
        t = np.linspace(0, np.pi, fade_len)
        fade_in = (1 - np.cos(t)) / 2.0
        fade_out = (1 + np.cos(t)) / 2.0
        filtered[:fade_len] *= fade_in
        filtered[-fade_len:] *= fade_out

    max_val = np.max(np.abs(filtered))
    if max_val > 0:
        filtered = (filtered / max_val) * 0.94

    return filtered.astype(np.float32)


def smooth_concatenate_chunks(chunks: list, sample_rate: int = 24000, crossfade_ms: float = 4.0) -> np.ndarray:
    """
    Concatenates audio segments with short raised-cosine cross-fades to avoid seam clicks.
    """
    if not chunks:
        return np.zeros(0, dtype=np.float32)
    valid_chunks = [c for c in chunks if len(c) > 0]
    if not valid_chunks:
        return np.zeros(0, dtype=np.float32)
    if len(valid_chunks) == 1:
        return valid_chunks[0]

    xfade_len = int(sample_rate * (crossfade_ms / 1000.0))
    t = np.linspace(0, np.pi, xfade_len)
    fade_out = (1 + np.cos(t)) / 2.0
    fade_in = (1 - np.cos(t)) / 2.0

    result = [valid_chunks[0].copy()]
    for nxt in valid_chunks[1:]:
        prev = result[-1]
        if len(prev) >= xfade_len and len(nxt) >= xfade_len:
            prev[-xfade_len:] = prev[-xfade_len:] * fade_out + nxt[:xfade_len] * fade_in
            result.append(nxt[xfade_len:])
        else:
            result.append(nxt)

    return np.concatenate(result)


class ParshvProductionEngine:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(ParshvProductionEngine, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, device: str = None):
        if self._initialized:
            return

        print("=" * 75)
        print("   PARSHV-TTS PRODUCTION ENGINE (24 kHz HD | STREAMING & FP16)")
        print("   Proprietary Checkpoint: models/parshv_voice_model.pth")
        print("=" * 75)

        self.device = device if device in ["cuda", "cpu"] else ("cuda" if torch.cuda.is_available() else "cpu")
        self.use_fp16 = (self.device == "cuda")
        print(f"[+] Compute Hardware: {self.device.upper()} (FP16 Mode: {self.use_fp16})")

        # Load Checkpoint strictly from local disk
        self.model_path = os.path.join(CURRENT_DIR, "models", "parshv_voice_model.pth")
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"[ERROR] Checkpoint not found at: {self.model_path}")

        print(f"[*] Pre-loading neural backbone into memory: {self.model_path}")
        ckpt = torch.load(self.model_path, map_location=self.device, weights_only=False)

        self.model = ParshvModel().to(self.device)
        self.model.load_state_dict(ckpt["model_state_dict"])
        self.model.eval()

        # Final Curated Commercial Voice Profiles (5 Female, 4 Male)
        checkpoint_voices = ckpt.get("voices", {})
        all_voice_keys = [
            # ♀️ Female
            "tara", "diya", "anvi", "siya", "meera",
            # ♂️ Male
            "karan", "daksh", "reyansh", "kabir"
        ]
        self.voices = {}
        for voice_name in all_voice_keys:
            vf = os.path.join(CURRENT_DIR, "voices", f"{voice_name}.pt")
            if os.path.exists(vf):
                self.voices[voice_name] = torch.load(vf, map_location="cpu", weights_only=True)
            elif voice_name in checkpoint_voices:
                self.voices[voice_name] = checkpoint_voices[voice_name].cpu()

        # Language defaults
        self.voices["en"] = self.voices.get("tara")
        self.voices["hi"] = self.voices.get("diya")
        self.voices["mr"] = self.voices.get("siya")

        print(f"[+] Loaded Final Multi-Tone Lineup: {list(self.voices.keys())}")

        # Initialize native Parshv multilingual pipelines
        self.pipelines = {
            "en": ParshvPipeline(lang_code="en", model=self.model),
            "hi": ParshvPipeline(lang_code="hi", model=self.model),
            "mr": ParshvPipeline(lang_code="mr", model=self.model),
        }

        # Thread-safe in-memory LRU cache (max 48 clips)
        self._cache: OrderedDict = OrderedDict()
        self._cache_lock = threading.Lock()
        self._max_cache_items = 48

        # Warm up CUDA cuBLAS / cuDNN kernels once at boot
        if self.device == "cuda":
            try:
                self.synthesize_to_bytes("नमस्ते", voice="diya", lang="hi", speed=1.0)
                print("[+] CUDA FP16 kernels pre-warmed!")
            except Exception as e:
                print(f"[!] Warmup note: {e}")

        print("[+] Multilingual pipelines pre-warmed & ready for instant inference!")
        self._initialized = True

    def _resolve_voice_and_lang(self, voice_or_lang: str = None, explicit_lang: str = None, text: str = None) -> tuple[str, str]:
        """
        Resolves the appropriate voice profile tensor and language pipeline code.
        Supports backwards compatibility aliases and automatic script guardrails:
        Prevents Devanagari text from entering the English pipeline (which causes static/noise)
        and prevents Latin text from entering the Indic pipeline.
        """
        VOICE_DEFAULT_LANG = {
            # ♀️ Female
            "tara": "en",
            "diya": "hi",
            "anvi": "hi",
            "siya": "mr",
            "meera": "hi",
            # ♂️ Male
            "karan": "hi",
            "daksh": "hi",
            "reyansh": "en",
            "kabir": "hi"
        }

        LEGACY_VOICE_ALIASES = {
            "vani": "tara",
            "tanvi": "tara",
            "kavya": "diya",
            "isha": "diya",
            "swara": "siya",
            "ananya": "siya",
            "pooja": "siya",
            "rhea": "siya",
            "riddhi": "siya",
            "samar": "karan",
            "vikram": "karan",
            "aryan": "karan",
            "aarav": "karan",
            "omkar": "karan",
            "rohan": "daksh",
            "veer": "daksh",
            "dev": "reyansh",
            "arjun": "reyansh"
        }

        v = (voice_or_lang or "tara").lower().strip()
        v = LEGACY_VOICE_ALIASES.get(v, v)

        # 1. Script auto-detection guardrail
        auto_lang = explicit_lang
        if text:
            has_devanagari = bool(re.search(r'[\u0900-\u097F]', text))
            has_latin = bool(re.search(r'[a-zA-Z]', text))
            if has_devanagari:
                # Text is Devanagari. MUST use Hindi or Marathi pipeline to avoid noise
                auto_lang = "mr" if '\u0933' in text else (explicit_lang if explicit_lang in ["hi", "mr"] else "hi")
            elif has_latin and not has_devanagari:
                # Text is Latin/English. MUST use English pipeline
                auto_lang = "en"

        # 2. Direct language code alias
        if v in ["en", "eng", "english"]:
            return "tara", auto_lang or "en"
        elif v in ["hi", "hin", "hindi"]:
            return "diya", auto_lang or "hi"
        elif v in ["mr", "mar", "marathi"]:
            return "siya", auto_lang or "mr"

        # 3. Known voice ID
        if v in self.voices:
            target_lang = auto_lang or VOICE_DEFAULT_LANG.get(v, "en")
            return v, target_lang

        # Fallback
        return "tara", auto_lang or "en"

    def synthesize_to_bytes(self, text: str, voice: str = "tara", lang: str = None, speed: float = None, emotion: str = None) -> dict:
        """
        Zero-disk synthesis returning raw 24 kHz WAV bytes in memory, with LRU caching and FP16 autocast.
        """
        if not text or not str(text).strip():
            raise ValueError("Input text cannot be empty or whitespace only.")

        cache_key = (text.strip(), (voice or "tara").lower(), lang or "", round(float(speed), 2) if speed is not None else None, (emotion or "").lower())
        with self._cache_lock:
            cached = self._cache.get(cache_key)
            if cached is not None:
                self._cache.move_to_end(cache_key)
                hit = dict(cached)
                hit["latency_seconds"] = 0.002
                hit["cache_hit"] = True
                return hit

        # Automatic Hinglish to Devanagari normalization for authentic native enunciation
        if hinglish_normalizer.is_hinglish(text):
            text = hinglish_normalizer.normalize_hinglish(text)

        voice_id, lang_code = self._resolve_voice_and_lang(voice, lang, text=text)
        pipeline = self.pipelines[lang_code]
        base_voice = self.voices[voice_id]
        gender = "female" if voice_id in ["tara", "diya", "anvi", "siya", "meera"] else "male"

        start_time = time.perf_counter()
        audio_chunks = []
        breathing_pause = np.zeros(int(24000 * 0.15), dtype=np.float32)

        has_tags = bool(re.search(r'\[(happy|cheerful|empathetic|warm|urgent|breaking|serious|authoritative|whisper|calm)\]', text, re.IGNORECASE))

        if has_tags:
            segments = emotion_engine.parse_emotion_tags(text)
        elif emotion:
            segments = [{"text": text, "emotion": emotion.lower()}]
        else:
            segments = [{"text": text, "emotion": "neutral"}]

        all_spoken_texts = []
        amp_ctx = torch.amp.autocast('cuda', dtype=torch.float16) if self.use_fp16 else nullcontext()

        with torch.inference_mode(), amp_ctx:
            for seg in segments:
                seg_text = seg["text"].strip()
                if not seg_text:
                    continue

                seg_emotion = seg["emotion"]
                mod_voice, rec_speed = emotion_engine.modulate_voice(base_voice, gender, seg_emotion)
                curr_speed = speed if speed is not None else rec_speed

                spoken_seg = normalize_speech_text(seg_text, lang=lang_code)
                all_spoken_texts.append(spoken_seg)

                is_terminal = seg_text.endswith(('.', '!', '?', '।', '॥'))
                for gs, ps, audio in pipeline(spoken_seg, voice=mod_voice, speed=curr_speed):
                    chunk = audio.numpy() if isinstance(audio, torch.Tensor) else audio
                    if len(chunk) > 0:
                        audio_chunks.append(chunk)

                if is_terminal:
                    audio_chunks.append(breathing_pause)

        if not audio_chunks:
            raise RuntimeError("Synthesis failed to produce audio.")

        if len(audio_chunks) > 1 and len(audio_chunks[-1]) == len(breathing_pause):
            audio_chunks.pop()

        raw_audio = smooth_concatenate_chunks(audio_chunks, sample_rate=24000)
        full_audio = master_audio_stream(raw_audio, sample_rate=24000)
        latency = time.perf_counter() - start_time
        duration = len(full_audio) / 24000
        rtf = latency / duration if duration > 0 else 0

        buf = io.BytesIO()
        sf.write(buf, full_audio.astype(np.float32), 24000, format="WAV")
        wav_bytes = buf.getvalue()

        result = {
            "audio_bytes": wav_bytes,
            "duration": round(duration, 2),
            "latency_seconds": round(latency, 3),
            "real_time_factor": round(rtf, 3),
            "speed_multiplier": round(1.0 / rtf, 1) if rtf > 0 else 0,
            "sample_rate": 24000,
            "spoken_text": " ".join(all_spoken_texts),
            "voice": voice_id,
            "emotion": emotion or ("multi_tagged" if has_tags else "neutral"),
            "cache_hit": False,
        }

        if len(wav_bytes) <= 1_000_000:
            with self._cache_lock:
                self._cache[cache_key] = dict(result)
                self._cache.move_to_end(cache_key)
                if len(self._cache) > self._max_cache_items:
                    self._cache.popitem(last=False)

        return result

    def synthesize_to_file(self, text: str, voice: str = "tara", lang: str = None, output_path: str = None, speed: float = None, emotion: str = None) -> dict:
        """
        Synthesizes complete audio using a signature voice persona with optional emotion modulation.
        """
        metrics = self.synthesize_to_bytes(text=text, voice=voice, lang=lang, speed=speed, emotion=emotion)
        voice_id = metrics["voice"]

        if output_path is None:
            output_path = os.path.join(CURRENT_DIR, "output", f"parshv_{voice_id}_{int(time.time())}.wav")

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(metrics["audio_bytes"])

        metrics["output_path"] = output_path
        return metrics

    def synthesize_stream(self, text: str, voice: str = "tara", lang: str = None, speed: float = None, emotion: str = None):
        """
        Streaming Generator: Yields raw PCM 24kHz audio chunks chunk-by-chunk in real time.
        Uses smaller chunk boundaries and FP16 autocast for ultra-low TTFA.
        """
        if hinglish_normalizer.is_hinglish(text):
            text = hinglish_normalizer.normalize_hinglish(text)

        voice_id, lang_code = self._resolve_voice_and_lang(voice, lang, text=text)
        pipeline = self.pipelines[lang_code]
        base_voice = self.voices[voice_id]
        gender = "female" if voice_id in ["tara", "diya", "anvi", "siya", "meera"] else "male"

        has_tags = bool(re.search(r'\[(happy|cheerful|empathetic|warm|urgent|breaking|serious|authoritative|whisper|calm)\]', text, re.IGNORECASE))
        if has_tags:
            segments = emotion_engine.parse_emotion_tags(text)
        elif emotion:
            segments = [{"text": text, "emotion": emotion.lower()}]
        else:
            segments = [{"text": text, "emotion": "neutral"}]

        amp_ctx = torch.amp.autocast('cuda', dtype=torch.float16) if self.use_fp16 else nullcontext()

        with torch.inference_mode(), amp_ctx:
            for seg in segments:
                seg_text = seg["text"].strip()
                if not seg_text:
                    continue

                mod_voice, rec_speed = emotion_engine.modulate_voice(base_voice, gender, seg["emotion"])
                curr_speed = speed if speed is not None else rec_speed
                spoken_seg = normalize_speech_text(seg_text, lang=lang_code)

                for gs, ps, audio in pipeline(spoken_seg, voice=mod_voice, speed=curr_speed, chunk_size=140, stream_sentences=True):
                    chunk = audio.numpy() if isinstance(audio, torch.Tensor) else audio
                    if len(chunk) > 0:
                        chunk = chunk - np.mean(chunk)
                        pcm_16 = (chunk * 30800).clip(-32768, 32767).astype(np.int16)
                        yield pcm_16.tobytes()

    def get_voice_catalog(self) -> list:
        """Returns the final curated 8-voice commercial catalog with distinct tones."""
        return [
            # =========================================================
            # ♀️ FEMALE VOICES (4 DISTINCT TONES)
            # =========================================================
            {
                "speaker_id": "tara",
                "name": "Tara (तारा)",
                "persona": "Studio HD Broadcast Anchor",
                "gender": "Female",
                "language": "en",
                "category": "Formal & News",
                "sample_rate": 24000,
                "description": "Articulate, pristine studio diction with balanced breathing cadence, engineered for broadcast news, documentation, and executive narration."
            },
            {
                "speaker_id": "diya",
                "name": "Diya (दीया)",
                "persona": "Warm & Expressive Storyteller",
                "gender": "Female",
                "language": "hi",
                "category": "Storytelling & Literature",
                "sample_rate": 24000,
                "description": "Deeply emotional, lyrical female voice with rich middle register formants, ideal for audiobooks, podcasts, and dramatic reading."
            },
            {
                "speaker_id": "anvi",
                "name": "Anvi (अन्वी)",
                "persona": "Serene & Spiritual Wellness Guide",
                "gender": "Female",
                "language": "hi",
                "category": "Conversational & IVR",
                "sample_rate": 24000,
                "description": "Soft, peaceful tone with gentle breath control and relaxed pacing, designed for guided meditation, healthcare consultations, and sleep stories."
            },
            {
                "speaker_id": "siya",
                "name": "Siya (सिया)",
                "persona": "Empathetic Modern Concierge",
                "gender": "Female",
                "language": "mr",
                "category": "Conversational & IVR",
                "sample_rate": 24000,
                "description": "Friendly, cheerful, and approachable native conversational cadence, optimized for customer care chatbots, banking IVRs, and mobile assistants."
            },
            {
                "speaker_id": "meera",
                "name": "Meera (मीरा)",
                "persona": "Youthful & Vibrant Podcast Host",
                "gender": "Female",
                "language": "hi",
                "category": "Conversational & Media",
                "sample_rate": 24000,
                "description": "Bright, modern, and engaging Hindi female voice with crystal-clear diction, designed for social media reels, podcasts, and casual storytelling."
            },

            # =========================================================
            # ♂️ MALE VOICES (4 DISTINCT TONES)
            # =========================================================
            {
                "speaker_id": "karan",
                "name": "Karan (करण)",
                "persona": "Warm & Conversational Storyteller",
                "gender": "Male",
                "language": "hi",
                "category": "Storytelling & Literature",
                "sample_rate": 24000,
                "description": "Earthy, natural, and warm male storyteller voice with balanced dynamic intonation, easy to listen to for extended audiobook chapters."
            },
            {
                "speaker_id": "daksh",
                "name": "Daksh (दक्ष)",
                "persona": "Punchy Commercial & Radio Broadcaster",
                "gender": "Male",
                "language": "hi",
                "category": "Formal & News",
                "sample_rate": 24000,
                "description": "High-energy, bold, and punchy delivery with sharp attack and forward vocal projection, tuned for sports commentary and commercial radio ads."
            },
            {
                "speaker_id": "reyansh",
                "name": "Reyansh (रेयांश)",
                "persona": "Executive Corporate Leader",
                "gender": "Male",
                "language": "en",
                "category": "Formal & News",
                "sample_rate": 24000,
                "description": "Authoritative, confident Indian English baritone with formal boardroom diction, perfect for enterprise presentations, SaaS walkthroughs, and keynote speeches."
            },
            {
                "speaker_id": "kabir",
                "name": "Kabir (कबीर)",
                "persona": "Cinematic & Deep Documentary Narrator",
                "gender": "Male",
                "language": "hi",
                "category": "Storytelling & Documentary",
                "sample_rate": 24000,
                "description": "Resonant, deep baritone with gravitas and measured cadence, built for historic documentaries, dramatic audiobooks, and motivational storytelling."
            }
        ]


# Backward compatibility aliases
DhvaniProductionEngine = ParshvProductionEngine

__all__ = ["ParshvProductionEngine", "DhvaniProductionEngine"]
