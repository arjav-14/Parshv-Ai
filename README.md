---
title: Parshv AI — Indic TTS
emoji: 🎙️
colorFrom: yellow
colorTo: orange
sdk: gradio
sdk_version: 4.44.0
app_file: app_gradio.py
pinned: false
license: apache-2.0
short_description: 24 kHz Neural TTS for Hindi, Marathi & English
---

# Parshv AI — Neural TTS Engine

**24 kHz HD multilingual text-to-speech for Hindi, Marathi & English.**

Built with a custom-trained 81M-parameter neural model running on FastAPI.

## Voices
| Voice | Language | Gender | Style |
|-------|----------|--------|-------|
| Tara | English | Female | Broadcast |
| Reyansh | English | Male | Narration |
| Diya | Hindi | Female | Conversational |
| Anvi | Hindi | Female | Storytelling |
| Karan | Hindi | Male | Long-form |
| Daksh | Hindi | Male | IVR |
| Siya | Marathi | Female | Conversational |

## API
```
POST /v1/tts/synthesize
Authorization: Bearer YOUR_KEY
{"text": "नमस्ते!", "voice": "diya", "language": "hi"}
```
