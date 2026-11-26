import urllib.request
import json
import time
import numpy as np

BASE = "http://localhost:8000"

print("========================================================")
print("   PARSHV REAL-TIME STREAMING API AUDIT (/v1/tts/stream) ")
print("========================================================")

# 1. Test unauthenticated rejection
req_unauth = urllib.request.Request(
    f"{BASE}/v1/tts/stream",
    data=json.dumps({"text": "Hello"}).encode(),
    headers={"Content-Type": "application/json"}
)
try:
    urllib.request.urlopen(req_unauth)
    print("FAIL: Unauthenticated call was not rejected!")
except urllib.error.HTTPError as e:
    print(f"PASS: Unauthenticated call properly rejected with HTTP {e.code} ({e.reason})")

# 2. Test live streaming across Hindi, Marathi, and English
test_cases = [
    ("Hindi (Diya)", {"text": "नमस्ते, पारश्व एआई में आपका स्वागत है।", "voice": "diya", "language": "hi"}),
    ("English (Tara)", {"text": "Welcome to Parshv AI, the real-time speech engine.", "voice": "tara", "language": "en"}),
    ("Marathi (Siya)", {"text": "नमस्कार, पारश्व व्हॉईस इंजिनवर आपले स्वागत आहे.", "voice": "siya", "language": "mr"}),
]

for label, payload in test_cases:
    post_data = json.dumps(payload).encode()
    headers = {
        "Content-Type": "application/json",
        "api-subscription-key": "parshv_live_b19812f5183e8e90d68cd4e8cbb7e4a70216ec03"
    }
    req = urllib.request.Request(f"{BASE}/v1/tts/stream", data=post_data, headers=headers)
    
    t0 = time.perf_counter()
    with urllib.request.urlopen(req) as resp:
        status = resp.status
        content_type = resp.headers.get("Content-Type")
        
        chunks = []
        ttfa_ms = None
        
        while True:
            chunk = resp.read(4096)
            if not chunk:
                break
            if ttfa_ms is None:
                ttfa_ms = (time.perf_counter() - t0) * 1000
            chunks.append(chunk)
            
        total_time_ms = (time.perf_counter() - t0) * 1000
        total_bytes = sum(len(c) for c in chunks)
        
        raw_audio = b"".join(chunks)
        samples = np.frombuffer(raw_audio, dtype=np.int16)
        duration_sec = len(samples) / 24000.0
        peak = int(np.max(np.abs(samples))) if len(samples) > 0 else 0
        rtf = (total_time_ms / 1000.0) / max(0.001, duration_sec)
        
        print(f"\n[{label}]")
        print(f"  HTTP Status:       {status} ({content_type})")
        print(f"  Chunks Received:   {len(chunks)} chunks")
        print(f"  Audio Duration:    {duration_sec:.2f} seconds ({len(samples):,} PCM samples)")
        print(f"  Streamed Data:     {total_bytes:,} bytes")
        print(f"  Peak Amplitude:    {peak:,} / 32,767")
        print(f"  Time-To-First-Chunk (TTFA): {ttfa_ms:.1f} ms")
        print(f"  Total Stream Time: {total_time_ms:.1f} ms")
        print(f"  Real-Time Factor:  {rtf:.2f}x (Speedup: {1.0/rtf:.1f}x faster than realtime)")
        print(f"  Verdict:           {'PASS (Healthy 24kHz PCM stream)' if peak > 1000 and len(chunks) > 0 else 'FAIL'}")

print("\n========================================================")
print("STREAMING AUDIT COMPLETE")
print("========================================================")
