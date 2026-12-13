# Katalyst Nord Uttalslexikon

A Swedish pronunciation lexicon for speech synthesis: 1,263,812 words, Braxen 1.0 with our changes plus the words of
the NST lexicon Braxen lacks, in IPA and in espeak-ng's notation, and compiled into espeak-ng's Swedish dictionary
(`sv_dict`) so a standard Piper says every word the lexicon's way with no extra code. Made by Katalyst Nord AB for
the Piper voice Jenny (piper-voice-jenny), released separately so any Swedish voice can use it.

Licence: Apache 2.0 (`LICENSE`, `NOTICE`). Credit it as "Katalyst Nord Uttalslexikon, Katalyst Nord AB" and keep the
NOTICE. The compiled `sv_dict` is the one exception: it is built from espeak-ng's GPL-3.0 sources and is GPL-3.0
(`COPYING-GPL-3.0`).

## Release files

| File | What it is |
|---|---|
| `uttalslexikon-sv.tsv` | the lexicon in IPA: word, transcription (tab-separated; `#` lines are comments) |
| `uttalslexikon-sv.espeak` | the same in espeak-ng's dictionary notation, with our abbreviations and number words: espeak-ng's `sv_extra` |
| `sv_dict` | espeak-ng's Swedish dictionary compiled with it, at the espeak-ng commit Piper bundles (GPL-3.0) |
| `SHA256SUMS` | checksums |

## Use it with Piper

    ./install.sh --python /path/to/piper-venv/bin/python [--sv-dict path/to/sv_dict]
    ./install.sh --python /path/to/piper-venv/bin/python --restore      # Piper's own sv_dict back

Piper (piper-tts 1.x) has no setting for its own espeak data, so the installer replaces `sv_dict` in Piper's bundled
`espeak-ng-data` and keeps the original as `sv_dict.piper-original`. It applies to every Swedish voice on that Piper,
and a Piper upgrade overwrites it: run it again after upgrading. With espeak-ng itself, put `uttalslexikon-sv.espeak`
into `dictsource/` as `sv_extra` and run `espeak-ng --compile=sv`.

## What is in it

- **Braxen 1.0** (Språkbanken Tal, KTH, and the Swedish Agency for Accessible Media, MTM; Apache 2.0; paper
  NoDaLiDa 2025, https://aclanthology.org/2025.nodalida-1.71; https://github.com/sprakbankental/braxen), as published
  in `braxen/braxen-sv.tsv.xz` with its LICENSE, NOTICE and checksum.
- **Our changes to Braxen**, all in `braxen/changes-sv.tsv`, each with the reason: Jenny (Jenni, two n), and three forms
  of mätvärde Braxen lacks.
- **Conversion conventions** (`pronunciation/braxen2ipa.py`): the open ä before r stays æ (Braxen writes it in 99.4 % of
  ä before r, NST in 100 %; David 2026-12-12, after hearing Stjärnorna); about 50 small words (och, att, jag, på ...)
  lose their stress; compound stress is kept, Swedish word accent 2 is not written as stress; Braxen's Swedish row is
  preferred when a word has several. r stays apart from a following s, t, d, n or l across a compound boundary
  (storstad stˈuːrstˌɑːd, not stˈuːʂʈˌɑːd), as Braxen has it.
- **The NST words Braxen lacks** (`braxen/nst-sv.tsv.xz`, 493,014 words, mostly compounds and inflected forms such as
  luffarliv and måndagskvällars): NST Swedish pronunciation lexicon (Nordisk Språkteknologi, 2003; CC0; Wikispeech's
  copy, stts-se/wikispeech-lexdata), converted to Braxen's notation and conventions by `pronunciation/nst2braxen.py`.
  On the words both lexicons have, 83.0 % then give exactly Braxen's sounds (54.7 % unconverted). Braxen wins wherever
  it has the word.
- **Abbreviations and number words** (`pronunciation/abbreviations-sv.list`, `numbers-sv.list`): kl., inkl., gg ...,
  and the decimal comma read as komma, not punkt.

## Build

    pronunciation/build-espeak-dict.sh      # -> dist/uttalslexikon-sv.tsv, dist/uttalslexikon-sv.espeak, dist/sv_dict

It builds espeak-ng at Piper's commit (724808c) in a temporary folder and checks that, without our list, the result is
byte-identical to Piper's own `sv_dict`. Version 1.0.0 (2026-12-13) gives exactly the `sv_dict` Jenny 1.1 was trained
and released with.

## History

The files and their history come from piper-voice-jenny (2026-12-03 to 2026-12-12), where the lexicon was made for
Jenny; named and released separately by David on 2026-12-13.
