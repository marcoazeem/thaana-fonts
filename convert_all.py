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
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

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
    # from the second folder of fonts (all_fonts/extra), 24 Dec 2026. "RVS" (mirrored) and "PRB" dropped from names.
    "extra/Aahthedu.ttf": ("Aammu Hima Thedhu", "Regular"),
    "extra/Raadha.ttf": ("Raadhavalhi", "Regular"),
    "extra/Radafala.ttf": ("Raadhavalhi", "Bold"),          # "A_Raadhavalhi B", the bold of the same design
    "extra/Akko.ttf": ("Akko", "Regular"),
    "extra/Thaana.ttf": ("Thaana Bold", "Regular"),         # "Thaana - BOLD": a revision of Akko
    "extra/Thanabuw.ttf": ("Thaana Bold 2", "Bold"),        # "Thaana - Bold"
    "extra/Athiri03.ttf": ("Novel 1", "Bold"),
    "extra/Athiri02.ttf": ("Novel 2", "Bold"),
    "extra/Athiri01.ttf": ("Novel 3", "Bold"),
    "extra/Athiri.ttf": ("Novel 4", "Regular"),
    "extra/AHMED2RV.ttf": ("Ahamedey", "Regular"),          # same outlines as "RVS Mohd" Normal (not kept)
    "extra/AKURH2RV.ttf": ("Akuru", "Bold"),
    "extra/Akurm2rv.ttf": ("Akuru Lined", "Bold"),
    "extra/Akurl2rv.ttf": ("Akuru Lined 2", "Bold"),
    "extra/Akuro2rv.ttf": ("Akuru Outline", "Bold"),
    "extra/RVS Akuru.TTF": ("Akuru 1", "Regular"),
    "extra/RVSAOBL0.TTF": ("Akuru Out", "Black"),
    "extra/rvsao___.TTF": ("Akuru Out 1", "Regular"),
    "extra/CYPRE2RV.TTF": ("Cyprea", "Regular"),
    "extra/CYPR2BRV.ttf": ("Cyprea", "Bold"),
    "extra/Cypr2trv.ttf": ("Cyprea", "Thin"),
    "extra/RVSCYP10.TTF": ("Cyprea 1", "Regular"),
    "extra/RVSCYP20.TTF": ("Cyprea 2", "Regular"),          # same outlines as "RVS Cyp1" (not kept)
    "extra/RVSMOHD0.TTF": ("Mohd", "Regular"),
    # held back until the user had permission (26 Dec 2026): all_fonts/permission
    "permission/A_Ilham.TTF": ("Ilham", "Regular"),
    "permission/A_Kaani.otf": ("Kaani", "Regular"),
    "permission/A_Midhili.otf": ("Midhili", "Regular"),
    "permission/A_Uni.otf": ("Uni", "Regular"),
    "permission/A_Waheed.otf": ("Waheed", "Regular"),             # (RVS AWaheed is the same design: not kept)
    "permission/A_Waheed_College.otf": ("Waheed College", "Regular"),
    "permission/utheem.otf": ("Utheem", "Regular"),
    "permission/Aafrasmy.ttf": ("Aammu F Rasmy", "Regular"),
    "permission/Aafthedu.ttf": ("Aammu F Thedhu", "Regular"),
    "permission/Amufk2.ttf": ("Aammu FK", "Regular"),
    "permission/Randhoo.ttf": ("Randhoo", "Regular"),
    "permission/RVSRAND0.TTF": ("Randhoo 2", "Regular"),         # "RVS Randhoo", a re-edit of Randhoo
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
    # ---- from the second folder of fonts (all_fonts/extra), added 24 Dec 2026 -----------------------
    dict(file="extra/Aahthedu.ttf"),
    dict(file="extra/Raadha.ttf"),
    dict(file="extra/Radafala.ttf"),
    dict(file="extra/Akko.ttf",
         maps=["~=FDFD",             # Bismillah calligraphy -> ﷽
               "&=none"],            # & held a second %
         build=[dict(spare="X", letter="ޘ", base="t", dots_from="C", place=("same_font", "Z"))]),   # ޘ was missing (X held a plain ތ), as in Nasr
    dict(file="extra/Thaana.ttf",
         wide_fili=.11,              # ޫ and ޭ carry 205 and 164 units of room after their letter, on purpose
         maps=["~=FDFD", "&=none"],
         build=[dict(spare="X", letter="ޘ", base="t", dots_from="C", place=("same_font", "Z"))]),
    dict(file="extra/Thanabuw.ttf"),
    dict(file="extra/Athiri03.ttf",
         maps=["x=0780",             # ހ is on x ...
               "h=none",             # ... h holds a stray caret
               "|=none",             # a credit mark: "Designed and Produced by Hassan Latheef Ahmed"
               "F=none",             # a filler box, not ﷲ
               "~=none"]),           # a filler box
    dict(file="extra/Athiri02.ttf", maps=["|=none"]),   # | holds a mark: "(c) 1994 Paul R. Beam"
    dict(file="extra/Athiri01.ttf", maps=["|=none"]),
    dict(file="extra/Athiri.ttf", maps=["|=none"]),
    # ---- held back until permission was given (26 Dec 2026): all_fonts/permission -------------------
    dict(file="permission/A_Ilham.TTF"),
    # Kaani, Midhili, Uni: Latin-1 (and oe, Y-diaeresis, single guillemets) holds a second set of Thaana letters
    # and small fili, left out so typing those characters doesn't show Thaana; the dashes and quotes stay
    dict(file="permission/A_Kaani.otf", drop=["0080-00FF", "0152-0178", "2039-203A"]),
    dict(file="permission/A_Midhili.otf", drop=["0080-00FF", "0152-0178", "2039-203A"]),
    dict(file="permission/A_Uni.otf", drop=["0080-00FF", "0152-0178", "2039-203A"],
         maps=["q=none",             # q held a gaafu without dots ...
               "\u00e2=07A4"]),      # ... the real qaafu (two dots) is in the second set, on a-circumflex
    dict(file="permission/A_Waheed.otf"),
    dict(file="permission/A_Waheed_College.otf"),
    dict(file="permission/utheem.otf"),
    dict(file="permission/Aafrasmy.ttf", drop=["0153", "203A"]),   # a stray bar on oe, a brace on the guillemet
    dict(file="permission/Aafthedu.ttf", drop=["0153", "203A"]),
    dict(file="permission/Amufk2.ttf"),
    dict(file="permission/Randhoo.ttf"),
    dict(file="permission/RVSRAND0.TTF", mirror=True),              # drawn mirrored, like the other RVS fonts
    # the RVS fonts: drawn mirrored; flipped back. ~ held a (mirrored) Bismillah, x a multiplication sign
    dict(file="extra/AHMED2RV.ttf", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/AKURH2RV.ttf", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/Akurm2rv.ttf", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/Akurl2rv.ttf", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/Akuro2rv.ttf", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/RVS Akuru.TTF", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/RVSAOBL0.TTF", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/rvsao___.TTF", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/CYPRE2RV.TTF", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/CYPR2BRV.ttf", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/Cypr2trv.ttf", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/RVSCYP10.TTF", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/RVSCYP20.TTF", mirror=True, maps=["~=FDFD", "x=00D7"]),
    dict(file="extra/RVSMOHD0.TTF", mirror=True, maps=["~=FDFD", "x=00D7"]),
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
    pts = [p for _, args in contour for p in args if p is not None]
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
        pt = next(p for _, args in c for p in args if p is not None)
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
    new = _contours(font, base) + [[(op, tuple(None if p is None else (p[0] + dx, p[1] + dy) for p in args)) for op, args in c]
                                   for d in dots for c in d["contours"]]
    adv = font["hmtx"][base][0]
    if "glyf" in font:                          # TrueType: quadratic contours, bounds set by hand
        pen = TTGlyphPen(None)
        for c in new:
            for op, args in c:
                getattr(pen, op)(*args)
        g = pen.glyph()
        font["glyf"][spare] = g
        g.recalcBounds(font["glyf"])
        font["hmtx"][spare] = (adv, getattr(g, "xMin", 0))
        return
    cs = font["CFF "].cff.topDictIndex[0].CharStrings
    private = cs[spare].private
    nominal, default = getattr(private, "nominalWidthX", 0), getattr(private, "defaultWidthX", 0)
    pen = T2CharStringPen(None if adv == default else adv - nominal, font.getGlyphSet())
    for c in new:
        for op, args in c:
            getattr(pen, op)(*args)
    cs[spare] = pen.getCharString(private=private, globalSubrs=cs[spare].globalSubrs)
    bp = ControlBoundsPen(font.getGlyphSet())
    font.getGlyphSet()[spare].draw(bp)
    font["hmtx"][spare] = (adv, int(round(bp.bounds[0])) if bp.bounds else 0)


