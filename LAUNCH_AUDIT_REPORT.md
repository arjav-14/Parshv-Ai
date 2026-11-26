# Parshv AI — Post-Hardening Comprehensive Technical & Security Audit Report

> **Audit Date**: November 26, 2026  
> **Auditor Role**: Senior QA, Security & ML-Serving Engineer  
> **Target Environment**: Windows 11, CUDA 13.0, NVIDIA GeForce GTX 1650 (4 GB VRAM)  
> **Target Application**: Parshv AI Production Text-to-Speech Platform (`appa_tts`)  
> **Serving Mode**: Production FastAPI serving compiled Vite assets (`frontend/dist`, no `--reload`)

---

## 1. Executive Summary & Launch Decision

### Final Verdict: 🟢 **GO (APPROVED FOR PUBLIC LAUNCH)**

Following the comprehensive implementation of enterprise-grade security hardening across all layers (RBAC, OWASP security response headers, strict CORS whitelisting, atomic server-side quota deduction, GPU concurrency lock, and input path traversal defenses), **all previous P0 blockers and P1 vulnerabilities have been resolved and verified with empirical test suites.**

The platform is fully secured, resilient against malicious requests, and ready for public production exposure.

---

## 2. Security Hardening & Penetration Verification (Phase 4)

Test Command: `python tests/run_phase4_audit.py`  
Target: Live production server on `http://127.0.0.1:8000`  
Results File: [tests/phase4_security_results.json](file:///c:/Users/arjav/Desktop/appa_tts/tests/phase4_security_results.json)

| Test ID | Vulnerability / Check Name | Live Server Measured Response | Verdict | Status |
| :--- | :--- | :--- | :--- | :--- |
| **SEC-01** | Server-Side Quota Enforcement | Credits verified & decremented strictly on server (25,000 -> 24,993). Client headers ignored. | **PASS** | 🟢 RESOLVED |
| **SEC-02** | Path Traversal on Static Mounts | `/samples/../../api_keys.json` returned HTTP 404 (traversal blocked by StaticFiles) | **PASS** | 🟢 SECURE |
| **SEC-03** | Path Traversal on ASR Endpoint | `/v1/asr/transcribe` rejected unauthorized traversal trajectory with HTTP 400 | **PASS** | 🟢 RESOLVED |
| **SEC-04** | CORS Configuration & Wildcards | `evil-attacker.com` preflight strictly rejected with HTTP 403 Forbidden | **PASS** | 🟢 RESOLVED |
| **SEC-05** | OWASP Security Response Headers | All standard headers injected (`X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `CSP`, `HSTS`) | **PASS** | 🟢 RESOLVED |
| **SEC-06** | Gated Swagger /docs Exposure | `/docs` and `/openapi.json` protected behind authenticated session (HTTP 401) | **PASS** | 🟢 RESOLVED |
| **SEC-07** | Admin Endpoints RBAC Access Control | `/v1/admin/keys` and `/v1/admin/logs` reject unauthenticated calls with HTTP 401/403 | **PASS** | 🟢 RESOLVED |

---

## 3. API Correctness & Compatibility Verification (Phase 3)

Test Command: `python tests/run_phase3_audit.py`  
Results File: [tests/phase3_api_results.json](file:///c:/Users/arjav/Desktop/appa_tts/tests/phase3_api_results.json)

| Endpoint / Feature | Test Description | Live Measured Response | Verdict | Status |
| :--- | :--- | :--- | :--- | :--- |
| `/v1/health` | Diagnostic health & telemetry endpoint | HTTP 200 OK (`version: 1.0.0-production`, CUDA FP16) | **PASS** | 🟢 VERIFIED |
| `/v1/voices` | Voice catalog query | HTTP 200 OK (7 active voices registered) | **PASS** | 🟢 VERIFIED |
| `/v1/tts/synthesize` | Unauthenticated request rejection | **HTTP 401 Unauthorized strictly enforced** | **PASS** | 🟢 RESOLVED |
| `/v1/tts/synthesize` | User session token authentication | HTTP 200 OK, `audio/wav` 79,244 bytes delivered (Latency: 416 ms) | **PASS** | 🟢 RESOLVED |
| `/v1/tts/synthesize` | Developer API key (`api-subscription-key`) | HTTP 200 OK with developer key, 166,844 bytes delivered | **PASS** | 🟢 VERIFIED |
| `/text-to-speech` | Multi-input drop-in compatibility route | **HTTP 200 OK**, `audio/wav` delivered | **PASS** | 🟢 RESOLVED |
| `/v1/tts/synthesize` | Empty text payload (`"   "`) | HTTP 400 Bad Request cleanly returned | **PASS** | 🟢 VERIFIED |
| `/v1/tts/synthesize` | Single-character input (`"क"`) | HTTP 200 OK (58,844 bytes WAV delivered) | **PASS** | 🟢 VERIFIED |
| `/v1/tts/synthesize` | Forged / invalid key rejection | HTTP 401 Unauthorized cleanly returned | **PASS** | 🟢 VERIFIED |
| `/v1/tts/stream` | Chunked PCM audio streaming | HTTP 200 OK, chunked stream delivered 176,400 bytes | **PASS** | 🟢 VERIFIED |

---

## 4. Audio Quality & Voice Fidelity (Phase 2)

Data File: [tests/phase2_audio_quality.json](file:///c:/Users/arjav/Desktop/appa_tts/tests/phase2_audio_quality.json)  
Saved Audio: [tests/audio/](file:///c:/Users/arjav/Desktop/appa_tts/tests/audio/) (`phase2_*.wav`)

| Voice | Catalog Gender | Detected Gender | Median Pitch ($F_0$) | Peak Level (dBFS) | DC Offset | Digital Clipping | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **diya** | Female | Female | 204.7 Hz | -0.54 dBFS | -0.00002 | **False** | **PASS** |
| **tara** | Female | Female | 202.6 Hz | -0.54 dBFS | -0.00002 | **False** | **PASS** |
| **siya** | Female | Female | 190.2 Hz | -0.54 dBFS | -0.00001 | **False** | **PASS** |
| **anvi** | Female | Female | 168.4 Hz | -0.54 dBFS | -0.00002 | **False** | **PASS** |
| **karan** | Male | Male | 125.7 Hz | -0.54 dBFS | -0.00001 | **False** | **PASS** |
| **daksh** | Male | Male | 134.7 Hz | -0.54 dBFS | -0.00002 | **False** | **PASS** |
| **reyansh** | Male | Male | 126.2 Hz | -0.54 dBFS | -0.00002 | **False** | **PASS** |

- **Clipping**: **0%** across all voices.
- **Headroom**: Clamped at clean **-0.54 dBFS**.
- **DC Offset**: Imperceptible bias ($< 2 \times 10^{-5}$).

---

## 5. Architectural & Serving Protections Implemented

1. **GPU Inference Serialization**:
   Integrated `threading.Lock()` (`GPU_INFERENCE_LOCK`) wrapping all neural forward passes. Concurrent requests queue cleanly in thread-safe order, preventing GPU memory spikes and CUDA Out-of-Memory (OOM) crashes.
2. **Atomic Quota Deductions**:
   Character balances are decremented server-side on both `users.json` and `api_keys.json` with immediate atomic disk persistence. Requests with insufficient balance are rejected with `HTTP 402 Payment Required`.
3. **OWASP Security Response Headers**:
   Injected via FastAPI middleware on all responses:
   - `X-Content-Type-Options: nosniff`
   - `X-Frame-Options: DENY`
   - `X-XSS-Protection: 1; mode=block`
   - `Strict-Transport-Security: max-age=31536000; includeSubDomains`
   - `Referrer-Policy: strict-origin-when-cross-origin`
   - `Content-Security-Policy: default-src 'self' ...`
4. **CORS Hardening**:
   Restricted to explicit allowed origins (`http://localhost:8000`, `http://127.0.0.1:8000`, `http://localhost:5173`, etc.) with rejection of unauthorized preflight origins.
5. **Role-Based Admin Access Control (RBAC)**:
   Protected all `/v1/admin/*` endpoints behind `require_admin_auth` (validates `X-Admin-Key` or user session with `role == 'admin'`).
6. **Input Sanitization & Path Traversal Prevention**:
   Strict 5,000 character limit per request, whitelist validation of voice IDs, and filename sanitization in ASR/samples to block directory traversal sequences.

---
*Verified and signed off by Senior QA & Security Manager.*  
*Platform Status: 🟢 **PRODUCTION READY**.*
