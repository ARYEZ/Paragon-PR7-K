#!/bin/sh
# The open-licence fonts the expansion artwork's titles are drawn in, from google/fonts (SIL OFL, and two under the
# Apache licence), into folder $1. Only the generator uses them: the plugin ships the finished pictures.
set -e
mkdir -p "$1"; cd "$1"
for f in tiltneon/TiltNeon%5BXROT,YROT%5D.ttf blackhansans/BlackHanSans-Regular.ttf monoton/Monoton-Regular.ttf \
         cinzel/Cinzel%5Bwght%5D.ttf orbitron/Orbitron%5Bwght%5D.ttf cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf \
         vt323/VT323-Regular.ttf sharetechmono/ShareTechMono-Regular.ttf juliussansone/JuliusSansOne-Regular.ttf \
         raleway/Raleway%5Bwght%5D.ttf josefinsans/JosefinSans%5Bwght%5D.ttf zendots/ZenDots-Regular.ttf \
         michroma/Michroma-Regular.ttf rubikdirt/RubikDirt-Regular.ttf marcellussc/MarcellusSC-Regular.ttf \
         audiowide/Audiowide-Regular.ttf kaushanscript/KaushanScript-Regular.ttf jura/Jura%5Bwght%5D.ttf \
         exo2/Exo2%5Bwght%5D.ttf ibmplexmono/IBMPlexMono-Regular.ttf anton/Anton-Regular.ttf \
         playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf blackopsone/BlackOpsOne-Regular.ttf \
         righteous/Righteous-Regular.ttf russoone/RussoOne-Regular.ttf abrilfatface/AbrilFatface-Regular.ttf \
         cinzeldecorative/CinzelDecorative-Bold.ttf rajdhani/Rajdhani-SemiBold.ttf quicksand/Quicksand%5Bwght%5D.ttf \
         poiretone/PoiretOne-Regular.ttf sairastencilone/SairaStencilOne-Regular.ttf \
         bebasneue/BebasNeue-Regular.ttf rye/Rye-Regular.ttf bungee/Bungee-Regular.ttf turretroad/TurretRoad-Bold.ttf \
         fredoka/Fredoka%5Bwdth,wght%5D.ttf imfellenglishsc/IMFeENsc28P.ttf sancreek/Sancreek-Regular.ttf outfit/Outfit%5Bwght%5D.ttf \
         chakrapetch/ChakraPetch-SemiBold.ttf kronaone/KronaOne-Regular.ttf teko/Teko%5Bwght%5D.ttf rubikmaze/RubikMaze-Regular.ttf \
         shojumaru/Shojumaru-Regular.ttf pirataone/PirataOne-Regular.ttf tektur/Tektur%5Bwdth,wght%5D.ttf \
         pressstart2p/PressStart2P-Regular.ttf uncialantiqua/UncialAntiqua-Regular.ttf \
         lexendzetta/LexendZetta%5Bwght%5D.ttf bangers/Bangers-Regular.ttf; do
  curl -sfLO "https://raw.githubusercontent.com/google/fonts/main/ofl/$f"
done
for f in yellowtail/Yellowtail-Regular.ttf syncopate/Syncopate-Bold.ttf; do
  curl -sfLO "https://raw.githubusercontent.com/google/fonts/main/apache/$f"
done
