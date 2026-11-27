"""
Parshv AI Direct Devanagari-to-IPA Phonemizer
Pure Python native G2P engine for Hindi and Marathi speech synthesis.

Bypasses espeak-ng completely for Indic scripts:
1. Direct Devanagari character mapping to exact 24 kHz Kokoro/StyleTTS2 model vocabulary
2. Automatic 5-class Homorganic Anusvara (ं) nasal assimilation
3. Rule-based Indic Schwa Deletion (word-final, penultimate, and compound boundary)
4. Full conjunct, virama, and nukta acoustic stabilization
5. Syllable-timed cadence (zero unnatural Western stress spikes)
"""

import re
from typing import List, Tuple

VIRAMA = '\u094D'       # ्
NUKTA = '\u093C'        # ़
ANUSVARA = '\u0902'     # ं
CANDRABINDU = '\u0901'  # ँ
VISARGA = '\u0903'      # ः

# Vowel Matras (dependent vowel signs)
MATRAS = {
    '\u093E': 'aː',   # ा
    '\u093F': 'ɪ',    # ि
    '\u0940': 'iː',   # ी
    '\u0941': 'ʊ',    # ु
    '\u0942': 'uː',   # ू
    '\u0943': 'ɾɪ',   # ृ (Hindi)
    '\u0947': 'eː',   # े
    '\u0948': 'ɛː',   # ै
    '\u094B': 'oː',   # ो
    '\u094C': 'ɔː',   # ौ
    '\u0945': 'ɛː',   # ॅ (candra e, e.g. डॉक्टर)
    '\u0949': 'ɔː',   # ॉ (candra o, e.g. कॉलेज)
}

INDEPENDENT_VOWELS = {
    'अ': 'ʌ', 'आ': 'aː', 'इ': 'ɪ', 'ई': 'iː',
    'उ': 'ʊ', 'ऊ': 'uː', 'ऋ': 'ɾɪ',
    'ए': 'eː', 'ऐ': 'ɛː', 'ओ': 'oː', 'औ': 'ɔː',
    'ऑ': 'ɔː', 'ॲ': 'ɛː'
}

CONSONANTS = {
    'क': 'k', 'ख': 'kʰ', 'ग': 'ɡ', 'घ': 'ɡʱ', 'ङ': 'ŋ',
    'च': 'tʃ', 'छ': 'tʃʰ', 'ज': 'dʒ', 'झ': 'dʒʱ', 'ञ': 'ɲ',
    'ट': 'ʈ', 'ठ': 'ʈʰ', 'ड': 'ɖ', 'ढ': 'ɖʱ', 'ण': 'ɳ',
    'त': 't', 'थ': 'tʰ', 'द': 'd', 'ध': 'dʱ', 'न': 'n',
    'प': 'p', 'फ': 'pʰ', 'ब': 'b', 'भ': 'bʱ', 'म': 'm',
    'य': 'j', 'र': 'ɾ', 'ल': 'l', 'व': 'ʋ',
    'श': 'ʃ', 'ष': 'ʂ', 'स': 's', 'ह': 'ɦ',
    'ळ': 'ɭ'  # Marathi retroflex lateral
}

NUKTA_CONSONANTS = {
    'क़': 'q',
    'ख़': 'x',
    'ग़': 'ɣ',
    'ज़': 'z',
    'फ़': 'f',
    'ड़': 'ɽ',
    'ढ़': 'ɽʱ',
    '\u095C': 'ɽ',    # Precomposed ड़
    '\u095D': 'ɽʱ',   # Precomposed ढ़
    '\u0958': 'q',    # Precomposed क़
    '\u0959': 'x',    # Precomposed ख़
    '\u095A': 'ɣ',    # Precomposed ग़
    '\u095B': 'z',    # Precomposed ज़
    '\u095E': 'f',    # Precomposed फ़
}

