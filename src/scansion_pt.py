"""
scansion_pt.py
Portuguese poetic scansion and synalepha module.
Depends on `stress_pt.py` for syllable splitting and lexical stress.
"""

import regex as re
from stress_pt import stressed

VOGAL_FINAL = re.compile(r'[aeiouáéíóúâêôãõàèü]$', re.IGNORECASE)
VOGAL_INICIAL = re.compile(r'^h?[aeiouáéíóúâêôãõàèü]', re.IGNORECASE)

# Clíticos e monossílabos átonos que o stress_pt marca como tónicos por terem 1 sílaba,
# mas que na métrica portuguesa são átonos e fundem por sinalefa
MONOSSILABOS_ATONOS = {
    'o', 'a', 'os', 'as',
    'um', 'uns', 'uma', 'umas',
    'de', 'do', 'da', 'dos', 'das',
    'em', 'no', 'na', 'nos', 'nas',
    'por', 'pelo', 'pela', 'pelos', 'pelas',
    'ao', 'aos', 'à', 'às',
    'e', 'ou', 'mas', 'nem', 'que', 'se', 'como',
    'me', 'te', 'lhe', 'lhes', 'vos',
    'meu', 'teu', 'seu', 'com'
}

METROS_PT = {
    1: "Monossílabo",
    2: "Dissílabo",
    3: "Trissílabo",
    4: "Tetrassílabo",
    5: "Pentassílabo (Redondilha Menor)",
    6: "Hexassílabo (Heroico Quebrado)",
    7: "Heptassílabo (Redondilha Maior)",
    8: "Octossílabo",
    9: "Eneassílabo",
    10: "Decassílabo",
    11: "Hendecassílabo",
    12: "Dodecassílabo (Alexandrino)",
}


def _tokenize_word(word: str) -> list[dict]:
    """Divide uma palavra em sílabas e corrige tonicidade de monossílabos átonos."""
    clean_lower = word.lower()
    processed = stressed(word)
    raw_syls = [s for s in processed.split('|') if s]

    if len(raw_syls) == 1 and clean_lower in MONOSSILABOS_ATONOS:
        return [{'text': raw_syls[0].replace('"', ''), 'tonic': False}]

    return [
        {'text': s.replace('"', ''), 'tonic': '"' in s}
        for s in raw_syls
    ]


def _can_elide(prev_syl: dict, next_syl: dict) -> bool:
    """Determina se duas sílabas adjacentes entre palavras sofrem sinalefa."""
    if not VOGAL_FINAL.search(prev_syl['text']):
        return False
    if not VOGAL_INICIAL.search(next_syl['text']):
        return False
    if prev_syl['tonic']:
        return False
    return True


def scan_verse(verse: str) -> dict:
    """Realiza a escansão poética completa de um verso."""
    clean_verse = re.sub(r"[^\p{L}\s-]", "", verse)
    words = [w for w in clean_verse.split() if w]

    if not words:
        return {"syllables": [], "count": 0, "meter": ""}

    word_syllables = [_tokenize_word(w) for w in words]

    poetic_syllables = []
    for syls in word_syllables:
        if not poetic_syllables:
            poetic_syllables.extend(syls)
            continue

        prev = poetic_syllables[-1]
        curr = syls[0]

        if _can_elide(prev, curr):
            prev['text'] = f"{prev['text']}‿{curr['text']}"
            prev['tonic'] = prev['tonic'] or curr['tonic']
            poetic_syllables.extend(syls[1:])
        else:
            poetic_syllables.extend(syls)

    last_tonic_idx = -1
    for i, s in enumerate(poetic_syllables):
        if s['tonic']:
            last_tonic_idx = i

    poetic_count = last_tonic_idx + 1 if last_tonic_idx >= 0 else len(poetic_syllables)

    for i, s in enumerate(poetic_syllables):
        s['counted'] = (i <= last_tonic_idx) if last_tonic_idx >= 0 else True

    meter_name = METROS_PT.get(poetic_count, f"{poetic_count} sílabas poéticas")

    return {
        "syllables": poetic_syllables,
        "count": poetic_count,
        "meter": meter_name,
    }


if __name__ == "__main__":
    import sys
    print(
        "Notice: 'scansion_pt.py' is a library module and should not be run directly.\n",
        file=sys.stderr,
    )
    sys.exit(1)
