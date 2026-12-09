"""Build the shared Latin source from one family source (Baloo2.glyphs by default).

    python extract_latin.py sources/Baloo2.glyphs sources/BalooLatin.glyphs

Keeps every non-script glyph, the Latin features/classes, the latn
languagesystems and the Latin-only kerning. Drops script glyphs, script
features, script classes and any kerning pair touching a script glyph.
"""
import re
import sys

from glyphsLib import GSFont, GSFeature

from balootools import LATIN_FEATURES, is_script_glyph, kerning_side_glyphs


def latin_part_of_locl(code):
    """Cut the locl code at the first non-Latin `script` statement."""
    m = re.search(r"^\s*script\s+(?!latn)\w+\s*;", code, re.M)
    return code[: m.start()] if m else code


def main(src, dst, family_name="Baloo Latin"):
    font = GSFont(src)
    script_names = {g.name for g in font.glyphs if is_script_glyph(g)}

    # Kerning first, while group membership is still complete
    for mid, table in font.kerning.items():
        for left in list(table):
            lg = kerning_side_glyphs(font, left, "L")
            if not lg or lg <= script_names or lg & script_names:
                del table[left]
                continue
            for right in list(table[left]):
                rg = kerning_side_glyphs(font, right, "R")
                if not rg or rg & script_names:
                    del table[left][right]
            if not table[left]:
                del table[left]

    for name in script_names:
        del font.glyphs[name]

    # Features: keep the Latin ones only
    kept = []
    for fea in font.features:
        if fea.name in LATIN_FEATURES:
            if fea.name == "locl":
                fea.code = latin_part_of_locl(fea.code)
            kept.append(fea)
    if not any(f.name == "aalt" for f in kept):
        aalt = GSFeature("aalt", "\n".join(
            f"feature {f.name};" for f in kept if f.name != "aalt"))
        kept.insert(0, aalt)
    font.features = kept

    # Classes that still only reference existing glyphs
    names = {g.name for g in font.glyphs}
    font.classes = [c for c in font.classes
                    if set(c.code.split()) <= names | {""}]

    # Prefixes: only DFLT/latn languagesystems
    prefixes = []
    for p in font.featurePrefixes:
        if "languagesystem" in p.code:
            p.code = "\n".join(l for l in p.code.splitlines()
                               if re.match(r"languagesystem (DFLT|latn) ", l))
            prefixes.append(p)
    font.featurePrefixes = prefixes

    # glyphOrder custom parameter would list deleted glyphs
    font.customParameters = [cp for cp in font.customParameters
                             if cp.name not in ("glyphOrder", "variableFileName",
                                                "Variable Font File Name")]
    font.familyName = family_name
    font.save(dst)
    print(f"{dst}: {len(font.glyphs)} glyphs, {len(kept)} features, "
          f"{len(font.classes)} classes, removed {len(script_names)} script glyphs")


if __name__ == "__main__":
    main(*sys.argv[1:])
