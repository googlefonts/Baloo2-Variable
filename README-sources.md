# Sources de Baloo 2 : une base latine commune

Le latin (et les signes communs : chiffres, ponctuation, symboles) est dessiné
**une seule fois**, dans `sources/BalooLatin.glyphs`. Chaque source de script
ne contient plus que son écriture. Le latin est ajouté au moment du build par
`gftools builder`, avec l'option `includeSubsets`. C'est le fonctionnement des
dépôts Noto (`notofonts/*`), où chaque script récupère le latin de
`notofonts/latin-greek-cyrillic`.

```
sources/
  BalooLatin.glyphs          base latine commune : la seule à modifier pour le latin
  BalooLatin-glyphs.txt      liste des glyphes injectés (générée, voir plus bas)
  Baloo2.glyphs              dévanagari seulement
  BalooBhai2.glyphs          gujarati seulement
  BalooBhaina2.glyphs        odia + ses surcharges latines
  BalooChettan2.glyphs       malayalam
  BalooDa2.glyphs            bengali / assamais
  BalooPaaji2.glyphs         gurmukhi
  BalooTamma2.glyphs         kannada + ses surcharges latines
  BalooTammudu2.glyphs       télougou
  BalooThambi2.glyphs        tamoul
  BalooBhaijaan2.glyphs      ourdou + son propre latin (pas encore branché, voir plus bas)
builder/*.yaml               une config par famille, avec includeSubsets
scripts/                     outils de découpage et de contrôle
```

## Ce qui est pris dans la base latine, et ce qui reste par script

`includeSubsets` ne remplace **jamais** un glyphe qui existe déjà dans la source
du script. Un glyphe latin présent dans une source de script est donc une
**surcharge** : cette famille garde sa version.

| Famille | Glyphes latins encore dans la source | Pourquoi |
|---|---|---|
| Baloo 2, Bhai, Da, Tammudu | 0 à 1 (`ZWJ`) | `ZWJ` est cité par le code OpenType du script |
| Paaji, Thambi, Chettan | 10 à 12 | `plusminus`, `uni25C1`, `uni25CC` dessinés autrement ; chasse de `uni1E09` et `uni0209` ; + leurs composants |
| Bhaina | 89 | ponctuation et chiffres remontés d'environ 50 unités pour l'odia, plus la série `*_alt` |
| Tamma | 58 | même ponctuation et mêmes chiffres que Bhaina, espace plus large de 100 unités |

Pour chaque surcharge, deux possibilités :

- c'est **voulu** (ponctuation de Bhaina et Tamma) : on la garde dans la source du script ;
- c'est une **dérive** (une correction faite dans un seul fichier) : on supprime
  le glyphe de la source du script, et la version commune est utilisée.

`python scripts/list_overrides.py sources/BalooLatin.glyphs sources/BalooTamma2.glyphs`
liste les surcharges d'une source et signale celles qui sont redevenues
identiques à la base.

## Au quotidien

- **Corriger le latin** : ouvrir `BalooLatin.glyphs`, modifier, recompiler les
  familles. Le crénage latin, `locl`, `frac`, `tnum`, `sups`… se trouvent aussi
  dans ce fichier.
- **Ajouter ou renommer un glyphe latin** : régénérer la liste des glyphes injectés :
  `python scripts/latin_glyph_list.py sources/BalooLatin.glyphs sources/BalooLatin-glyphs.txt`
- **Travailler un script** : ouvrir sa source. Le latin n'y apparaît plus. Pour
  vérifier une composition mixte, ouvrir `BalooLatin.glyphs` à côté ou tester la
  police compilée.
- **Crénage entre le script et la ponctuation latine** : il reste dans la source
  du script et fonctionne après la fusion, car les groupes de crénage latins sont
  apportés par la base.
- **Code OpenType d'un script qui cite un glyphe latin** : ce glyphe doit rester
  dans la source du script. La fusion analyse le code du script *avant*
  d'ajouter le latin et échoue sinon (c'est pourquoi `ZWJ` y reste).

## Infos de police : `sources/fontinfo.yaml`

La version, le designer, les URL, le fabricant, le copyright, la licence et
le vendor des 10 familles se règlent dans `sources/fontinfo.yaml`, pas dans
Font Info de Glyphs. Les valeurs communes sont en haut du fichier, et chaque
famille peut les remplacer dans `families:`. C'est le cas du designer, qui
est différent pour chaque écriture.

`build.sh` écrit ces valeurs dans les sources avant chaque build
(`scripts/apply_fontinfo.py`). Une valeur changée dans Glyphs est donc
écrasée au build suivant. Pour appliquer sans compiler :

```sh
python3 scripts/apply_fontinfo.py sources/fontinfo.yaml           # écrit dans les sources
python3 scripts/apply_fontinfo.py sources/fontinfo.yaml --check   # signale les écarts, sans écrire
```

