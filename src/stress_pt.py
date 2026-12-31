"""
stress_pt.py
Python port of stress-pt.js (by André Santos), originally based on the Perl
module Lingua::PT::PLN (by Alberto Manuel Brandão Simões).

Translated to Python by Donaldo Falcão.
"""

import regex as re

acento = r'[áéíóúâêôãõüöäëï]'
vogal = r'[áéíóúâêôãõàèaeiouüöäëï]'
consoante = r'[bcçdfghjklmñnpqrstvwyxz]'

syl = {
    20: " -.!?:;",
    10: "bçdfgjkpqtv",
    8: "sc",
    7: "m",
    6: "lzx",
    5: "nr",
    4: "h",
    3: "wy",
    2: "eaoáéíóúôâêûàãõäëïöü",
    1: "iu",
    'breakpair':
      "sl|sm|sn|sc|sr|rn|bc|lr|lz|bd|bj|bg|bq|bt|bv|pt|pc|dj|pç|ln|nr|mn|tp|bf|bp|xc|sç|ss|rr",
}

spri = {}
for pri in syl:
    if isinstance(pri, int):
        for x in syl[pri]:
            spri[x] = pri

sylseppair = re.sub(r'(\p{L})(\p{L})', r'(?<=\1)(?=\2)', syl['breakpair'])

