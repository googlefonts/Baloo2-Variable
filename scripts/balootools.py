"""Shared helpers for splitting the Baloo 2 sources into a common Latin
source plus one script-only source per family."""
import re
import unicodedata

import numpy as np
from PIL import Image, ImageDraw

# Glyph-name suffix used by each family for its own script glyphs.
SCRIPT_SUFFIX = {
    "Baloo2": "dv",
    "BalooBhai2": "gj",
    "BalooBhaijaan2": "ar",
    "BalooBhaina2": "or",
    "BalooChettan2": "mlm",
    "BalooDa2": "bn",  # also uses .as for Assamese
    "BalooPaaji2": "gm",
    "BalooTamma2": "kn",
    "BalooTammudu2": "te",
    "BalooThambi2": "tm",
}

SCRIPT_RE = re.compile(r"\.(dv|gj|or|mlm|bn|as|gm|kn|te|tm|ar)(\.|$)")
SCRIPT_BLOCKS = {
    "DEVANAGARI", "GUJARATI", "ARABIC", "ORIYA", "MALAYALAM", "BENGALI",
    "GURMUKHI", "KANNADA", "TELUGU", "TAMIL", "VEDIC",
}
# Glyphs that belong to a script family even without suffix
SCRIPT_EXTRA = {"Swastik", "dummy", "dummy1"}

# Features that carry the shared Latin layout
LATIN_FEATURES = ["aalt", "frac", "tnum", "numr", "dnom", "sups", "subs",
                  "sinf", "ordn", "liga", "locl"]


def is_script_glyph(glyph):
    if glyph.name in SCRIPT_EXTRA or SCRIPT_RE.search(glyph.name):
        return True
    for u in glyph.unicodes or []:
        try:
            block = unicodedata.name(chr(int(u, 16))).split()[0]
        except ValueError:
            continue
        if block in SCRIPT_BLOCKS:
            return True
    return False


# ---------------------------------------------------------------- shapes
def _polys(layer, font, master_id, tx=(1, 0, 0, 1, 0, 0), depth=0):
    polys = []
    for p in layer.paths:
        nodes = list(p.nodes)
        if not nodes:
            continue
        k = next((i for i, n in enumerate(nodes) if n.type != "offcurve"), 0)
        nodes = nodes[k + 1:] + nodes[:k + 1]
        cur = (nodes[-1].position.x, nodes[-1].position.y)
        buf, pts = [], []
        for n in nodes:
            pt = (n.position.x, n.position.y)
            if n.type == "offcurve":
                buf.append(pt)
                continue
            if len(buf) == 2:
                p0, p1, p2, p3 = cur, buf[0], buf[1], pt
                for t in np.linspace(0, 1, 12)[1:]:
                    mt = 1 - t
                    pts.append((
                        mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0],
                        mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]))
            else:
                pts.append(pt)
            buf, cur = [], pt
        a, b, c, d, e, f = tx
        polys.append([(a * x + c * y + e, b * x + d * y + f) for x, y in pts])
    if depth < 6:
        for comp in layer.components:
            g = font.glyphs[comp.name]
            if g is None or g.layers[master_id] is None:
                continue
            A, B, C, D, E, F = tuple(comp.transform)
            a, b, c, d, e, f = tx
            comb = (a * A + c * B, b * A + d * B, a * C + c * D, b * C + d * D,
                    a * E + c * F + e, b * E + d * F + f)
            polys += _polys(g.layers[master_id], font, master_id, comb, depth + 1)
    return polys


def _raster(polys, S=0.25, W=1800, H=2600, ox=400, oy=1200):
    arr = np.zeros((int(H * S), int(W * S)), bool)
    for poly in polys:
        if len(poly) < 3:
            continue
        im = Image.new("1", (int(W * S), int(H * S)), 0)
        ImageDraw.Draw(im).polygon(
            [((x + ox) * S, (H - (y + oy)) * S) for x, y in poly], fill=1)
        arr ^= np.array(im)
    return arr


def shape_difference(glyph_a, font_a, glyph_b, font_b):
    """Max over masters of (differing area / glyph area), and max width delta.
    Masters are matched by index (all Baloo 2 sources share the same masters)."""
    worst, wdelta = 0.0, 0.0
    for ma, mb in zip(font_a.masters, font_b.masters):
        la, lb = glyph_a.layers[ma.id], glyph_b.layers[mb.id]
        if la is None or lb is None:
            return 1.0, 999
        A = _raster(_polys(la, font_a, ma.id))
        B = _raster(_polys(lb, font_b, mb.id))
        area = max(A.sum(), B.sum(), 1)
        worst = max(worst, (A ^ B).sum() / area)
        wdelta = max(wdelta, abs(la.width - lb.width))
    return worst, wdelta


def same_shape(glyph_a, font_a, glyph_b, font_b, tol=0.01):
    d, w = shape_difference(glyph_a, font_a, glyph_b, font_b)
    return d < tol and w < 1


# --------------------------------------------------------------- kerning
def kerning_side_glyphs(font, key, side):
    """Glyph names covered by a kerning key (glyph name or @MMK group)."""
    if key.startswith("@MMK_"):
        group = key[len("@MMK_L_"):]
        attr = "rightKerningGroup" if side == "L" else "leftKerningGroup"
        return {g.name for g in font.glyphs if getattr(g, attr) == group}
    g = font.glyphs[key]
    return {g.name} if g is not None else set()
