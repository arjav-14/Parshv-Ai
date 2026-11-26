"""
Neural Acoustic Model for Appa TTS (AppaVoiceNet)
End-to-End Sequence-to-Sequence Architecture:
 1. Multilingual Character / Phoneme Encoder (Convolutional + BiLSTM)
 2. Additive Cross-Attention Mechanism
 3. Autoregressive Frame Decoder with Pre-Net and Stop Token Head
 4. Post-Net Residual Mel Refinement Convolutional Network
"""

import math
import torch
import torch.nn as nn
import torch.nn.functional as F
from audio_config import VOCAB_SIZE, N_MELS

class PreNet(nn.Module):
    """Bottleneck pre-net with dropout to prevent autoregressive overfitting."""
    def __init__(self, in_dim: int, hidden_dim: int = 128, dropout: float = 0.5):
        super().__init__()
        self.fc1 = nn.Linear(in_dim, hidden_dim)
        self.fc2 = nn.Linear(hidden_dim, hidden_dim)
        self.dropout = dropout

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = F.relu(self.fc1(x))
        x = F.dropout(x, p=self.dropout, training=self.training)
        x = F.relu(self.fc2(x))
        x = F.dropout(x, p=self.dropout, training=self.training)
        return x

class TextEncoder(nn.Module):
    """Encodes character sequences into contextual representations."""
    def __init__(self, vocab_size: int, embed_dim: int = 256, conv_channels: int = 256, lstm_dim: int = 128):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        
        # 3 Convolutional Layers with BatchNorm
        self.convolutions = nn.ModuleList([
            nn.Sequential(
                nn.Conv1d(embed_dim, conv_channels, kernel_size=5, padding=2),
                nn.BatchNorm1d(conv_channels),
                nn.ReLU(),
                nn.Dropout(0.2)
            ),
            nn.Sequential(
                nn.Conv1d(conv_channels, conv_channels, kernel_size=5, padding=2),
                nn.BatchNorm1d(conv_channels),
                nn.ReLU(),
                nn.Dropout(0.2)
            ),
            nn.Sequential(
                nn.Conv1d(conv_channels, conv_channels, kernel_size=5, padding=2),
                nn.BatchNorm1d(conv_channels),
                nn.ReLU(),
                nn.Dropout(0.2)
            )
        ])
        
        # Bidirectional LSTM to capture bidirectional acoustic context
        self.bilstm = nn.LSTM(conv_channels, lstm_dim, batch_first=True, bidirectional=True)

    def forward(self, text_seq: torch.Tensor) -> torch.Tensor:
        # text_seq: (B, T_text)
        x = self.embedding(text_seq) # (B, T_text, embed_dim)
        x = x.transpose(1, 2)        # (B, embed_dim, T_text)
        for conv in self.convolutions:
            x = conv(x)
        x = x.transpose(1, 2)        # (B, T_text, conv_channels)
        outputs, _ = self.bilstm(x)  # (B, T_text, lstm_dim * 2)
        return outputs

