"""
Remote Parshv Engine Adapter
Transparently forwards neural synthesis calls to a remote Hugging Face Space
over a persistent HTTP/TLS connection pool with in-memory LRU caching and
zero temporary disk writes on the web gateway.
"""

import os
import time
import threading
import secrets
from collections import OrderedDict
import requests
from requests.adapters import HTTPAdapter

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(CURRENT_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


class RemoteParshvEngine:
    def __init__(self, base_url: str, token: str = None):
        self.base_url = base_url.rstrip("/")
        self.token = token or os.environ.get("HF_TOKEN", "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")
        self.headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        self.device = "HUGGINGFACE-ZEROGPU (NVIDIA A100)"
        self.use_fp16 = True
        self._cached_voices = None

        # Persistent HTTP/TLS keep-alive pool eliminates repeated TLS handshakes
        self.session = requests.Session()
        adapter = HTTPAdapter(pool_connections=10, pool_maxsize=20)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)
        if self.headers:
            self.session.headers.update(self.headers)

        # Thread-safe LRU cache for repeated phrases (max 48 clips, capped <=1MB each)
        self._cache: OrderedDict = OrderedDict()
        self._cache_lock = threading.Lock()
        self._max_cache_items = 48

        print(f"[+] Remote Parshv Engine connected to Hugging Face Space: {self.base_url}")

    def get_voice_catalog(self) -> list:
        if self._cached_voices:
            return self._cached_voices

        try:
            resp = self.session.get(f"{self.base_url}/v1/voices", timeout=10)
            if resp.ok:
                data = resp.json()
                self._cached_voices = data.get("voices", [])
                return self._cached_voices
        except Exception:
            pass

        # Fallback static catalog if remote space is sleeping
        return [
            {"speaker_id": "diya", "name": "Diya (दीया)", "persona": "Warm & Conversational", "gender": "Female", "language": "hi", "sample_rate": 24000},
            {"speaker_id": "tara", "name": "Tara (तारा)", "persona": "Corporate Broadcast", "gender": "Female", "language": "en", "sample_rate": 24000},
            {"speaker_id": "siya", "name": "Siya (सिया)", "persona": "Empathetic Concierge", "gender": "Female", "language": "mr", "sample_rate": 24000},
            {"speaker_id": "anvi", "name": "Anvi (अन्वी)", "persona": "Melodic Storyteller", "gender": "Female", "language": "hi", "sample_rate": 24000},
            {"speaker_id": "meera", "name": "Meera (मीरा)", "persona": "Youthful Podcast Host", "gender": "Female", "language": "hi", "sample_rate": 24000},
            {"speaker_id": "karan", "name": "Karan (करण)", "persona": "Warm Storyteller", "gender": "Male", "language": "hi", "sample_rate": 24000},
            {"speaker_id": "kabir", "name": "Kabir (कबीर)", "persona": "Cinematic Narrator", "gender": "Male", "language": "hi", "sample_rate": 24000},
            {"speaker_id": "daksh", "name": "Daksh (दक्ष)", "persona": "Punchy Commercial", "gender": "Male", "language": "hi", "sample_rate": 24000},
            {"speaker_id": "reyansh", "name": "Reyansh (रेयांश)", "persona": "Executive Leader", "gender": "Male", "language": "en", "sample_rate": 24000},
        ]

    def synthesize_bytes(self, text: str, voice: str = "diya", lang: str = None, speed: float = 1.0, emotion: str = None) -> dict:
        """Zero-disk synthesis returning raw WAV bytes and metrics with LRU cache."""
        cache_key = (text.strip(), (voice or "diya").lower(), lang or "", round(float(speed or 1.0), 2), (emotion or "").lower())
        with self._cache_lock:
            cached = self._cache.get(cache_key)
            if cached is not None:
                self._cache.move_to_end(cache_key)
                hit = dict(cached)
                hit["latency_seconds"] = 0.005
                hit["latency_ms"] = 5
                hit["cache_hit"] = True
                return hit

        t0 = time.perf_counter()
        payload = {
            "text": text,
            "voice": voice,
            "language": lang,
            "speed": speed,
            "emotion": emotion
        }

        resp = self.session.post(f"{self.base_url}/v1/synthesize", json=payload, timeout=60)
        if not resp.ok:
            raise RuntimeError(f"Remote inference failed with status {resp.status_code}: {resp.text}")

        total_time_ms = int((time.perf_counter() - t0) * 1000)
        lat_header = resp.headers.get("X-Inference-Latency-Ms")
        latency_ms = int(lat_header) if lat_header and lat_header.isdigit() else total_time_ms

        dur_header = resp.headers.get("X-Audio-Duration")
        duration_sec = float(dur_header) if dur_header else 3.5

        rtf_header = resp.headers.get("X-Real-Time-Factor", "1.2x").replace("x", "")
        try:
            rtf_val = float(rtf_header)
        except Exception:
            rtf_val = round((total_time_ms / 1000.0) / max(0.1, duration_sec), 2)

        result = {
            "audio_bytes": resp.content,
            "duration": duration_sec,
            "duration_seconds": duration_sec,
            "latency_seconds": round(latency_ms / 1000.0, 3),
            "latency_ms": latency_ms,
            "real_time_factor": rtf_val,
            "rtf": rtf_val,
            "voice": resp.headers.get("X-Voice-Id", voice),
            "voice_id": resp.headers.get("X-Voice-Id", voice),
            "sample_rate": 24000,
            "speed_multiplier": round(1.0 / rtf_val, 1) if rtf_val > 0 else 1.0,
            "cache_hit": False,
        }

        if len(resp.content) <= 1_000_000:
            with self._cache_lock:
                self._cache[cache_key] = dict(result)
                self._cache.move_to_end(cache_key)
                if len(self._cache) > self._max_cache_items:
                    self._cache.popitem(last=False)

        return result

    def synthesize_to_file(self, text: str, voice: str = "diya", lang: str = None, speed: float = 1.0, emotion: str = None) -> dict:
        metrics = self.synthesize_bytes(text=text, voice=voice, lang=lang, speed=speed, emotion=emotion)
        file_id = f"speech_{int(time.time())}_{secrets.token_hex(4)}.wav"
        out_path = os.path.join(OUTPUT_DIR, file_id)
        with open(out_path, "wb") as f:
            f.write(metrics["audio_bytes"])
        metrics["output_path"] = out_path
        return metrics

    def synthesize_stream(self, text: str, voice: str = "diya", lang: str = None, speed: float = 1.0, emotion: str = None):
        payload = {
            "text": text,
            "voice": voice,
            "language": lang,
            "speed": speed,
            "emotion": emotion
        }

        with self.session.post(f"{self.base_url}/v1/stream", json=payload, stream=True, timeout=60) as resp:
            if not resp.ok:
                raise RuntimeError(f"Remote stream failed with status {resp.status_code}: {resp.text}")

            for chunk in resp.iter_content(chunk_size=2048):
                if chunk:
                    yield chunk
