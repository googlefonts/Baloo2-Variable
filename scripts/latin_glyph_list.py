"""Write the list of exported glyphs of the shared Latin source, used by
`includeSubsets: glyphNamesFile` in the builder configs. Run it after adding
or renaming a glyph in BalooLatin.glyphs.

    python scripts/latin_glyph_list.py sources/BalooLatin.glyphs sources/BalooLatin-glyphs.txt
"""
import sys
from glyphsLib import GSFont

src, dst = sys.argv[1:3]
font = GSFont(src)
names = [g.name for g in font.glyphs if g.export]
with open(dst, "w") as f:
    f.write("\n".join(names) + "\n")
print(f"{dst}: {len(names)} glyphs")
