"""
Parshv AI Direct Devanagari-to-IPA Phonemizer  v2.0
Pure Python native G2P engine for Hindi and Marathi speech synthesis.

Bypasses espeak-ng completely for Indic scripts:
1. Direct Devanagari character mapping to exact 24 kHz Kokoro/StyleTTS2 model vocabulary
2. Automatic 5-class Homorganic Anusvara (ं) nasal assimilation
3. Linguistically correct Ohala Schwa Deletion (VC_CV, final, VCC, cluster)
4. Full conjunct (halanta), virama, and nukta acoustic stabilization
5. Precomposed nukta-consonant normalization (ड + ़ -> U+095C -> ɽ)
6. Syllable-timed cadence (zero unnatural Western stress spikes)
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
    'क': 'k', 'ख': 'kʰ', 'ग': 'ɡ', 'घ': 'ɡʰ', 'ङ': 'ŋ',
    'च': 'tʃ', 'छ': 'tʃʰ', 'ज': 'dʒ', 'झ': 'dʒʰ', 'ञ': 'ɲ',
    'ट': 'ʈ', 'ठ': 'ʈʰ', 'ड': 'ɖ', 'ढ': 'ɖʰ', 'ण': 'ɳ',
    'त': 't', 'थ': 'tʰ', 'द': 'd', 'ध': 'dʰ', 'न': 'n',
    'प': 'p', 'फ': 'pʰ', 'ब': 'b', 'भ': 'bʰ', 'म': 'm',
    'य': 'j', 'र': 'ɾ', 'ल': 'l', 'व': 'ʋ',
    'श': 'ʃ', 'ष': 'ʂ', 'स': 's', 'ह': 'h',
    'ळ': 'l'  # Marathi retroflex lateral (mapped to l for model compatibility)
}

# Nukta consonants: mapped via PRECOMPOSED codepoints to avoid 2-char key lookup failures
NUKTA_CONSONANTS = {
    'क़': 'q',  # U+0915+U+093C
    'ख़': 'x',  # U+0916+U+093C
    'ग़': 'ɣ',  # U+0917+U+093C
    'ज़': 'z',  # U+091C+U+093C
    'फ़': 'f',  # U+092B+U+093C
    'ड़': 'ɽ',  # U+0921+U+093C
    'ढ़': 'ɽʰ', # U+0922+U+093C
    '\u095C': 'ɽ',    # Precomposed ड़ U+095C
    '\u095D': 'ɽʰ',   # Precomposed ढ़ U+095D
    '\u0958': 'q',    # Precomposed क़ U+0958
    '\u0959': 'x',    # Precomposed ख़ U+0959
    '\u095A': 'ɣ',    # Precomposed ग़ U+095A
    '\u095B': 'z',    # Precomposed ज़ U+095B
    '\u095E': 'f',    # Precomposed फ़ U+095E
}

# Nukta normalization map: combining forms -> precomposed single codepoints
# This ensures the character loop never sees a bare NUKTA as a stray character
NUKTA_NORMALIZE = {
    'क\u093C': '\u0958',  # क़ -> U+0958
    'ख\u093C': '\u0959',  # ख़ -> U+0959
    'ग\u093C': '\u095A',  # ग़ -> U+095A
    'ज\u093C': '\u095B',  # ज़ -> U+095B
    'फ\u093C': '\u095E',  # फ़ -> U+095E
    'ड\u093C': '\u095C',  # ड़ -> U+095C
    'ढ\u093C': '\u095D',  # ढ़ -> U+095D
}

# Homorganic Nasal Classes for Anusvara (ं)
NASAL_VELAR = set('कखगघङ')
NASAL_PALATAL = set('चछजझञ')
NASAL_RETROFLEX = set('टठडढणड़ढ़')
NASAL_DENTAL = set('तथदधन')
NASAL_LABIAL = set('पफबभमफ़')


class DirectDevanagariPhonemizer:
    """Direct, pure Python Devanagari to IPA phonemizer — v2.0."""

    @staticmethod
    def phonemize_word(word: str, lang: str = "hi") -> str:
        """Converts a single Devanagari word into accurate IPA phonemes."""
        if not word:
            return ""

        # Step 1: Normalize all nukta combinations -> precomposed single codepoints
        # This prevents the character loop from seeing stray NUKTA chars
        for k, v in NUKTA_NORMALIZE.items():
            word = word.replace(k, v)

        # Step 2: Standardize special ligatures per language
        if lang in ["mr", "marathi"]:
            word = word.replace('ज्ञ', 'द्न्य')
            MATRAS_LOCAL = dict(MATRAS, **{'\u0943': 'ɾʊ'})   # Marathi: ृ = ɾʊ
            INDEP_LOCAL = dict(INDEPENDENT_VOWELS, **{'ऋ': 'ɾʊ'})
        else:
            word = word.replace('ज्ञ', 'ग्य')
            MATRAS_LOCAL = MATRAS
            INDEP_LOCAL = INDEPENDENT_VOWELS

        # Step 3: Tokenize — build phoneme_tokens list
        # Each token is (ipa_string, token_type)
        # token_type:
        #   'V'  = vowel/matra/independent vowel (no inherent schwa possible)
        #   'C'  = bare consonant WITH inherent schwa (needs schwa-deletion pass)
        #   'CH' = halanta (virama-stripped) consonant — pure cluster consonant, no schwa
        chars = list(word)
        n = len(chars)
        i = 0
        phoneme_tokens: List[Tuple[str, str]] = []  # (ipa, token_type)

        while i < n:
            ch = chars[i]

            # 1. Independent Vowel
            if ch in INDEP_LOCAL:
                phoneme_tokens.append((INDEP_LOCAL[ch], 'V'))
                i += 1
                continue

            # 2. Consonant (plain or nukta)
            consonant_ipa = NUKTA_CONSONANTS.get(ch) or CONSONANTS.get(ch)
            if consonant_ipa:
                next_ch = chars[i + 1] if i + 1 < n else None

                if next_ch == VIRAMA:
                    # Halanta: consonant stripped of vowel (pure cluster member)
                    phoneme_tokens.append((consonant_ipa, 'CH'))
                    i += 2
                    continue
                elif next_ch == NUKTA:
                    # Stray nukta not normalized (shouldn't happen after Step 1, but guard anyway)
                    # Treat consonant + nukta as nukta-consonant if possible
                    combined = ch + NUKTA
                    nukta_ipa = NUKTA_CONSONANTS.get(combined, consonant_ipa)
                    after_nukta = chars[i + 2] if i + 2 < n else None
                    if after_nukta == VIRAMA:
                        phoneme_tokens.append((nukta_ipa, 'CH'))
                        i += 3
                    elif after_nukta in MATRAS_LOCAL:
                        phoneme_tokens.append((nukta_ipa + MATRAS_LOCAL[after_nukta], 'V'))
                        i += 3
                    else:
                        phoneme_tokens.append((nukta_ipa, 'C'))
                        i += 2
                    continue
                elif next_ch in MATRAS_LOCAL:
                    # Dependent Matra: explicit vowel attached
                    matra_ipa = MATRAS_LOCAL[next_ch]
                    phoneme_tokens.append((consonant_ipa + matra_ipa, 'V'))
                    i += 2
                    continue
                else:
                    # Bare consonant: carries potential inherent schwa /ʌ/
                    phoneme_tokens.append((consonant_ipa, 'C'))
                    i += 1
                    continue

            # 3. Anusvara (ं) — homorganic nasal assimilation
            if ch == ANUSVARA:
                next_ch = chars[i + 1] if i + 1 < n else None
                if next_ch in NASAL_VELAR:
                    phoneme_tokens.append(('ŋ', 'V'))
                elif next_ch in NASAL_PALATAL:
                    phoneme_tokens.append(('ɲ', 'V'))
                elif next_ch in NASAL_RETROFLEX:
                    phoneme_tokens.append(('ɳ', 'V'))
                elif next_ch in NASAL_DENTAL:
                    phoneme_tokens.append(('n', 'V'))
                elif next_ch in NASAL_LABIAL:
                    phoneme_tokens.append(('m', 'V'))
                else:
                    phoneme_tokens.append(('̃', 'V'))
                i += 1
                continue

            # 4. Candrabindu (ँ) — nasalization
            if ch == CANDRABINDU:
                phoneme_tokens.append(('̃', 'V'))
                i += 1
                continue

            # 5. Visarga (ः) — breathy /h/ coda
            if ch == VISARGA:
                phoneme_tokens.append(('h', 'V'))
                i += 1
                continue

            # Pass-through for punctuation or unmapped characters
            phoneme_tokens.append((ch, 'V'))
            i += 1

        # -------------------------------------------------------------
        # SCHWA DELETION PASS — Ohala's Hindi Schwa Deletion Law v2.2
        # -------------------------------------------------------------
        # Token type key:
        #   'C'  = bare consonant with inherent schwa /ʌ/
        #   'CH' = halanta consonant (virama-stripped, pure cluster member, no schwa)
        #   'V'  = vowel/matra/explicit-vowel token (no inherent schwa)
        #
        # Rules (priority order):
        #   D1. WORD-FINAL C: drops schwa (e.g. भारत: t drops)
        #   D2. C before any 'V' token: drops (C bonds with following vowel)
        #       — covers both pure-vowel (aː, iː...) and consonant+vowel (kaː, teː, ɾoː...)
        #       — EXCEPTION: if idx==0 (first token) AND next V has consonant prefix → RETAIN (own syllable)
        #         e.g. करोड़: [k-C][ɾoː-V][ɖ-C] → k is idx=0, ɾoː has consonant prefix → kʌ retained
        #         But: [k-C][aː-V] → k at idx=0, aː is pure → drops (k bonds with following pure vowel)
        #   D3. C before 'CH' + pure-V chain AND preceded by V: drops
        #   D4. C-C-V: first C (before another C before V) drops too (pre-cluster chain)
        #   R1. SINGLETON C: retains
        #   R2. C immediately after 'CH': retains (new syllable after cluster)
        #   R3. C before 'CH' + pure-V AND preceded by C (not V): RETAINS schwa
        #       — but NOT if next CH is itself followed by another CH (double cluster, all drop)
        #   R4. PENULTIMATE C before final bare C: retains
        #   DEFAULT: retain
        # -------------------------------------------------------------

        total_tokens = len(phoneme_tokens)
        result_parts = []

        # IPA strings beginning with a pure vowel (not a consonant leading)
        IPA_PURE_VOWEL_STARTS = ('ʌ', 'aː', 'ɪ', 'iː', 'ʊ', 'uː', 'eː', 'ɛː',
                                 'oː', 'ɔː', 'ɾɪ', 'ɾʊ', '̃', 'ŋ', 'ɲ', 'ɳ')

        def v_follows_ch_chain(start: int) -> bool:
            """True if a 'V' token is reachable from start through only 'CH' tokens."""
            for j in range(start, total_tokens):
                _, t = phoneme_tokens[j]
                if t == 'V':
                    return True
                if t != 'CH':
                    return False
            return False

        for idx, (token_ipa, ttype) in enumerate(phoneme_tokens):
            # Non-bare-consonants pass through unchanged
            if ttype != 'C':
                result_parts.append(token_ipa)
                continue

            is_last = (idx == total_tokens - 1)
            prev_type = phoneme_tokens[idx - 1][1] if idx > 0 else None

            # D1: Word-final bare consonant always drops schwa (R1: singleton retains)
            if is_last:
                result_parts.append(token_ipa + 'ʌ' if total_tokens == 1 else token_ipa)
                continue

            next_ipa, next_type = phoneme_tokens[idx + 1]
            next_is_last = (idx + 1 == total_tokens - 1)

            # R2: C immediately after a halanta consonant starts a new syllable → RETAINS schwa
            if prev_type == 'CH':
                result_parts.append(token_ipa + 'ʌ')
                continue

            # --- Next token is a 'V' ---
            if next_type == 'V':
                next_is_pure = any(next_ipa.startswith(vs) for vs in IPA_PURE_VOWEL_STARTS)
                # Exception for first-position C before consonant+vowel token: RETAIN own syllable
                # (e.g. करोड़: k at idx=0 before ɾoː → kʌ, महाराज: m at idx=0 before ɦaː → mʌ)
                if idx == 0 and not next_is_pure:
                    result_parts.append(token_ipa + 'ʌ')
                else:
                    # D2: drops schwa (bonds with following vowel)
                    result_parts.append(token_ipa)
                continue

            # --- Next token is a 'CH' (halanta/cluster consonant) ---
            if next_type == 'CH':
                v_ahead = v_follows_ch_chain(idx + 1)
                if v_ahead:
                    # R3: C before CH before V AND prev is C (not V) → RETAIN
                    # Except when it's a double cluster (CH + CH + V) where C drops
                    double_cluster = (idx + 2 < total_tokens and phoneme_tokens[idx + 2][1] == 'CH')
                    if prev_type != 'V' and not double_cluster:
                        # e.g. परन्तु: ɾ before न् before तु → pʌɾʌntʊ (ɾ retains)
                        result_parts.append(token_ipa + 'ʌ')
                    else:
                        # D3: preceded by V → drop (e.g. absorbed into cluster)
                        result_parts.append(token_ipa)
                else:
                    # CH leads to end-of-word without V → RETAIN
                    result_parts.append(token_ipa + 'ʌ')
                continue

            # --- Next token is also type 'C' (bare consonant) ---

            # Pre-cluster chain: if preceded by V and next is not word-final C, drop schwa
            # (e.g. मिलकर: ल after मि before क drops → mɪlkʌɾ)
            if prev_type == 'V' and not next_is_last:
                result_parts.append(token_ipa)
                continue

            # D4: If next-next is a V, the next C will drop (before V), so current C also drops
            # This covers CCV cluster: e.g. समझना: म before झ before ना drops → sʌmdʒʰnaː
            if idx > 0 and idx + 2 < total_tokens:
                after_ipa, after_type = phoneme_tokens[idx + 2]
                if after_type == 'V' or (after_type == 'CH' and v_follows_ch_chain(idx + 2)):
                    result_parts.append(token_ipa)
                    continue

            # R4: Penultimate C before word-final bare C → RETAIN
            if next_is_last:
                result_parts.append(token_ipa + 'ʌ')
                continue

            # DEFAULT: retain schwa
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
                clean_tok = tok.strip('।,!.?:;—\u2014"\'')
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
