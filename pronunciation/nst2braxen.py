"""NST Swedish pronunciation lexicon -> Braxen's notation and conventions, for the words Braxen lacks.

  python3 -I pronunciation/nst2braxen.py NST_WS_GZ | xz -9 > braxen/nst-sv.tsv.xz   the words Braxen lacks
  python3 -I pronunciation/nst2braxen.py NST_WS_GZ --score                        agreement on the shared words

NST_WS_GZ is Wikispeech's copy of the NST lexicon (stts-se/wikispeech-lexdata, sv-se/nst/
swe030224NST.pron-ws.utf8.gz: NST's 2003 lexicon, CC0, in Wikispeech's WS-SAMPA). Output rows have the columns of
braxen/changes-sv.tsv (word, transcription, word class, language), so braxen2ipa.py can read them after Braxen.

Built 2026-12-03 for David: one list from Braxen and NST. Symbols map through the IPA columns of Wikispeech's two
symbol tables. The conventions come from the 320,846 words both lexicons have (aligned word by word):
  - NST's unstressed e in the last syllable is Braxen's schwa (ex) in 100 % of cases; earlier in the word it is
    schwa 41 %, e, eh or ä 54 %. Learnt word by word from the shared words: schwa before l, s or r in the same
    syllable, or after the main stress when open or before n (eleverna, rättegång); eh otherwise (detektiv).
  - NST's unstressed U in an open syllable just before the main stress is Braxen's o in 78 to 85 % (imponera,
    procent); u elsewhere.
  - NST's unstressed long u (}:) is Braxen's unstressed u (uuh) in 69 %.
  - NST keeps the g of -lighet, -igare, -igast, -igs and the k of -ligt, -igt (spelling style); Braxen has the
    spoken forms (-lihet, -iare, -it).
  - NST merges r with a following s, t, d, n, l across a compound boundary (storstad with rs rt); Braxen keeps the r
    (David 2026-12-03: Jenny is from Småland, her r is pronounced). Un-merged after an r, where NST's spelling column
    marks the join (stor+stad) and the first part ends in r, and after a retroflex at a join (bort+slump).
  - Braxen's secondary stress counts as a stress in braxen2ipa.py only after a compound boundary (-), so a - goes
    before each syllable with NST's secondary stress.
Result 2026-12-03: on the 399,201 NST rows for words Braxen has, 83.0 % give exactly the sounds Braxen gives Jenny
(54.7 % before conversion); the rest are mostly real differences of opinion between the lexicons. Braxen wins
wherever it has the word: only words it lacks are written (493,014 rows).
"""
import gzip
import lzma
import os
import sys

MAP = {
    'i:': 'i:', 'I': 'i', 'u0': 'uu', '}:': 'uu:', 'a': 'a', 'A:': 'a:', 'a:': 'aa:', 'u:': 'u:', 'U': 'u',
    'E:': 'ä:', '{:': 'ae:', 'E': 'ä', '{': 'ae', 'au': 'au', 'y:': 'y:', 'Y': 'y', 'e:': 'e:', 'e': 'e',
    '2:': 'ö:', '9:': 'oe:', '2': 'ö', '9': 'oe', 'o:': 'o:', 'O': 'o', 'eu': 'eu', '@': 'ex',
    'p': 'p', 'b': 'b', 't': 't', 'rt': 'rt', 'm': 'm', 'n': 'n', 'd': 'd', 'rd': 'rd', 'k': 'k', 'g': 'g',
    'N': 'ng', 'rn': 'rn', 'f': 'f', 'v': 'v', 'C': 'c', 'rs': 'rs', 'r': 'r', 'l': 'l', 's': 's', 'x': 'x',
    'h': 'h', 'rl': 'rl', 'j': 'j', 'w': 'w', 'S': 'sh',
}
VOWELS = {'i:', 'i', 'uu', 'uu:', 'a', 'a:', 'aa:', 'u:', 'u', 'ä:', 'ae:', 'ä', 'ae', 'au', 'y:', 'y', 'e:', 'e',
          'ö:', 'oe:', 'ö', 'oe', 'o:', 'o', 'eu', 'ex', 'eh', 'uuh'}
STRESS = {'"': "'", '""': '"', '%': ','}
PLAIN = {'rs': 's', 'rt': 't', 'rd': 'd', 'rn': 'n', 'rl': 'l'}
LANG = {'sv-se': 'swe', 'en': 'eng', 'de-de': 'ger', 'fr-fr': 'fre', 'fi-fi': 'fin', 'es-es': 'spa', 'la': 'lat'}


def syllables(ws):
    """WS-SAMPA -> [[stress, [Braxen symbols]], ...]; None if a symbol has no Braxen counterpart."""
    out, cur, mark = [], [], ''
    for s in ws.split() + ['.']:
        if s == '.':
            if cur:
                out.append([mark, cur])
            cur, mark = [], ''
        elif s in STRESS:
            mark = STRESS[s]
        elif s in MAP:
            cur.append(MAP[s])
        else:
            return None
    return out


