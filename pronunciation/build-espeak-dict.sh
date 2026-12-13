#!/bin/bash
# Build Katalyst Nord Uttalslexikon into dist/:
#   dist/uttalslexikon-sv.tsv         the list in IPA: Braxen 1.0 with our changes, plus the NST words Braxen lacks
#   dist/uttalslexikon-sv.espeak      the same in espeak-ng's notation, with our abbreviations and number words
#                                     (pronunciation/*.list): drop it into espeak-ng's dictsource as sv_extra
#   dist/sv_dict                      espeak-ng's Swedish dictionary compiled with it, for Piper (GPL-3.0, as espeak-ng)
# espeak-ng is built at exactly the commit Piper bundles (piper1-gpl CMakeLists.txt, GIT_TAG 724808c), so sv_dict
# matches Piper's format; built without our list it must be byte-identical to Piper's own sv_dict (checked here).
# The espeak-ng build happens in a temporary folder that is removed afterwards.
#   pronunciation/build-espeak-dict.sh [PIPER_SV_DICT]    (default: an unmodified Piper checkout's sv_dict on beast)
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
ESPEAK_COMMIT=724808c5a83f9ef95fdd0db886ba7ba537ff224a
PIPER_SV=${1:-$HOME/ml/tts/piper1-gpl/src/piper/espeak-ng-data/sv_dict}
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
git init -q "$W/src" && git -C "$W/src" remote add origin https://github.com/espeak-ng/espeak-ng.git
git -C "$W/src" fetch -q --filter=blob:none --shallow-since=2026-03-20 origin master
git -C "$W/src" checkout -q "$ESPEAK_COMMIT"
cmake -S "$W/src" -B "$W/build" -DCMAKE_BUILD_TYPE=Release -DUSE_MBROLA=OFF -DUSE_LIBSONIC=OFF -DUSE_LIBPCAUDIO=OFF \
  -DUSE_ASYNC=OFF -DEXTRA_cmn=ON -DEXTRA_ru=ON > "$W/cmake.log"
nice cmake --build "$W/build" -j6 > "$W/build.log"
mkdir -p "$W/ds" && cp "$W/src/dictsource"/sv_* "$W/ds/"
compile() { (cd "$W/ds" && LD_LIBRARY_PATH="$W/build/src" "$W/build/src/espeak-ng" --path="$W/build" --compile=sv > "$W/compile.log" 2>&1); }
if [ -f "$PIPER_SV" ]; then
  compile; cmp -s "$W/build/espeak-ng-data/sv_dict" "$PIPER_SV" && echo "check: plain build = Piper's sv_dict" \
    || { echo "plain build differs from Piper's sv_dict ($PIPER_SV)"; exit 1; }
fi
mkdir -p dist
python3 -I pronunciation/braxen2ipa.py > dist/uttalslexikon-sv.tsv
# Abbreviations after Braxen: espeak tries the later of two entries for a word first (tested 2026-12-03), so "kap."
# finds kapitel while Braxen's plain kap stays for the word without a dot.
{ python3 -I pronunciation/braxen2espeak.py dist/uttalslexikon-sv.tsv; cat pronunciation/abbreviations-sv.list pronunciation/numbers-sv.list; } > dist/uttalslexikon-sv.espeak
cp dist/uttalslexikon-sv.espeak "$W/ds/sv_extra"
compile
cp "$W/build/espeak-ng-data/sv_dict" dist/sv_dict
(cd dist && sha256sum uttalslexikon-sv.tsv uttalslexikon-sv.espeak sv_dict)
echo "built dist/: $(grep -vc '^#' dist/uttalslexikon-sv.tsv) words"
