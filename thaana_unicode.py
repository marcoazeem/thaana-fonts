#!/usr/bin/env python3
"""
thaana_unicode.py - make a legacy Latin-keyed Thaana font work as a Unicode Thaana font.

Old Dhivehi fonts (the "A_Faseyha" generation) keep Thaana letters on Latin keys: the
text was really "dwrivwru" and the font drew it as Thaana. Current systems type real
Unicode Thaana (U+0780-U+07B1). Those fonts have nothing at those codepoints, so the
system quietly draws the text in some other font instead.

This script writes a NEW font file in which

  * every Thaana letter and fili sits on its Unicode codepoint;
  * fili are real combining marks (zero width, GDEF mark class, GPOS mark-to-base),
    attached exactly where the legacy font drew them;
  * Latin letter keys no longer produce Thaana, so English text falls back to a
    Latin font instead of turning into Thaana letters;
  * the family name gets a suffix, so the original font can stay installed.

The source file is never modified and glyph shapes are not redrawn. The one optional
exception is --fix-outlines, for fonts whose contours overlap so that different
systems fill them differently (see the option's help).

Two key layouts are understood and detected automatically:

  accent    w=abafili  a=alifu  c=sukun   (the "A_" fonts)
  phonetic  a=abafili  w=alifu  q=sukun   (same keys as today's Thaana keyboard)

Usage:
  python3 thaana_unicode.py SRC.otf [-o OUT_DIR] [--suffix Unicode]
                            [--layout auto|accent|phonetic]
                            [--map KEY=HEX ...] [--fix-outlines]

Needs fontTools (pip install fonttools); --fix-outlines also needs skia-pathops.
Check the licence of a font before converting it: some forbid modification.
"""
import argparse
import os
import re
import sys
import unicodedata

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.misc.timeTools import timestampFromString
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable


def _table(pairs):
    return {k: int(v, 16) for k, v in (p.split(":") for p in pairs.split())}


# Latin key -> Unicode, for the two legacy layouts. Checked glyph by glyph against Faruma.
LAYOUTS = {
    "accent": {
        "letters": _table(
            "h:0780 S:0781 n:0782 r:0783 b:0784 L:0785 k:0786 a:0787 v:0788 m:0789 f:078A d:078B "
            "t:078C l:078D g:078E N:078F s:0790 D:0791 z:0792 T:0793 y:0794 p:0795 j:0796 C:0797 "
            "X:0798 H:0799 K:079A J:079B R:079C x:079D B:079E F:079F Y:07A0 Z:07A1 A:07A2 G:07A3 "
            "q:07A4 V:07A5"
        ),
        "fili": _table("w:07A6 W:07A7 i:07A8 I:07A9 u:07AA U:07AB e:07AC E:07AD o:07AE O:07AF c:07B0"),
        "extra": _table("Q:FDF2"),  # the Allah ligature
        "tell": ("w", "c", "a"),  # narrow, narrow, wide
    },
    "phonetic": {
        "letters": _table(
            "h:0780 S:0781 n:0782 r:0783 b:0784 L:0785 k:0786 w:0787 v:0788 m:0789 f:078A d:078B "
            "t:078C l:078D g:078E N:078F s:0790 D:0791 z:0792 T:0793 y:0794 p:0795 j:0796 c:0797 "
            "X:0798 H:0799 K:079A J:079B R:079C C:079D B:079E M:079F Y:07A0 Z:07A1 W:07A2 G:07A3 "
            "Q:07A4 V:07A5"
        ),
        "fili": _table("a:07A6 A:07A7 i:07A8 I:07A9 u:07AA U:07AB e:07AC E:07AD o:07AE O:07AF q:07B0"),
        "extra": _table("F:FDF2"),
        "tell": ("a", "q", "w"),
    },
}
# The Thaana keyboards type the Arabic comma, semicolon and question mark.
ARABIC_PUNCT = {0x2C: 0x60C, 0x3B: 0x61B, 0x3F: 0x61F}
THAANA = range(0x0780, 0x07B2)
NARROW = 0.09  # an advance below this share of the em counts as "no width"


def die(msg):
    sys.exit("error: " + msg)


def legacy_cmap(font):
    """The font's key -> glyph map, with symbol-encoded fonts (keys at U+F0xx) brought down to ASCII."""
    cmap = font["cmap"]
    for pid, eid in ((3, 1), (3, 10), (3, 0), (0, 3), (0, 4), (0, 0), (0, 1), (0, 2), (1, 0)):
        st = cmap.getcmap(pid, eid)
        if st is None or not st.cmap:
            continue
        m = dict(st.cmap)
        if (pid, eid) == (3, 0) and not any(0x20 <= c <= 0x7E for c in m):
            m = {c - 0xF000: g for c, g in m.items() if 0xF020 <= c <= 0xF0FF}
        if (pid, eid) == (1, 0):
            m = {c: g for c, g in m.items() if c < 0x80}  # Mac Roman: only ASCII is safe
        return m
    die("no usable character map in this font")