- Écrire la version entre guillemets avec 3 chiffres après le point
  (`"1.701"`) : sans guillemets, YAML lirait `1.700` comme `1.7`.
- Un champ absent du fichier n'est pas touché (Creation Date, par exemple).
- Une source n'est réenregistrée que si une valeur change.
- Fonctionne avec les fichiers Glyphs 2 et Glyphs 3 (Bhaijaan est en
  Glyphs 3).
- Les métriques verticales et le nom de famille restent dans chaque source :
  ils sont propres à chaque écriture.

## Compiler

Avec `gftools` (testé avec gftools 0.10.9, glyphsLib 6.17.2, ufomerge 1.9.8) :

```sh
./build.sh                # toutes les familles
./build.sh BalooPaaji2    # une seule
```

Passer par `build.sh` plutôt que d'appeler `gftools builder` directement :
pendant la fusion, gftools convertit `BalooLatin.glyphs` en
`sources/BalooLatin.designspace` + UFO, et **réutilise cette conversion si
elle existe déjà**. Sans l'effacer, une retouche du latin ne serait pas prise
en compte. `build.sh` l'efface avant et après, et compile les familles une
par une (deux builds parallèles dans `builder/` écraseraient le même
`build.ninja`).

Les configs utilisent les clés actuelles de `gftools builder` (`buildStatic`
au lieu de `buildTTF`/`buildOTF`).

## Vérification faite lors du découpage

Les 9 familles branchées sur la base ont été compilées avant et après le
découpage avec `gftools builder`, puis comparées (`scripts/compare_builds.py`
et `scripts/compare_pairs.py`) :

- même jeu de glyphes et même cmap partout (seule exception : Da ne mappe plus
  U+0000 sur `NULL`, sans effet) ;
- mêmes features GPOS ; même GSUB, sauf les ajouts listés ci-dessous ;
- 720 compositions HarfBuzz par famille (latin avec `locl` NLD/TRK/ROM/CAT,
  fractions, exposants, ordinaux ; textes dans le script) : identiques pour
  Baloo 2, Bhai, Bhaina, Chettan, Paaji et Tamma ;
- toutes les paires de caractères de Paaji (1,3 million de compositions) :
  seules 47 paires commençant par `Ľ` changent.

Différences introduites, toutes venant de la base (Baloo 2), qui avait reçu
des corrections que les autres fichiers n'avaient pas :

- **Thambi et Tammudu** : leurs features `tnum`, `sups`, `subs`, `numr`, `dnom`
  et `frac` étaient vides, alors que les glyphes existent. Elles fonctionnent
  désormais.
- **Paaji et les autres** : crénage de `Ľ` (exceptions avec T, V, W, Y, ', *, 1, 7, ?)
  repris de Baloo 2.
- **Da** : quelques valeurs de crénage des chiffres en exposant (2 à 10 unités).
- **`aalt`** ajouté là où il manquait (Baloo 2, Bhai, Chettan, Tammudu, Thambi).
- **Contours** : 29 glyphes (Y, eth, five, carons, ₩…) ont une structure de
  contours un peu différente (chevauchements, points de départ). Le dessin est
  le même à l'œil.

## Baloo Bhaijaan 2

Son latin a été reconstruit autrement : accents faits avec des marques
combinantes (`acutecomb.case`…), accents isolés de chasse différente,
ligatures `f_f_i`… Sur 490 glyphes communs, seuls 324 sont identiques à la
base. Tant que ce latin n'est pas aligné sur `BalooLatin.glyphs` (ou
l'inverse, si celui de Bhaijaan est le plus à jour), sa source reste complète
et sa config n'utilise pas `includeSubsets`. Une fois les deux alignés,
`scripts/strip_latin.py` fait le découpage :

```sh
python scripts/strip_latin.py sources/BalooBhaijaan2.glyphs sources/BalooLatin.glyphs sources/BalooBhaijaan2.glyphs
```

et il suffit d'ajouter le bloc `includeSubsets` à `builder/BalooBhaijaan2.yaml`.

## Refaire le découpage depuis les sources d'origine

```sh
python scripts/extract_latin.py sources/Baloo2.glyphs sources/BalooLatin.glyphs
python scripts/latin_glyph_list.py sources/BalooLatin.glyphs sources/BalooLatin-glyphs.txt
for f in Baloo2 BalooBhai2 BalooBhaina2 BalooChettan2 BalooDa2 BalooPaaji2 BalooTamma2 BalooTammudu2 BalooThambi2; do
  python scripts/strip_latin.py sources/$f.glyphs sources/BalooLatin.glyphs sources/$f.glyphs
done
```

`strip_latin.py` ne supprime un glyphe latin que si son dessin et sa chasse
sont identiques à la base dans les deux masters. Sinon il le garde et le
signale comme surcharge.
