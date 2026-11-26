"""
Local Neural / Mathematical Vocoder for Appa TTS
Converts 80-channel Mel-Spectrogram frames directly into audible PCM Waveform (.wav).
Zero cloud dependencies. Runs 100% offline on CPU or CUDA GPU.
"""

import os
import torch
import torchaudio.transforms as T
import scipy.io.wavfile
import numpy as np
from audio_config import SAMPLE_RATE, N_FFT, HOP_LENGTH, WIN_LENGTH, N_MELS

class LocalVocoder:
    def __init__(self, device: str = "cpu"):
        self.device = device
        self.sample_rate = SAMPLE_RATE
        self.inv_mel = T.InverseMelScale(
            n_stft=N_FFT // 2 + 1,
            n_mels=N_MELS,
            sample_rate=SAMPLE_RATE
        ).to(device)
        self.griffin_lim = T.GriffinLim(
            n_fft=N_FFT,
            n_iter=32,
            win_length=WIN_LENGTH,
            hop_length=HOP_LENGTH
        ).to(device)

    def mel_to_audio(self, mel_spec: torch.Tensor) -> np.ndarray:
        """
        Takes mel-spectrogram of shape (1, n_mels, time_frames) or (n_mels, time_frames)
        and reconstructs the audio waveform as a 1D float32 numpy array.
        """
        if mel_spec.dim() == 2:
            mel_spec = mel_spec.unsqueeze(0)

        mel_spec = mel_spec.to(self.device)
        # Denormalize if log-scale was applied
        linear_spec = self.inv_mel(torch.exp(mel_spec))
        waveform = self.griffin_lim(linear_spec)

        wav_np = waveform.squeeze().cpu().detach().numpy()
        # Normalize audio amplitude
        max_val = np.max(np.abs(wav_np))
        if max_val > 0:
            wav_np = wav_np / max_val
        return wav_np

    def save_wav(self, audio_data: np.ndarray, file_path: str):
        """Saves float32 numpy audio array as a 16-bit PCM WAV file."""
        os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
        int16_audio = (audio_data * 32767).astype(np.int16)
        scipy.io.wavfile.write(file_path, self.sample_rate, int16_audio)
        return file_path
