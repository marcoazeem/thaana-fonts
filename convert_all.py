#!/usr/bin/env python3
"""Convert every legacy Thaana font listed below (in all_fonts/) to a Unicode Thaana font.

    python3 convert_all.py [-o converted] [--only NAME ...]

The per-font settings below record every fix and why it was made (see REPORT.md). Needs fontTools, and skia-pathops for the fonts marked fix_outlines.

Three kinds of per-font fix:
  maps          legacy key -> character, where the original font put a letter on the wrong key, or a
                picture (ﷲ, Bismillah, state emblem) on a punctuation key. KEY=none drops a spare key.
  fix_outlines  the original's overlapping outlines fill differently on different systems; they are
                redrawn as clean shapes, read the way the design shows them.
  build         the original lacks a letter outright (its key holds a duplicate of another letter).
                The letter is built from the font's own parts, a base letter plus the font's own dots,
                placed as a model letter places them, and replaces the duplicate on that key.
Smaller ones: drop (characters the font used for something else), mirror (drawn back to front),
wide_fili, repair_cmap (a damaged character table), space (a space with no width), refit (signs left
at another size and height than the rest of the font), style_flags.
"""
import argparse
import io
import os
import struct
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
    # from the "Fonts 2" folder (all_fonts/fonts2), 30 Dec 2026. Where it had several near-identical files of
    # one design, the most complete one is used (the others are listed in REPORT.md, 2d)
    "fonts2/AAFKATHI.TTF": ("Aammu F Kathi", "Regular"),         # "Aammu FalaKathi", named like its sisters above
    "fonts2/a_hameed blood bold.TTF": ("Haleem Blood", "Bold"),
    "fonts2/a_hameed boom.TTF": ("Haleem Boom", "Bold"),
    "fonts2/a_hameed hiyani.TTF": ("Haleem Hiyani", "Regular"),
    "fonts2/A_Haleem BTl.TTF": ("Haleem BT", "Regular"),
    "fonts2/AISHA.TTF": ("Aisha", "Light"),                      # also called NASR, but Nasr above is another design
    "fonts2/AKURU.TTF": ("Akuru 2", "Regular"),                  # "Akuru": not the design of Akuru (Bold) above
    "fonts2/areenum.TTF": ("Areenum", "Light"),
    "fonts2/atuakuru.TTF": ("Atuakuru", "Light"),
    "fonts2/atuliyun.TTF": ("Atuliyun", "Light"),
    "fonts2/funab.ttf": ("Funa", "Bold"),
    "fonts2/HIYALA.TTF": ("Hiyala", "Light"),
    "fonts2/HIYALA1.TTF": ("Hiyala 1", "Light"),
    "fonts2/kathiali.TTF": ("Thaana Slant", "Regular"),          # "Thaana - SLANT": a slanted Thaana Bold
    "fonts2/NASIR3.TTF": ("Nasir", "Light"),
    "fonts2/NASIR4.TTF": ("Nasir 4", "Light"),
    "fonts2/NASIR5.TTF": ("Nasir 5", "Light"),
    "fonts2/NAYAA.TTF": ("Nayaa", "Light"),
    "fonts2/NOOS.TTF": ("Noos", "Regular"),
    "fonts2/pm_rb___.TTF": ("Randhoo", "Bold"),                  # "PM_Randoo Bold": the bold of Randhoo above
    "fonts2/RADAFATI.TTF": ("Radafati", "Light"),
    "fonts2/REETHI.TTF": ("Reethi", "Light"),
    "fonts2/rev_arabithaana.TTF": ("Arabithaana", "Regular"),
    "fonts2/thaana-s.TTF": ("Thaana Small", "Regular"),          # "Thaana - SMALL"
    "fonts2/THAANAB.TTF": ("Thana", "Bold"),
}


def f2(file, **fixes):
    """A font from "Fonts 2". Their bold/italic flags are often wrong (NASIR3, a light upright font, says bold in
    one place and italic in another), and apps believe them, so the flags are set to match the style above."""
    return dict(file="fonts2/" + file, style_flags=True, **fixes)


