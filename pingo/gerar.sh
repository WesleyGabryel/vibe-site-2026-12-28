#!/bin/bash
set -euo pipefail
export TEMA="${1:-memoria}"
case "$TEMA" in
  memoria|pulo|tamanho|posicao|cor) ;;
  *) exit 2 ;;
esac
export ALVO="${ALVO:-1}"
export VARIANTE="${VARIANTE:-0}"
mkdir -p frames
blender -b --python-exit-code 1 -P pingo/cena.py -a > blender.log || { tail -25 blender.log; exit 1; }
python3 pingo/voz.py
python3 pingo/montar.py voz.wav
ffprobe -v error -show_entries stream=codec_name,width,height,duration Pingo.mp4
