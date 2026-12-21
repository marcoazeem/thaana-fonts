#!/usr/bin/env python3
"""Convert every legacy Thaana font in all_fonts/ef and all_fonts/et to a Unicode Thaana font.

    python3 convert_all.py [-o converted] [--only NAME ...]

The per-font settings below record every fix and why it was made (see REPORT.md). Fonts in
all_fonts/forbidden are never read. Needs fontTools, and skia-pathops for the fonts marked fix_outlines.

Three kinds of per-font fix:
  maps          legacy key -> character, where the original font put a letter on the wrong key, or a
                picture (ﷲ, Bismillah, state emblem) on a punctuation key. KEY=none drops a spare key.
  fix_outlines  the original's overlapping outlines fill differently on different systems; they are
                redrawn as clean shapes, read the way the design shows them.
  build         the original lacks a letter outright (its key holds a duplicate of another letter).
                The letter is built from the font's own parts, a base letter plus the font's own dots,
                placed as a model letter places them, and replaces the duplicate on that key.
"""
import argparse
import os
import sys
import tempfile

from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import ControlBoundsPen
from fontTools.pens.pointInsidePen import PointInsidePen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import thaana_unicode as tu  # noqa: E402

SRC = os.path.join(HERE, "all_fonts")
EMBLEM = "E000"  # Maldives state emblem: no standard character exists, so a private-use one

# The names the converted fonts get: the originals' names, tidied. No "A_" (it marked the old
# English-key layout, which these fonts no longer use; the official Unicode versions dropped it too,
# e.g. A_Waheed became MV Waheed), normal capitals, and the style the original had. No suffix (the
# user's choice, 2026-12-21): the six whose original had the same name (Athu Casual, Avas Thaana,
# Bodukuru, Faiy, Nasr, Samee Avas Thaana) should replace the old version rather than sit next to it.
NAMES = {
    "ef/Athu_Casual.otf": ("Athu Casual", "Regular"),
    "ef/Avas_Thaana.otf": ("Avas Thaana", "Regular"),
    "ef/BODUKURU_Light.otf": ("Bodukuru", "Light"),
    "ef/Faiy_Light.otf": ("Faiy", "Light"),
    "ef/Nasr_Light.otf": ("Nasr", "Light"),
    "ef/Samee_Avas_Thaana.ttf": ("Samee Avas Thaana", "Regular"),
    "et/A_Haleem__Kirudhooni.otf": ("Haleem Kirudhooni", "Regular"),
    "et/A_Haleem_Bolhu__Bold.otf": ("Haleem Bolhu", "Bold"),
    "et/A_Haleem_faseyha.otf": ("Haleem Faseyha", "Regular"),
    "et/A_Haleem_KB.otf": ("Haleem KB", "Regular"),
    "et/A_Haleem_Mathi_Bold.otf": ("Haleem Mathi", "Bold"),
    "et/A_Haleem_Raaveri.otf": ("Haleem Raaveri", "Regular"),
    "et/A_Haleem_Riveli.otf": ("Haleem Riveli", "Regular"),
    "et/A_Haleem_SH_Bold_Italic.otf": ("Haleem SH", "Bold"),
    "et/A_Haleem_Thangi_Bold.otf": ("Haleem Thangi", "Bold"),
    "et/A_Haleem_Thiki_Bold.otf": ("Haleem Thiki", "Bold"),
    "et/A_Haleem_Uivashaa.otf": ("Haleem Uivashaa", "Regular"),
    "et/A_Koagannu.TTF": ("Koagannu", "Regular"),
    "et/A_Lakudi.otf": ("Lakudi", "Regular"),
    "et/A_Lakudi_College.otf": ("Lakudi College", "Regular"),
    "et/faseyha.otf": ("Faseyha", "Regular"),
}

