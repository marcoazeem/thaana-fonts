#!/usr/bin/env python3
"""Fill public/ from ../converted: the fonts to download, a web copy of each for the previews,
   one zip of all of them, and public/fonts.js (the list the page draws).

    python3 build.py [--assets FOLDER]

Run it again whenever ../converted changes. Needs fontTools and brotli (for the woff2 web copies).
To leave a font off the site, add its file name to SKIP.
"""
import json
import re
import os
import shutil
import zipfile

import sys

from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import convert_all  # noqa: E402  (the names table: which original each converted font comes from)
import graphics  # noqa: E402  (the blueprint figures, drawn from the font files)
CONVERTED = os.path.join(HERE, "..", "converted")
PUBLIC = os.path.join(HERE, "public")
DOWNLOAD = os.path.join(PUBLIC, "download")
WEB = os.path.join(PUBLIC, "fonts", "web")
ZIP_NAME = "thaana-fonts-unicode.zip"

SKIP = set()  # e.g. {"SameeAvasThaana-Regular.ttf"}

# What was done to each font beyond the conversion itself (see ../REPORT.md, section 3).
FIXES = {
    "HaleemBolhu-Bold.otf": ["Outlines cleaned"],
    "HaleemFaseyha-Regular.otf": ["Outlines cleaned"],
    "HaleemKB-Regular.otf": ["ޘ and ޡ were on each other's keys"],
    "HaleemMathi-Bold.otf": ["ޙ and ޚ were on each other's keys"],
    "HaleemThangi-Bold.otf": ["ޠ and ޡ were on each other's keys", "ޚ was missing: built from the font's own ހ and dot"],
    "HaleemThiki-Bold.otf": ["ޙ/ޚ and ޠ/ޡ were on each other's keys"],
    "HaleemUivashaa-Regular.otf": ["Outlines cleaned"],
    "Koagannu-Regular.ttf": ["ޘ and ޠ were on each other's keys"],
    "LakudiCollege-Regular.otf": ["Outlines cleaned"],
    "AthuCasual-Regular.otf": ["Bismillah on ﷽"],
    "AvasThaana-Regular.otf": ["ޞ and ޟ were on each other's keys", "Bismillah on ﷽"],
    "Bodukuru-Light.otf": ["ޘ, ޡ, ޞ and ޟ were on other keys", "ﷲ and Bismillah moved off # and *"],
    "Faiy-Light.otf": ["Bismillah moved off |"],
    "Nasr-Light.otf": ["ޘ and ޟ were missing: built from the font's own letters and dots", "ﷲ moved off #"],
    "SameeAvasThaana-Regular.ttf": ["Bismillah on ﷽"],
    # from the second folder of fonts, 24 Dec 2026
    "Akko-Regular.ttf": ["ޘ was missing: built from the font's own ތ and dots", "Bismillah on ﷽"],
    "ThaanaBold-Regular.ttf": ["ޘ was missing: built from the font's own ތ and dots", "Bismillah on ﷽"],
    "Novel1-Bold.ttf": ["ހ was on the wrong key"],
    **{f: ["Drawn mirrored in the original: flipped back", "Bismillah on ﷽"] for f in (
        "Ahamedey-Regular.ttf", "Akuru-Bold.ttf", "AkuruLined-Bold.ttf", "AkuruLined2-Bold.ttf", "AkuruOutline-Bold.ttf",
        "Akuru1-Regular.ttf", "AkuruOut-Black.ttf", "AkuruOut1-Regular.ttf", "Cyprea-Regular.ttf", "Cyprea-Bold.ttf",
        "Cyprea-Thin.ttf", "Cyprea1-Regular.ttf", "Cyprea2-Regular.ttf", "Mohd-Regular.ttf")},
    # held back until permission was given, 26 Dec 2026 (their notices restrict remapping or editing)
    **{f: ["Converted with permission"] for f in (
        "Ilham-Regular.ttf", "Kaani-Regular.otf", "Midhili-Regular.otf", "Waheed-Regular.otf", "WaheedCollege-Regular.otf",
        "Utheem-Regular.otf", "AammuFRasmy-Regular.ttf", "AammuFThedhu-Regular.ttf", "AammuFK-Regular.ttf", "Randhoo-Regular.ttf")},
    "Uni-Regular.otf": ["Converted with permission", "ޤ was missing from its key (q held a ގ without dots): taken from the font's second set of letters"],
    "Randhoo2-Regular.ttf": ["Converted with permission", "Drawn mirrored in the original: flipped back"],
    # from the "Fonts 2" folder, 30 Dec 2026
    "AammuFKathi-Regular.ttf": ["Converted with permission"],
    "Aisha-Light.ttf": ["ޘ, ޡ, ޞ and ޟ were on other keys", "ﷲ and Bismillah moved off # and *"],
    "Akuru2-Regular.ttf": ["The original file was damaged: repaired"],
    "Arabithaana-Regular.ttf": ["Drawn mirrored in the original: flipped back", "ޤ and ﷲ were on each other's keys",
                                "Bismillah on ﷽", "Has no full stop: it shows in another font"],
    "Areenum-Light.ttf": ["ޘ was missing: built from the font's own ތ and dots", "ޞ and ޟ were on each other's keys", "ﷲ moved off #"],
    "Atuakuru-Light.ttf": ["ޘ, ޡ, ޞ and ޟ were on other keys", "ﷲ moved off #"],
    "Atuliyun-Light.ttf": ["ޘ, ޡ, ޞ and ޟ were on other keys", "ﷲ moved off #"],
    "HaleemBlood-Bold.ttf": ["ޠ and ޡ were on each other's keys"],
    "HaleemBT-Regular.ttf": ["Bismillah on ﷽"],
    "HaleemHiyani-Regular.ttf": ["Has no full stop: it shows in another font"],
    "Hiyala-Light.ttf": ["ޘ, ޡ, ޞ and ޟ were on other keys", "ﷲ and Bismillah moved off # and *"],
    "Hiyala1-Light.ttf": ["ޘ, ޡ, ޞ and ޟ were on other keys", "ﷲ and Bismillah moved off # and +"],
    "Nasir-Light.ttf": ["ޘ, ޡ, ޞ and ޟ were on other keys", "Bismillah moved off +"],
    "Nasir4-Light.ttf": ["ޘ, ޡ, ޞ and ޟ were on other keys", "Bismillah moved off +"],
    "Nasir5-Light.ttf": ["ޘ, ޡ, ޞ and ޟ were on other keys", "Bismillah moved off +"],
    "Nayaa-Light.ttf": ["ޘ, ޡ, ޞ and ޟ were on other keys", "Some punctuation was on the wrong keys",
                        "ﷲ and Bismillah moved off # and *"],
    "Noos-Regular.ttf": ["Bismillah on ﷽"],
    "Radafati-Light.ttf": ["ޘ, ޡ, ޞ and ޟ were on other keys", "ﷲ and Bismillah moved off # and *"],
    "Randhoo-Bold.ttf": ["Drawn mirrored in the original: flipped back"],
    "Reethi-Light.ttf": ["ޘ, ޡ, ޞ and ޟ were on other keys", "Bismillah on ﷽"],
    "ThaanaSlant-Regular.ttf": ["ޘ was missing: built from the font's own ތ and dots",
                                "The space had no width, so words ran together: fixed", "Bismillah on ﷽"],
    "ThaanaSmall-Regular.ttf": ["ޘ was missing: built from the font's own ތ and dots",
                                "؟ and six other signs were too big: made to match", "Bismillah on ﷽"],
    "Thana-Bold.ttf": ["ޝ was on the wrong key", "Bismillah on ﷽"],
}

