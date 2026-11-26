import os
import sys
import torch
import torch.nn as nn
import torchaudio.transforms as T
import soundfile as sf
import numpy as np

# Ensure UTF-8 output on Windows
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(CURRENT_DIR, "models", "appa_tts_24k_multilingual.pth")
OUTPUT_DIR = os.path.join(CURRENT_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Architecture definition matching training
class TextEncoder(nn.Module):
    def __init__(self, vocab_size, hidden_dim=256, num_layers=4, num_langs=3):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, hidden_dim, padding_idx=0)
        self.lang_embedding = nn.Embedding(num_langs, hidden_dim)
        self.layers = nn.ModuleList([
            nn.Sequential(
                nn.Conv1d(hidden_dim, hidden_dim, kernel_size=5, padding=2),
                nn.BatchNorm1d(hidden_dim),
                nn.ReLU(),
                nn.Dropout(0.1)
            ) for _ in range(num_layers)
        ])
        self.proj = nn.Linear(hidden_dim, hidden_dim)

    def forward(self, x, lang_id):
        emb = self.embedding(x) + self.lang_embedding(lang_id).unsqueeze(1)
        h = emb.transpose(1, 2)
        for layer in self.layers:
            h = layer(h) + h
        h = h.transpose(1, 2)
        return self.proj(h)

class AcousticDecoder(nn.Module):
    def __init__(self, hidden_dim=256, mel_dim=80):
        super().__init__()
        self.lstm = nn.LSTM(hidden_dim, hidden_dim, num_layers=2, batch_first=True, bidirectional=True)
        self.out_proj = nn.Linear(hidden_dim * 2, mel_dim)

    def forward(self, x):
        h, _ = self.lstm(x)
        return self.out_proj(h)

class AppaTTSModel(nn.Module):
    def __init__(self, vocab_size):
        super().__init__()
        self.encoder = TextEncoder(vocab_size)
        self.decoder = AcousticDecoder()

    def forward(self, text_seq, lang_id):
        enc_out = self.encoder(text_seq, lang_id)
        mel_pred = self.decoder(enc_out)
        return mel_pred


def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Checkpoint not found at: {MODEL_PATH}")

    print(f"[*] Loading model from {MODEL_PATH}...")
    ckpt = torch.load(MODEL_PATH, map_location="cpu", weights_only=False)
    vocab = ckpt["vocab"]
    char_to_id = ckpt["char_to_id"]
    lang_to_id = ckpt["lang_to_id"]

    model = AppaTTSModel(vocab_size=len(vocab) + 2)
    model.load_state_dict(ckpt["model_state_dict"])
    model.eval()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)
    print(f"[+] Model loaded successfully on {device}! (Trained for {ckpt.get('epoch', 100)} epochs)")
    return model, char_to_id, lang_to_id, device


def synthesize(model, char_to_id, lang_to_id, device, text, lang="en", output_filename="sample.wav"):
    seq = [char_to_id.get(c, 0) for c in text]
    seq_tensor = torch.tensor([seq], dtype=torch.long).to(device)
    lang_id_tensor = torch.tensor([lang_to_id.get(lang, 0)], dtype=torch.long).to(device)

    with torch.no_grad():
        mel_pred = model(seq_tensor, lang_id_tensor)  # [1, T, 80]
        mel_pred = mel_pred.transpose(1, 2)  # [1, 80, T]

        # Convert Mel to Audio waveform using inverse Mel + Griffin-Lim
        inv_mel = T.InverseMelScale(
            n_stft=1024 // 2 + 1,
            n_mels=80,
            sample_rate=24000
        ).to(device)
        spec = inv_mel(mel_pred.clamp(min=1e-5))

        griffin_lim = T.GriffinLim(
            n_fft=1024,
            win_length=1024,
            hop_length=256,
            n_iter=32
        ).to(device)
        waveform = griffin_lim(spec).squeeze().cpu().numpy()

    # Normalize audio
    if np.max(np.abs(waveform)) > 0:
        waveform = waveform / np.max(np.abs(waveform)) * 0.95

    out_path = os.path.join(OUTPUT_DIR, output_filename)
    sf.write(out_path, waveform.astype(np.float32), 24000)
    print(f"  [+] Generated ({lang.upper()}): {out_path} ({len(waveform)/24000:.2f}s)")
    return out_path


def main():
    print("=" * 70)
    print("   APPA-TTS 24kHz MULTI-LINGUAL OFFLINE INFERENCE TEST")
    print("=" * 70)

    model, char_to_id, lang_to_id, device = load_model()

    test_samples = [
        ("en", "Welcome to Appa voice assistant, your intelligent partner.", "test_english_24k.wav"),
        ("hi", "नमस्ते! आप्पा वॉइस असिस्टेंट में आपका हार्दिक स्वागत है।", "test_hindi_24k.wav"),
        ("mr", "नमस्कार! आप्पा व्हॉइस असिस्टंट मध्ये आपले सहर्ष स्वागत आहे.", "test_marathi_24k.wav")
    ]

    print("\n[*] Synthesizing test sentences across English, Hindi, and Marathi...")
    for lang, text, filename in test_samples:
        synthesize(model, char_to_id, lang_to_id, device, text, lang, filename)

    print("\n" + "=" * 70)
    print(f"🎉 All audio files are generated at: {OUTPUT_DIR}")
    print("Your model is 100% offline, requires zero API keys, and has zero running cost!")
    print("=" * 70)


if __name__ == "__main__":
    main()