class LocationSensitiveAttention(nn.Module):
    """Additive attention mechanism over encoder memory."""
    def __init__(self, query_dim: int, memory_dim: int, attn_dim: int = 128):
        super().__init__()
        self.w_query = nn.Linear(query_dim, attn_dim, bias=False)
        self.w_memory = nn.Linear(memory_dim, attn_dim, bias=False)
        self.v = nn.Linear(attn_dim, 1, bias=False)

    def forward(self, query: torch.Tensor, memory: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        # query: (B, 1, query_dim), memory: (B, T_text, memory_dim)
        score = self.v(torch.tanh(self.w_query(query) + self.w_memory(memory))) # (B, T_text, 1)
        alignments = F.softmax(score, dim=1)                                  # (B, T_text, 1)
        context = torch.bmm(alignments.transpose(1, 2), memory)               # (B, 1, memory_dim)
        return context, alignments.squeeze(-1)

class PostNet(nn.Module):
    """5-layer 1D convolutional network to refine the predicted mel-spectrogram."""
    def __init__(self, n_mels: int = 80, conv_channels: int = 256):
        super().__init__()
        self.convolutions = nn.ModuleList([
            nn.Sequential(
                nn.Conv1d(n_mels, conv_channels, kernel_size=5, padding=2),
                nn.BatchNorm1d(conv_channels),
                nn.Tanh(),
                nn.Dropout(0.2)
            ),
            nn.Sequential(
                nn.Conv1d(conv_channels, conv_channels, kernel_size=5, padding=2),
                nn.BatchNorm1d(conv_channels),
                nn.Tanh(),
                nn.Dropout(0.2)
            ),
            nn.Sequential(
                nn.Conv1d(conv_channels, conv_channels, kernel_size=5, padding=2),
                nn.BatchNorm1d(conv_channels),
                nn.Tanh(),
                nn.Dropout(0.2)
            ),
            nn.Sequential(
                nn.Conv1d(conv_channels, conv_channels, kernel_size=5, padding=2),
                nn.BatchNorm1d(conv_channels),
                nn.Tanh(),
                nn.Dropout(0.2)
            ),
            nn.Sequential(
                nn.Conv1d(conv_channels, n_mels, kernel_size=5, padding=2),
                nn.BatchNorm1d(n_mels),
                nn.Dropout(0.2)
            )
        ])

    def forward(self, mel: torch.Tensor) -> torch.Tensor:
        # mel: (B, n_mels, T_mel)
        x = mel
        for conv in self.convolutions:
            x = conv(x)
        return x

class AppaVoiceNet(nn.Module):
    """Complete Neural Text-to-Speech Acoustic Architecture."""
    def __init__(self, vocab_size: int = VOCAB_SIZE, n_mels: int = N_MELS):
        super().__init__()
        self.n_mels = n_mels
        self.encoder = TextEncoder(vocab_size=vocab_size, embed_dim=256, conv_channels=256, lstm_dim=128)
        self.prenet = PreNet(in_dim=n_mels, hidden_dim=128)
        self.attention = LocationSensitiveAttention(query_dim=256, memory_dim=256, attn_dim=128)
        
        # Decoder 2-layer LSTM
        self.decoder_lstm = nn.LSTM(128 + 256, 256, num_layers=2, batch_first=True)
        self.linear_proj = nn.Linear(256 + 256, n_mels)
        self.stop_linear = nn.Linear(256 + 256, 1)
        self.postnet = PostNet(n_mels=n_mels)

    def forward(self, text_seq: torch.Tensor, target_mel: torch.Tensor = None, max_frames: int = 400):
        """
        Training & Inference forward pass.
        If target_mel is provided: Uses teacher forcing for fast, stable training.
        If target_mel is None: Generates autoregressively step-by-step.
        """
        device = text_seq.device
        batch_size = text_seq.shape[0]
        encoder_outputs = self.encoder(text_seq) # (B, T_text, 256)
        
        mel_outputs = []
        stop_tokens = []
        
        # Initial frame (zero vector)
        current_frame = torch.zeros(batch_size, 1, self.n_mels, device=device)
        h_state = None
        
        t_steps = target_mel.shape[2] if target_mel is not None else max_frames
        
        for step in range(t_steps):
            # PreNet
            prenet_out = self.prenet(current_frame) # (B, 1, 128)
            
            # Use top LSTM hidden state for attention query if available
            query = h_state[0][-1:].transpose(0, 1) if h_state is not None else torch.zeros(batch_size, 1, 256, device=device)
            context, _ = self.attention(query, encoder_outputs) # (B, 1, 256)
            
            decoder_input = torch.cat([prenet_out, context], dim=-1) # (B, 1, 128 + 256)
            lstm_out, h_state = self.decoder_lstm(decoder_input, h_state)
            
            proj_input = torch.cat([lstm_out, context], dim=-1)
            pred_mel_frame = self.linear_proj(proj_input) # (B, 1, 80)
            pred_stop = self.stop_linear(proj_input)      # (B, 1, 1)
            
            mel_outputs.append(pred_mel_frame)
            stop_tokens.append(pred_stop)
            
            # Next step input: Teacher forcing if target available, else previous frame
            if target_mel is not None and step < target_mel.shape[2] - 1:
                current_frame = target_mel[:, :, step + 1].unsqueeze(1)
            else:
                current_frame = pred_mel_frame
                # Autoregressive stop condition
                if target_mel is None and torch.sigmoid(pred_stop).item() > 0.65 and step > 20:
                    break
                    
        # Stack frames
        mel_outputs = torch.cat(mel_outputs, dim=1).transpose(1, 2) # (B, n_mels, T_mel)
        stop_tokens = torch.cat(stop_tokens, dim=1).squeeze(-1)     # (B, T_mel)
        
        # PostNet residual refinement
        postnet_residual = self.postnet(mel_outputs)
        mel_refined = mel_outputs + postnet_residual
        
        return mel_outputs, mel_refined, stop_tokens

    @torch.no_grad()
    def synthesize(self, text_seq: torch.Tensor, max_frames: int = 400):
        self.eval()
        _, mel_refined, _ = self.forward(text_seq, target_mel=None, max_frames=max_frames)
        return mel_refined
