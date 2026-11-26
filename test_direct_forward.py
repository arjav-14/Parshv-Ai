import os
import sys
import torch
import soundfile as sf
from kokoro import KModel

model_dir = "c:/Users/arjav/Desktop/appa_tts/bol_model"
kmodel = KModel(
    config=os.path.join(model_dir, "config.json"),
    model=os.path.join(model_dir, "kokoro-mr-v1_0.pth")
)
kmodel.train(False)

voice = torch.load(os.path.join(model_dir, "voices", "mm_vivek.pt"), map_location="cpu", weights_only=True)
phonemes = "nˌəmskˈaːɾ mˈi ˈaːpːaː ˈaːheː"

print("Vocab size:", len(kmodel.vocab))
print("Voice shape:", voice.shape)

# Run forward
with torch.no_grad():
    audio = kmodel.forward(phonemes, ref_s=voice, speed=1.0)

audio_np = audio.numpy() if isinstance(audio, torch.Tensor) else audio
print("Output audio shape:", audio_np.shape)
print("Min:", audio_np.min(), "Max:", audio_np.max(), "RMS:", float((audio_np**2).mean()**0.5))

sf.write("appa_tts/test_direct_forward.wav", audio_np, 24000)
print("Saved to appa_tts/test_direct_forward.wav")
