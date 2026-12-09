#!/bin/sh
# Build the Baloo 2 families (all of them, or the ones given as arguments).
#   ./build.sh                 all families
#   ./build.sh BalooPaaji2     one family
set -e
cd "$(dirname "$0")"

# Font info (version, designers, URLs, license...): sources/fontinfo.yaml is
# the reference; write it into the ten sources before building.
python3 scripts/apply_fontinfo.py sources/fontinfo.yaml

# gftools converts BalooLatin.glyphs to a designspace + UFOs next to the
# source and reuses that conversion when it exists: delete it so that every
# build starts from the current Latin.
rm -rf sources/BalooLatin.designspace sources/BalooLatin-*.ufo

if [ $# -eq 0 ]; then
  set -- $(ls builder/*.yaml | xargs -n1 basename | sed 's/\.yaml$//')
fi
cd builder
# One family at a time: two builds in this folder would overwrite the same
# build.ninja.
for fam in "$@"; do
  echo "== $fam"
  gftools builder "$fam.yaml"
done
cd ..
rm -rf sources/BalooLatin.designspace sources/BalooLatin-*.ufo
