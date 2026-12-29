#!/bin/bash
set -euo pipefail
export TEMA="${1:-memoria}"
case "$TEMA" in
  memoria|posicao) export ALVO=1 ;;
  pulo) export ALVO=0 ;;
  tamanho) export ALVO=2 ;;
  *) exit 2 ;;
esac
mkdir -p frames
blender -b --python-exit-code 1 -P pingo/cena.py -a > blender.log || { tail -25 blender.log; exit 1; }
python3 pingo/voz.py
python3 pingo/montar.py voz.wav
ffprobe -v error -show_entries stream=codec_name,width,height,duration Pingo.mp4
