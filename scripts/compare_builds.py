"""Compare two builds of the same family (e.g. before/after the split).

    python compare_builds.py old.ttf new.ttf
"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
import uharfbuzz as hb

old_p, new_p = sys.argv[1:3]
old, new = TTFont(old_p), TTFont(new_p)

print("== glyphes")
go, gn = set(old.getGlyphOrder()), set(new.getGlyphOrder())
print(f"  ancien {len(go)}  nouveau {len(gn)}  manquants {sorted(go-gn)[:20]}  en plus {sorted(gn-go)[:20]}")

print("== cmap")
co, cn = old.getBestCmap(), new.getBestCmap()
print(f"  ancien {len(co)}  nouveau {len(cn)}  manquants {[hex(c) for c in sorted(set(co)-set(cn))][:20]}  "
      f"en plus {[hex(c) for c in sorted(set(cn)-set(co))][:20]}  mapping changé "
      f"{[hex(c) for c in co if c in cn and co[c]!=cn[c]][:10]}")

print("== features par script")
for tag in ("GSUB", "GPOS"):
    def feats(f):
        t = f[tag].table; out = {}
        for sr in t.ScriptList.ScriptRecord:
            fs = set()
            langs = [sr.Script.DefaultLangSys] + [l.LangSys for l in sr.Script.LangSysRecord]
            for ls in langs:
                if ls: fs |= {t.FeatureList.FeatureRecord[i].FeatureTag for i in ls.FeatureIndex}
            out[sr.ScriptTag] = sorted(fs)
        return out
    fo, fn = feats(old), feats(new)
    for s in sorted(set(fo) | set(fn)):
        if fo.get(s) != fn.get(s):
            print(f"  {tag} {s}: ancien {fo.get(s)}  nouveau {fn.get(s)}")
    if fo == fn: print(f"  {tag}: identiques")

print("== contours (aire, boîte, chasse) à wght 400 et 800")
for loc in ({"wght": 400}, {"wght": 800}):
    so, sn = old.getGlyphSet(location=loc), new.getGlyphSet(location=loc)
    diffs = []
    for g in sorted(go & gn):
        po, pn = AreaPen(so), AreaPen(sn); so[g].draw(po); sn[g].draw(pn)
        bo, bn = BoundsPen(so), BoundsPen(sn); so[g].draw(bo); sn[g].draw(bn)
        rb = lambda b: tuple(round(v) for v in b) if b else None
        if abs(abs(po.value) - abs(pn.value)) > 0.5 or rb(bo.bounds) != rb(bn.bounds) or so[g].width != sn[g].width:
            diffs.append(g)
    print(f"  {loc}: {len(diffs)} glyphes différents {diffs[:30]}")

print("== rendu HarfBuzz")
TEXTS = {
    "latn": ["Baloo bounces ½ 1/2 3/4 office affluent", "Hamburgefonstiv 0123456789 (€$£) “quotes”",
             "Ąćęłńóśźż ŠšŽž Đđ ẠẢẤẦẨẪẬ ịỉ ơư Ỹỹ", "AVATAR Tooth WAVY ff fi fl ffi ffl №1 2ª 1º",
             "İstanbul ĳs ŀl Șș Țț"],
    "guru": ["ਪੰਜਾਬੀ ਗੁਰਮੁਖੀ ਲਿਪੀ", "ਕ੍ਰਿਸ਼ਨ ਸ੍ਵਰ ਪ੍ਰੇਮ ਦ੍ਯ", "ਖ਼ੁਸ਼ੀ ਗ਼ਜ਼ਲ ਫ਼ਰਕ", "ਸਿੱਖ ਧਰਮ ੴ ੧੨੩", "ਪੰਜਾਬ, ਭਾਰਤ. “ਕਹਾਣੀ” (੧੯੪੭) - 2024"],
}
FEATS = [{}, {"tnum": True}, {"frac": True}, {"sups": True}, {"subs": True}, {"numr": True}, {"dnom": True}, {"ordn": True}]
LANGS = [None, "nld", "trk", "rom", "cat"]

def shape(path, text, feats, lang, wght):
    blob = hb.Blob.from_file_path(path); face = hb.Face(blob); font = hb.Font(face)
    font.set_variations({"wght": wght})
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    if lang: buf.language = lang
    hb.shape(font, buf, feats)
    names = [font.glyph_to_string(i.codepoint) for i in buf.glyph_infos]
    pos = [(p.x_advance, p.x_offset, p.y_offset) for p in buf.glyph_positions]
    return list(zip(names, pos))

n = bad = 0
for script, texts in TEXTS.items():
    for t in texts:
        for feats in FEATS:
            for lang in (LANGS if script == "latn" else [None]):
                for w in (400, 600, 800):
                    n += 1
                    a, b = shape(old_p, t, feats, lang, w), shape(new_p, t, feats, lang, w)
                    if a != b:
                        bad += 1
                        if bad <= 12:
                            d = [(x, y) for x, y in zip(a, b) if x != y][:4]
                            print(f"  ≠ [{script} {feats or ''} {lang or ''} {w}] {t[:30]!r}: {d}")
print(f"  {n} rendus comparés, {bad} différents")
