import os
import sys
import time
import soundfile as sf
import torch
import torch.nn.functional as F
import numpy as np
import whisper

user_profile = os.environ.get('USERPROFILE', '')
p = os.path.join(user_profile, '.cache', 'whisper', 'base.pt')
print('[1] Loading whisper on cuda...', flush=True)
m = whisper.load_model(p, device='cuda')

print('[2] Resampling and decoding...', flush=True)
data, sr = sf.read('tests/audio/TEST_0001_diya_hi.wav')
t_data = torch.from_numpy(data.astype(np.float32)).unsqueeze(0).unsqueeze(0)
resampled = F.interpolate(t_data, size=int(len(data)*16000/sr), mode='linear', align_corners=False).squeeze()
padded = whisper.pad_or_trim(resampled)
mel = whisper.log_mel_spectrogram(padded).to('cuda')

options = whisper.DecodingOptions(language='hi', fp16=True)
t0 = time.time()
res = whisper.decode(m, mel, options)
print('CUDA Decoded in {:.2f}s! Text: "{}"'.format(time.time() - t0, res.text), flush=True)
