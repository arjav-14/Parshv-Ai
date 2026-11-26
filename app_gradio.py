"""
Parshv AI — Gradio wrapper for HuggingFace Spaces deployment.
Wraps the existing ParshvProductionEngine with a Gradio UI.
Run:  python app_gradio.py
"""

import os, sys, io, wave, struct, gradio as gr

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from parshv_engine import ParshvProductionEngine

print("[*] Loading Parshv engine...")
engine = ParshvProductionEngine()
print("[+] Engine ready.")

VOICES = [
    ("Tara — English Female",    "tara"),
    ("Reyansh — English Male",   "reyansh"),
    ("Diya — Hindi Female",      "diya"),
    ("Anvi — Hindi Female",      "anvi"),
    ("Karan — Hindi Male",       "karan"),
    ("Daksh — Hindi Male",       "daksh"),
    ("Siya — Marathi Female",    "siya"),
]
VOICE_CHOICES = [v[0] for v in VOICES]
VOICE_MAP     = {v[0]: v[1] for v in VOICES}

LANG_CHOICES = ["Auto-detect", "Hindi (hi)", "Marathi (mr)", "English (en)"]
LANG_MAP     = {"Auto-detect": None, "Hindi (hi)": "hi", "Marathi (mr)": "mr", "English (en)": "en"}

EMOTION_CHOICES = ["Neutral", "Happy", "Empathetic", "Urgent", "Serious", "Whisper", "Calm"]
EMOTION_MAP     = {e: e.lower() if e != "Neutral" else "" for e in EMOTION_CHOICES}


def synthesize(text, voice_label, lang_label, emotion_label, speed):
    text = text.strip()
    if not text:
        return None, "⚠ Please enter some text."
    voice   = VOICE_MAP.get(voice_label, "diya")
    lang    = LANG_MAP.get(lang_label, None)
    emotion = EMOTION_MAP.get(emotion_label, "")
    final_text = f"[{emotion}]{text}[/{emotion}]" if emotion else text
    try:
        metrics = engine.synthesize_to_file(text=final_text, voice=voice, lang=lang, speed=float(speed))
        wav_path = metrics["output_path"]
        info = (f"✅ {metrics['duration']:.1f}s audio · "
                f"{int(metrics['latency_seconds']*1000)} ms latency · "
                f"{metrics['real_time_factor']:.1f}× real-time · 24 kHz")
        return wav_path, info
    except Exception as e:
        return None, f"⚠ Error: {str(e)}"


with gr.Blocks(title="Parshv AI — Indic TTS", theme=gr.themes.Base()) as demo:
    gr.Markdown("# 🎙️ Parshv AI — Neural TTS\n**24 kHz HD · Hindi · Marathi · English · 81M params**")

    with gr.Row():
        with gr.Column(scale=1):
            voice_dd  = gr.Dropdown(VOICE_CHOICES, value="Diya — Hindi Female",   label="Voice")
            lang_dd   = gr.Dropdown(LANG_CHOICES,  value="Auto-detect",            label="Language")
            emot_dd   = gr.Dropdown(EMOTION_CHOICES, value="Neutral",              label="Emotion / Style")
            speed_sl  = gr.Slider(0.5, 1.5, value=1.0, step=0.05,                 label="Speed")
        with gr.Column(scale=2):
            text_in   = gr.Textbox(label="Text", lines=5,
                                   placeholder="नमस्ते! मैं परश्व हूँ। भारत की पहली 24 kHz neural TTS engine।")
            synth_btn = gr.Button("▶ Synthesize", variant="primary")
            audio_out = gr.Audio(label="Output Audio", type="filepath")
            info_out  = gr.Markdown()

    synth_btn.click(synthesize,
                    inputs=[text_in, voice_dd, lang_dd, emot_dd, speed_sl],
                    outputs=[audio_out, info_out])

    gr.Examples(
        examples=[
            ["नमस्ते! मैं परश्व हूँ। आपसे मिलकर बहुत खुशी हुई।", "Diya — Hindi Female", "Hindi (hi)", "Neutral", 1.0],
            ["नमस्कार! मी परश्व आहे — महाराष्ट्राची आवाज।", "Siya — Marathi Female", "Marathi (mr)", "Neutral", 1.0],
            ["Hello! I'm Parshv, India's first 24 kHz neural TTS engine.", "Tara — English Female", "English (en)", "Neutral", 1.0],
        ],
        inputs=[text_in, voice_dd, lang_dd, emot_dd, speed_sl],
    )


if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
