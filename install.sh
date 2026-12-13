#!/bin/bash
# Install Katalyst Nord Uttalslexikon as espeak-ng's Swedish dictionary in a standard Piper (piper-tts 1.x, pip).
#   ./install.sh                                   python3 is the one Piper is installed in; sv_dict from dist/ or here
#   ./install.sh --python /path/to/venv/bin/python [--sv-dict path/to/sv_dict]
#   ./install.sh --python ... --restore            put Piper's own sv_dict back
# Replaces sv_dict inside Piper's bundled espeak-ng-data (Piper has no setting for its own data); the original is kept
# as sv_dict.piper-original. Applies to every Swedish voice on that Piper; a Piper upgrade overwrites it: run again.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
PY=python3; SV=; RESTORE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --python) PY=$2; shift 2 ;;
    --sv-dict) SV=$2; shift 2 ;;
    --restore) RESTORE=1; shift ;;
    *) echo "unknown option: $1"; exit 2 ;;
  esac
done
DATA=$("$PY" -c 'from piper.phonemize_espeak import ESPEAK_DATA_DIR; print(ESPEAK_DATA_DIR)' 2>/dev/null) ||
  { echo "Piper (piper-tts) not found for $PY; pass --python with the python Piper is installed in"; exit 1; }
[ -f "$DATA/sv_dict" ] || { echo "no sv_dict in $DATA"; exit 1; }
if [ $RESTORE = 1 ]; then
  [ -f "$DATA/sv_dict.piper-original" ] || { echo "no saved original in $DATA"; exit 1; }
  cp --remove-destination "$DATA/sv_dict.piper-original" "$DATA/sv_dict"; echo "restored Piper's own sv_dict in $DATA"; exit 0
fi
[ -n "$SV" ] || for c in dist/sv_dict sv_dict; do [ -f $c ] && { SV=$c; break; }; done
[ -n "$SV" ] && [ -f "$SV" ] || { echo "no sv_dict: download it from the release, build it (pronunciation/build-espeak-dict.sh) or pass --sv-dict"; exit 1; }
# --remove-destination: uv and pip caches hard-link package files, and writing into a linked sv_dict would change the
# cached copy too; this replaces the link with a file of its own.
[ -f "$DATA/sv_dict.piper-original" ] || cp "$DATA/sv_dict" "$DATA/sv_dict.piper-original"
cp --remove-destination "$SV" "$DATA/sv_dict"
echo "installed Katalyst Nord Uttalslexikon as $DATA/sv_dict (Piper's own kept as sv_dict.piper-original)"