# Who made each font, only where the font itself says so. Everything else: not stated in the file.
MAKER = {
    "SameeAvasThaana-Regular.ttf": "Nexus Maldives Pvt. Ltd.",
    "Koagannu-Regular.ttf": "Hassan Hameed",
    "Lakudi-Regular.otf": "Hassan Hameed",
    "LakudiCollege-Regular.otf": "Hassan Hameed",
    "Faseyha-Regular.otf": "Calligraphy by Abdulla Waheed; managed by Hassan Shujau; edited by Hassan Hameed",
    "AammuHimaThedhu-Regular.ttf": "Hassan Hameed with Hassan Shujau",
    "Raadhavalhi-Regular.ttf": "Hassan Hameed",
    "Raadhavalhi-Bold.ttf": "Hassan Hameed",
    "Novel1-Bold.ttf": "Hassan Latheef Ahmed (a credit mark in the font)",
    "Novel2-Bold.ttf": "Paul R. Beam, 1994 (a © mark in the font)",
    "Novel3-Bold.ttf": "Paul R. Beam, 1994 (a © mark in the font)",
    "Novel4-Regular.ttf": "Paul R. Beam, 1994 (a © mark in the font)",
    "Ilham-Regular.ttf": "Started by Ilham as a GCE O-level project; completely revised by Hassan Hameed",
    "Kaani-Regular.otf": "Dr Hassan Hameed, 1998",
    "Midhili-Regular.otf": "Dr Hassan Hameed, 1998",
    "Uni-Regular.otf": "Dr Hassan Hameed, 1998",
    "Waheed-Regular.otf": "Hassan Shujau and Hassan Hameed; named after the calligrapher Abdulla Waheed",
    "WaheedCollege-Regular.otf": "Hassan Shujau and Hassan Hameed; named after the calligrapher Abdulla Waheed",
    "Utheem-Regular.otf": "Hassan Shujau and Hassan Hameed; calligraphy by Abdulla Waheed, 1995",
    "AammuFRasmy-Regular.ttf": "Written by Abdulla Waheed; edited by Hassan Hameed; managed by Hassan Shujau, 1995",
    "AammuFThedhu-Regular.ttf": "Hassan Shujau and Ibrahim Waheed (Office of the President), assisted by Hassan Hameed",
    "AammuFK-Regular.ttf": "Written by Abdulla Waheed; edited by Hassan Hameed; managed by Hassan Shujau, 1995",
    "Randhoo-Regular.ttf": "Edited by Abdulla Waheed; defined by Hassan Hameed, with thanks to Hassan Shujau, 1995",
    "Randhoo2-Regular.ttf": "Re-edited by Mohamed, from Randhoo",
    "AammuFKathi-Regular.ttf": "Hassan Shujau and Ibrahim Waheed (Office of the President), assisted by Hassan Hameed, 1995",
    "Arabithaana-Regular.ttf": "Registered to Abdulla Farish",
    "Funa-Bold.ttf": "Dr Hassan Hameed, 1999; based on calligraphy in Viyafaari Miadhu, 1968",
    "Randhoo-Bold.ttf": "Dr Hassan Hameed, 1998",
    "Thana-Bold.ttf": "dTECh, 1997",
}
NO_NOTICE = ("Generated by Fontographer", "Generated in 2014 by FontLab Studio. Copyright info pending.")