def bounds(glyphset, name):
    pen = BoundsPen(glyphset)
    glyphset[name].draw(pen)
    return pen.bounds


def rename_glyphs(font, ren):
    """Rename glyphs in every table that stores glyph names."""
    old = font.getGlyphOrder()
    new = [ren.get(g, g) for g in old]
    if len(set(new)) != len(new):
        die("glyph rename would create duplicate names")
    for tag in font.keys():  # decompile everything while the old names are still valid
        if tag != "GlyphOrder":
            font[tag]
    if "glyf" in font:
        glyf = font["glyf"]
        for g in old:
            glyph = glyf[g]
            if glyph.isComposite():
                for comp in glyph.components:
                    comp.glyphName = ren.get(comp.glyphName, comp.glyphName)
        glyf.glyphs = {ren.get(k, k): v for k, v in glyf.glyphs.items()}
        glyf.glyphOrder = new
    if "CFF " in font:
        top = font["CFF "].cff.topDictIndex[0]
        cs = top.CharStrings
        for g in old:
            cs[g]
        cs.charStrings = {ren.get(k, k): v for k, v in cs.charStrings.items()}
        top.charset = new
    hmtx = font["hmtx"]
    hmtx.metrics = {ren.get(k, k): v for k, v in hmtx.metrics.items()}
    if "vmtx" in font:
        font["vmtx"].metrics = {ren.get(k, k): v for k, v in font["vmtx"].metrics.items()}
    for st in font["cmap"].tables:
        st.cmap = {c: ren.get(g, g) for c, g in st.cmap.items()}
    post = font["post"]
    if getattr(post, "mapping", None):
        post.mapping = {ren.get(k, k): v for k, v in post.mapping.items() if k not in ren}
    if hasattr(post, "extraNames"):
        post.extraNames = []
    font.setGlyphOrder(new)


def redraw_cff(font, names, clean, report):
    """Re-encode CFF glyphs: always with the current hmtx width, optionally with overlaps resolved.

    clean=True reads the outline with the even-odd rule (how these fonts were drawn) and writes
    plain non-overlapping contours, so every rasteriser fills the glyph the same way.
    """
    top = font["CFF "].cff.topDictIndex[0]
    cs = top.CharStrings
    glyphset = font.getGlyphSet()
    hmtx = font["hmtx"]
    if clean:
        try:
            from pathops import FillType, Path, PathPen
        except ImportError:
            die("--fix-outlines needs skia-pathops (pip install skia-pathops)")
    fresh = {}
    for name in names:
        private = cs[name].private
        adv = hmtx[name][0]
        default_w = getattr(private, "defaultWidthX", 0)
        nominal_w = getattr(private, "nominalWidthX", 0)
        width = None if adv == default_w else adv - nominal_w
        # Without clean-up only the width changes: keep every point exactly (fractions included)
        # and write them unoptimised, since the optimiser drops collinear points and tiny curves.
        pen = T2CharStringPen(width, glyphset, roundTolerance=0.01 if clean else 0)
        if clean:
            try:
                path = Path(fillType=FillType.EVEN_ODD)
                glyphset[name].draw(PathPen(path, glyphSet=glyphset))
                path.simplify(fix_winding=True, keep_starting_points=False, clockwise=False)
                path.draw(pen)
            except Exception as exc:  # leave this glyph as it was rather than damage it
                report["outline_failures"].append(f"{name}: {type(exc).__name__}: {exc}")
                continue
        else:
            glyphset[name].draw(pen)
        fresh[name] = pen.getCharString(private=private, globalSubrs=cs[name].globalSubrs, optimize=clean)
    for name, charstring in fresh.items():
        cs[name] = charstring
    return len(fresh)


RIBBI = ("Regular", "Bold", "Italic", "Bold Italic")


