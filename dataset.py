"""
PyTorch Dataset and Dynamic Collation for Appa TTS
Loads audio .wav files, extracts log-mel spectrograms, tokenizes multilingual text,
and pads variable-length sequences cleanly for batch training.
"""

import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

import torch
from torch.utils.data import Dataset
import torchaudio
import torchaudio.transforms as T
import scipy.io.wavfile
import numpy as np
from audio_config import (
    SAMPLE_RATE, N_FFT, HOP_LENGTH, WIN_LENGTH, N_MELS,
    text_to_sequence
)

class AppaVoiceDataset(Dataset):
    def __init__(self, data_dir: str, metadata_file: str):
        self.data_dir = data_dir
        self.samples = []
        
        metadata_path = os.path.join(data_dir, metadata_file)
        if os.path.exists(metadata_path):
            with open(metadata_path, "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.strip().split("|")
                    if len(parts) >= 2:
                        wav_name, text = parts[0].strip(), parts[1].strip()
                        wav_path = os.path.join(data_dir, "wavs", wav_name)
                        if not wav_path.endswith(".wav"):
                            wav_path += ".wav"
                        if os.path.exists(wav_path):
                            self.samples.append((wav_path, text))

        self.mel_transform = T.MelSpectrogram(
            sample_rate=SAMPLE_RATE,
            n_fft=N_FFT,
            win_length=WIN_LENGTH,
            hop_length=HOP_LENGTH,
            n_mels=N_MELS,
            power=1.0
        )

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        wav_path, text = self.samples[idx]
        
        # Load audio using scipy
        sr, audio_np = scipy.io.wavfile.read(wav_path)
        if audio_np.dtype == np.int16:
            audio_float = audio_np.astype(np.float32) / 32768.0
        else:
            audio_float = audio_np.astype(np.float32)
            
        # Mono conversion
        if len(audio_float.shape) > 1:
            audio_float = np.mean(audio_float, axis=1)

        audio_tensor = torch.from_numpy(audio_float).unsqueeze(0)
        
        # Resample to target SAMPLE_RATE (22,050 Hz) if original audio differs
        if sr != SAMPLE_RATE:
            audio_tensor = torchaudio.functional.resample(audio_tensor, orig_freq=sr, new_freq=SAMPLE_RATE)
        
        # Compute Log-Mel Spectrogram
        mel = torch.log(torch.clamp(self.mel_transform(audio_tensor), min=1e-5)).squeeze(0) # (80, T_mel)
        
        # Convert text to token sequence
        text_seq = torch.tensor(text_to_sequence(text), dtype=torch.long)
        
        return text_seq, mel

def tts_collate_fn(batch):
    """
    Dynamically pads variable-length text sequences and audio mel-frames.
    Returns:
      padded_text: (B, max_text_len)
      padded_mel:  (B, 80, max_mel_len)
      stop_targets:(B, max_mel_len)
    """
    text_seqs, mels = zip(*batch)
    
    text_lens = [len(seq) for seq in text_seqs]
    mel_lens = [mel.shape[1] for mel in mels]
    
    max_text_len = max(text_lens)
    max_mel_len = max(mel_lens)
    
    batch_size = len(batch)
    
    padded_text = torch.zeros(batch_size, max_text_len, dtype=torch.long)
    padded_mel = torch.zeros(batch_size, N_MELS, max_mel_len, dtype=torch.float32)
    stop_targets = torch.zeros(batch_size, max_mel_len, dtype=torch.float32)
    
    for i in range(batch_size):
        seq = text_seqs[i]
        mel = mels[i]
        
        padded_text[i, :len(seq)] = seq
        padded_mel[i, :, :mel.shape[1]] = mel
        # The last frame is the stop frame
        stop_targets[i, mel.shape[1] - 1:] = 1.0
        
    return padded_text, padded_mel, stop_targets
