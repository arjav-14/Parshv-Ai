"""
Appa Neural TTS Production Training Pipeline
Trains AppaVoiceNet end-to-end on CUDA (NVIDIA GTX 1650).
Uses Teacher Forcing, L1 + MSE Mel-Spectrogram Loss, and Binary Cross-Entropy Stop Loss.
"""

import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

import time
import argparse
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from audio_config import VOCAB_SIZE, N_MELS
from voice_model import AppaVoiceNet
from dataset import AppaVoiceDataset, tts_collate_fn

# Ensure UTF-8 output on Windows consoles
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

CHECKPOINT_PATH = os.path.join(CURRENT_DIR, "appa_tts_checkpoint.pt")
DATASET_DIR = os.path.join(CURRENT_DIR, "dataset")

def train_tts(epochs: int = 30, batch_size: int = 4, lr: float = 1e-3, metadata_file: str = "metadata_studio.csv"):
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("=" * 70)
    print("[*] Appa Custom Neural TTS Training Pipeline")
    print(f"   Target Device: {device.upper()} ({torch.cuda.get_device_name(0) if device == 'cuda' else 'CPU'})")
    print(f"   Dataset: {metadata_file}")
    print("=" * 70)

    # 1. Dataset & DataLoader
    print("[1/4] Loading audio-text dataset...", flush=True)
    dataset = AppaVoiceDataset(data_dir=DATASET_DIR, metadata_file=metadata_file)
    if len(dataset) == 0:
        print("[!] Error: No audio samples found in dataset/wavs. Run prepare_data.py first.")
        return

    dataloader = DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=True,
        collate_fn=tts_collate_fn,
        pin_memory=(device == "cuda")
    )
    print(f"      Loaded {len(dataset)} paired speech samples. Batch size: {batch_size}.", flush=True)

    # 2. Model Initialization
    print("[2/4] Initializing AppaVoiceNet architecture...", flush=True)
    model = AppaVoiceNet(vocab_size=VOCAB_SIZE, n_mels=N_MELS).to(device)
    total_params = sum(p.numel() for p in model.parameters())
    print(f"      Model Parameters: {total_params:,} ({total_params / 1e6:.2f} Million).", flush=True)

    # 3. Loss Functions and AdamW Optimizer
    print("[3/4] Configuring Gradient Descent & Losses...", flush=True)
    mel_l1_criterion = nn.L1Loss()
    mel_mse_criterion = nn.MSELoss()
    stop_criterion = nn.BCEWithLogitsLoss()

    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, betas=(0.9, 0.999), weight_decay=1e-6)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs * len(dataloader), eta_min=1e-5)

    # 4. Training Loop
    print(f"\n[4/4] Starting Training for {epochs} Epochs...", flush=True)
    model.train()
    start_time = time.time()

    for epoch in range(1, epochs + 1):
        epoch_loss = 0.0
        steps = 0

        for text_seq, target_mel, stop_target in dataloader:
            text_seq = text_seq.to(device)
            target_mel = target_mel.to(device)
            stop_target = stop_target.to(device)

            optimizer.zero_grad()

            # Forward pass with teacher forcing
            mel_out, mel_refined, stop_out = model(text_seq, target_mel=target_mel)

            # Match lengths if dynamic padding difference exists
            min_mel_len = min(mel_out.shape[2], target_mel.shape[2])
            loss_mel = mel_l1_criterion(mel_out[:, :, :min_mel_len], target_mel[:, :, :min_mel_len])
            loss_refined = mel_mse_criterion(mel_refined[:, :, :min_mel_len], target_mel[:, :, :min_mel_len])
            
            min_stop_len = min(stop_out.shape[1], stop_target.shape[1])
            loss_stop = stop_criterion(stop_out[:, :min_stop_len], stop_target[:, :min_stop_len])

            total_loss = loss_mel + loss_refined + (0.5 * loss_stop)

            # Backpropagation (Gradient Descent)
            total_loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            optimizer.step()
            scheduler.step()

            epoch_loss += total_loss.item()
            steps += 1

        avg_loss = epoch_loss / max(1, steps)
        current_lr = optimizer.param_groups[0]["lr"]
        print(f"   Epoch [{epoch:02d}/{epochs:02d}] Loss: {avg_loss:.4f} (Mel L1: {loss_mel.item():.4f}, Refined: {loss_refined.item():.4f}) | LR: {current_lr:.6f}", flush=True)

        if epoch % 5 == 0 or epoch == epochs:
            checkpoint_data = {
                "model_state_dict": model.state_dict(),
                "vocab_size": VOCAB_SIZE,
                "n_mels": N_MELS,
                "loss": avg_loss,
                "epoch": epoch
            }
            torch.save(checkpoint_data, CHECKPOINT_PATH)
            print(f"      -> Checkpoint saved at epoch {epoch} to: {CHECKPOINT_PATH}", flush=True)

    elapsed = time.time() - start_time
    print(f"\n[OK] Training completed in {elapsed:.1f}s ({elapsed/60:.2f} mins).")
    print(f"[SUCCESS] Final Appa TTS checkpoint saved to: {CHECKPOINT_PATH}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Appa Voice TTS Model")
    parser.add_argument("--epochs", type=int, default=30, help="Number of epochs to train")
    parser.add_argument("--batch_size", type=int, default=4, help="Batch size")
    parser.add_argument("--lr", type=float, default=1e-3, help="Learning rate")
    parser.add_argument("--metadata", type=str, default="metadata_studio.csv", help="Metadata filename")
    args = parser.parse_args()

    train_tts(epochs=args.epochs, batch_size=args.batch_size, lr=args.lr, metadata_file=args.metadata)
