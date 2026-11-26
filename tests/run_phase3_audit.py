import os
import sys
import json
import time
import requests

CURRENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_URL = "http://127.0.0.1:8000"

with open(os.path.join(CURRENT_DIR, "api_keys.json"), "r", encoding="utf-8") as f:
    API_KEYS = json.load(f)

with open(os.path.join(CURRENT_DIR, "users.json"), "r", encoding="utf-8") as f:
    USERS = json.load(f)

print("[*] Running Phase 3: Comprehensive API Correctness Audit against live server...", flush=True)

test_results = []

def run_test(name, fn):
    try:
        status, detail = fn()
        test_results.append({"name": name, "status": status, "detail": detail})
        print(f"[{status}] {name}: {detail}", flush=True)
    except Exception as e:
        test_results.append({"name": name, "status": "FAIL", "detail": str(e)})
        print(f"[FAIL] {name}: {str(e)}", flush=True)

# Test 1: Health check
def t_health():
    res = requests.get(f"{BASE_URL}/v1/health", timeout=5)
    if res.status_code == 200 and res.json().get("status") == "online":
        return "PASS", f"Status 200 OK, Version: {res.json().get('version')}"
    return "FAIL", f"Unexpected response {res.status_code}"

# Test 2: Voice Catalog
def t_voices():
    res = requests.get(f"{BASE_URL}/v1/voices", timeout=5)
    data = res.json()
    if res.status_code == 200 and data.get("count", 0) >= 7:
        return "PASS", f"Status 200 OK, {data.get('count')} voices registered"
    return "FAIL", f"Expected >=7 voices, got {data}"

# Test 3: Unauthenticated /v1/tts/synthesize (Must return 401)
def t_unauth_synth():
    res = requests.post(f"{BASE_URL}/v1/tts/synthesize", json={"text": "Hello"}, timeout=5)
    if res.status_code == 401:
        return "PASS", "HTTP 401 Unauthorized correctly enforced"
    return "FAIL", f"Expected 401, got {res.status_code}: {res.text}"

# Test 4: Authenticated synthesis with Bearer User Token
def t_user_token_synth():
    user = USERS[0]
    token = user["token"]
    res = requests.post(
        f"{BASE_URL}/v1/tts/synthesize",
        headers={"Authorization": f"Bearer {token}"},
        json={"text": "नमस्ते", "voice": "diya", "language": "hi"},
        timeout=15
    )
    if res.status_code == 200 and res.headers.get("content-type") == "audio/wav":
        return "PASS", f"HTTP 200 OK, audio/wav {len(res.content)} bytes, Latency: {res.headers.get('X-Inference-Latency-Ms')}ms"
    return "FAIL", f"Expected 200 audio/wav, got {res.status_code}: {res.text}"

# Test 5: Authenticated synthesis with api-subscription-key
def t_api_key_synth():
    key = API_KEYS[0]["key"]
    res = requests.post(
        f"{BASE_URL}/v1/tts/synthesize",
        headers={"api-subscription-key": key},
        json={"text": "Hello world from developer API key", "voice": "karan", "language": "en"},
        timeout=15
    )
    if res.status_code == 200:
        return "PASS", f"HTTP 200 OK with developer key, {len(res.content)} bytes"
    return "FAIL", f"Got {res.status_code}: {res.text}"

# Test 6: Standard multi-input api-subscription-key header & inputs payload
def t_standard_header_compat():
    key = API_KEYS[0]["key"]
    res = requests.post(
        f"{BASE_URL}/text-to-speech",
        headers={"api-subscription-key": key},
        json={"inputs": ["नमस्ते भारत!"], "target_language_code": "hi-IN", "speaker": "diya"},
        timeout=15
    )
    if res.status_code == 200:
        return "PASS", f"HTTP 200 OK on /text-to-speech, audio/wav returned"
    return "FAIL", f"Got {res.status_code}: {res.text}"

# Test 7: Empty text rejected cleanly (400 Bad Request)
def t_empty_text():
    key = API_KEYS[0]["key"]
    res = requests.post(
        f"{BASE_URL}/v1/tts/synthesize",
        headers={"Authorization": f"Bearer {key}"},
        json={"text": "   "},
        timeout=5
    )
    if res.status_code == 400:
        return "PASS", "HTTP 400 Bad Request returned for empty text"
    return "FAIL", f"Expected 400, got {res.status_code}"

# Test 8: Single character synthesis
def t_single_char():
    key = API_KEYS[0]["key"]
    res = requests.post(
        f"{BASE_URL}/v1/tts/synthesize",
        headers={"Authorization": f"Bearer {key}"},
        json={"text": "क", "voice": "diya", "language": "hi"},
        timeout=15
    )
    if res.status_code == 200 and len(res.content) > 1000:
        return "PASS", f"HTTP 200 OK, single character synthesized ({len(res.content)} bytes)"
    return "FAIL", f"Single character failed: {res.status_code}"

# Test 9: Invalid / Revoked API key
def t_invalid_key():
    res = requests.post(
        f"{BASE_URL}/v1/tts/synthesize",
        headers={"Authorization": "Bearer parshv_live_invalidkey99999999"},
        json={"text": "test"},
        timeout=5
    )
    if res.status_code == 401:
        return "PASS", "HTTP 401 returned for forged key"
    return "FAIL", f"Expected 401, got {res.status_code}"

# Test 10: Chunked HTTP Streaming endpoint (/v1/tts/stream)
def t_http_streaming():
    key = API_KEYS[0]["key"]
    res = requests.post(
        f"{BASE_URL}/v1/tts/stream",
        headers={"Authorization": f"Bearer {key}"},
        json={"text": "नमस्कार, आजचे हवामान खूप छान आहे.", "voice": "siya", "language": "mr"},
        timeout=15,
        stream=True
    )
    if res.status_code == 200:
        total_bytes = 0
        for chunk in res.iter_content(chunk_size=4096):
            if chunk:
                total_bytes += len(chunk)
        if total_bytes > 2000:
            return "PASS", f"HTTP 200 OK, chunked stream delivered {total_bytes} bytes"
    return "FAIL", f"Streaming failed: {res.status_code}"

run_test("Health Endpoint Check", t_health)
run_test("Voice Catalog Check", t_voices)
run_test("Unauthenticated Synthesize Rejection", t_unauth_synth)
run_test("User Token Session Synthesize", t_user_token_synth)
run_test("Developer API Key Synthesize", t_api_key_synth)
run_test("Standard Multi-Input Compatibility Endpoint", t_standard_header_compat)
run_test("Empty Text Validation", t_empty_text)
run_test("Single Character Synthesis", t_single_char)
run_test("Invalid Key Rejection", t_invalid_key)
run_test("HTTP Chunked Streaming", t_http_streaming)

with open("tests/phase3_api_results.json", "w", encoding="utf-8") as f:
    json.dump(test_results, f, indent=2)

print("\n[+] Phase 3 API Correctness Suite Complete! Saved to tests/phase3_api_results.json", flush=True)
