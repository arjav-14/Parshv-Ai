import sys
import os
import time

CURRENT_DIR = os.getcwd()
sys.path.insert(0, CURRENT_DIR)

print('[1] Importing ParshvProductionEngine...', flush=True)
from parshv_engine import ParshvProductionEngine
print('[2] Initializing engine...', flush=True)
engine = ParshvProductionEngine()
print('[3] Engine ready. Synthesizing...', flush=True)
t0 = time.time()
res = engine.synthesize_to_file('नमस्ते', voice='diya', lang='hi', output_path='tests/audio/test_sync.wav')
print('[4] Synthesized in {:.2f}s, duration: {}s'.format(time.time() - t0, res['duration']), flush=True)

print('[5] Importing asr_engine...', flush=True)
from parshv_asr import asr_engine
print('[6] Transcribing...', flush=True)
with open('tests/audio/test_sync.wav', 'rb') as f:
    b = f.read()
a = asr_engine.transcribe(b, language='hi')
print('[7] Transcript: {}'.format(a['text']), flush=True)
print('[8] Test completed cleanly!', flush=True)
