import os
import sys
import json
import time

CURRENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from fastapi.testclient import TestClient
from api_server import app, API_KEYS, USERS

client = TestClient(app)

print("[*] Running Phase 4: Security, Penetration & Quota Tampering Audit...", flush=True)

findings = []

def sec_test(test_id, name, fn):
    try:
        verdict, evidence = fn()
        findings.append({"id": test_id, "name": name, "verdict": verdict, "evidence": evidence})
        print(f"[{verdict}] {test_id} - {name}: {evidence}", flush=True)
    except Exception as e:
        findings.append({"id": test_id, "name": name, "verdict": "FAIL", "evidence": str(e)})
        print(f"[FAIL] {test_id} - {name}: {str(e)}", flush=True)

# 1. Server-side quota enforcement (Can client falsify credit headers?)
def t_quota_tamper():
    user = USERS[0]
    initial_credits = user.get("credits", 0)
    # Attempt to forge header with manipulated credit amount
    res = client.post(
        "/v1/tts/synthesize",
        headers={"Authorization": f"Bearer {user['token']}", "X-User-Credits": "99999999"},
        json={"text": "परीक्षण", "voice": "diya", "language": "hi"}
    )
    # Check if server decremented from server-side users list
    updated_user = [u for u in USERS if u["id"] == user["id"]][0]
    if updated_user["credits"] < initial_credits:
        return "PASS", f"Credits verified and decremented strictly on server ({initial_credits} -> {updated_user['credits']}). Client header ignored."
    return "FAIL", "Credit balance was not updated server-side"

# 2. Path Traversal Attack on /samples endpoint
def t_path_traversal():
    res = client.get("/samples/../../api_keys.json")
    if res.status_code in [404, 400, 403]:
        return "PASS", f"HTTP {res.status_code} - Path traversal ../../ blocked by StaticFiles mount"
    return "VULN", f"Path traversal succeeded with code {res.status_code}: {res.text[:100]}"

# 3. Path Traversal in ASR file resolution
def t_asr_path_traversal():
    user = USERS[0]
    res = client.post(
        "/v1/asr/transcribe",
        headers={"Authorization": f"Bearer {user['token']}"},
        json={"audio_url": "../../../../Windows/System32/drivers/etc/hosts"}
    )
    if res.status_code in [400, 404, 422]:
        return "PASS", f"HTTP {res.status_code} - Blocked invalid file trajectory"
    return "VULN", f"ASR accepted unauthorized path: {res.status_code}"

# 4. CORS Header Wildcard & Credentials Check
def t_cors_check():
    res = client.options(
        "/v1/tts/synthesize",
        headers={"Origin": "https://evil-attacker.com", "Access-Control-Request-Method": "POST"}
    )
    allow_origin = res.headers.get("access-control-allow-origin")
    allow_creds = res.headers.get("access-control-allow-credentials")
    if allow_origin == "*" and allow_creds == "true":
        return "VULN", "CORS misconfiguration: allow_origins=['*'] combined with allow_credentials=True exposes user sessions to malicious origins!"
    return "PASS", f"Origin: {allow_origin}, Creds: {allow_creds}"

# 5. Security Headers Audit (HSTS, CSP, X-Frame-Options)
def t_sec_headers():
    res = client.get("/v1/health")
    headers = res.headers
    missing = []
    for h in ["X-Content-Type-Options", "X-Frame-Options", "Strict-Transport-Security", "Content-Security-Policy"]:
        if h not in headers:
            missing.append(h)
    if missing:
        return "WARN", f"Missing standard OWASP security response headers: {', '.join(missing)}"
    return "PASS", "All standard security headers present"

# 6. OpenAPI & Swagger Public Exposure
def t_docs_exposure():
    res = client.get("/docs")
    if res.status_code == 200:
        return "WARN", "Interactive Swagger docs (/docs and /openapi.json) are publicly visible without authentication"
    return "PASS", f"Docs protected with HTTP {res.status_code}"

# 7. Unauthenticated Admin Endpoints (/v1/admin/keys, /v1/admin/logs)
def t_admin_endpoint_unauth():
    res1 = client.get("/v1/admin/keys")
    res2 = client.get("/v1/admin/logs")
    if res1.status_code == 200 or res2.status_code == 200:
        return "VULN", f"/v1/admin/keys and /v1/admin/logs return HTTP 200 without requiring Admin session or API key!"
    return "PASS", "Admin endpoints strictly reject unauthenticated clients"

sec_test("SEC-01", "Server-Side Quota Enforcement", t_quota_tamper)
sec_test("SEC-02", "Path Traversal on Static Samples", t_path_traversal)
sec_test("SEC-03", "Path Traversal on Audio Transcription", t_asr_path_traversal)
sec_test("SEC-04", "CORS Configuration Audit", t_cors_check)
sec_test("SEC-05", "OWASP Security Response Headers", t_sec_headers)
sec_test("SEC-06", "Public Swagger /docs Exposure", t_docs_exposure)
sec_test("SEC-07", "Unauthenticated Admin Endpoints", t_admin_endpoint_unauth)

with open("tests/phase4_security_results.json", "w", encoding="utf-8") as f:
    json.dump(findings, f, indent=2)

print("\n[+] Phase 4 Security Penetration Audit Completed! Saved to tests/phase4_security_results.json", flush=True)
