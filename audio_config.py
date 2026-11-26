"""
Audio and Mel-Spectrogram Hyperparameters for Appa TTS Engine
Matches industry standards for single-speaker & multilingual neural acoustic modeling.
"""

import torch

# Audio Configuration
SAMPLE_RATE = 22050
N_FFT = 1024
HOP_LENGTH = 256
WIN_LENGTH = 1024
N_MELS = 80
F_MIN = 0.0
F_MAX = 8000.0

# Supported Character Set (ASCII + Latin + Devanagari Unicode Range 0x0900 - 0x097F + Punctuation)
_pad = "_"
_punctuation = " !'(),-.:;?।॥"
_letters_latin = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
# Complete Devanagari alphabet (Vowels, Consonants, Matras, Halant, Anusvara, Visarga)
_letters_devanagari = "".join(chr(c) for c in range(0x0900, 0x0980))

SYMBOLS = [_pad] + list(_punctuation) + list(_letters_latin) + list(_letters_devanagari)
SYMBOL_TO_ID = {s: i for i, s in enumerate(SYMBOLS)}
ID_TO_SYMBOL = {i: s for i, s in enumerate(SYMBOLS)}
VOCAB_SIZE = len(SYMBOLS)

def text_to_sequence(text: str) -> list[int]:
    """Converts a text string to an integer token sequence."""
    sequence = []
    for char in text:
        if char in SYMBOL_TO_ID:
            sequence.append(SYMBOL_TO_ID[char])
        else:
            # Fallback for unexpected characters
            sequence.append(SYMBOL_TO_ID.get(" ", 1))
    return sequence

def sequence_to_text(sequence: list[int]) -> str:
    """Converts a token sequence back to readable text."""
    return "".join(ID_TO_SYMBOL.get(id, "") for id in sequence if id != 0)
