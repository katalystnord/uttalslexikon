"""Braxen (Swedish pronunciation lexicon) -> the IPA symbols the Swedish Piper voices learned from espeak "sv".

  python3 -I pronunciation/braxen2ipa.py [BRAXEN_TSV[.xz]] [CHANGES_TSV] [NST_TSV[.xz]] > lexicon-braxen-sv.tsv

Defaults: braxen/braxen-sv.tsv.xz, braxen/changes-sv.tsv and braxen/nst-sv.tsv.xz in this repo (our changes replace
Braxen's rows for those words; the NST rows, made by nst2braxen.py, add only words neither of the other two has:
David 2026-12-03, after listening, "deploy the combined nst and braxen list now"). Of several rows for one word the Swedish one (language column swe) is kept, else the first (2026-12-03: the
first row of Jenny was English, "Djenny").

Writes word<TAB>IPA lines, the format openai_tts_server.py's lexicon-sv.tsv and say-braxen.py read. Built
2026-12-03 for David's question: can I hear Jenny with Braxen's pronunciations, at the epoch she is at now.

Symbol choices come from comparing Braxen with Piper's own espeak output word by word (2026-12-03) and from the
symbols that actually occur in Jenny's training sentences (2578 sentences phonemized with her voice): only those are
used, because a symbol she never heard may come out wrong (ʏ, z, w, θ never occur). The exception is the open ä
(Braxen ae, æ), the ä before r: until 2026-12-11 it became ɛ, as espeak writes it, but David heard stjärnorna with
æ and chose it (Jenny says it well, likely from Tove, whose Norwegian has æ). Braxen writes it in 99.4 % of ä before
r, NST in all; from Jenny's denoise fine-tune on, her training labels carry it too. Stress marks go just before the vowel, as espeak puts them. Swedish word accent
(Braxen ' vs ") is not in espeak's output, so both become ˈ; Braxen's secondary stress (,) becomes ˌ in compounds,
which gives buss-last its second stress (see convert() for simple words). Words with a symbol not mapped here (loan sounds: th, dh,
zh, w, French nasals, English diphthongs) are left out, so espeak handles them as before. Of several entries for
one word the Swedish row is kept.
"""
import lzma
import os
import sys

VOWELS = {
    'a:': 'ɑː', 'a': 'a', 'aa:': 'ɑː',
    'e:': 'eː', 'e': 'ɛ', 'eh': 'ɛ',
    'ä:': 'ɛː', 'ä': 'ɛ', 'ae:': 'æː', 'ae': 'æ',
    'ex': 'ə',
    'i:': 'iː', 'i': 'ɪ', 'ih': 'ɪ',
    'o:': 'oː', 'o': 'ɔ', 'oh': 'ɔ',
    'u:': 'uː', 'u': 'ʊ',
    'uu:': 'ʉː', 'uu': 'ɵ', 'uuh': 'ɵ',
    'y:': 'yː', 'y': 'y',
    'ö:': 'øː', 'ö': 'œ', 'oe:': 'œː', 'oe': 'œ',
    'au': 'aʉ', 'eu': 'ɛʉ', 'ai': 'aj', 'ei': 'ɛj', 'oi': 'ɔj', 'ou': 'ɔʊ',
    'uw:': 'uː', 'uw': 'ʊ',
}
CONSONANTS = {
    'p': 'p', 'b': 'b', 't': 't', 'd': 'd', 'k': 'k', 'g': 'ɡ', 'f': 'f', 'v': 'v', 's': 's', 'h': 'h',
    'm': 'm', 'n': 'n', 'ng': 'ŋ', 'l': 'l', 'r': 'r', 'j': 'j',
    'rs': 'ʂ', 'rt': 'ʈ', 'rd': 'ɖ', 'rn': 'ɳ', 'rl': 'ɭ',
    'x': 'ɧ', 'c': 'ɕ', 'tc': 'tɕ', 'dj': 'dj', 'z': 's',
}
STRESS = {"'": 'ˈ', '"': 'ˈ', ',': 'ˌ'}
SKIP = {'.', '-', '|'}
# Braxen gives each word as said on its own, so small words carry a stress; in running speech they have none, and
# with ˈ Jenny stresses every och, på and jag (heard as choppy in the 2026-12-03 test). These lose their stress
# marks; Braxen's spoken forms stay (och as å, jag as ja, med as me).
UNSTRESSED = set('''och att i på av för till från med om vid en ett den det de dem som jag du han hon vi ni man
mig dig sig oss er hans hennes deras min din sin mitt ditt sitt mina dina sina är var har hade kan ska skall vill
blir blev inte så men eller när där då än hos mot'''.split())


