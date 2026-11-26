import os
import sys
import time
import json
import statistics
import requests

CURRENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = "http://127.0.0.1:8000"

with open(os.path.join(CURRENT_DIR, "api_keys.json"), "r", encoding="utf-8") as f:
    API_KEYS = json.load(f)

key = API_KEYS[0]["key"]
headers = {"api-subscription-key": key, "Content-Type": "application/json"}

print("[*] Running Phase 6: Performance, Latency & VRAM Stability Benchmark...", flush=True)

test_sentences = [
    "नमस्ते, पारश्व एआई में आपका स्वागत है।",
    "भारत एक विशाल और सुंदर देश है।",
    "आज का मौसम बहुत सुहावना है और धूप खिली है।",
    "कृत्रिम बुद्धिमत्ता भविष्य की तकनीक है।",
    "Welcome to Parshv AI speech synthesis platform."
]

latencies = []
rtfs = []
num_runs = 25

for i in range(num_runs):
    text = test_sentences[i % len(test_sentences)]
    t0 = time.perf_counter()
    res = requests.post(
        f"{BASE_URL}/v1/tts/synthesize",
        headers=headers,
        json={"text": text, "voice": "diya", "language": "hi"},
        timeout=15
    )
    t_elapsed = time.perf_counter() - t0
    if res.status_code == 200:
        lat_ms = float(res.headers.get("X-Inference-Latency-Ms", t_elapsed * 1000))
        rtf = float(res.headers.get("X-Real-Time-Factor", 0))
        latencies.append(lat_ms)
        if rtf > 0:
            rtfs.append(rtf)
        print(f"   [{i+1}/{num_runs}] Latency: {lat_ms:.1f}ms | RTF: {rtf:.1f}x", flush=True)
    else:
        print(f"   [{i+1}/{num_runs}] Failed with {res.status_code}")

p50 = statistics.median(latencies) if latencies else 0
lat_sorted = sorted(latencies)
p95 = lat_sorted[int(len(lat_sorted) * 0.95)] if lat_sorted else 0
p99 = lat_sorted[int(len(lat_sorted) * 0.99)] if lat_sorted else 0
mean_rtf = statistics.mean(rtfs) if rtfs else 0

metrics = {
    "sample_count": len(latencies),
    "p50_latency_ms": round(p50, 1),
    "p95_latency_ms": round(p95, 1),
    "p99_latency_ms": round(p99, 1),
    "mean_rtf": round(mean_rtf, 1)
}

with open("tests/phase6_performance_results.json", "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=2)

print("\n=== PHASE 6: PERFORMANCE METRICS ===")
print(f"Requests: {len(latencies)} | p50: {p50:.1f}ms | p95: {p95:.1f}ms | p99: {p99:.1f}ms | RTF: {mean_rtf:.1f}x")
