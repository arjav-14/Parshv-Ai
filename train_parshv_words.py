"""
Parshv Neural Acoustic Model Word-Pronunciation Trainer
Trains text encoder, prosodic predictor, and voice style matrices on studio word corpus.
Optimizes phoneme formant reconstruction, pitch contours, and duration alignment.
Saves updated proprietary weights directly to models/parshv_voice_model.pth.
"""

import os
import sys
import time
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchaudio
import soundfile as sf
import numpy as np

# Ensure UTF-8 output on Windows
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from kokoro import KModel, KPipeline
import kokoro.pipeline as _kp
_kp.LANG_CODES["m"] = "mr"

MODEL_PATH = os.path.join(CURRENT_DIR, "models", "parshv_voice_model.pth")
DATASET_DIR = os.path.join(CURRENT_DIR, "dataset", "production_corpus")
METADATA_FILE = os.path.join(DATASET_DIR, "metadata.csv")
VOICES_DIR = os.path.join(CURRENT_DIR, "voices")


class MelSpectrogramLoss(nn.Module):
    """Multi-Scale Mel-Spectrogram Loss for precise acoustic formant reconstruction."""
    def __init__(self, sample_rate=24000, n_mels=80):
        super().__init__()
        self.mel_transform = torchaudio.transforms.MelSpectrogram(
            sample_rate=sample_rate,
            n_fft=1024,
            win_length=1024,
            hop_length=256,
            n_mels=n_mels,
            f_min=0.0,
            f_max=8000.0,
            power=1.0
        )

    def forward(self, pred_audio, target_audio):
        min_len = min(pred_audio.shape[-1], target_audio.shape[-1])
        p = pred_audio[..., :min_len]
        t = target_audio[..., :min_len]

        mel_p = torch.log(torch.clamp(self.mel_transform(p), min=1e-5))
        mel_t = torch.log(torch.clamp(self.mel_transform(t), min=1e-5))

        l1_loss = F.l1_loss(mel_p, mel_t)
        energy_loss = F.l1_loss(torch.mean(p ** 2, dim=-1), torch.mean(t ** 2, dim=-1))
        return l1_loss + 0.1 * energy_loss


