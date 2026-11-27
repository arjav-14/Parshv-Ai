import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from parshv_devanagari_g2p import (
    NUKTA, VIRAMA, MATRAS, INDEPENDENT_VOWELS, NUKTA_CONSONANTS, CONSONANTS,
    ANUSVARA, CANDRABINDU, VISARGA, NASAL_VELAR, NASAL_PALATAL, NASAL_RETROFLEX, NASAL_DENTAL, NASAL_LABIAL
)

def phonemize_word_new(word, lang='hi'):
    nukta_map = {
        'क' + NUKTA: 'क़', 'ख' + NUKTA: 'ख़', 'ग' + NUKTA: 'ग़',
        'ज' + NUKTA: 'ज़', 'फ' + NUKTA: 'फ़', 'ड' + NUKTA: 'ड़',
        'ढ' + NUKTA: 'ढ़'
    }
    for k, v in nukta_map.items():
        word = word.replace(k, v)
    word = word.replace('ज्ञ', 'ग्य')

    chars = list(word.strip('।,!.?:;—"\''))
    n = len(chars)
    i = 0
    phoneme_tokens = []

    while i < n:
        ch = chars[i]
        if ch in INDEPENDENT_VOWELS:
            phoneme_tokens.append((INDEPENDENT_VOWELS[ch], False))
            i += 1
            continue
        consonant_ipa = NUKTA_CONSONANTS.get(ch, CONSONANTS.get(ch))
        if consonant_ipa:
            next_ch = chars[i + 1] if i + 1 < n else None
            if next_ch == VIRAMA:
                phoneme_tokens.append((consonant_ipa, False))
                i += 2
                continue
            elif next_ch in MATRAS:
                matra_ipa = MATRAS[next_ch]
                phoneme_tokens.append((consonant_ipa + matra_ipa, False))
                i += 2
                continue
            else:
                phoneme_tokens.append((consonant_ipa, True))
                i += 1
                continue
        if ch == ANUSVARA:
            next_ch = chars[i + 1] if i + 1 < n else None
            if next_ch in NASAL_VELAR: phoneme_tokens.append(('ŋ', False))
            elif next_ch in NASAL_PALATAL: phoneme_tokens.append(('ɲ', False))
            elif next_ch in NASAL_RETROFLEX: phoneme_tokens.append(('ɳ', False))
            elif next_ch in NASAL_DENTAL: phoneme_tokens.append(('n', False))
            elif next_ch in NASAL_LABIAL: phoneme_tokens.append(('m', False))
            else: phoneme_tokens.append(('̃', False))
            i += 1
            continue
        if ch == CANDRABINDU:
            phoneme_tokens.append(('̃', False))
            i += 1
            continue
        if ch == VISARGA:
            phoneme_tokens.append(('ɦ', False))
            i += 1
            continue
        phoneme_tokens.append((ch, False))
        i += 1

    total = len(phoneme_tokens)
    result = []
    for idx, (token_ipa, has_schwa) in enumerate(phoneme_tokens):
        if not has_schwa:
            result.append(token_ipa)
            continue
        is_last = (idx == total - 1)
        is_first = (idx == 0)

        # 1. Word-final consonant drops schwa
        if is_last and total > 1:
            result.append(token_ipa)
            continue
        # 2. Single consonant word retains schwa
        if is_last and total == 1:
            result.append(token_ipa + 'ʌ')
            continue
        # 3. First consonant retains schwa
        if is_first:
            result.append(token_ipa + 'ʌ')
            continue

        # 4. Universal Hindi Schwa Deletion (Ohala Law: VC_CV):
        # In a 3-token word, the middle consonant ALWAYS drops schwa
        # (e.g. आपसे -> aːpseː, करते -> kʌɾteː, उसने -> ʊsneː, देखना -> deːkʰnaː)
        if total == 3 and idx == 1:
            result.append(token_ipa)
            continue

        # In 4+ token words:
        if total >= 4:
            # Suffix matra like समझना -> samajh-na, चमकता -> chamak-ta
            if idx == total - 2 and not phoneme_tokens[-1][1]:
                result.append(token_ipa)
                continue
            # Compound words (kar-vat, shar-bat)
            elif idx == 1 and phoneme_tokens[2][1]:
                result.append(token_ipa)
                continue

        # If immediately followed by a conjunct (halant)
        if idx + 1 < total and not phoneme_tokens[idx + 1][1] and len(phoneme_tokens[idx + 1][0]) == 1:
            result.append(token_ipa)
            continue

        result.append(token_ipa + 'ʌ')
    return ''.join(result)

test_words = ['आपसे', 'करते', 'देखना', 'उसने', 'बोलना', 'लड़का', 'कमरा', 'जनता', 'मिलकर', 'समझना', 'चमकता', 'करवट', 'पार्श्व', 'भारत']
print(f"{'WORD':<10} | {'OLD (Glitchy)':<16} | {'NEW (Authentic)':<16}")
print("-" * 50)
from parshv_devanagari_g2p import DirectDevanagariPhonemizer
for w in test_words:
    old = DirectDevanagariPhonemizer.phonemize_word(w)
    new = phonemize_word_new(w)
    print(f"{w:<10} | {old:<16} | {new:<16}")