def set_names(font, family, style, ps_name, version, description):
    name = font["name"]
    full = family if style == "Regular" else f"{family} {style}"
    # Regular/Bold/Italic/Bold Italic go in the basic name fields; any other style (Light) also gets
    # the typographic family/style fields, so apps that know them group it under the family name.
    ribbi = style in RIBBI
    values = {1: family if ribbi else full, 2: style if ribbi else "Regular", 3: f"{ps_name};{version}", 4: full,
              5: version, 6: ps_name, 10: description}
    if not ribbi:
        values.update({16: family, 17: style})
    name.names = [n for n in name.names if n.nameID not in values and n.nameID not in (16, 17, 18, 21, 22)]
    for name_id, text in values.items():
        name.setName(text, name_id, 3, 1, 0x409)
        # the old Mac records are Mac Roman: drop what it can't hold (some fonts carry stray symbols)
        name.setName(text.encode("mac_roman", "ignore").decode("mac_roman"), name_id, 1, 0, 0)
    if "CFF " in font:
        cff = font["CFF "].cff
        cff.fontNames[0] = ps_name
        top = cff.topDictIndex[0]
        top.FullName = full
        top.FamilyName = family


def convert(src, out_dir, layout_name="auto", suffix="Unicode", extra_maps=(), fix_outlines=False, family=None,
            style=None, notes=(), wide_fili=0.0, drop=()):
    font = TTFont(src)
    if "glyf" in font:
        # Keep the stored glyph bounds and side bearings byte-for-byte. Several of these fonts have
        # stale values there; "correcting" them would shift glyphs in rasterisers that rely on them.
        font = TTFont(src, recalcBBoxes=False)
    report = {"source": src, "dropped_keys": [], "missing_keys": [], "outline_failures": [], "notes": []}
    keymap = legacy_cmap(font)
    if any(c in THAANA for c in keymap):
        die(f"{os.path.basename(src)} already has Unicode Thaana; nothing to convert")
    glyphset = font.getGlyphSet()
    hmtx = font["hmtx"]
    upm = font["head"].unitsPerEm

    def empty(g):
        return bounds(glyphset, g) is None

    def narrow(key):
        g = keymap.get(ord(key))
        return g is not None and abs(hmtx[g][0]) <= upm * NARROW and not empty(g)

    if layout_name == "auto":
        hits = [n for n, l in LAYOUTS.items() if narrow(l["tell"][0]) and narrow(l["tell"][1]) and not narrow(l["tell"][2])]
        if len(hits) != 1:
            die("could not tell the key layout apart; this font may use spacing fili. Pass --layout to force it.")
        layout_name = hits[0]
    layout = LAYOUTS[layout_name]
    report["layout"] = layout_name

    # ---- new character map --------------------------------------------------------
    new_cmap = {}
    marks = {}  # glyph -> advance it had in the legacy font
    for key, cp in layout["fili"].items():
        g = keymap.get(ord(key))
        if g is None or empty(g):
            report["missing_keys"].append(f"{key} (U+{cp:04X})")
            continue
        # (wide_fili: a share of the em a fili may still be given as extra room after its letter, for
        # fonts that do that on purpose; the room is kept, see the mark feature below)
        if not narrow(key) and not (wide_fili and 0 <= hmtx[g][0] <= font["head"].unitsPerEm * wide_fili):
            die(f"fili key '{key}' has a real advance width ({hmtx[g][0]}); this font is not built the usual way")
        new_cmap[cp] = g
        marks[g] = hmtx[g][0]
    wanted = dict(layout["letters"])
    wanted.update(layout["extra"])
    moved = set()  # keys given with --map: they are moved, never also kept on their own key
    for spec in extra_maps:
        key, hexcp = spec[:1], spec[2:] if spec[1:2] == "=" else ""   # not partition: the key can be = itself
        if len(key) != 1 or not (hexcp.lower() == "none" or re.fullmatch(r"[0-9A-Fa-f]{4,6}", hexcp)):
            die(f"bad --map value {spec!r}; expected KEY=HEX such as P=FDFD, or KEY=none")
        moved.add(ord(key))
        if hexcp.lower() == "none":
            wanted.pop(key, None)  # glyph stays in the font without a codepoint
        else:
            wanted[key] = int(hexcp, 16)
    for key, cp in wanted.items():
        g = keymap.get(ord(key))
        if g is None or empty(g):
            report["missing_keys"].append(f"{key} (U+{cp:04X})")
            continue
        if g in marks:
            die(f"key '{key}' shares a glyph with a fili")
        new_cmap[cp] = g
    letter_keys = set(range(0x41, 0x5B)) | set(range(0x61, 0x7B))
    explicit = {ord(k) for k in list(wanted) + list(layout["fili"])}
    # drop: ranges such as "0080-00FF" - characters the old font used for things other than themselves
    # (a second set of Thaana letters on Latin-1, say), left out so typing them doesn't show a Thaana letter
    dropped = set()
    for r in drop:
        a, _, b = r.partition("-")
        dropped.update(range(int(a, 16), int(b or a, 16) + 1))
    for cp, g in sorted(keymap.items()):
        if cp in dropped:
            continue
        if cp in letter_keys:
            if cp not in explicit and not empty(g):
                report["dropped_keys"].append(chr(cp))
            continue
        if cp < 0x20 or 0x7F <= cp <= 0x9F or 0xE000 <= cp <= 0xF8FF or cp in moved:
            continue
        if cp > 0x7E and empty(g) and unicodedata.category(chr(cp)) != "Zs" and cp != 0xAD:
            continue  # blank filler glyph: let another font draw this character
        new_cmap.setdefault(cp, g)
    for latin, arabic in ARABIC_PUNCT.items():
        if latin in new_cmap:
            new_cmap.setdefault(arabic, new_cmap[latin])
    if 0x20 in new_cmap:
        new_cmap.setdefault(0xA0, new_cmap[0x20])

    # ---- glyph names --------------------------------------------------------------
    by_glyph = {}
    for cp, g in new_cmap.items():
        by_glyph.setdefault(g, []).append(cp)
    taken = set(font.getGlyphOrder())
    ren = {}

    def claim(glyph, want):
        name, n = want, 1
        while name in taken and name != glyph:
            name, n = f"{want}.{n}", n + 1
        if name != glyph:
            ren[glyph] = name
            taken.add(name)

    for g, cps in by_glyph.items():
        if min(cps) >= 0x600:  # a glyph that is now only Thaana / Arabic
            claim(g, f"uni{min(cps):04X}")
    for cp in sorted(letter_keys):
        g = keymap.get(cp)
        if g is not None and g not in by_glyph and g not in ren and not empty(g):
            claim(g, f"{g}.legacy")  # unencoded leftover: no longer pretend to be a Latin letter
    rename_glyphs(font, ren)
    new_cmap = {cp: ren.get(g, g) for cp, g in new_cmap.items()}
    marks = {ren.get(g, g): adv for g, adv in marks.items()}
    hmtx = font["hmtx"]

    # ---- marks: zero width ----------------------------------------------------------
    for g in marks:
        hmtx.metrics[g] = (0, hmtx.metrics[g][1])
    for tag in ("hdmx", "LTSH", "VDMX", "kern"):  # device-metric caches and LTR-era kerning: stale now
        if tag in font:
            del font[tag]
            report["notes"].append(f"removed stale '{tag}' table")
    if "CFF " in font:
        todo = list(font.getGlyphOrder()) if fix_outlines else [g for g, adv in marks.items() if adv != 0]
        report["glyphs_reencoded"] = redraw_cff(font, todo, fix_outlines, report)
    elif fix_outlines:
        die("--fix-outlines is only implemented for CFF (.otf) fonts")

    # ---- cmap -----------------------------------------------------------------------
    cmap = font["cmap"]
    cmap.tables = []
    for pid, eid in ((0, 3), (3, 1)):
        st = CmapSubtable.newSubtable(4)
        st.platformID, st.platEncID, st.language, st.cmap = pid, eid, 0, dict(new_cmap)
        cmap.tables.append(st)

    # ---- GDEF + GPOS ----------------------------------------------------------------
    glyphset = font.getGlyphSet()
    bases = [g for cp, g in sorted(new_cmap.items()) if cp in THAANA and g not in marks]
    others = sorted({g for g in new_cmap.values() if g not in marks and bounds(glyphset, g) is not None})
    esc = lambda g: "\\" + g
    fea = ["languagesystem DFLT dflt;", "languagesystem thaa dflt;"]
    # The legacy font drew a fili at the origin of the letter it sits on, so both anchors are the
    # origin. Some fonts gave every fili a small advance (about 5% of the em): right to left, that
    # put the fili that far left of its letter and made the pair that much wider. Both are kept:
    # the anchor carries the offset, and a pair adjustment gives the letter the extra room.
    fea += [f"markClass {esc(g)} <anchor {adv} 0> @FILI;" for g, adv in marks.items()]
    fea.append("feature mark {")
    spaced = sorted({adv for adv in marks.values() if adv})
    if spaced and bases:
        # Must run before the attachment below: CoreText attaches a mark to wherever its letter
        # stands at that moment and does not move it again when the letter is shifted later.
        fea.append("  lookup filiroom {")
        for adv in spaced:
            group = " ".join(esc(g) for g, a in marks.items() if a == adv)
            fea.append(f"    pos [{' '.join(map(esc, bases))}] [{group}] <{adv} 0 {adv} 0>;")
        fea.append("  } filiroom;")
    fea.append("  lookup fili {")
    fea += [f"    pos base {esc(g)} <anchor 0 0> mark @FILI;" for g in bases]
    fea.append("  } fili;\n} mark;")
    fea.append(
        "table GDEF {\n  GlyphClassDef [%s], , [%s], ;\n} GDEF;"
        % (" ".join(map(esc, others)), " ".join(map(esc, marks)))
    )
    addOpenTypeFeaturesFromString(font, "\n".join(fea))

    # ---- OS/2, names ----------------------------------------------------------------
    os2 = font["OS/2"]
    if os2.version < 1:
        os2.version, os2.ulCodePageRange1, os2.ulCodePageRange2 = 1, 1, 0
    os2.ulUnicodeRange3 |= 1 << (72 - 64)  # Thaana
    os2.ulUnicodeRange1 |= 1  # Basic Latin: digits and punctuation
    os2.usFirstCharIndex = min(new_cmap)
    os2.usLastCharIndex = min(max(new_cmap), 0xFFFF)
    os2.fsSelection = (os2.fsSelection & ~0x21) | 0x40 if not (font["head"].macStyle & 1) else os2.fsSelection
    names = font["name"]
    old_family = " ".join((names.getDebugName(16) or names.getDebugName(1) or "Thaana").split())
    old_version = (names.getDebugName(5) or "").strip()
    family = family or f"{old_family} {suffix}"
    style = style or ("Bold" if font["head"].macStyle & 1 else "Regular")
    ps_name = re.sub(r"[^A-Za-z0-9_-]", "", family) + "-" + style.replace(" ", "")
    weight = {"Thin": 100, "ExtraLight": 200, "Light": 300, "Medium": 500, "SemiBold": 600, "ExtraBold": 800, "Black": 900}
    if style in weight:
        font["OS/2"].usWeightClass = weight[style]
    done = ["the encoding and mark positioning were added"]
    if fix_outlines:
        done.append("overlapping outlines were redrawn as clean shapes")
    set_names(
        font,
        family,
        style,
        ps_name,
        "Version 1.000",
        f"Unicode Thaana conversion of the legacy font '{old_family}'"
        + (f" ({old_version})" if old_version else "")
        + ". Letter shapes are the original designer's; " + "; ".join(done) + "."
        + "".join(" " + n for n in notes),
    )

    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, ps_name + os.path.splitext(src)[1].lower())
    # a fixed "modified" date (the day these were first converted, as in the site's zip): the same
    # input always gives the same file
    font["head"].modified = timestampFromString("Mon Dec 21 00:00:00 2026")
    font.recalcTimestamp = False
    font.save(dst)
    report.update(
        output=dst,
        family=family,
        thaana=sorted(cp for cp in new_cmap if cp in THAANA),
        missing_thaana=[f"U+{cp:04X}" for cp in THAANA if cp not in new_cmap],
        codepoints=len(new_cmap),
        marks=len(marks),
        renamed=len(ren),
    )
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fonts", nargs="+", help="legacy .ttf/.otf files")
    ap.add_argument("-o", "--out", default="converted", help="output folder (default: ./converted)")
    ap.add_argument("--layout", choices=["auto", "accent", "phonetic"], default="auto")
    ap.add_argument("--suffix", default="Unicode", help="added to the family name (default: Unicode)")
    ap.add_argument("--family", help="exact family name to use instead of '<original> <suffix>'")
    ap.add_argument("--map", action="append", default=[], metavar="KEY=HEX",
                    help="map one more legacy key to a codepoint, e.g. --map P=FDFD (repeatable)")
    ap.add_argument("--fix-outlines", action="store_true",
                    help="CFF fonts only: rewrite overlapping contours as plain shapes, reading them with the "
                         "even-odd rule. Use it when letters come out hollow on one system and solid on another.")
    args = ap.parse_args()
    for src in args.fonts:
        r = convert(src, args.out, args.layout, args.suffix, args.map, args.fix_outlines, args.family)
        print(f"{os.path.basename(src)}  ->  {r['output']}")
        print(f"   family '{r['family']}', {r['layout']} layout, {len(r['thaana'])} Thaana codepoints, "
              f"{r['marks']} fili as marks, {r['codepoints']} codepoints in all")
        if r["missing_thaana"]:
            print("   not in this font:", " ".join(r["missing_thaana"]))
        if r["dropped_keys"]:
            print("   legacy keys left unmapped (glyph kept, no codepoint):", " ".join(r["dropped_keys"]))
        if r.get("glyphs_reencoded"):
            print(f"   {r['glyphs_reencoded']} glyph outlines re-encoded")
        for line in r["outline_failures"]:
            print("   outline NOT cleaned:", line)
        for line in r["notes"]:
            print("   note:", line)


if __name__ == "__main__":
    main()