def syllable(word, syl_sep='|'):
    word = re.sub(sylseppair, '|', word)
    word = re.sub(
        r'(\p{L})(?=(\p{L})(\p{L}))',
        lambda m: m.group(1) + '|'
        if spri.get(m.group(1).lower(), 0) < spri.get(m.group(2).lower(), 0)
        and spri.get(m.group(2).lower(), 0) >= spri.get(m.group(3).lower(), 0)
        else m.group(1),
        word,
    )
    word = re.sub(r'([a])(i[ru])$', r'\1|\2', word)
    word = re.sub(r'(?<!^h)([ioeê])([e])', r'\1|\2', word, flags=re.I)
    word = re.sub(r'([ioeêé])([ao])', r'\1|\2', word, flags=re.I)
    word = re.sub(r'([^qg]u)(ai|ou|a)', r'\1|\2', word)
    word = re.sub(r'([^qgc]u)(i|ei|iu|ir|' + acento + r'|e)', r'\1|\2', word)
    word = re.sub(r'([lpt]u)\|(i)(?=\|[ao])', r'\1\2', word, flags=re.I)
    word = re.sub(r'([^q]u)(o)', r'\1|\2', word)
    word = re.sub(r'([aeio])(' + acento + r')', r'\1|\2', word)
    word = re.sub(r'([íúô])(' + vogal + r')', r'\1|\2', word)
    word = re.sub(r'^a(o|e)', r'a|\1', word)

    if re.search(r'([\p{L}\|]*' + acento + r'[\p{L}\|]*)\-', word):
        match = re.search(r'([eiou])\|([aeio])\-', word)
        if match and match.group(1) != match.group(2):
            word = re.sub(r'([eiou])\|([aeio])(?=\-)', r'\1\2', word, flags=re.I)

    if re.search(r'([\p{L}\|]*' + acento + r'[\p{L}\|]*)$', word):
        match = re.search(r'([eiou])\|([aeio])$', word)
        if match and match.group(1) != match.group(2):
            word = re.sub(r'([eiou])\|([aeio])$', r'\1\2', word, flags=re.I)

    word = re.sub(r'rein', r're|in', word, flags=re.I)
    word = re.sub(r'ae', r'a|e', word, flags=re.I)
    word = re.sub(r'ain', r'a|in', word, flags=re.I)
    word = re.sub(r'ao(?!s)', r'a|o', word, flags=re.I)
    word = re.sub(r'cue', r'cu|e', word, flags=re.I)
    word = re.sub(r'cui(?=\|?[mnr])', r'cu|i', word, flags=re.I)
    word = re.sub(r'cui(?=\|da\|de$)', r'cu|i', word, flags=re.I)
    word = re.sub(r'coi(?=[mn])', r'co|i', word, flags=re.I)
    word = re.sub(r'cai(?=\|?[mnd])', r'ca|i', word, flags=re.I)
    word = re.sub(r'ca\|i(?=\|?[m]' + acento + r')', r'cai', word, flags=re.I)
    word = re.sub(r'cu([áó])', r'cu|\1', word, flags=re.I)
    word = re.sub(r'ai(?=\|?[z])', r'a|i', word, flags=re.I)
    word = re.sub(r'i(u\|?)n', r'i|\1n', word, flags=re.I)
    word = re.sub(r'i(u\|?)r', r'i|\1r', word, flags=re.I)
    word = re.sub(r'i(u\|?)v', r'i|\1v', word, flags=re.I)
    word = re.sub(r'i(u\|?)l', r'i|\1l', word, flags=re.I)
    word = re.sub(r'ium', r'i|um', word, flags=re.I)
    word = re.sub(r'([ta])iu', r'\1i|u', word, flags=re.I)
    word = re.sub(r'miu\|d', r'mi|u|d', word, flags=re.I)
    word = re.sub(r'au\|to(?=i)', r'au|to|', word, flags=re.I)
    word = re.sub(r'(?<=' + vogal + r')i\|nh(?=[ao])', r'|i|nh', word, flags=re.I)
    word = re.sub(r'oi([mn])', r'o|i\1', word, flags=re.I)
    word = re.sub(r'oi\|b', r'o|i|b', word, flags=re.I)
    word = re.sub(r'ois(?!$)', r'o|is', word, flags=re.I)
    word = re.sub(r'o(i\|?)s(?=' + acento + r')', r'o|\1s', word, flags=re.I)
    word = re.sub(r'([dtm])aoi', r'\1a|o|i', word, flags=re.I)
    word = re.sub(r'(?<=[trm])u\|i(?=\|?[tvb][oa])', r'ui', word, flags=re.I)
    word = re.sub(r'^gas\|tro(?!-)', r'gas|tro|', word, flags=re.I)
    word = re.sub(r'^fais', r'fa|is', word, flags=re.I)
    word = re.sub(r'^hie', r'hi|e', word, flags=re.I)
    word = re.sub(r'^ciu', r'ci|u', word, flags=re.I)
    word = re.sub(r'(?<=^al\|ca)\|i', r'i', word, flags=re.I)
    word = re.sub(r'(?<=^an\|ti)(p)\|?', r'|\1', word, flags=re.I)
    word = re.sub(r'(?<=^an\|ti)(\-p)\|?', r'\1', word, flags=re.I)
    word = re.sub(r'(?<=^neu\|ro)p\|', r'|p', word, flags=re.I)
    word = re.sub(r'(?<=^pa\|ra)p\|', r'|p', word, flags=re.I)
    word = re.sub(r'(?<=^ne\|)op\|', r'o|p', word, flags=re.I)
    word = re.sub(r'^re(?=[i]\|?[md])', r're|', word, flags=re.I)
    word = re.sub(r'^re(?=i\|n[ií]\|c)', r're|', word, flags=re.I)
    word = re.sub(r'^re(?=i\|nau\|g)', r're|', word, flags=re.I)
    word = re.sub(r'^re(?=[u]\|?[ntsr])', r're|', word, flags=re.I)
    word = re.sub(r'(?<=^vi\|de\|)o(' + vogal + r')', r'o|\1', word, flags=re.I)
    word = re.sub(r'^su\|b(?!' + vogal + r')', r'sub|', word, flags=re.I)
    word = re.sub(r'(?<=[\|\-])su\|b(?!' + vogal + r')', r'sub|', word, flags=re.I)
    word = re.sub(r'^sub\|l(?=i\|?m)', r'su|bl', word, flags=re.I)
    word = re.sub(r'(?<=\|)sub\|l(?=i\|?m)', r'su|bl', word, flags=re.I)
    word = re.sub(r'^sub\|l(?=i\|?nh)', r'su|bl', word, flags=re.I)
    word = re.sub(r'(?<=\|)sub\|l(?=i\|?nh)', r'su|bl', word, flags=re.I)
    word = re.sub(r'^sub\|s(?=\|?' + vogal + r')', r'sub|s', word, flags=re.I)
    word = re.sub(r'(?<=\|)sub\|s(?=\|?' + vogal + r')', r'sub|s', word, flags=re.I)
    word = re.sub(r'^sub\|s(?=\|?' + consoante + r')', r'subs|', word, flags=re.I)
    word = re.sub(r'(?<=\|)sub\|s(?=\|?' + consoante + r')', r'subs|', word, flags=re.I)
    word = re.sub(r'so\|bs', r'sobs', word, flags=re.I)
    word = re.sub(r'(?<=\|)trai(?=\|d)', r'tra|i', word, flags=re.I)
    word = re.sub(r'^e\|cze', r'ec|ze', word, flags=re.I)
    word = re.sub(r'^ex\|tra(?=' + vogal + r')', r'ex|tra|', word, flags=re.I)
    word = re.sub(r'u\|i$', r'ui', word, flags=re.I)
    word = re.sub(r'\|?ói([ao])$', r'ói|\1', word, flags=re.I)
    word = re.sub(r'ei([oa])(?=$|\-)', r'ei|\1', word, flags=re.I)
    word = re.sub(r'^a\|([bd])([svqnmgfz])(' + vogal + r')', r'a\1|\2\3', word, flags=re.I)
    word = re.sub(r'(?<=[\|])a\|([bd])([svqnmgfz])(' + vogal + r')', r'a\1|\2\3', word, flags=re.I)
    word = re.sub(r'^a\|(b)(r)(o)(?=\|g)', r'a\1|\2\3', word, flags=re.I)
    word = re.sub(r'^a\|([bd])([s])\|?(' + consoante + r')', r'a\1\2|\3', word, flags=re.I)
    word = re.sub(r'^o\|([bd])([svqnmgfz])(' + vogal + r')', r'o\1|\2\3', word, flags=re.I)
    word = re.sub(r'^o\|([bd])([s])\|?(' + consoante + r')', r'o\1\2|\3', word, flags=re.I)
    word = re.sub(r'([qg]u)\|([aeií])', r'\1\2', word, flags=re.I)
    word = re.sub(r'([qg]u)\|([o])$', r'\1\2', word, flags=re.I)
    word = re.sub(r'^(' + consoante + r')\|', r'\1', word, flags=re.I)
    word = re.sub(r'tun\|gs', r'tungs', word, flags=re.I)
    word = re.sub(r'p\|s$', r'ps', word, flags=re.I)
    word = re.sub(r'(^p|\-p)\|s([ií])', r'\1s\2', word, flags=re.I)
    word = re.sub(r's\|s$', r'ss', word, flags=re.I)
    word = re.sub(r'\|\|', r'|', word, flags=re.I)

    return word if syl_sep == '|' else word.replace('|', syl_sep)

def word_stressed(word, syl_sep='|'):
    """Devolve a palavra dividida em sílabas com `"` antes da sílaba tónica."""
    word = syllable(word, syl_sep='|')
    oldword = word

    word = re.sub(r'(\p{L}*' + acento + r')', r'"\1', oldword)

    if word == oldword:
        word = re.sub(r'(\p{L}*([zlr]|[iu]s?|um))$', r'"\1', word)
    if word == oldword:
        word = re.sub(r'(\p{L}+\|\p{L}+)$', r'"\1', word)
    if word == oldword:
        word = re.sub(r'(\p{L})', r'"\1', word)

    return word if syl_sep == '|' else word.replace('|', syl_sep)

def stressed(text, syl_sep='|'):
    """Processa um texto completo, mantendo a marcação `"` nas sílabas tónicas."""
    return re.sub(r'(\p{L}+)', lambda m: word_stressed(m.group(1), syl_sep), text)

if __name__ == "__main__":
    import sys
    print(
        "Notice: 'stress_pt.py' is a library module and should not be run directly.\n",
        file=sys.stderr,
    )
    sys.exit(1)