FONTS = [
    # ---- phonetic layout (all_fonts/ef) ---------------------------------------------------------
    dict(file="ef/Athu_Casual.otf",
         maps=["P=FDFD",             # Bismillah calligraphy -> ﷽
               "x=00D7"]),           # multiplication sign -> ×
    dict(file="ef/Avas_Thaana.otf",
         maps=["B=079F", "M=079E",   # ޞ and ޟ were on each other's keys
               "P=FDFD"]),           # Bismillah calligraphy -> ﷽
    dict(file="ef/BODUKURU_Light.otf",
         maps=["Z=0798",             # Z holds ޘ (three dots drawn as a small hat)
               "F=07A1",             # F holds ޡ
               "X=none",             # X holds a plain copy of ތ
               "B=079F", "M=079E",   # ޞ and ޟ were on each other's keys
               "#=FDF2",             # ﷲ was on #
               "*=FDFD",             # Bismillah calligraphy was on *
               f"&={EMBLEM}"]),      # state emblem was on &
    dict(file="ef/Faiy_Light.otf",
         maps=[f"&={EMBLEM}",        # state emblem was on &
               "|=FDFD"]),           # Bismillah calligraphy was on |
    dict(file="ef/Nasr_Light.otf",
         maps=["F=none",             # F holds a plain copy of ފ (ﷲ is on #)
               "#=FDF2",             # ﷲ was on #
               f"&={EMBLEM}"],       # state emblem was on &
         build=[
             # ޘ was missing (X held a plain ތ): ތ + the three dots of ޝ, where ޡ has its dot
             dict(spare="X", letter="ޘ", base="t", dots_from="C", place=("same_font", "Z")),
             # ޟ was missing (M held a second ޞ): ސ + the dot of ޞ, above, where Faiy and Athu put it
             dict(spare="M", letter="ޟ", base="s", dots_from="B", place=("models", [("ef/Faiy_Light.otf", "M"),
                                                                       ("ef/Athu_Casual.otf", "M")])),
         ]),
    dict(file="ef/Samee_Avas_Thaana.ttf",
         maps=["~=FDFD"]),           # Bismillah calligraphy -> ﷽
    # ---- accent layout (all_fonts/et) -----------------------------------------------------------
    dict(file="et/A_Haleem__Kirudhooni.otf"),
    dict(file="et/A_Haleem_Bolhu__Bold.otf", fix_outlines=True),
    dict(file="et/A_Haleem_faseyha.otf", fix_outlines=True),
    dict(file="et/A_Haleem_KB.otf",
         maps=["X=07A1", "Z=0798"]),  # ޘ and ޡ were on each other's keys
    dict(file="et/A_Haleem_Mathi_Bold.otf",
         maps=["H=079A", "K=0799"]),  # ޙ and ޚ were on each other's keys
    dict(file="et/A_Haleem_Raaveri.otf"),
    dict(file="et/A_Haleem_Riveli.otf"),
    dict(file="et/A_Haleem_SH_Bold_Italic.otf"),
    dict(file="et/A_Haleem_Thangi_Bold.otf",
         maps=["Y=07A1", "Z=07A0"],   # ޠ and ޡ were on each other's keys
         build=[
             # ޚ was missing (K held a second ޙ): ހ + the dot of ޙ, above, where sister font Thiki puts it
             dict(spare="K", letter="ޚ", base="h", dots_from="H", place=("models", [("et/A_Haleem_Thiki_Bold.otf", "H")])),
         ]),
    dict(file="et/A_Haleem_Thiki_Bold.otf",
         maps=["H=079A", "K=0799",    # ޙ and ޚ were on each other's keys
               "Y=07A1", "Z=07A0"]),  # ޠ and ޡ were on each other's keys
    dict(file="et/A_Haleem_Uivashaa.otf", fix_outlines=True),
    dict(file="et/A_Koagannu.TTF",
         maps=["X=07A0", "Y=0798"]),  # ޘ and ޠ were on each other's keys
    dict(file="et/A_Lakudi.otf"),
    dict(file="et/A_Lakudi_College.otf", fix_outlines=True),
    dict(file="et/faseyha.otf"),     # A_Faseyha
]


# ---- building a missing letter ---------------------------------------------------------------------
def _contours(font, glyph):
    gs = font.getGlyphSet()
    rec = DecomposingRecordingPen(gs)
    gs[glyph].draw(rec)
    out, cur = [], []
    for op, args in rec.value:
        cur.append((op, args))
        if op in ("closePath", "endPath"):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def _cbox(contour):
    pts = [p for _, args in contour for p in args]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))


def _union(boxes):
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def _area(b):
    return (b[2] - b[0]) * (b[3] - b[1])


def _center(b):
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


def _inside(pt, contour):
    pen = PointInsidePen(None, pt, evenOdd=False)
    for op, args in contour:
        getattr(pen, op)(*args)
    return pen.getResult()


def _shapes(font, glyph):
    """Contours grouped into shapes (a contour inside another belongs to it), biggest first."""
    cs = sorted(_contours(font, glyph), key=lambda c: -_area(_cbox(c)))
    root = list(range(len(cs)))
    for i, c in enumerate(cs):
        pt = next(args[-1] for _, args in c if args)
        holders = [j for j in range(i) if _area(_cbox(cs[j])) > _area(_cbox(c)) and _inside(pt, cs[j])]
        if holders:
            root[i] = root[min(holders, key=lambda j: _area(_cbox(cs[j])))]
    shapes = {}
    for i, c in enumerate(cs):
        shapes.setdefault(root[i], []).append(c)
    return sorted(({"contours": v, "box": _union([_cbox(c) for c in v])} for v in shapes.values()),
                  key=lambda s: -_area(s["box"]))


def _body_and_dots(font, glyph, max_share=0.12):
    """Big shapes are the letter body, small ones its dots. Specks of a few units (stray points
       some fonts contain) are in neither list: they stay in the outline, unmoved."""
    shapes = _shapes(font, glyph)
    big = _area(shapes[0]["box"])
    upm = font["head"].unitsPerEm
    speck = lambda b: (b[2] - b[0]) < upm * 0.01 or (b[3] - b[1]) < upm * 0.01
    body = [s for s in shapes if _area(s["box"]) > big * max_share and not speck(s["box"])]
    dots = [s for s in shapes if s not in body and not speck(s["box"])]
    return _union([s["box"] for s in body]), dots


