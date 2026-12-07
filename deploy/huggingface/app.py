"""
Parshv AI - Free Hugging Face Space (Gradio + FastAPI Microservice)
Dedicated 24 kHz Neural Speech Synthesis Engine for Free Hugging Face Spaces (16 GB RAM).
"""

import os
import sys
import io
import time
import numpy as np
import soundfile as sf
import torch
import gradio as gr
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

# ZeroGPU Decorator (Graceful Fallback)
try:
    import spaces
    gpu_decorator = spaces.GPU
except (ImportError, Exception):
    def gpu_decorator(fn):
        return fn

from parshv_engine import ParshvProductionEngine

# 1. Initialize Neural Acoustic Engine
print("[*] Loading Parshv Acoustic Engine on Hugging Face Space...")
engine = ParshvProductionEngine()
print(f"[+] Engine loaded successfully on {engine.device.upper()} (FP16: {engine.use_fp16})")

# 2. Setup FastAPI App for Render API integration
fastapi_app = FastAPI(
    title="Parshv Neural Speech Engine (Hugging Face Microservice)",
    version="1.0.0",
    docs_url="/docs"
)

fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TTSRequest(BaseModel):
    text: Optional[str] = Field(None, example="नमस्ते, पारश्व एआई में आपका स्वागत है।")
    inputs: Optional[List[str]] = Field(None, example=["Welcome to Parshv AI"])
    voice: Optional[str] = Field("diya", example="diya")
    speaker: Optional[str] = Field(None, example="diya")
    language: Optional[str] = Field(None, example="hi")
    target_language_code: Optional[str] = Field(None, example="hi-IN")
    speed: Optional[float] = Field(1.0, example=1.0)
    pace: Optional[float] = Field(None, example=1.0)
    emotion: Optional[str] = Field(None, example="neutral")

@fastapi_app.get("/health")
def health():
    return {
        "status": "online",
        "service": "Parshv Neural Speech Engine",
        "sample_rate": 24000,
        "device": engine.device.upper(),
        "timestamp": time.time()
    }

@fastapi_app.get("/v1/voices")
def get_voices():
    return {
        "count": len(engine.get_voice_catalog()),
        "voices": engine.get_voice_catalog()
    }

@gpu_decorator
def run_neural_synthesis(text, voice, lang, speed, emotion=None):
    return engine.synthesize_to_bytes(text=text, voice=voice, lang=lang, speed=speed, emotion=emotion)

@fastapi_app.post("/v1/synthesize")
def synthesize(req: TTSRequest):
    text_content = req.text
    if not text_content and req.inputs and len(req.inputs) > 0:
        text_content = " ".join(req.inputs)

    if not text_content or not str(text_content).strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    voice = req.voice or req.speaker or "diya"
    speed = req.pace if req.pace is not None else (req.speed if req.speed is not None else 1.0)
    lang = req.language or req.target_language_code

    try:
        metrics = run_neural_synthesis(
            text=text_content,
            voice=voice,
            lang=lang,
            speed=speed,
            emotion=req.emotion
        )

        audio_bytes = metrics["audio_bytes"]

        lat_ms = int(metrics.get("latency_seconds", 0.5) * 1000) if "latency_seconds" in metrics else int(metrics.get("latency_ms", 500))
        dur_sec = metrics.get("duration", metrics.get("duration_seconds", 3.0))
        rtf_val = metrics.get("real_time_factor", metrics.get("rtf", 1.0))
        voice_id_val = metrics.get("voice", metrics.get("voice_id", voice))

        headers = {
            "Content-Type": "audio/wav",
            "X-Inference-Latency-Ms": str(lat_ms),
            "X-Audio-Duration": str(dur_sec),
            "X-Real-Time-Factor": f"{rtf_val}x",
            "X-Voice-Id": str(voice_id_val)
        }

        return Response(content=audio_bytes, media_type="audio/wav", headers=headers)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")

@gpu_decorator
def run_neural_stream(text, voice, lang, speed, emotion=None):
    for chunk in engine.synthesize_stream(text=text, voice=voice, lang=lang, speed=speed, emotion=emotion):
        yield chunk

@fastapi_app.post("/v1/stream")
def stream(req: TTSRequest):
    text_content = req.text
    if not text_content and req.inputs and len(req.inputs) > 0:
        text_content = " ".join(req.inputs)

    if not text_content or not str(text_content).strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    voice = req.voice or req.speaker or "diya"
    speed = req.pace if req.pace is not None else (req.speed if req.speed is not None else 1.0)
    lang = req.language or req.target_language_code

    def audio_generator():
        for chunk in run_neural_stream(text=text_content, voice=voice, lang=lang, speed=speed, emotion=req.emotion):
            yield chunk

    return StreamingResponse(
        audio_generator(),
        media_type="audio/pcm;rate=24000;channels=1"
    )

# 3. Setup Gradio Web UI for Direct Testing
@gpu_decorator
def gradio_synthesize(text, voice, speed):
    if not text.strip():
        return None
    metrics = engine.synthesize_to_file(text=text.strip(), voice=voice, speed=speed)
    return metrics["output_path"]

with gr.Blocks(title="Parshv AI - Neural Voice Studio", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🎙️ Parshv AI — 24 kHz Indic Speech Engine")
    gr.Markdown("High-Fidelity Neural Speech Synthesis for Hindi, Marathi, and Indian English.")

    with gr.Row():
        with gr.Column():
            text_input = gr.Textbox(
                label="Text to Synthesize",
                value="नमस्ते, पारश्व एआई में आपका स्वागत है।",
                lines=3
            )
            voice_select = gr.Dropdown(
                choices=["diya", "tara", "siya", "anvi", "meera", "karan", "kabir", "daksh", "reyansh"],
                value="diya",
                label="Voice Persona"
            )
            speed_input = gr.Slider(minimum=0.5, maximum=1.5, value=1.0, step=0.1, label="Speed / Pace")
            btn = gr.Button("Generate 24 kHz Speech", variant="primary")

        with gr.Column():
            audio_output = gr.Audio(label="Synthesized Speech (24 kHz Studio WAV)", type="filepath")

    btn.click(gradio_synthesize, inputs=[text_input, voice_select, speed_input], outputs=[audio_output])

# 4. Mount Gradio interface into FastAPI app
app = gr.mount_gradio_app(fastapi_app, demo, path="/")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 7860))
    uvicorn.run(app, host="0.0.0.0", port=port)
