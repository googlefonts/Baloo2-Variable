# Baloo 2 sources: a shared Latin base

The Latin (and the shared signs: figures, punctuation, symbols) is drawn
**once**, in `sources/BalooLatin.glyphs`. Each script source holds its own
script only. The Latin is added at build time by `gftools builder`, with the
`includeSubsets` option. This is how the Noto repositories (`notofonts/*`)
work: each script gets its Latin from `notofonts/latin-greek-cyrillic`.

```
sources/
  BalooLatin.glyphs          shared Latin base: the only place to edit the Latin
  BalooLatin-glyphs.txt      list of the glyphs added to each family (generated, see below)
  fontinfo.yaml              font info of the ten families (see below)
  Baloo2.glyphs              Devanagari only
  BalooBhai2.glyphs          Gujarati only
  BalooBhaina2.glyphs        Odia + its Latin overrides
  BalooChettan2.glyphs       Malayalam
  BalooDa2.glyphs            Bengali / Assamese
  BalooPaaji2.glyphs         Gurmukhi
  BalooTamma2.glyphs         Kannada + its Latin overrides
  BalooTammudu2.glyphs       Telugu
  BalooThambi2.glyphs        Tamil
  BalooBhaijaan2.glyphs      Urdu + its own Latin (not connected yet, see below)
builder/*.yaml               one config per family, with includeSubsets
scripts/                     tools to split and check the sources
```

## What comes from the shared Latin, and what stays per script

`includeSubsets` **never** replaces a glyph that already exists in the script
source. A Latin glyph left in a script source is therefore an **override**:
that family keeps its own version.

| Family | Latin glyphs still in the source | Why |
|---|---|---|
| Baloo 2, Bhai, Da, Tammudu | 0 to 1 (`ZWJ`) | `ZWJ` is named by the script's OpenType code |
| Paaji, Thambi, Chettan | 10 to 12 | `plusminus`, `uni25C1`, `uni25CC` drawn differently; advance width of `uni1E09` and `uni0209`; plus their components |
| Bhaina | 89 | punctuation and figures raised by about 50 units for Odia, plus the `*_alt` series |
| Tamma | 58 | same punctuation and figures as Bhaina, space 100 units wider |

Each override is one of two things:

- **intended** (Bhaina and Tamma punctuation): keep it in the script source;
- **drift** (a fix made in one file only): delete the glyph from the script
  source, and the shared version is used.

`python3 scripts/list_overrides.py sources/BalooLatin.glyphs sources/BalooTamma2.glyphs`
lists the overrides of a source and flags those that have become identical
to the base again.

## Day-to-day work

- **Fixing the Latin**: open `BalooLatin.glyphs`, edit, rebuild the
  families. The Latin kerning, `locl`, `frac`, `tnum`, `sups`… are in this
  file too.
- **Adding or renaming a Latin glyph**: regenerate the list of added glyphs:
  `python3 scripts/latin_glyph_list.py sources/BalooLatin.glyphs sources/BalooLatin-glyphs.txt`
- **Working on a script**: open its source. The Latin no longer appears in
  it. To check mixed text, open `BalooLatin.glyphs` alongside it or test the
  built font.
- **Kerning between the script and Latin punctuation**: it stays in the
  script source and works after the merge, because the Latin kerning groups
  come with the base.
- **Script OpenType code that names a Latin glyph**: that glyph must stay in
  the script source. The merge parses the script's code *before* adding the
  Latin and fails otherwise (this is why `ZWJ` stays).

## Font info: `sources/fontinfo.yaml`

The version, designers, URLs, manufacturer, copyright, license and vendor ID
of the ten families are set in `sources/fontinfo.yaml`, not in Glyphs' Font
Info. Common values are at the top of the file, and each family can override
them under `families:`. This is the case for the designers, who are different
for each script.

`build.sh` writes these values into the sources before every build
(`scripts/apply_fontinfo.py`), so a value changed in Glyphs is overwritten by
the next build. To apply them without building:

```sh
python3 scripts/apply_fontinfo.py sources/fontinfo.yaml           # write into the sources
python3 scripts/apply_fontinfo.py sources/fontinfo.yaml --check   # report differences, write nothing
```

