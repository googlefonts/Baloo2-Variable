# Baloo 2

A perfect blend of pointy paws in a coat of fur, Baloo is an affable display typeface by Ek Type. This heavy spurless design has garnered praise for its distinctive jovial nature and its multi script design.

Baloo 2 is an extension of the earlier Baloo project. The new Baloo 2 includes additional weights and glyphs, redesign of Baloo Tammudu and Baloo Bahaijan, engineering improvements and is available as a variable font. It has five weights, ranging from the light footed Regular to the amiable ExtraBold. The lighter weights retain Baloo’s characteristic bounce, but they do so slightly, infusing life into each word. This allows the new family to freely fraternise with texts of all sizes and temperaments. Carefree yet confident, sprightly yet versatile, the renewed family of Baloo promises to bring warmth to every project.

Just like the heavier weight, the lighter generation of Baloos speak many tongues. The project consists of ten font families with unique local names for each of the ten Indic scripts. Each family supports one Indic script plus Latin, Latin Extended, and Vietnamese.

Baloo 2 for Devanagari
Baloo Bhai 2 for Gujarati
Baloo Bhaijaan 2 for Urdu
Baloo Bhaina 2 for Odia
Baloo Chettan 2 for Malayalam
Baloo Da 2 for Bengali
Baloo Paaji 2 for Gurmukhi
Baloo Tamma 2 for Kannada
Baloo Tammudu 2 for Telugu
Baloo Thambi 2 for Tamil

It took a team of committed type designers to rear Baloo and raise it to be the typeface we love. The Gurmukhi is designed by Shuchita Grover; Bangla by Noopur Datye and Sulekha Rajkumar; Odia by Yesha Goshar, Manish Minz, and Shuchita Grover; Gujarati by Noopur Datye and Supriya Tembe; Kannada by Divya Kowshik and Shuchita Grover; Telugu by Maithili Shingre and Omkar Shende; Malayalam by Maithili Shingre and Unnati Kotecha; Tamil by Aadarsh Rajan; and Urdu by Sanskriti Dholi, Devika Bhansali and Noopur Datye. Baloo Devanagari and Latin are collaboratively designed by Ek Type. Font engineering and type design assistance by Girish Dalvi.

### License