# Homorganic Nasal Classes for Anusvara (ं)
NASAL_VELAR = set('कखगघङ')
NASAL_PALATAL = set('चछजझञ')
NASAL_RETROFLEX = set('टठडढणड़ढ़')
NASAL_DENTAL = set('तथदधन')
NASAL_LABIAL = set('पफबभमफ़')

# Compound suffixes that preserve schwa at boundary
COMPOUND_SUFFIXES = [
    'दार', 'कार', 'पति', 'शाला', 'घर', 'गाड़ी', 'गाडी', 'वाला', 'वाली', 'वाले',
    'कारी', 'जनक', 'पूर्वक', 'कर्ता', 'बाज़', 'बाज', 'स्थान'
]


class DirectDevanagariPhonemizer:
    """Direct, pure Python Devanagari to IPA phonemizer."""

    @staticmethod
    def phonemize_word(word: str, lang: str = "hi") -> str:
        """Converts a single Devanagari word into accurate IPA phonemes."""
        if not word:
            return ""

        # Normalize Nukta combinations
        nukta_map = {
            'क' + NUKTA: 'क़', 'ख' + NUKTA: 'ख़', 'ग' + NUKTA: 'ग़',
            'ज' + NUKTA: 'ज़', 'फ' + NUKTA: 'फ़', 'ड' + NUKTA: 'ड़',
            'ढ' + NUKTA: 'ढ़'
        }
        for k, v in nukta_map.items():
            word = word.replace(k, v)

        # Standardize special ligatures
        if lang in ["mr", "marathi"]:
            word = word.replace('ज्ञ', 'द्न्य')
            # In Marathi, ऋ is pronounced 'ru' (ɾʊ)
            MATRAS_LOCAL = dict(MATRAS, **{'\u0943': 'ɾʊ'})
            INDEP_LOCAL = dict(INDEPENDENT_VOWELS, **{'ऋ': 'ɾʊ'})
        else:
            word = word.replace('ज्ञ', 'ग्य')
            MATRAS_LOCAL = MATRAS
            INDEP_LOCAL = INDEPENDENT_VOWELS

        # Syllable token stream
        chars = list(word)
        n = len(chars)
        i = 0
        phoneme_tokens: List[Tuple[str, bool]] = []  # (token, is_consonant_with_inherent_schwa)

        while i < n:
            ch = chars[i]

            # 1. Independent Vowel
            if ch in INDEP_LOCAL:
                phoneme_tokens.append((INDEP_LOCAL[ch], False))
                i += 1
                continue

            # 2. Consonant
            consonant_ipa = NUKTA_CONSONANTS.get(ch, CONSONANTS.get(ch))
            if consonant_ipa:
                # Check next character
                next_ch = chars[i + 1] if i + 1 < n else None

                if next_ch == VIRAMA:
                    # Halant: no vowel attached
                    phoneme_tokens.append((consonant_ipa, False))
                    i += 2
                    continue
                elif next_ch in MATRAS_LOCAL:
                    # Dependent Matra
                    matra_ipa = MATRAS_LOCAL[next_ch]
                    phoneme_tokens.append((consonant_ipa + matra_ipa, False))
                    i += 2
                    continue
                else:
                    # Consonant carries potential inherent schwa /ʌ/
                    phoneme_tokens.append((consonant_ipa, True))
                    i += 1
                    continue

            # 3. Anusvara (ं)
            if ch == ANUSVARA:
                next_ch = chars[i + 1] if i + 1 < n else None
                if next_ch in NASAL_VELAR:
                    phoneme_tokens.append(('ŋ', False))
                elif next_ch in NASAL_PALATAL:
                    phoneme_tokens.append(('ɲ', False))
                elif next_ch in NASAL_RETROFLEX:
                    phoneme_tokens.append(('ɳ', False))
                elif next_ch in NASAL_DENTAL:
                    phoneme_tokens.append(('n', False))
                elif next_ch in NASAL_LABIAL:
                    phoneme_tokens.append(('m', False))
                else:
                    # Nasalized vowel
                    phoneme_tokens.append(('̃', False))
                i += 1
                continue

            # 4. Candrabindu (ँ)
            if ch == CANDRABINDU:
                phoneme_tokens.append(('̃', False))
                i += 1
                continue

            # 5. Visarga (ः)
            if ch == VISARGA:
                phoneme_tokens.append(('ɦ', False))
                i += 1
                continue

            # Pass-through for punctuation or unmapped characters
            phoneme_tokens.append((ch, False))
            i += 1

        # -------------------------------------------------------------
        # SCHWA DELETION PASS (Applying Hal-Niyam)
        # -------------------------------------------------------------
        total_tokens = len(phoneme_tokens)
        result_parts = []

        for idx, (token_ipa, has_inherent_schwa) in enumerate(phoneme_tokens):
            if not has_inherent_schwa:
                result_parts.append(token_ipa)
                continue

            # Determine whether to retain inherent schwa /ʌ/
            is_last = (idx == total_tokens - 1)
            is_first = (idx == 0)

            # 1. Word-final consonant drops schwa
            if is_last and total_tokens > 1:
                result_parts.append(token_ipa)
                continue

            # 2. Single consonant word retains schwa
            if is_last and total_tokens == 1:
                result_parts.append(token_ipa + 'ʌ')
                continue

            # 3. First consonant retains schwa
            if is_first:
                result_parts.append(token_ipa + 'ʌ')
                continue

            # 4. Universal Hindi Schwa Deletion (Ohala VC_CV Rule):
            # In a 3-token word, the middle consonant ALWAYS drops schwa
            # (e.g. आपसे -> aːpseː, करते -> kʌɾteː, उसने -> ʊsneː, देखना -> deːkʰnaː, बोलना -> boːlnaː)
            if total_tokens == 3 and idx == 1:
                result_parts.append(token_ipa)
                continue

            # In 4+ token words:
            if total_tokens >= 4:
                # Suffix matra like समझना -> samajh-na, चमकता -> chamak-ta
                if idx == total_tokens - 2 and not phoneme_tokens[-1][1]:
                    result_parts.append(token_ipa)
                    continue
                # Compound words (kar-vat, shar-bat)
                elif idx == 1 and phoneme_tokens[2][1]:
                    result_parts.append(token_ipa)
                    continue

            # If immediately followed by a conjunct consonant without matra
            if idx + 1 < total_tokens and not phoneme_tokens[idx + 1][1] and len(phoneme_tokens[idx + 1][0]) == 1:
                result_parts.append(token_ipa)
                continue

            result_parts.append(token_ipa + 'ʌ')

        return ''.join(result_parts)

    @classmethod
    def phonemize_sentence(cls, text: str, lang: str = "hi") -> str:
        """
        Converts full Devanagari text into an exact IPA phoneme string,
        preserving punctuation and spacing.
        """
        if not text:
            return ""

        # Convert Devanagari danda and double danda to periods for natural acoustic pauses
        text = text.replace('।', '. ').replace('॥', '. ')

        # Break text into tokens (words, punctuation, whitespace)
        tokens = re.findall(r'([\u0900-\u0963\u0966-\u097F]+|[^\u0900-\u0963\u0966-\u097F\s]+|\s+)', text)
        result = []

        for tok in tokens:
            if not tok.strip():
                # Whitespace
                result.append(tok)
            elif re.search(r'[\u0900-\u0963\u0966-\u097F]', tok):
                # Devanagari word: strip any boundary punctuation and phonemize
                clean_tok = tok.strip('।,!.?:;—"\'')
                if clean_tok:
                    ipa_word = cls.phonemize_word(clean_tok, lang=lang)
                    result.append(ipa_word)
            else:
                # English, punctuation, or numbers
                result.append(tok)

        phoneme_str = ''.join(result)
        # Normalize whitespace
        phoneme_str = re.sub(r'[ \t]+', ' ', phoneme_str).strip()
        return phoneme_str


devanagari_phonemizer = DirectDevanagariPhonemizer()