NOTICE_TXT = """Thaana fonts, converted to Unicode
==================================

These are classic Dhivehi (Thaana) fonts, converted so that they work with real Unicode Thaana
text on current systems. The old versions drew Thaana letters over English letter keys, so on
today's computers and phones the text silently showed in another font.

COPYRIGHT
Every font here belongs to its original designer or publisher. The copyright stays with them, and
the original copyright notice inside each font file has been kept unchanged. No ownership of any
font is claimed, and none of them is sold.

USE
Shared free, for personal use, as is, without any warranty of any kind. The person who converted
and shared them is not responsible for any loss, damage or claim arising from their use. Fonts
whose notice says "All rights reserved" need the owner's permission for anything beyond personal
use.

IF A FONT IS YOURS
If you made one of these fonts or hold its rights and want it removed or credited differently,
please write to marcoazeem@gmail.com, and it will be done promptly.

Converted with the help of Claude, Anthropic's AI assistant.

THE FONTS
"""


def original_names():
    """(converted family, style) -> the original font's own name, e.g. 'A_Haleem Uivashaa'. By style too:
    two styles of one family can come from differently named originals (A_Raadhavalhi, A_Raadhavalhi B)."""
    out = {}
    for src, (family, style) in convert_all.NAMES.items():
        n = TTFont(os.path.join(convert_all.SRC, src), lazy=True)["name"]
        out[family, style] = " ".join((n.getDebugName(16) or n.getDebugName(1) or "").split())
    return out


