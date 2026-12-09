"""Write the font info of sources/fontinfo.yaml into the family sources.

    python scripts/apply_fontinfo.py sources/fontinfo.yaml           # write
    python scripts/apply_fontinfo.py sources/fontinfo.yaml --check   # only report

Each family listed under `families:` gets the common values, overridden
by its own. A source is saved only if a value changed. --check exits with
status 1 when a source differs from the YAML file (for CI).

Works on Glyphs 2 and Glyphs 3 files: in Glyphs 2, license, licenseURL,
vendorID, trademark and description are custom parameters; in Glyphs 3
they are font properties, like designer or copyright.
"""
import datetime
import os
import re
import sys

import yaml
from glyphsLib import GSFont
from glyphsLib.classes import GSFontInfoValue

# YAML key -> Glyphs 3 property key
PROPERTIES = {
    "designer": "designers",
    "designerURL": "designerURL",
    "manufacturer": "manufacturers",
    "manufacturerURL": "manufacturerURL",
    "copyright": "copyrights",
    # Glyphs 2 stores these as custom parameters (YAML key = parameter name)
    "license": "licenses",
    "licenseURL": "licenseURL",
    "vendorID": "vendorID",
    "trademark": "trademarks",
    "description": "descriptions",
}
GLYPHS2_CUSTOM_PARAMETERS = {"license", "licenseURL", "vendorID", "trademark", "description"}
KNOWN = set(PROPERTIES) | {"version", "date"}


def get_property(font, key):
    item = font.properties._get_by_name(key)
    return None if item is None else item.value


def set_property(font, key, value):
    item = font.properties._get_by_name(key)
    if item is None:
        font.properties.append(GSFontInfoValue(key, value))
    elif item._localized_values:
        # Localized property: change the default entry, keep the other languages
        lang = next((l for l in ("dflt", "default", "ENG") if l in item._localized_values),
                    next(iter(item._localized_values)))
        item._localized_values[lang] = value
    else:
        item.value = value


def current(font, field):
    if field == "version":
        return f"{font.versionMajor}.{font.versionMinor:03d}"
    if field == "date":
        return font.date.date().isoformat() if font.date else None
    if font.format_version == 2 and field in GLYPHS2_CUSTOM_PARAMETERS:
        return font.customParameters[field]
    return get_property(font, PROPERTIES[field])


def apply(font, field, value):
    if field == "version":
        major, minor = value.split(".")
        font.versionMajor, font.versionMinor = int(major), int(minor)
    elif field == "date":
        font.date = datetime.datetime.combine(datetime.date.fromisoformat(value),
                                              datetime.time(12, 0))
    elif font.format_version == 2 and field in GLYPHS2_CUSTOM_PARAMETERS:
        font.customParameters[field] = value
    else:
        set_property(font, PROPERTIES[field], value)


def normalize(field, value):
    if field == "version":
        if not isinstance(value, str) or not re.fullmatch(r"\d+\.\d{3}", value):
            raise SystemExit(f'version must be a quoted string with 3 digits after the '
                             f'dot, e.g. "1.701" (read: {value!r})')
    if field == "date" and isinstance(value, datetime.date):
        value = value.isoformat()
    return str(value)


def main(yaml_path, check=False):
    conf = yaml.safe_load(open(yaml_path))
    families = conf.pop("families", {}) or {}
    src_dir = os.path.dirname(os.path.abspath(yaml_path))
    for key in list(conf) + [k for f in families.values() for k in (f or {})]:
        if key not in KNOWN:
            raise SystemExit(f"Unknown field in {yaml_path}: {key}")

    differs = 0
    for family, own in families.items():
        values = {**conf, **(own or {})}
        path = os.path.join(src_dir, f"{family}.glyphs")
        font = GSFont(path)
        changes = []
        for field, value in values.items():
            value = normalize(field, value)
            old = current(font, field)
            if old != value:
                changes.append((field, old, value))
                apply(font, field, value)
        if not changes:
            print(f"{family}: up to date")
            continue
        differs += 1
        for field, old, new in changes:
            print(f"{family}: {field}: {str(old)[:60]!r} -> {new[:60]!r}")
        if not check:
            font.save(path)
    if check and differs:
        print(f"{differs} source(s) do not match {yaml_path}")
        sys.exit(1)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--check"]
    main(args[0] if args else "sources/fontinfo.yaml", check="--check" in sys.argv)