def convert(trans):
    # Braxen writes accent 2 as " plus , on a later syllable (skata: s k "a: . t ,a). In a simple word that , is the
    # tone, not a stress, and as espeak's ˌ it would stress the ending (skatˌa); only after a compound boundary (-)
    # is it a real second stress (busslast: b "uu s - l ,a s t -> bˈɵslˌast). So , counts only after a -.
    out, compound = [], False
    for tok in trans.split():
        if tok == '-':
            compound = True
        if tok in SKIP:
            continue
        if tok == '~':
            out.append(' ')
            continue
        mark = ''
        if tok[0] in STRESS:
            mark, tok = STRESS[tok[0]], tok[1:]
            if mark == 'ˌ' and not compound:
                mark = ''
        if tok in VOWELS:
            out.append(mark + VOWELS[tok])
        elif tok in CONSONANTS and not mark:
            out.append(CONSONANTS[tok])
        else:
            return None
    return ''.join(out)


# Word classes (SUC tags, Braxen's third column) by how common they are in running text: function words first.
POS_RANK = {t: 0 for t in ('KN', 'SN', 'PP', 'PN', 'PS', 'HA', 'HP', 'HS', 'HD', 'DT', 'IE', 'AB', 'IN')}
POS_RANK.update({'VB': 1, 'JJ': 2, 'PC': 2, 'RG': 2, 'RO': 2, 'NN': 3, 'PM': 4})


def rows(path):
    opener = lzma.open if path.endswith('.xz') else open
    with opener(path, 'rt', encoding='utf-8') as f:
        for line in f:
            if line.strip() and not line.startswith('#'):
                cols = line.rstrip('\n').split('\t')
                if len(cols) >= 2:
                    yield cols


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'braxen', 'braxen-sv.tsv.xz')
    changes = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, 'braxen', 'changes-sv.tsv')
    nst = sys.argv[3] if len(sys.argv) > 3 else os.path.join(here, 'braxen', 'nst-sv.tsv.xz')
    ours = list(rows(changes))
    replaced = {c[0].lower() for c in ours}
    base = [c for c in rows(path) if c[0].lower() not in replaced] + ours
    known = {c[0].lower() for c in base}
    added = [c for c in rows(nst) if c[0].lower() not in known] if os.path.exists(nst) else []
    # One row per spelling, lower-cased as espeak looks words up. Of several: the lower-case spelling before a name
    # (hans before Hans), a Swedish row, the word class most common in running text (men the conjunction before men
    # the noun), then the first. Until 2026-12-03 the first row per exact spelling won and braxen2espeak kept the
    # first per lower-cased spelling, so Jenny said hans as the name and men with the long e of the noun; found when
    # Petra's own recordings were compared with both label sets (her hans and men are short).
    best = {}
    for order, cols in enumerate(base + added):
        w = cols[0]
        key = w.lower()
        tag = cols[2].split()[0] if len(cols) > 2 and cols[2].split() else ''
        # rows with a sound Jenny never heard rank last, so a usable row of the same spelling wins
        rank = (convert(cols[1]) is None, w != key, not (len(cols) > 3 and cols[3] == 'swe'), POS_RANK.get(tag, 5),
                order)
        if key not in best or rank < best[key][1]:
            best[key] = (cols, rank)
    kept, skipped = 0, 0
    print('# Braxen 1.0 (Apache 2.0, Språkbanken Tal and MTM; keep its NOTICE) with our changes (braxen/changes-sv.tsv)'
          ' and the words of the NST lexicon (CC0) Braxen lacks (braxen/nst-sv.tsv.xz), converted by braxen2ipa.py')
    for _, (cols, _) in best.items():
        w = cols[0]
        ipa = convert(cols[1])
        if ipa and w.lower() in UNSTRESSED:
            ipa = ipa.replace('ˈ', '').replace('ˌ', '')
        # Short a + j (kaj, kajen, majs, fajt, majonnäs) is rare in Petra's book (11 times in all her labels), so Jenny
        # never learned it and said "kad-jen". Written a + ɪ + j, a glide she knows, it sounds right: David picked it
        # by ear 2026-12-05 out of four spellings, then in sentences with aj before a vowel, at a word's end and before
        # consonants. A fix for this voice's training data, not a claim about Swedish: not for espeak upstream.
        if ipa:
            ipa = ipa.replace('aj', 'aɪj')
        if ipa is None or ' ' in w:
            skipped += 1
            continue
        print(f'{w}\t{ipa}')
        kept += 1
    print(f'{kept} words converted, {skipped} left to espeak, {len(ours)} rows ours, {len(added)} rows from NST',
          file=sys.stderr)


if __name__ == '__main__':
    main()