Baloo 2 is licensed under the SIL Open Font License v1.1 (<http://scripts.sil.org/OFL>). 
To view the copyright and specific terms and conditions please refer to [OFL.txt](https://github.com/EkType/Baloo2-Variable/blob/master/OFL.txt)

### Downloading font binaries (TTF files)

Find binary releases on <https://github.com/EkType/Baloo2-Variable/releases>

### How do I install the font on my computer?

First download the font binaries (TTF files) from the [Github Releases page](https://github.com/EkType/Baloo2-Variable/releases), then follow these instructions:

- [Windows](http://windows.microsoft.com/en-us/windows-vista/install-or-uninstall-fonts)
- [GNU/Linux](http://lmgtfy.com/?q=how+to+install+fonts+in+linux)
- [Mac OS X](http://support.apple.com/kb/HT2509)

### Getting Involved

Would you like to contribute to the development of this font? Here is how **you** can help:

1. Tell us about any bugs you find, or enhancements you would like to see

2. Contribute directly to the fonts. In this repository we provide the complete set of source files that we use ourselves to develop the fonts. If you with to contribute directly, please see below how we build the fonts and follow our build process so that we can easily include your contribution, and follow the Github pull request process to send your contribution. 

### Building the fonts

#### How the sources are organised

The Latin, figures, punctuation and symbols are drawn once, in
`sources/BalooLatin.glyphs`. Each family source (`sources/Baloo2.glyphs`,
`sources/BalooBhai2.glyphs`, …) holds its own script only. The Latin is
added to each family at build time, the same way the Noto script fonts get
their Latin from `notofonts/latin-greek-cyrillic`.

| To change | Edit |
|---|---|
| Latin glyphs, Latin kerning, Latin features (`locl`, `frac`, `tnum`, `sups`…) | `sources/BalooLatin.glyphs` |
| A script's glyphs, features and kerning (including kerning against Latin punctuation) | that family's source |
| Version, designers, URLs, manufacturer, copyright, license, vendor ID | `sources/fontinfo.yaml` |
| Vertical metrics, family name | that family's source |
| Build options | `builder/<Family>.yaml` |

A Latin glyph that is still drawn in a family source overrides the shared
one for that family. Baloo Bhaina 2 and Baloo Tamma 2 use this for their
raised punctuation and figures. Baloo Bhaijaan 2 still has its own Latin and
does not use the shared source yet. `README-sources.md` (in French) has the
details.

#### Requirements

Python 3 and the tools in `requirements.txt`, ideally in a virtual
environment:

```sh
python3 -m venv venv
. venv/bin/activate
pip install -r requirements.txt
```

#### Building

```sh
./build.sh                # all ten families
./build.sh BalooPaaji2    # one family, or several separated by spaces
```

The variable fonts are written to `fonts/variable/<Family>[wght].ttf`.

`build.sh` does the following:

1. **Applies the font info.** `scripts/apply_fontinfo.py` writes the values
   of `sources/fontinfo.yaml` into the family sources. A source is saved
   only when a value changed; commit those changes with the fonts.
2. **Clears the cached Latin.** During the build, gftools converts
   `BalooLatin.glyphs` to `sources/BalooLatin.designspace` and UFOs, and
   reuses that conversion if it already exists. `build.sh` deletes it
   before and after the build so that edits to the Latin are always picked
   up (the files are also in `.gitignore`).
3. **Runs `gftools builder` on each `builder/<Family>.yaml`, one family at
   a time** (two builds in `builder/` would overwrite the same
   `build.ninja`). For each family, gftools:
   - converts the family's `.glyphs` source to a designspace and UFOs;
   - adds the Latin from `BalooLatin.glyphs`, as configured by
     `includeSubsets` in the family's config: every glyph named in
     `sources/BalooLatin-glyphs.txt`, with its features, kerning and
     glyph categories. Glyphs that already exist in the family source are
     kept as they are. This step is skipped for Baloo Bhaijaan 2;
   - compiles the variable font with fontmake;
   - applies the Google Fonts fixes (`gftools fix`) and writes the STAT
     table.

Don't call `gftools builder` directly: step 2 would be skipped and an
outdated Latin could end up in the fonts.

#### Changing the font info

Edit `sources/fontinfo.yaml`, not Font Info in Glyphs, since the next
build would overwrite the change. Common values are at the top, and each
family can override them under `families:`. Write the version as a quoted
string with three decimals (`version: "1.702"`); unquoted, YAML would read
`1.700` as `1.7`. To apply or check the values without building:

```sh
python3 scripts/apply_fontinfo.py sources/fontinfo.yaml           # write into the sources
python3 scripts/apply_fontinfo.py sources/fontinfo.yaml --check   # report differences, exit 1 if any
```

#### Adding or renaming a Latin glyph

Regenerate the list of glyphs added to the families:

```sh
python3 scripts/latin_glyph_list.py sources/BalooLatin.glyphs sources/BalooLatin-glyphs.txt
```

If a family's OpenType code names a Latin glyph (for example `ZWJ`), that
glyph must stay in the family source: gftools reads the family's feature
code before adding the Latin, and the build fails otherwise.

#### Checking a build

`scripts/compare_builds.py old.ttf new.ttf` compares two builds of a family
(glyph set, cmap, features per script, outlines, HarfBuzz shaping of sample
texts). `scripts/compare_pairs.py old.ttf new.ttf` shapes every pair of
characters to catch kerning changes. `scripts/list_overrides.py
sources/BalooLatin.glyphs sources/<Family>.glyphs` lists the Latin glyphs a
family still draws.

### Bug Reports

Send us bug reports, feature enhancements or glyph requests, using the [Github Issue Tracker](https://github.com/EkType/Baloo2-Variable/issues/). 


