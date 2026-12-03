#!/bin/bash
# Build voice/espeak-ng-data/sv_dict: espeak-ng's Swedish dictionary with our abbreviations (abbreviations-sv.list), number words (numbers-sv.list)
# and our Braxen version (with the NST words Braxen lacks, braxen/nst-sv.tsv.xz) compiled in, for a standard Piper (see install.sh). Uses espeak-ng at exactly the commit Piper bundles (piper1-gpl CMakeLists.txt,
# GIT_TAG 724808c), so the file matches Piper's format: built without our words, it is byte-identical to Piper's own
# sv_dict (checked 2026-12-03). The espeak-ng build happens in a temporary folder that is removed afterwards.
#   pronunciation/build-espeak-dict.sh
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
ESPEAK_COMMIT=724808c5a83f9ef95fdd0db886ba7ba537ff224a
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
git init -q "$W/src" && git -C "$W/src" remote add origin https://github.com/espeak-ng/espeak-ng.git
git -C "$W/src" fetch -q --filter=blob:none --shallow-since=2026-03-20 origin master
git -C "$W/src" checkout -q "$ESPEAK_COMMIT"
cmake -S "$W/src" -B "$W/build" -DCMAKE_BUILD_TYPE=Release -DUSE_MBROLA=OFF -DUSE_LIBSONIC=OFF -DUSE_LIBPCAUDIO=OFF \
  -DUSE_ASYNC=OFF -DEXTRA_cmn=ON -DEXTRA_ru=ON > "$W/cmake.log"
nice cmake --build "$W/build" -j6 > "$W/build.log"
python3 -I pronunciation/braxen2ipa.py > "$W/lexicon-braxen-sv.tsv"
mkdir -p "$W/ds" && cp "$W/src/dictsource"/sv_* "$W/ds/"
# Abbreviations after Braxen: espeak tries the later of two entries for a word first (tested 2026-12-03), so "kap."
# finds kapitel while Braxen's plain kap stays for the word without a dot.
{ python3 -I pronunciation/braxen2espeak.py "$W/lexicon-braxen-sv.tsv"; cat pronunciation/abbreviations-sv.list pronunciation/numbers-sv.list; } > "$W/ds/sv_extra"
(cd "$W/ds" && LD_LIBRARY_PATH="$W/build/src" "$W/build/src/espeak-ng" --path="$W/build" --compile=sv > "$W/compile.log" 2>&1)
mkdir -p voice/espeak-ng-data
cp "$W/build/espeak-ng-data/sv_dict" voice/espeak-ng-data/sv_dict
cp "$W/lexicon-braxen-sv.tsv" voice/lexicon-braxen-sv.tsv
(cd voice && sha256sum espeak-ng-data/sv_dict lexicon-braxen-sv.tsv)
echo "built voice/espeak-ng-data/sv_dict ($(stat -c %s voice/espeak-ng-data/sv_dict) bytes) and voice/lexicon-braxen-sv.tsv"
