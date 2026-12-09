#!/bin/sh
# Compile les familles Baloo 2 (toutes, ou celles passées en argument).
#   ./build.sh                 toutes les familles
#   ./build.sh BalooPaaji2     une seule
set -e
cd "$(dirname "$0")"

# gftools convertit BalooLatin.glyphs en designspace + UFO à côté de la source
# et réutilise cette conversion si elle existe : on l'efface pour que le build
# parte toujours de la version actuelle du latin.
rm -rf sources/BalooLatin.designspace sources/BalooLatin-*.ufo

if [ $# -eq 0 ]; then
  set -- $(ls builder/*.yaml | xargs -n1 basename | sed 's/\.yaml$//')
fi
cd builder
# Une famille à la fois : deux builds parallèles dans ce dossier
# écraseraient le même build.ninja.
for fam in "$@"; do
  echo "== $fam"
  gftools builder "$fam.yaml"
done
cd ..
rm -rf sources/BalooLatin.designspace sources/BalooLatin-*.ufo