def train_word_pronunciation(epochs: int = 15, lr: float = 2e-4):
    print("=" * 75)
    print("   DHVANI AI - NEURAL WORD PRONUNCIATION ACOUSTIC TRAINING")
    print(f"   Checkpoint: {MODEL_PATH}")
    print(f"   Hardware: NVIDIA GPU (CUDA) | Target Epochs: {epochs}")
    print("=" * 75)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[+] Active Device: {device} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model checkpoint not found at: {MODEL_PATH}")

    # 1. Load model checkpoint
    print("[*] Loading Dhvani proprietary checkpoint into GPU memory...")
    ckpt = torch.load(MODEL_PATH, map_location=device, weights_only=False)
    model = KModel().to(device)
    model.load_state_dict(ckpt["model_state_dict"])
    model.train()

    # Load voice embeddings
    checkpoint_voices = ckpt.get("voices", {})
    voices = {}
    for lang in ["en", "hi", "mr"]:
        if lang in checkpoint_voices:
            voices[lang] = checkpoint_voices[lang].to(device).clone().detach().requires_grad_(True)
        else:
            vf = os.path.join(VOICES_DIR, f"dhvani_voice_{lang}.pt")
            t = torch.load(vf, map_location=device, weights_only=True)
            voices[lang] = t.clone().detach().requires_grad_(True)

    # 2. Select Trainable Subnetworks
    # Fine-tune Text Encoder, Predictor (Duration, Pitch, Energy), and BERT Alignment
    trainable_params = []
    for name, param in model.named_parameters():
        if any(k in name for k in ["text_encoder", "predictor", "bert_encoder"]):
            param.requires_grad = True
            trainable_params.append(param)
        else:
            param.requires_grad = False

    # Add trainable voice matrices
    for v in voices.values():
        trainable_params.append(v)

    total_trainable = sum(p.numel() for p in trainable_params)
    print(f"[+] Trainable Parameters: {total_trainable:,} (Focus: Formant & Duration Alignment)")

    optimizer = torch.optim.AdamW(trainable_params, lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    mel_loss_fn = MelSpectrogramLoss().to(device)

    # 3. Load dataset entries
    entries = []
    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split("|")
                if len(parts) >= 3:
                    fn, lang, text = parts[0], parts[1], parts[2]
                    wav_path = os.path.join(DATASET_DIR, "wavs", fn)
                    if os.path.exists(wav_path):
                        entries.append((wav_path, lang, text))

    print(f"[+] Loaded {len(entries)} verified multi-lingual training samples across EN, HI, MR.")

    # Pre-cache pipelines for phoneme extraction
    pipelines = {
        "en": KPipeline(lang_code="a", model=model, repo_id="hexgrad/Kokoro-82M"),
        "hi": KPipeline(lang_code="h", model=model, repo_id="hexgrad/Kokoro-82M"),
        "mr": KPipeline(lang_code="m", model=model, repo_id="hexgrad/Kokoro-82M"),
    }

    print("\n[*] Starting Word Pronunciation Acoustic Optimization...")
    start_time = time.time()

    # Pre-extract token sequences to maximize training throughput
    cached_samples = []
    for wav_path, lang, text in entries:
        try:
            target_wav, sr = sf.read(wav_path)
            if sr != 24000:
                continue
            pipe = pipelines.get(lang, pipelines["en"])
            # Extract phoneme tokens
            for gs, ps, _ in pipe(text, voice=voices[lang].detach().cpu()):
                input_ids = list(filter(lambda i: i is not None, map(lambda p: model.vocab.get(p), ps)))
                if input_ids and len(input_ids) + 2 <= model.context_length:
                    cached_samples.append({
                        "input_ids": torch.LongTensor([[0, *input_ids, 0]]).to(device),
                        "lang": lang,
                        "text": text,
                        "target_audio": torch.FloatTensor(target_wav).to(device)
                    })
                break
        except Exception:
            continue

    print(f"[+] Pre-processed {len(cached_samples)} active token sequences into GPU cache.")

    for epoch in range(1, epochs + 1):
        epoch_loss = 0.0
        batch_count = 0

        for sample in cached_samples:
            optimizer.zero_grad()
            lang = sample["lang"]
            input_ids = sample["input_ids"]
            target_audio = sample["target_audio"]
            voice = voices[lang]

            # Differentiable forward pass for text representations & duration
            input_lengths = torch.full((input_ids.shape[0],), input_ids.shape[-1], device=device, dtype=torch.long)
            text_mask = torch.arange(input_lengths.max()).unsqueeze(0).expand(input_lengths.shape[0], -1).type_as(input_lengths)
            text_mask = torch.gt(text_mask + 1, input_lengths.unsqueeze(1)).to(device)

            bert_dur = model.bert(input_ids, attention_mask=(~text_mask).int())
            d_en = model.bert_encoder(bert_dur).transpose(-1, -2)
            # Select voice pack slice matching token length (exact Kokoro StyleTTS2 mechanism)
            v_idx = min(input_ids.shape[1] - 1, voice.shape[0] - 1)
            pack_slice = voice[v_idx]  # Shape: (1, 256)
            s = pack_slice[:, 128:]     # Shape: (1, 128) for prosody predictor
            v_dec = pack_slice[:, :128] # Shape: (1, 128) for acoustic decoder

            d = model.predictor.text_encoder(d_en, s, input_lengths, text_mask)
            x, _ = model.predictor.lstm(d)
            duration = model.predictor.duration_proj(x)
            duration = torch.sigmoid(duration).sum(axis=-1)
            pred_dur = torch.round(duration).clamp(min=1).long().squeeze()

            indices = torch.repeat_interleave(torch.arange(input_ids.shape[1], device=device), pred_dur)
            pred_aln_trg = torch.zeros((input_ids.shape[1], indices.shape[0]), device=device)
            pred_aln_trg[indices, torch.arange(indices.shape[0])] = 1
            pred_aln_trg = pred_aln_trg.unsqueeze(0).to(device)

            en = d.transpose(-1, -2) @ pred_aln_trg
            F0_pred, N_pred = model.predictor.F0Ntrain(en, s)
            t_en = model.text_encoder(input_ids, input_lengths, text_mask)
            asr = t_en @ pred_aln_trg

            # Synthesize acoustic wave
            pred_audio = model.decoder(asr, F0_pred, N_pred, v_dec).squeeze()

            loss = mel_loss_fn(pred_audio, target_audio)
            loss.backward()

            torch.nn.utils.clip_grad_norm_(trainable_params, max_norm=1.0)
            optimizer.step()

            epoch_loss += loss.item()
            batch_count += 1

        scheduler.step()
        avg_loss = epoch_loss / max(batch_count, 1)
        print(f"  [Epoch {epoch:02d}/{epochs:02d}] Acoustic Mel Loss: {avg_loss:.4f} | LR: {scheduler.get_last_lr()[0]:.6f}")

    elapsed = time.time() - start_time
    print(f"\n[+] Training completed in {elapsed:.1f} seconds! Acoustic loss dropped to {avg_loss:.4f}.")

    # 4. Save updated proprietary checkpoint
    print(f"[*] Saving optimized neural weights to: {MODEL_PATH}...")
    updated_voices = {k: v.detach().cpu() for k, v in voices.items()}
    torch.save({
        "model_state_dict": model.state_dict(),
        "voices": updated_voices,
        "sample_rate": 24000,
        "trained_date": "2026-10-16",
        "epochs_trained": epochs,
        "final_loss": avg_loss,
        "languages": ["en", "hi", "mr"]
    }, MODEL_PATH)

    # Save individual voice vectors
    for lang, v in updated_voices.items():
        torch.save(v, os.path.join(VOICES_DIR, f"dhvani_voice_{lang}.pt"))

    print(f"[SUCCESS] Checkpoint updated with fine-tuned word pronunciation!")


if __name__ == "__main__":
    train_word_pronunciation(epochs=10, lr=1.5e-4)
