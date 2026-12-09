"""Turn a full family source into a script-only source, relying on the shared
Latin source at build time (gftools builder `includeSubsets`).

    python strip_latin.py sources/BalooPaaji2.glyphs sources/BalooLatin.glyphs \
        sources/BalooPaaji2.glyphs

A Latin glyph is removed from the script source only if it is drawn the
same as in the Latin source (same outline area and advance width in every
master). Glyphs that differ are kept and reported: they act as per-script
overrides, because includeSubsets never replaces a glyph that already
exists in the target.
"""
import re
import sys

from glyphsLib import GSFont

from balootools import (LATIN_FEATURES, is_script_glyph, kerning_side_glyphs,
                        shape_difference)


def main(src, latin_src, dst):
    font = GSFont(src)
    latin = GSFont(latin_src)

    removable, overrides = set(), []
    for g in font.glyphs:
        if is_script_glyph(g):
            continue
        lg = latin.glyphs[g.name]
        if lg is None:
            overrides.append((g.name, "absent from Latin source"))
            continue
        d, w = shape_difference(g, font, lg, latin)
        if d < 0.01 and w < 1:
            removable.add(g.name)
        else:
            overrides.append((g.name, f"shape Δ {d:.0%}, width Δ {w:.0f}"))

    # Keep the Latin glyphs that the script source still needs on its own:
    # - glyphs named in its remaining feature code (ZWJ, tabularone...): the
    #   subset merger parses that code before adding the Latin glyphs;
    # - components of the glyphs it keeps, so they still draw in Glyphs.
    script_code = " ".join(
        [f.code for f in font.features if f.name not in LATIN_FEATURES]
        + [p.code for p in font.featurePrefixes]
        + [c.code for c in font.classes if not set(c.code.split()) <= removable])
    script_code = re.sub(r"#.*", "", script_code)
    needed = set(re.findall(r"[A-Za-z_.][A-Za-z0-9_.\-]*", script_code)) & removable
    while True:
        kept = {g.name for g in font.glyphs} - removable | needed
        comps = {c.name for n in kept for l in font.glyphs[n].layers
                 for c in l.components} & removable
        if comps <= needed:
            break
        needed |= comps
    removable -= needed

    # Kerning: drop pairs that are entirely Latin (they come from the Latin
    # source); keep pairs that touch a script glyph or a kept override.
    latin_names = removable
    for mid, table in font.kerning.items():
        for left in list(table):
            lg = kerning_side_glyphs(font, left, "L")
            for right in list(table[left]):
                rg = kerning_side_glyphs(font, right, "R")
                if lg and rg and lg <= latin_names and rg <= latin_names:
                    del table[left][right]
            if not table[left]:
                del table[left]

    for name in removable:
        del font.glyphs[name]

    # Latin features move to the Latin source. Keep a family's locl if it has
    # non-Latin parts.
    feats = []
    for fea in font.features:
        if fea.name in LATIN_FEATURES:
            if fea.name == "locl" and re.search(r"^\s*script\s+(?!latn)\w+", fea.code, re.M):
                m = re.search(r"^\s*script\s+(?!latn)\w+\s*;", fea.code, re.M)
                fea.code = fea.code[m.start():]
                feats.append(fea)
            continue
        feats.append(fea)
    font.features = feats

    names = {g.name for g in font.glyphs}
    used = " ".join(f.code for f in feats) + " ".join(p.code for p in font.featurePrefixes)
    font.classes = [c for c in font.classes
                    if not set(c.code.split()) <= latin_names
                    or re.search(r"@" + re.escape(c.name.lstrip("@")) + r"\b", used)]

    font.customParameters = [cp for cp in font.customParameters
                             if cp.name != "glyphOrder"]
    font.save(dst)
    print(f"{dst}: removed {len(removable)} shared Latin glyphs, kept "
          f"{len(font.glyphs)} glyphs ({len(overrides)} Latin overrides, "
          f"{len(needed)} identical Latin glyphs kept because the source uses them)")
    if needed:
        print("   kept identical:", " ".join(sorted(needed)))
    for n, why in overrides:
        print(f"   override {n}: {why}")


if __name__ == "__main__":
    main(*sys.argv[1:])