def mirror_glyphs(font):
    """Flip every glyph left to right within its own advance. The "RVS" fonts were drawn mirrored, for
    programs that could only run text left to right (type, then print the page flipped). Flipped back,
    each letter is its normal shape, and a zero-width fili that hung to the left of its origin (over the
    letter before it, left to right) sits over its letter the way every other font draws it."""
    if "glyf" not in font:
        raise SystemExit("mirroring is only implemented for TrueType fonts")
    gs, glyf, hm = font.getGlyphSet(), font["glyf"], font["hmtx"]
    flipped = {}
    for name in font.getGlyphOrder():
        rec = DecomposingRecordingPen(gs)
        gs[name].draw(rec)
        if not rec.value:
            continue
        pen = TTGlyphPen(None)
        rec.replay(ReverseContourPen(TransformPen(pen, (-1, 0, 0, 1, hm[name][0], 0))))   # keep outer contours clockwise
        flipped[name] = pen.glyph()
    for name, g in flipped.items():
        glyf[name] = g
        g.recalcBounds(glyf)
        hm[name] = (hm[name][0], g.xMin)
    boxes = [(g.xMin, g.yMin, g.xMax, g.yMax) for g in flipped.values() if g.numberOfContours]
    head = font["head"]
    head.xMin, head.yMin = min(b[0] for b in boxes), min(b[1] for b in boxes)
    head.xMax, head.yMax = max(b[2] for b in boxes), max(b[3] for b in boxes)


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
            if spec.get("build") or spec.get("mirror"):
                font = TTFont(src, recalcBBoxes=False)   # keep the other glyphs' stored bounds as they are
                if spec.get("mirror"):
                    mirror_glyphs(font)
                for b in spec.get("build", []):
                    build_letter(font, b["spare"], b["base"], b["dots_from"], b["place"])
                patched_dir = args.keep_patched or tmp
                os.makedirs(patched_dir, exist_ok=True)
                src = os.path.join(patched_dir, os.path.basename(src))
                font.recalcTimestamp = False          # same input, same file
                font.save(src)
            family, style = NAMES[spec["file"]]
            built = [f"U+{ord(b['letter']):04X}" for b in spec.get("build", [])]  # name fields must stay ASCII
            notes = [f"Missing from the original, built from the font's own letters and dots: {', '.join(built)}."] if built else []
            if spec.get("mirror"):
                notes.append("The original was drawn mirrored (for left-to-right programs); every glyph is flipped back.")
            r = tu.convert(src, args.out, "auto", "Unicode", spec.get("maps", []), spec.get("fix_outlines", False),
                           family=family, style=style, notes=notes, wide_fili=spec.get("wide_fili", 0.0),
                           drop=spec.get("drop", ()))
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