def main():
    originals = original_names()
    for d in (DOWNLOAD, WEB):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
    fonts = []
    for name in sorted(os.listdir(CONVERTED), key=str.lower):
        if not name.lower().endswith((".otf", ".ttf")) or name in SKIP:
            continue
        src = os.path.join(CONVERTED, name)
        f = TTFont(src, recalcTimestamp=False)   # same input, same bytes: no noise in git
        n = f["name"]
        family = n.getDebugName(16) or n.getDebugName(1)
        style = n.getDebugName(17) or n.getDebugName(2)
        notice = (n.getDebugName(0) or "").strip()
        shutil.copy2(src, os.path.join(DOWNLOAD, name))
        web = os.path.splitext(name)[0] + ".woff2"
        f.flavor = "woff2"
        f.save(os.path.join(WEB, web))
        fonts.append({
            "family": family,
            "original": originals.get((family, style), ""),
            "style": style,
            "file": "download/" + name,
            "web": "fonts/web/" + web,
            "format": os.path.splitext(name)[1][1:].upper(),
            "kb": round(os.path.getsize(src) / 1024),
            "fixes": FIXES.get(name, []),
            "maker": MAKER.get(name, ""),
            "notice": "" if notice.startswith(NO_NOTICE) else notice,
            "reserved": "all rights reserved" in notice.lower(),
        })
    # one zip with every font and the notice
    lines = [NOTICE_TXT]
    for x in fonts:
        lines.append(f"- {x['family']} ({x['style']}), {os.path.basename(x['file'])}, from the original font '{x['original']}'\n"
                     f"  Made by: {x['maker'] or 'not stated in the font'}\n"
                     f"  Original notice: {x['notice'] or 'none in the font'}\n")
    zpath = os.path.join(DOWNLOAD, ZIP_NAME)
    def entry(name):   # a fixed date, so the zip only changes when its contents do
        return zipfile.ZipInfo("thaana-fonts-unicode/" + name, date_time=(2026, 12, 21, 0, 0, 0))
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(entry("READ ME - copyright.txt"), "\n".join(lines), zipfile.ZIP_DEFLATED)
        for x in fonts:
            with open(os.path.join(PUBLIC, x["file"]), "rb") as fh:
                z.writestr(entry(os.path.basename(x["file"])), fh.read(), zipfile.ZIP_DEFLATED)
    data = {"zip": "download/" + ZIP_NAME, "zipKb": round(os.path.getsize(zpath) / 1024), "fonts": fonts}
    with open(os.path.join(PUBLIC, "fonts.js"), "w", encoding="utf-8") as out:
        out.write("// Written by build.py from ../converted. Don't edit by hand.\n")
        out.write("window.THAANA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n")
    # the figures, put into the page between <!-- fig:NAME --> and <!-- /fig:NAME -->
    page = os.path.join(PUBLIC, "index.html")
    text = open(page, encoding="utf-8").read()
    for name, svg in graphics.render_all().items():
        start, end = f"<!-- fig:{name} -->", f"<!-- /fig:{name} -->"
        a, b = text.index(start) + len(start), text.index(end)
        text = text[:a] + svg + text[b:]
    with open(page, "w", encoding="utf-8") as out:
        out.write(text)
    # the site icon (favicon.png, apple-touch-icon.png and favicon.ico are rendered from it: see README)
    with open(os.path.join(PUBLIC, "favicon.svg"), "w", encoding="utf-8") as out:
        out.write(graphics.favicon_svg())
    # every font's hero drawing, loaded after the page (the first one is in the page itself)
    plates = [{"file": name, "family": lab, "svg": svg} for name, lab, svg in graphics.hero_plates()]
    with open(os.path.join(PUBLIC, "hero.js"), "w", encoding="utf-8") as out:
        out.write("// Written by build.py (graphics.py). Don't edit by hand.\n")
        out.write("window.HERO_PLATES = " + json.dumps(plates, ensure_ascii=False) + ";\n")
    print(f"{len(fonts)} fonts, zip {data['zipKb']} KB, web copies {sum(os.path.getsize(os.path.join(WEB, w)) for w in os.listdir(WEB)) // 1024} KB")