# The Fontographer 3.5 fonts (Nasir, Hiyala, Aisha ...) share these habits, as Bodukuru and Nasr did:
SWAP = ["B=079F", "M=079E"]                   # ޞ and ޟ on each other's keys
SPARE_FILI = [k + "=none" for k in "$&*[]<>{}"]  # a second set of fili on signs: typing [ must not give a fili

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
    # ---- from the "Fonts 2" folder (all_fonts/fonts2), added 30 Dec 2026 ----------------------------
    # Common fixes: ;=none where ; is drawn as a colon, '=none where ' is drawn as a double quote, &=none where &
    # is a second % or +: left out, so another font draws the real sign. A picture found on two keys is used once.
    f2("AAFKATHI.TTF", maps=["&=none"], drop=["0131"]),       # dotless i held a stray bar
    f2("a_hameed blood bold.TTF",
       maps=["Y=07A1", "Z=07A0"]),                             # ޠ and ޡ were on each other's keys
    f2("a_hameed boom.TTF"),
    f2("a_hameed hiyani.TTF", maps=[".=none"]),                # the full stop held a tiny credit mark
    f2("A_Haleem BTl.TTF",
       maps=["P=FDFD",                                         # Bismillah calligraphy -> ﷽
             "*=none", "`=none"]),                             # both held a hyphen
    f2("AISHA.TTF",
       maps=SWAP + ["Z=0798", "x=07A1",                        # ޘ is on Z, ޡ on x
                    "X=none", "F=none",                        # X holds a second ޟ, F a second sukun
                    "#=FDF2", "*=FDFD", f"&={EMBLEM}", ";=none", "'=none"]),
    f2("AKURU.TTF", repair_cmap=True, maps=["~=none"]),        # ~ held a stray sliver
    f2("areenum.TTF",
       maps=SWAP + ["F=none", "#=FDF2", f"&={EMBLEM}", ";=none", "'=none"],   # F holds a second ޡ
       drop=["0153", "0161", "02DC", "203A", "2122"],          # spare Thaana letters on these
       build=[dict(spare="X", letter="ޘ", base="t", dots_from="C", place=("same_font", "Z"))]),   # X held a plain ތ
    f2("atuakuru.TTF",
       maps=SWAP + ["Z=0798", "F=07A1", "X=none", "#=FDF2", f"&={EMBLEM}", "'=none"],             # X: a plain ތ
       drop=["0153", "0161", "02DC", "203A", "2122"]),
    f2("atuliyun.TTF",
       maps=SWAP + ["Z=0798", "F=07A1", "X=none", "#=FDF2", f"&={EMBLEM}", "'=none"],
       drop=["0153", "0161", "02DC", "2013-2014", "201D", "2022", "203A", "2122"]),
    f2("funab.ttf",
       maps=["&=00D7", "`=none"],                              # × was on &, a bullet on `
       drop=["0080-00FF", "0152-0178", "2039-203A"]),          # a second set of letters, as in Uni
    f2("HIYALA.TTF",
       maps=SWAP + ["Z=0798", "F=07A1", "X=none", "#=FDF2", "*=FDFD", f"&={EMBLEM}", ";=none", "'=none"],
       drop=["0153", "0161", "02DC", "2013-2014", "201D", "2022", "203A", "2122"]),
    f2("HIYALA1.TTF",
       maps=SWAP + SPARE_FILI + ["Z=0798", "x=07A1", "X=none", "#=FDF2", "+=FDFD", "^=none"]),   # X: no letter
    f2("kathiali.TTF",
       wide_fili=.11,                                          # room after ޫ and ޭ, as in Thaana Bold
       space=410,                                              # the space had no width: words ran together
       maps=["~=FDFD", "&=none", "^=none", "`=none", "\\=none"],
       build=[dict(spare="X", letter="ޘ", base="t", dots_from="C", place=("same_font", "Z"))]),
    f2("NASIR3.TTF",
       maps=SWAP + SPARE_FILI + ["Z=0798", "x=07A1", "X=none", "#=none", "+=FDFD", ";=none", "\\=none"]),
    f2("NASIR4.TTF",
       maps=SWAP + SPARE_FILI + ["Z=0798", "x=07A1", "#=none", "+=FDFD", f":={EMBLEM}", "\\=none"]),
    f2("NASIR5.TTF",
       maps=SWAP + SPARE_FILI + ["Z=0798", "x=07A1", "#=none", "^=none", "+=FDFD",
                                 f":={EMBLEM}", ";=003A"],     # the emblem is on : and the colon on ;
       drop=["2030"]),
    f2("NAYAA.TTF",
       maps=SWAP + ["Z=0798", "x=07A1", "X=none", "F=none", "#=FDF2", "*=FDFD", f"&={EMBLEM}",
                    "'=003A", ":=00BD", ";=00BC", "<=00BE", "==003C", ">=003D"],  # signs one key along: colon on ',
       drop=["0161", "02C6", "02DC", "2014", "2020-2021", "203A", "2122"]),      # then 1/2 1/4 3/4 < =
    f2("NOOS.TTF", maps=["P=FDFD", "x=00D7"]),
    f2("pm_rb___.TTF", mirror=True,
       maps=["&=00D7", "`=none"],
       drop=["0152", "0160", "2013", "201A", "201E", "2020-2021", "2039"]),      # quotes and dashes on wrong signs
    f2("RADAFATI.TTF",
       maps=SWAP + ["Z=0798", "F=07A1", "X=none", "#=FDF2", "*=FDFD", f"&={EMBLEM}", ";=none", "'=none"],
       drop=["0153", "0161", "02DC", "2013-2014", "201C-201D", "2022", "203A", "2122"]),
    f2("REETHI.TTF",
       maps=["X=079F", "M=079E", "Z=0798", "x=07A1", "B=FDFD",  # ޟ on X, ޞ on M; the Bismillah on B
             "#=none", "*=none", "&=none", ";=none", "^=none", "\\=none"]),      # ^ held a second ާ
    f2("rev_arabithaana.TTF", mirror=True,
       maps=["Q=07A4", "q=FDF2",                               # ޤ and ﷲ were on each other's keys
             "M=FDFD", f"P={EMBLEM}", "\x80=FDFA", "\xa5=FD41"],   # Bismillah, emblem, ﷺ, radi allahu anhu
       drop=["00A1-00B6"]),                                    # other pictures with no character of their own
    f2("thaana-s.TTF",                                         # Akko made smaller (65% wide, 60% high, 410 lower) ...
       refit=('?:"<>_|', .65, .6, -410),                       # ... but these signs were missed: ؟ floated far above
       maps=["~=FDFD", "&=none", "^=none", "`=none"],
       build=[dict(spare="X", letter="ޘ", base="t", dots_from="C", place=("same_font", "Z"))]),   # as in Akko
    f2("THAANAB.TTF",
       maps=["C=none", "x=079D",                               # ޝ is on x; C holds a second ޗ
             "&=00D7", f"`={EMBLEM}", "~=FDFD"],
       drop=["0131"]),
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


