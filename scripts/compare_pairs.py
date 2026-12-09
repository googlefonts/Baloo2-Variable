"""Shape every pair of characters with both builds and compare glyph names
and positions (catches any kerning or contextual difference).

    python compare_pairs.py old.ttf new.ttf
"""
import sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont

A, B = sys.argv[1:3]
cm = TTFont(A).getBestCmap()
chars = [chr(c) for c in cm if c > 0x20]
print(len(chars), "caractères ->", len(chars) ** 2, "paires par graisse")

def mk(p, w):
    f = hb.Font(hb.Face(hb.Blob.from_file_path(p))); f.set_variations({"wght": w}); return f

bad = tot = 0
diffs = []
for w in (400, 800):
    fa, fb = mk(A, w), mk(B, w)
    for a in chars:
        for b in chars:
            res = []
            for f in (fa, fb):
                buf = hb.Buffer(); buf.add_str(a + b); buf.guess_segment_properties(); hb.shape(f, buf, {})
                res.append([(f.glyph_to_string(i.codepoint), p.x_advance, p.x_offset, p.y_offset)
                            for i, p in zip(buf.glyph_infos, buf.glyph_positions)])
            tot += 1
            if res[0] != res[1]:
                bad += 1
                diffs.append((w, res[0][0][0], res[0][-1][0]))
                if bad <= 15:
                    print(" ≠", w, repr(a + b), res[0], "->", res[1])
print(tot, "paires testées,", bad, "différentes")
from collections import Counter
print("glyphes concernés (gauche):", Counter(d[1] for d in diffs).most_common(10))
print("glyphes concernés (droite):", Counter(d[2] for d in diffs).most_common(10))