# ── standalone copies of the graphics (python3 build.py --assets FOLDER) ─────────────────────────────
# The page styles its plates with its own CSS; a standalone file needs that styling inside it.
PLATE_CSS = """
.bp{color:#0a0a0a;background:#fafafa}
.bp .grid{fill:none;stroke:currentColor;stroke-width:.5;opacity:.07}.bp .grid.major{opacity:.1}
.bp .guide{stroke:currentColor;stroke-width:1;stroke-dasharray:3 5;opacity:.35}.bp .base{stroke:currentColor;stroke-width:1;opacity:.7}
.bp .box{fill:none;stroke:currentColor;stroke-width:1;stroke-dasharray:1 4;opacity:.5}
.bp .glyph{fill:currentColor;fill-opacity:.07;stroke:currentColor;stroke-width:1.2}.bp .glyph.solid{fill-opacity:1;stroke:none}
.bp .glyph.hero{fill-opacity:1;stroke:currentColor;stroke-width:1}.bp .glyph.ghost{fill-opacity:.9;stroke:none}
.bp .glyph.dashed{fill:none;stroke-dasharray:3 3;opacity:.6}.bp .glyph.wire{fill:none;stroke-width:1}
.bp .handles path{stroke:currentColor;stroke-width:.8;opacity:.4}.bp .on rect{fill:#fafafa;stroke:currentColor;stroke-width:1}.bp .off circle{fill:currentColor}
.bp .anchor circle{fill:none;stroke:currentColor;stroke-width:1.2}.bp .anchor path{stroke:currentColor;stroke-width:1.2}
.bp .leader{stroke:currentColor;stroke-width:.8;fill:none;opacity:.6}.bp .dot{fill:currentColor}.bp .ring{fill:none;stroke:currentColor;stroke-width:1.2}
.bp .dim path{stroke:currentColor;stroke-width:1;fill:none}.bp .head{fill:currentColor}.bp .flow{stroke:currentColor;stroke-width:1.2;fill:none}
.bp .sep{stroke:currentColor;stroke-width:1;opacity:.15}.bp .frame,.bp .tofu{fill:#fafafa;stroke:currentColor;stroke-width:1.2}
.bp .hex{font:500 16px ui-monospace,Menlo,monospace;fill:currentColor;fill-opacity:.55}
.bp .key rect{fill:#fafafa;stroke:currentColor;stroke-width:1.2}.bp .key .cap{stroke-opacity:.35}
.bp .keych{font:500 26px ui-monospace,Menlo,monospace;fill:currentColor}.bp .stored{font:500 40px ui-monospace,Menlo,monospace;fill:currentColor}
.bp .lbl{font:500 10.5px "General Sans",system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;fill:currentColor;fill-opacity:.55}
.bp .lbl.strong{fill-opacity:.9}.bp .tblock rect{fill:#fafafa;stroke:currentColor;stroke-width:1}.bp .tblock path{stroke:currentColor;stroke-width:1;opacity:.35}
"""
PLATE_NAMES = {"keys": "Fig 1 - How the old fonts worked", "boxes": "Fig 2 - Why they stopped working",
               "anatomy": "Fig 3 - What the conversion does", "swap": "Fig 4 - Letters on the wrong keys",
               "built": "Fig 5 - A missing letter, built", "mirror": "Fig 6 - Drawn back to front",
               "clean": "Fig 7 - Overlaps cleaned", "test": "Fig 8 - Tested against the old font"}


def standalone(svg, clear=False):
    """An inline plate as a file of its own: its styling inside it, on a paper background, or with
    clear=True on nothing at all (no paper, no grid; boxes and points hollow) for use over anything."""
    head = svg.index(">") + 1
    if not clear:
        return ('<?xml version="1.0" encoding="UTF-8"?>\n' + svg[:head] + f"<style>{PLATE_CSS}</style>"
                + '<rect width="100%" height="100%" fill="#fafafa"/>' + svg[head:] + "\n")
    body = re.sub(r'<rect width="\d+" height="\d+" fill="url\(#[\w-]+\)"/>', "", svg[head:])   # the grid
    css = PLATE_CSS.replace(".bp{color:#0a0a0a;background:#fafafa}", ".bp{color:#0a0a0a}") + \
        ".bp .on rect,.bp .tblock rect,.bp .frame,.bp .tofu,.bp .key rect{fill:none}"
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + svg[:head] + f"<style>{css}</style>" + body + "\n"


def export_assets(dest):
    plates, specimens = os.path.join(dest, "Plates"), os.path.join(dest, "Specimens")
    os.makedirs(plates, exist_ok=True)
    os.makedirs(specimens, exist_ok=True)
    for key, fn in graphics.FIGURES.items():
        if key in PLATE_NAMES:
            with open(os.path.join(plates, PLATE_NAMES[key] + ".svg"), "w", encoding="utf-8") as out:
                out.write(standalone(fn()))
    clear = os.path.join(dest, "Specimens (transparent)")
    os.makedirs(clear, exist_ok=True)
    for _, label, svg in graphics.hero_plates():
        with open(os.path.join(specimens, f"Specimen - {label}.svg"), "w", encoding="utf-8") as out:
            out.write(standalone(svg))
        with open(os.path.join(clear, f"Specimen - {label}.svg"), "w", encoding="utf-8") as out:
            out.write(standalone(svg, clear=True))
    icons = os.path.join(dest, "Favicon")
    os.makedirs(icons, exist_ok=True)
    with open(os.path.join(icons, "favicon.svg"), "w", encoding="utf-8") as out:
        out.write(graphics.favicon_svg())
    with open(os.path.join(icons, "favicon-square.svg"), "w", encoding="utf-8") as out:
        out.write(graphics.favicon_svg(rounded=False))
    print(f"assets: {len(PLATE_NAMES)} plates and {sum(x.endswith('.svg') for x in os.listdir(specimens))} specimens in {dest}")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Fill public/ from ../converted.")
    ap.add_argument("--assets", metavar="FOLDER", help="also save the plates and specimens as standalone SVG files here")
    args = ap.parse_args()
    main()
    if args.assets:
        export_assets(args.assets)
