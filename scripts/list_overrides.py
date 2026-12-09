"""List the Latin glyphs that a script source draws itself (its overrides).

When a glyph exists both in BalooLatin.glyphs and in a script source, the
build keeps the script source's version. Run this to see those glyphs, and
to spot the ones that are identical and could be deleted from the script
source.

    python scripts/list_overrides.py sources/BalooLatin.glyphs sources/BalooBhaina2.glyphs
"""
import sys
from glyphsLib import GSFont
from balootools import is_script_glyph, shape_difference

latin = GSFont(sys.argv[1])
for path in sys.argv[2:]:
    font = GSFont(path)
    rows = []
    for g in font.glyphs:
        lg = latin.glyphs[g.name]
        if lg is None or is_script_glyph(g):
            continue
        d, w = shape_difference(g, font, lg, latin)
        rows.append((g.name, d, w))
    print(f"== {path}: {len(rows)} glyphes latins présents dans la source")
    for n, d, w in rows:
        tag = "identique (supprimable)" if d < 0.01 and w < 1 else f"surcharge : forme Δ {d:.0%}, chasse Δ {w:.0f}"
        print(f"   {n:20} {tag}")