- Write the version as a quoted string with 3 digits after the dot
  (`"1.701"`): unquoted, YAML would read `1.700` as `1.7`.
- A field missing from the file is left untouched (Creation Date, for
  example).
- A source is saved again only when a value changes.
- Works with Glyphs 2 and Glyphs 3 files (Bhaijaan is a Glyphs 3 file).
- Vertical metrics and family names stay in each source: they are specific
  to each script.

## Building

See "Building the fonts" in `README.md` for the full build process. In
short:

```sh
./build.sh                # all families
./build.sh BalooPaaji2    # one family
```

Use `build.sh` rather than calling `gftools builder` directly: during the
merge, gftools converts `BalooLatin.glyphs` to
`sources/BalooLatin.designspace` + UFOs, and **reuses that conversion if it
already exists**. Without deleting it, an edit to the Latin would be ignored.
`build.sh` deletes it before and after, and builds the families one at a
time (two parallel builds in `builder/` would overwrite the same
`build.ninja`).

The configs use the current `gftools builder` keys (`buildStatic` instead of
`buildTTF`/`buildOTF`).

## Checks made when the sources were split

The nine families connected to the base were built before and after the
split with `gftools builder`, then compared (`scripts/compare_builds.py` and
`scripts/compare_pairs.py`):

- same glyph set and same cmap everywhere (one exception: Da no longer maps
  U+0000 to `NULL`, with no effect);
- same GPOS features; same GSUB, apart from the additions listed below;
- 720 HarfBuzz runs per family (Latin with `locl` NLD/TRK/ROM/CAT,
  fractions, superiors, ordinals; texts in the script): identical for
  Baloo 2, Bhai, Bhaina, Chettan, Paaji and Tamma;
- every character pair of Paaji (1.3 million runs): only 47 pairs starting
  with `Ľ` change.

Differences introduced, all coming from the base (Baloo 2), which had fixes
the other files lacked:

- **Thambi and Tammudu**: their `tnum`, `sups`, `subs`, `numr`, `dnom` and
  `frac` features were empty, although the glyphs exist. They now work.
- **Paaji and the others**: `Ľ` kerning (exceptions with T, V, W, Y, ', *,
  1, 7, ?) taken from Baloo 2.
- **Da**: a few kerning values of superior figures (2 to 10 units).
- **`aalt`** added where it was missing (Baloo 2, Bhai, Chettan, Tammudu,
  Thambi).
- **Outlines**: 29 glyphs (Y, eth, five, carons, ₩…) have a slightly
  different contour structure (overlaps, start points). They look the same.

## Baloo Bhaijaan 2

Its Latin was rebuilt differently: accents made from combining marks
(`acutecomb.case`…), spacing accents with other widths, `f_f_i` ligatures…
Of its 490 glyphs shared with the base, only 324 are identical. Until this
Latin is aligned with `BalooLatin.glyphs` (or the other way round, if
Bhaijaan's is the more recent one), its source stays complete and its config
does not use `includeSubsets`. Once both are aligned, `scripts/strip_latin.py`
does the split:

```sh
python3 scripts/strip_latin.py sources/BalooBhaijaan2.glyphs sources/BalooLatin.glyphs sources/BalooBhaijaan2.glyphs
```

then add the `includeSubsets` block to `builder/BalooBhaijaan2.yaml`.

## Redoing the split from the original sources

Starting from the complete family sources (before the split):

```sh
python3 scripts/extract_latin.py sources/Baloo2.glyphs sources/BalooLatin.glyphs
python3 scripts/latin_glyph_list.py sources/BalooLatin.glyphs sources/BalooLatin-glyphs.txt
for f in Baloo2 BalooBhai2 BalooBhaina2 BalooChettan2 BalooDa2 BalooPaaji2 BalooTamma2 BalooTammudu2 BalooThambi2; do
  python3 scripts/strip_latin.py sources/$f.glyphs sources/BalooLatin.glyphs sources/$f.glyphs
done
```

`strip_latin.py` removes a Latin glyph only if its drawing and advance width
are identical to the base in both masters. Otherwise it keeps it and reports
it as an override.
