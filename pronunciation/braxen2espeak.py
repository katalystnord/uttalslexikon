"""Our Braxen list (braxen2ipa.py's word<TAB>IPA) -> espeak-ng dictionary source lines, for the Swedish dictionary.

  python3 -I pronunciation/braxen2espeak.py lexicon-braxen-sv.tsv > sv_extra

Why: standard Piper has no slot for a pronunciation list; it asks espeak-ng. Compiled into espeak's Swedish dictionary
(build-espeak-dict.sh), our Braxen reaches any standard Piper with one replaced file, no code (tested 2026-12-03).

The IPA symbols map to espeak's own Swedish phoneme names; the table was read off espeak itself (each name spoken
with --ipa) at the version Piper bundles; æ is espeak's & (2026-12-11), long æː is &:. Swedish uses R for r. Unstressed vowels get % so espeak adds no stress of its
own (it otherwise stresses final syllables), and a word with no stress at all gets $u. A long consonant (nː) cannot
be stored inside a word: espeak writes it as two (nn). Spellings are lower-cased; the first entry per spelling wins.
"""
import sys

M = {'ɑː': 'A:', 'eː': 'e:', 'ɛː': 'E:', 'iː': 'i:', 'oː': 'o:', 'uː': 'u:', 'ʉː': 'u-', 'yː': 'y:', 'øː': 'Y:',
     'œː': 'W:', 'a': 'a', 'n': 'n', 't': 't', 'r': 'R', 's': 's', 'ə': '@', 'ɛ': 'E', 'd': 'd', 'l': 'l', 'k': 'k',
     'm': 'm', 'ɔ': 'O', 'ɪ': 'I', 'v': 'v', 'h': 'h', 'ɡ': 'g', 'e': 'e', 'j': 'j', 'o': 'o', 'i': 'i', 'f': 'f',
     'u': 'u', 'p': 'p', 'b': 'b', 'ɵ': '8', 'ŋ': 'N', 'œ': 'W', 'y': 'y', 'ɳ': 'n.', 'ɧ': 'sx', 'ʈ': 't.', 'ʂ': 's.',
     'ɖ': 'd.', 'ʊ': 'U', 'ɕ': 'S;', 'ɭ': 'l.', 'ʃ': 'S', 'ʉ': '8', 'æ': '&', 'ˈ': "'", 'ˌ': ',', 'ː': ':'}
KEYS = sorted(M, key=len, reverse=True)
VOWELS = sorted(('A:', 'e:', 'E:', 'i:', 'o:', 'u:', 'u-', 'y:', 'Y:', 'W:', 'a', '@', 'E', 'O', 'I', 'e', 'o', 'i',
                 'u', '8', 'W', 'y', 'U', '&'), key=len, reverse=True)
MULTI = VOWELS + ["'", ',', 'sx', 'n.', 't.', 's.', 'd.', 'l.', 'S;']


def espeak(ipa):
    out, i = [], 0
    while i < len(ipa):
        for k in KEYS:
            if ipa.startswith(k, i):
                out.append(M[k])
                i += len(k)
                break
        else:
            return None
    p, toks, j = ''.join(out), [], 0
    while j < len(p):
        for t in MULTI:
            if p.startswith(t, j):
                toks.append(t)
                j += len(t)
                break
        else:
            toks.append(p[j])
            j += 1
    q, prev = [], ''
    for t in toks:
        if t in VOWELS and prev not in ("'", ','):
            q.append('%')
        q.append(t)
        prev = t
    p = ''.join(q)
    return p if "'" in p else p + ' $u'


def main():
    seen, n, bad = set(), 0, 0
    for line in open(sys.argv[1], encoding='utf-8'):
        if line.startswith('#'):
            continue
        w, ipa = line.rstrip('\n').split('\t')
        lw = w.lower()
        if lw in seen or ' ' in ipa or not lw.isalpha():
            continue
        p = espeak(ipa)
        if p is None:
            bad += 1
            continue
        seen.add(lw)
        n += 1
        print(f'{lw}\t{p}')
    print(f'{n} words written, {bad} with unmapped symbols', file=sys.stderr)


if __name__ == '__main__':
    main()