def convert(ws, decomp):
    syl = syllables(ws)
    if not syl:
        return None
    last = len(syl) - 1
    main = next((i for i, (m, _) in enumerate(syl) if m in ("'", '"')), 0)
    for i, (mark, ss) in enumerate(syl):
        for j, s in enumerate(ss):
            coda = ss[j + 1] if j + 1 < len(ss) else ''
            if not mark and s == 'e':
                schwa = i == last or coda in ('l', 's', 'r') or i > main and coda in ('', 'n')
                ss[j] = 'ex' if schwa else 'eh'
            elif not mark and s == 'u' and i < last and i + 1 == main and not coda:
                ss[j] = 'o'
            elif not mark and s == 'uu:':
                ss[j] = 'uuh'
    # -ighet: drop the g before a syllable starting with h (skrikighet, -lighet)
    for i in range(last):
        ss = syl[i][1]
        if ss[-2:] == ['i', 'g'] and syl[i + 1][1][:1] == ['h']:
            ss.pop()
    # -igare, -igast(e): drop the g (roligare is ro-li-are in Braxen); -ige keeps it
    for i in range(1, len(syl)):
        if not syl[i][0] and not syl[i - 1][0] and syl[i - 1][1][-1:] == ['i'] and syl[i][1][:2] == ['g', 'a']:
            syl[i][1].pop(0)
    # -igt(s), -igs in an unstressed last syllable: drop the k or g (taskigt, -ligt, slösaktigs)
    ss = syl[last][1]
    if not syl[last][0]:
        for tail in (['i', 'k', 't'], ['i', 'k', 't', 's'], ['i', 'g', 's']):
            if ss[-len(tail):] == tail:
                del ss[-len(tail) + 1]
    # compound boundaries: before each syllable with a secondary stress (Braxen writes - there)
    bounds = {i for i, (m, _) in enumerate(syl) if m == ',' and i > 0}
    # joins where the spelling has a part ending in r and the next part starting with s, t, d, n or l (stor+stad)
    parts = decomp.lower().replace('-', '+').split('+')
    joins = [parts[j + 1][0] for j in range(len(parts) - 1)
             if parts[j].endswith('r') and parts[j + 1][:1] in ('s', 't', 'd', 'n', 'l')]
    for i in range(1, len(syl)):
        left, right = syl[i - 1][1], syl[i][1]
        if not left or not right or right[0] not in PLAIN:
            continue
        if left[-1] == 'r':
            unmerge, add_r = True, False      # r then a retroflex: the r is pronounced, the next sound is plain
        elif left[-1] in VOWELS and (i in bounds and joins or joins and PLAIN[right[0]] == joins[0]):
            unmerge, add_r = True, True       # the r of the first part merged into the second part's first sound
        elif left[-1] in PLAIN and i in bounds:
            unmerge, add_r = True, False      # bort+slump: the first part keeps its retroflex, the second starts plain
        else:
            continue
        if add_r:
            left.append('r')
            if joins and PLAIN[right[0]] == joins[0]:
                joins.pop(0)
            bounds.add(i)
        k = 0
        while k < len(right) and right[k] in PLAIN:
            right[k] = PLAIN[right[k]]
            k += 1
    toks = []
    for i, (mark, ss) in enumerate(syl):
        if i:
            toks.append('-' if i in bounds else '.')
        put = False
        for s in ss:
            if mark and not put and s in VOWELS:
                toks.append(mark + s)
                put = True
            else:
                toks.append(s)
    return ' '.join(toks)


def nst_rows(path):
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        for line in f:
            c = line.rstrip('\n').split('\t')
            if len(c) > 8 and c[7].strip():
                yield c[0], c[1].split(' ')[0], c[3] or c[0], c[7], LANG.get(c[8], 'oth')


def braxen_words(here):
    words = set()
    with lzma.open(os.path.join(here, 'braxen', 'braxen-sv.tsv.xz'), 'rt', encoding='utf-8') as f:
        for line in f:
            if not line.startswith('#'):
                words.add(line.split('\t', 1)[0].lower())
    return words


def score(path, here):
    sys.path.insert(0, os.path.join(here, 'pronunciation'))
    import braxen2ipa
    bx = {}
    with lzma.open(os.path.join(here, 'braxen', 'braxen-sv.tsv.xz'), 'rt', encoding='utf-8') as f:
        for line in f:
            if not line.startswith('#'):
                c = line.split('\t')
                ipa = braxen2ipa.convert(c[1])
                if ipa:
                    bx.setdefault(c[0].lower(), set()).add(ipa)
    n = same = 0
    for word, _, decomp, ws, _ in nst_rows(path):
        w = word.lower()
        if w not in bx:
            continue
        t = convert(ws, decomp)
        ipa = braxen2ipa.convert(t) if t else None
        if ipa is None:
            continue
        n += 1
        same += ipa in bx[w]
    print(f'{n} shared NST rows, {same} give exactly the sounds Braxen gives Jenny ({100 * same / n:.1f} %)')


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = sys.argv[1]
    if '--score' in sys.argv:
        score(path, here)
        return
    known = braxen_words(here)
    kept = skipped = 0
    seen = set()
    print('# NST Swedish pronunciation lexicon (2003, CC0; Wikispeech copy) for the words Braxen 1.0 lacks, in Braxen'
          ' notation, converted by pronunciation/nst2braxen.py')
    for word, pos, decomp, ws, lang in nst_rows(path):
        if word.lower() in known:
            continue
        t = convert(ws, decomp)
        if t is None:
            skipped += 1
            continue
        if (word, t) in seen:
            continue
        seen.add((word, t))
        print(f'{word}\t{t}\t{pos}\t{lang}')
        kept += 1
    print(f'{kept} rows written, {skipped} with a symbol Braxen notation lacks', file=sys.stderr)


if __name__ == '__main__':
    main()