def open_font(path, repair_cmap=False):
    """Open a font. repair_cmap: the last subtable of its character table says it is longer than the table that
    holds it (1824 bytes in 480), so nothing can read it. All its data is there; only the length is put right."""
    if not repair_cmap:
        return TTFont(path, recalcBBoxes=False)   # keep the other glyphs' stored bounds as they are
    with open(path, "rb") as f:
        data = bytearray(f.read())
    for i in range(struct.unpack(">H", data[4:6])[0]):
        tag, _, start, size = struct.unpack(">4sIII", data[12 + 16 * i:28 + 16 * i])
        if tag == b"cmap":
            count = struct.unpack(">H", data[start + 2:start + 4])[0]
            offsets = [struct.unpack(">I", data[start + 8 + 8 * j:start + 12 + 8 * j])[0] for j in range(count)]
            fmt, length = struct.unpack(">HH", data[start + max(offsets):start + max(offsets) + 4])
            if fmt != 4 or max(offsets) + length <= size:
                raise SystemExit(f"{path}: the character table is not damaged in the expected way")
            data[start + max(offsets) + 2:start + max(offsets) + 4] = struct.pack(">H", size - max(offsets))
    return TTFont(io.BytesIO(bytes(data)), recalcBBoxes=False)


def refit_glyphs(font, keys, sx, sy, dy):
    """Scale the glyphs on these keys and move them up by dy, widths included."""
    keymap, gs, glyf, hm = tu.legacy_cmap(font), font.getGlyphSet(), font["glyf"], font["hmtx"]
    fresh = {}
    for name in {keymap[ord(k)] for k in keys}:
        rec, pen = DecomposingRecordingPen(gs), TTGlyphPen(None)
        gs[name].draw(rec)
        rec.replay(TransformPen(pen, (sx, 0, 0, sy, 0, dy)))
        fresh[name] = pen.glyph()
    for name, g in fresh.items():
        glyf[name] = g
        g.recalcBounds(glyf)
        hm[name] = (round(hm[name][0] * sx), g.xMin)


def set_style_flags(font, style):
    """Bold/italic flags and weight to match the style name (Light's own weight is set by the converter)."""
    bold = style == "Bold"
    font["head"].macStyle = 1 if bold else 0
    font["OS/2"].fsSelection = 0x20 if bold else 0x40
    font["OS/2"].usWeightClass = 700 if bold else 400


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
            if any(spec.get(k) for k in ("build", "mirror", "repair_cmap", "space", "refit", "style_flags")):
                font = open_font(src, spec.get("repair_cmap"))
                if spec.get("style_flags"):
                    set_style_flags(font, NAMES[spec["file"]][1])
                if spec.get("space"):
                    glyph = tu.legacy_cmap(font)[0x20]
                    font["hmtx"][glyph] = (spec["space"], font["hmtx"][glyph][1])
                if spec.get("refit"):
                    refit_glyphs(font, *spec["refit"])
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
