import os
import sys

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from transformers import AutoTokenizer

tok = AutoTokenizer.from_pretrained('facebook/mms-tts-mar')
text = 'नमस्कार, मी आप्पा आहे, तुमचा कृषी सहाय्यक.'
tokens = tok(text)
print('Input text:', text)
print('Token IDs:', tokens['input_ids'])
print('Tokens as text:', tok.convert_ids_to_tokens(tokens['input_ids']))
decoded = tok.decode(tokens['input_ids'])
print('Decoded back:', repr(decoded))
print('Vocab size:', len(tok.get_vocab()))
print('Sample vocab items:', list(tok.get_vocab().items())[:20])
