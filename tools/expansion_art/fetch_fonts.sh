#!/bin/sh
# The open-licence (SIL OFL) fonts the expansion artwork's titles are drawn in, from google/fonts, into folder $1.
# Only the generator uses them: the plugin ships the finished pictures.
set -e
mkdir -p "$1"; cd "$1"
for f in tiltneon/TiltNeon%5BXROT,YROT%5D.ttf blackhansans/BlackHanSans-Regular.ttf monoton/Monoton-Regular.ttf \
         cinzel/Cinzel%5Bwght%5D.ttf orbitron/Orbitron%5Bwght%5D.ttf cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf \
         vt323/VT323-Regular.ttf sharetechmono/ShareTechMono-Regular.ttf juliussansone/JuliusSansOne-Regular.ttf; do
  curl -sfLO "https://raw.githubusercontent.com/google/fonts/main/ofl/$f"
done