def _relative_dot_place(font, glyph):
    """Centre of a letter's dots as fractions of its body box."""
    body, dots = _body_and_dots(font, glyph)
    c = _center(_union([d["box"] for d in dots]))
    return ((c[0] - body[0]) / (body[2] - body[0]), (c[1] - body[1]) / (body[3] - body[1]))


def build_letter(font, spare, base, dots_from, place):
    """Replace the outline of glyph `spare` with glyph `base` plus the dots of glyph `dots_from`."""
    if "CFF " not in font:
        raise SystemExit("building a letter is only implemented for CFF (.otf) fonts")
    body, _ = _body_and_dots(font, base)
    _, dots = _body_and_dots(font, dots_from)
    if not dots:
        raise SystemExit(f"glyph {dots_from!r} has no dots to borrow")
    dbox = _union([d["box"] for d in dots])
    kind, model = place
    if kind == "same_font":
        # same horizontal centre and bottom edge as the model letter's dots (model has the same body)
        mbody, mdots = _body_and_dots(font, model)
        mbox = _union([d["box"] for d in mdots])
        cx = _center(mbox)[0] + (body[0] - mbody[0])
        cy = mbox[1] + (body[3] - mbody[3]) + (dbox[3] - dbox[1]) / 2
    else:
        # average dot position of model letters in other fonts, relative to the body box
        rel = [_relative_dot_place(TTFont(os.path.join(SRC, f)), g) for f, g in model]
        rx = sum(r[0] for r in rel) / len(rel)
        ry = sum(r[1] for r in rel) / len(rel)
        cx, cy = body[0] + rx * (body[2] - body[0]), body[1] + ry * (body[3] - body[1])
    dx, dy = cx - _center(dbox)[0], cy - _center(dbox)[1]
    new = _contours(font, base) + [[(op, tuple((x + dx, y + dy) for x, y in args)) for op, args in c]
                                   for d in dots for c in d["contours"]]
    cs = font["CFF "].cff.topDictIndex[0].CharStrings
    private = cs[spare].private
    adv = font["hmtx"][base][0]
    nominal, default = getattr(private, "nominalWidthX", 0), getattr(private, "defaultWidthX", 0)
    pen = T2CharStringPen(None if adv == default else adv - nominal, font.getGlyphSet())
    for c in new:
        for op, args in c:
            getattr(pen, op)(*args)
    cs[spare] = pen.getCharString(private=private, globalSubrs=cs[spare].globalSubrs)
    bp = ControlBoundsPen(font.getGlyphSet())
    font.getGlyphSet()[spare].draw(bp)
    font["hmtx"][spare] = (adv, int(round(bp.bounds[0])) if bp.bounds else 0)


# ---- run -------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("-o", "--out", default=os.path.join(HERE, "converted"))
    ap.add_argument("--only", nargs="*", help="convert only fonts whose file name contains one of these")
    ap.add_argument("--keep-patched", help="also keep the patched legacy copies (with built letters) here")
    args = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        for spec in FONTS:
            if args.only and not any(o.lower() in spec["file"].lower() for o in args.only):
                continue
            src = os.path.join(SRC, spec["file"])
            if spec.get("build"):
                font = TTFont(src)
                for b in spec["build"]:
                    build_letter(font, b["spare"], b["base"], b["dots_from"], b["place"])
                patched_dir = args.keep_patched or tmp
                os.makedirs(patched_dir, exist_ok=True)
                src = os.path.join(patched_dir, os.path.basename(src))
                font.save(src)
            family, style = NAMES[spec["file"]]
            built = [f"U+{ord(b['letter']):04X}" for b in spec.get("build", [])]  # name fields must stay ASCII
            notes = [f"Missing from the original, built from the font's own letters and dots: {', '.join(built)}."] if built else []
            r = tu.convert(src, args.out, "auto", "Unicode", spec.get("maps", []), spec.get("fix_outlines", False),
                           family=family, style=style, notes=notes)
            print(f"{spec['file']}  ->  {os.path.relpath(r['output'], HERE)}")
            print(f"   {r['layout']} layout, {len(r['thaana'])} Thaana characters"
                  + (f", missing {' '.join(r['missing_thaana'])}" if r["missing_thaana"] else "")
                  + (f", spare keys left out: {' '.join(r['dropped_keys'])}" if r["dropped_keys"] else ""))
            for b in spec.get("build", []):
                print(f"   built missing letter on key {b['spare']} from {b['base']} + dots of {b['dots_from']}")
            for line in r["outline_failures"]:
                print("   outline NOT cleaned:", line)


if __name__ == "__main__":
    main()
