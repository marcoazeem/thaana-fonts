"""Blueprint-style figures for the page, drawn from the real font files (no hand-drawn copies).

Seven 4:3 plates, one per step of the "Why they were converted" tour; the pinned stage shows one at
a time and they trace themselves in (lines carry pathLength="1" for that). Each is an inline SVG in
the page's ink, so it uses the page's fonts and colours. build.py puts them into public/index.html
between <!-- fig:NAME --> and <!-- /fig:NAME -->. Needs fontTools and uharfbuzz.
"""
import html
import os
import sys

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
CONVERTED = os.path.join(HERE, "..", "converted")
ORIGINALS = os.path.join(HERE, "..", "all_fonts")
sys.path.insert(0, os.path.join(HERE, ".."))
import convert_all  # noqa: E402  (shape grouping: which contours are a letter's dots)

W, H = 800, 600
L = ' pathLength="1"'  # traced in when the plate comes up


def num(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def esc(s):
    return html.escape(str(s), quote=True)


class Font:
    def __init__(self, path):
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.cmap = self.tt.getBestCmap()
        self.upm = self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(open(path, "rb").read()))

    def g(self, ch):
        return self.cmap[ord(ch)]

    def adv(self, g):
        return self.tt["hmtx"][g][0]

    def bounds(self, g):
        p = BoundsPen(self.gs)
        self.gs[g].draw(p)
        return p.bounds

    def d(self, g, x, y, s):
        """SVG path data: the glyph with its origin at (x, y), s pixels per font unit, y up."""
        pen = SVGPathPen(self.gs, ntos=num)
        self.gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
        return pen.getCommands()

    def d_contours(self, contours, x, y, s):
        pen = SVGPathPen(None, ntos=num)
        tp = TransformPen(pen, (s, 0, 0, -s, x, y))
        for c in contours:
            for op, args in c:
                getattr(tp, op)(*args)
        return pen.getCommands()

    def nodes(self, g, x, y, s):
        """On-curve points, off-curve points and handle lines, in SVG coordinates."""
        rec = DecomposingRecordingPen(self.gs)
        self.gs[g].draw(rec)
        P = lambda p: (x + p[0] * s, y - p[1] * s)
        on, off, handles, last = [], [], [], None
        for op, args in rec.value:
            if op in ("moveTo", "lineTo"):
                last = P(args[0]); on.append(last)
            elif op == "curveTo":
                c1, c2, e = map(P, args)
                off += [c1, c2]; handles += [(last, c1), (c2, e)]; on.append(e); last = e
            elif op == "qCurveTo" and args[-1] is not None:
                pts = list(map(P, args))
                off += pts[:-1]
                if len(pts) > 1:
                    handles += [(last, pts[0]), (pts[-2], pts[-1])]
                on.append(pts[-1]); last = pts[-1]
        return on, off, handles

    def shape(self, text, direction=None):
        """(glyph, x, y) per glyph in visual order, in font units, and the total advance."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        if direction:
            buf.direction = direction
        hb.shape(self.hb, buf)
        order = self.tt.getGlyphOrder()
        x, out = 0, []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((order[info.codepoint], x + pos.x_offset, pos.y_offset))
            x += pos.x_advance
        return out, x

    def run_bounds(self, run):
        boxes = [(gx + b[0], gy + b[1], gx + b[2], gy + b[3]) for g, gx, gy in run if (b := self.bounds(g))]
        return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def fit_box(b, bx, by, bw, bh, align="center"):
    """Origin and scale that put font-unit box b inside an SVG box (y down; origin on the baseline)."""
    s = min(bw / (b[2] - b[0]), bh / (b[3] - b[1]))
    x = {"center": bx + (bw - (b[2] - b[0]) * s) / 2, "right": bx + bw - (b[2] - b[0]) * s, "left": bx}[align] - b[0] * s
    y = by + (bh - (b[3] - b[1]) * s) / 2 + b[3] * s
    return x, y, s


def fit(font, g, bx, by, bw, bh, align="center"):
    return fit_box(font.bounds(g), bx, by, bw, bh, align)


def glyph(font, g, x, y, s, cls="glyph"):
    return f'<path class="{cls}"{L} d="{font.d(g, x, y, s)}"/>'


def run_svg(font, run, x, y, s, cls="glyph solid"):
    return "".join(glyph(font, g, x + gx * s, y - gy * s, s, cls) for g, gx, gy in run)


def nodes_svg(font, g, x, y, s):
    on, off, handles = font.nodes(g, x, y, s)
    out = ['<g class="handles">'] + [f'<path d="M{num(a[0])} {num(a[1])}L{num(b[0])} {num(b[1])}"/>' for a, b in handles if a and b] + ["</g>"]
    out += ['<g class="on">'] + [f'<rect x="{num(px - 2.6)}" y="{num(py - 2.6)}" width="5.2" height="5.2"/>' for px, py in on] + ["</g>"]
    out += ['<g class="off">'] + [f'<circle cx="{num(px)}" cy="{num(py)}" r="2.1"/>' for px, py in off] + ["</g>"]
    return "".join(out)


def label(x, y, text, anchor="start", cls="lbl"):
    return f'<text x="{num(x)}" y="{num(y)}" text-anchor="{anchor}" class="{cls}">{esc(text)}</text>'


def leader(x1, y1, x2, y2):
    return f'<path class="leader"{L} d="M{num(x1)} {num(y1)}L{num(x2)} {num(y2)}"/><circle class="dot" cx="{num(x1)}" cy="{num(y1)}" r="2.4"/>'


def flow(fid, d, both=False):
    start = f' marker-start="url(#{fid}-a)"' if both else ""
    return f'<path class="flow"{L} d="{d}"{start} marker-end="url(#{fid}-a)"/>'


def dim(fid, x1, x2, y, text, tick=10):
    return (f'<g class="dim"><path d="M{num(x1)} {num(y - tick)}V{num(y + tick)}M{num(x2)} {num(y - tick)}V{num(y + tick)}"/>'
            f'<path{L} d="M{num(x1 + 1)} {num(y)}H{num(x2 - 1)}" marker-start="url(#{fid}-a)" marker-end="url(#{fid}-a)"/></g>'
            + label((x1 + x2) / 2, y - 9, text, "middle"))


def ring(cx, cy, r):
    return f'<circle class="ring"{L} cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}"/>'


def heading(title, sub):
    return label(36, 52, title, cls="lbl strong") + label(36, 70, sub)


def title_block(n, title):
    w = 300
    x, y = W - w - 20, H - 50
    return (f'<g class="tblock"><rect{L} x="{x}" y="{y}" width="{w}" height="32"/>'
            f'<path d="M{x + 64} {y}V{y + 32}"/></g>'
            + label(x + 12, y + 20, f"fig. {n}", cls="lbl strong") + label(x + 76, y + 20, title))


def svg(fid, body, title):
    defs = (f'<defs><pattern id="{fid}-grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" class="grid"/></pattern>'
            f'<pattern id="{fid}-grid5" width="100" height="100" patternUnits="userSpaceOnUse"><path d="M100 0H0V100" class="grid major"/></pattern>'
            f'<marker id="{fid}-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0 1.5 9 5 0 8.5" class="head"/></marker></defs>')
    return (f'<svg class="bp" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}" xmlns="http://www.w3.org/2000/svg">'
            f'<title>{esc(title)}</title>{defs}<rect width="{W}" height="{H}" fill="url(#{fid}-grid)"/>'
            f'<rect width="{W}" height="{H}" fill="url(#{fid}-grid5)"/>{body}</svg>')


def athu():
    return Font(os.path.join(CONVERTED, "AthuCasual-Regular.otf"))


# ── 1. what the key stored, before and now ───────────────────────────────────────────────────────
def fig_keys():
    fid, f = "f1", athu()
    g = f.g("ހ")
    body = [heading("the key, the text, the letter", "same key, different text underneath")]
    rows = [("before", "h", "u+0068", "english letter", "old font: ހ", "other fonts: “h”"),
            ("now", "ހ", "u+0780", "thaana letter", "any font: ހ", "the same everywhere")]
    for i, (tag, stored, code, kind, seen, note) in enumerate(rows):
        y = 140 + i * 210
        body.append(label(40, y - 22, tag, cls="lbl strong"))
        body.append(f'<g class="key"><rect{L} x="40" y="{y}" width="72" height="72" rx="10"/><rect x="47" y="{y + 5}" width="58" height="56" rx="7" class="cap"/></g>')
        body.append(f'<text x="76" y="{y + 44}" text-anchor="middle" class="keych">h</text>')
        body.append(label(76, y + 98, "key", "middle"))
        body.append(flow(fid, f"M124 {y + 36}H176"))
        body.append(f'<rect class="frame"{L} x="190" y="{y - 8}" width="222" height="96"/>')
        body.append(label(204, y + 10, "text stored"))
        if stored == "h":
            body.append(f'<text x="212" y="{y + 70}" class="stored">h</text>')
        else:
            gx, gy, gs = fit(f, g, 204, y + 26, 54, 48)
            body.append(glyph(f, g, gx, gy, gs, "glyph solid"))
        body.append(label(282, y + 52, code, cls="lbl strong"))
        body.append(label(282, y + 70, kind))
        body.append(flow(fid, f"M424 {y + 36}H476"))
        body.append(f'<rect class="frame"{L} x="490" y="{y - 8}" width="270" height="96"/>')
        body.append(label(504, y + 10, "what you see"))
        body.append(label(504, y + 52, seen, cls="lbl strong"))
        body.append(label(504, y + 70, note))
        gx, gy, gs = fit(f, g, 650, y + 14, 96, 66, "right")
        body.append(glyph(f, g, gx, gy, gs, "glyph solid"))
    body.append(title_block(1, "how the old fonts worked"))
    return svg(fid, "".join(body), "Before: the h key stored the English letter h, and only the old font drew ހ for it. Now: the key stores the Thaana letter ހ itself, and any font draws it.")


# ── 2. the old font today: empty boxes ──────────────────────────────────────────────────────────
def fig_boxes():
    fid = "f2"
    word = "ދަރިވަރު"
    body = [heading("the old font, today", "it has no thaana in it")]
    bw, gap, right, y = 60, 12, 760, 118
    for j, ch in enumerate(word):
        x = right - (j + 1) * bw - j * gap          # right to left, as the text runs
        cp = f"{ord(ch):04X}"
        body.append(f'<rect class="tofu"{L} x="{x}" y="{y}" width="{bw}" height="84"/>')
        body.append(f'<text x="{x + bw / 2}" y="{y + 38}" text-anchor="middle" class="hex">{cp[:2]}</text>')
        body.append(f'<text x="{x + bw / 2}" y="{y + 60}" text-anchor="middle" class="hex">{cp[2:]}</text>')
    body.append(label(right, y + 118, "eight characters, nothing to draw them with: boxes", "end"))
    body.append(label(right, y + 136, "(or the device quietly picks another font)", "end"))
    body.append('<path class="sep" d="M36 300H764"/>')
    body.append(label(36, 340, "converted", cls="lbl strong"))
    body.append(label(36, 358, "haleem uivashaa"))
    f = Font(os.path.join(CONVERTED, "HaleemUivashaa-Regular.otf"))
    run, _ = f.shape(word)
    x, yb, s = fit_box(f.run_bounds(run), 230, 360, 530, 150, "right")
    body.append(run_svg(f, run, x, yb, s, "glyph solid"))
    body.append(title_block(2, "why they stopped working"))
    return svg(fid, "".join(body), "The word ދަރިވަރު in an old font today: eight empty boxes, one per character. In the converted Haleem Uivashaa it draws properly.")


# ── 3. one letter and its fili, as the converted font builds them ──────────────────────────────
def fig_anatomy():
    fid, f = "f3", athu()
    s, base_y = 0.36, 352
    asc, desc = f.tt["OS/2"].sTypoAscender, -abs(f.tt["OS/2"].sTypoDescender)
    run, total = f.shape("ހަ")
    x0 = (W - total * s) / 2 + 40
    body = [heading("one letter, one fili", "athu casual · ހަ · drawn from the file")]
    for val, name in ((asc, "ascender"), (0, "baseline"), (desc, "descender")):
        yy = base_y - val * s
        body.append(f'<path class="{"base" if val == 0 else "guide"}" d="M0 {num(yy)}H{W}"/>')
        body.append(label(W - 14, yy - 7, f"{name} {val}", "end"))
    letter = next(r for r in run if r[0] == f.g("ހ"))
    mark = next(r for r in run if r[0] == f.g("ަ"))
    for g, gx, gy in run:
        body.append(glyph(f, g, x0 + gx * s, base_y - gy * s, s))
    for g, gx, gy in run:
        body.append(nodes_svg(f, g, x0 + gx * s, base_y - gy * s, s))
    lx, adv = x0 + letter[1] * s, f.adv(letter[0])
    body.append(f'<rect class="box" x="{num(lx)}" y="{num(base_y - asc * s)}" width="{num(adv * s)}" height="{num((asc - desc) * s)}"/>')
    body.append(dim(fid, lx, lx + adv * s, base_y - desc * s + 34, f"advance {adv}"))
    body.append(f'<g class="anchor"><circle cx="{num(lx)}" cy="{base_y}" r="9"/><path d="M{num(lx - 16)} {base_y}H{num(lx + 16)}M{num(lx)} {base_y - 16}V{base_y + 16}"/></g>')
    body.append(leader(lx - 6, base_y + 6, 96, base_y + 70))
    body.append(label(96, base_y + 88, "anchor 0, 0", cls="lbl strong"))
    body.append(label(96, base_y + 106, "the fili attaches here"))
    mb = f.bounds(mark[0])
    mx, my = x0 + mark[1] * s + (mb[0] + mb[2]) / 2 * s, base_y - mb[3] * s
    body.append(leader(mx, my, mx - 150, 112))
    body.append(label(mx - 156, 112, "fili · u+07a6 · width 0", "end", "lbl strong"))
    body.append(label(mx - 156, 130, "a mark, not a letter", "end"))
    lb = f.bounds(letter[0])
    hx, hy = lx + lb[2] * s - 8, base_y - lb[3] * s + 8
    body.append(leader(hx, hy, W - 110, base_y - 128))
    body.append(label(W - 14, base_y - 146, "ހ · u+0780", "end", "lbl strong"))
    body.append(label(W - 14, base_y - 128, "the letter", "end"))
    body.append(title_block(3, "what the conversion does"))
    return svg(fid, "".join(body), "Construction drawing of the letter ހ with the vowel sign ަ in Athu Casual: outline points, baseline, advance width and the anchor where the vowel sign attaches.")


# ── 4. letters on the wrong keys ─────────────────────────────────────────────────────────────────
def fig_swap():
    fid = "f4"
    k = Font(os.path.join(CONVERTED, "Koagannu-Regular.ttf"))
    body = [heading("koagannu", "two letters had come out on each other's keys")]
    items = (("ޘ", "u+0798", "three dots above", "was on key y", 120), ("ޠ", "u+07a0", "dot below", "was on key x", 470))
    for j, (ch, code, where, was, bx) in enumerate(items):
        g = k.g(ch)
        gx, gy, gs = fit(k, g, bx, 196, 210, 250)          # below the heading, with room for labels above and below
        b = k.bounds(g)
        cxg = gx + (b[0] + b[2]) / 2 * gs
        body.append(glyph(k, g, gx, gy, gs))
        _, dots = convert_all._body_and_dots(k.tt, g)
        db = convert_all._union([d["box"] for d in dots])
        cx, cy = gx + (db[0] + db[2]) / 2 * gs, gy - (db[1] + db[3]) / 2 * gs
        r = max(db[2] - db[0], db[3] - db[1]) * gs / 2 + 10
        body.append(ring(cx, cy, r))
        if j == 0:   # labels above the first letter, below the second
            body.append(leader(cx, cy - r, cxg, 166))
            body += [label(cxg, 118, f"{ch} {code}", "middle", "lbl strong"), label(cxg, 136, where, "middle"), label(cxg, 154, was, "middle")]
        else:
            body.append(leader(cx, cy + r, cxg, 472))
            body += [label(cxg, 490, f"{ch} {code}", "middle", "lbl strong"), label(cxg, 508, where, "middle"), label(cxg, 526, was, "middle")]
    body.append(flow(fid, "M352 326H440", both=True))
    body.append(label(396, 312, "swapped back", "middle"))
    body.append(title_block(4, "letters on the wrong keys"))
    return svg(fid, "".join(body), "Koagannu: ޘ (three dots above) had been on key Y and ޠ (dot below) on key X; both were put back on the right characters.")


# ── 5. a missing letter, built from the font's own parts ────────────────────────────────────────
def fig_built():
    fid = "f5"
    n = Font(os.path.join(CONVERTED, "Nasr-Light.otf"))
    body = [heading("nasr", "ޘ and ޟ were missing; built from its own letters")]
    t, t2 = n.g("ތ"), n.g("ޘ")
    gx, gy, s = fit(n, t2, 60, 160, 300, 300, "left")
    tb = n.bounds(t)
    body.append(glyph(n, t, gx, gy, s))
    _, dots = convert_all._body_and_dots(n.tt, n.g("ޝ"))
    _, placed = convert_all._body_and_dots(n.tt, t2)
    sb = convert_all._union([d["box"] for d in dots])
    pb = convert_all._union([d["box"] for d in placed])
    lift = 70
    dx, dy = gx + (pb[0] - sb[0]) * s + 60, gy - (pb[1] - sb[1]) * s - lift
    body.append(f'<path class="glyph ghost" d="{n.d_contours([c for d in dots for c in d["contours"]], dx, dy, s)}"/>')
    body.append(f'<path class="glyph dashed" d="{n.d_contours([c for d in placed for c in d["contours"]], gx, gy, s)}"/>')
    gcx, gcy = dx + (sb[0] + sb[2]) / 2 * s, dy - sb[1] * s + 6
    tcx, tcy = gx + (pb[0] + pb[2]) / 2 * s, gy - pb[3] * s - 8
    body.append(flow(fid, f"M{num(gcx)} {num(gcy)}L{num(tcx + 8)} {num(tcy)}"))
    body.append(label(dx + sb[2] * s + 14, dy - (sb[1] + sb[3]) / 2 * s + 4, "the dots of its ޝ"))
    body.append(label(gx + (tb[0] + tb[2]) / 2 * s, 512, "its own ތ + dots", "middle", "lbl strong"))
    rx, ry, rs = fit(n, t2, 470, 160, 280, 300, "right")
    b2 = n.bounds(t2)
    body.append(glyph(n, t2, rx, ry, rs, "glyph solid"))
    body.append(flow(fid, f"M{num(gx + tb[2] * s + 20)} {num(gy - 80)}H{num(rx + b2[0] * rs - 20)}"))
    body.append(label(rx + (b2[0] + b2[2]) / 2 * rs, 512, "= ޘ u+0798", "middle", "lbl strong"))
    body.append(title_block(5, "a missing letter, built"))
    return svg(fid, "".join(body), "Nasr had no ޘ: it was built from Nasr's own ތ and the three dots of its own ޝ.")


# ── 6. overlapping outlines, cleaned ─────────────────────────────────────────────────────────────
def fig_clean():
    fid = "f6"
    old = Font(os.path.join(ORIGINALS, "et", "A_Haleem_Uivashaa.otf"))
    new = Font(os.path.join(CONVERTED, "HaleemUivashaa-Regular.otf"))
    og, ng = old.cmap[ord("v")], new.g("ވ")
    body = [heading("haleem uivashaa · ވ", "the same shape, drawn two ways")]
    ox, oy, s = fit(old, og, 50, 150, 300, 300)
    ob = old.bounds(og)
    body.append(glyph(old, og, ox, oy, s, "glyph wire"))
    nx = ox + 400
    body.append(glyph(new, ng, nx, oy, s, "glyph solid"))
    body.append(flow(fid, f"M{num(ox + ob[2] * s + 20)} {num(oy - 60)}H{num(nx + ob[0] * s - 20)}"))
    for x, a1, a2 in ((ox, "overlapping outlines", "solid or hollow, by system"), (nx, "one clean outline", "the same everywhere")):
        cx = x + (ob[0] + ob[2]) / 2 * s
        body += [label(cx, 494, a1, "middle", "lbl strong"), label(cx, 512, a2, "middle")]
    body.append(title_block(7, "overlaps cleaned"))
    return svg(fid, "".join(body), "Haleem Uivashaa: overlapping outlines that filled differently on different systems, redrawn as one clean outline.")


# ── 7. old and new, measured ─────────────────────────────────────────────────────────────────────
def fig_test():
    fid = "f7"
    old = Font(os.path.join(ORIGINALS, "et", "A_Lakudi.otf"))
    new = Font(os.path.join(CONVERTED, "Lakudi-Regular.otf"))
    r_old, w_old = old.shape("hwSi n", "rtl")      # the old font, typed the old way, right to left
    r_new, w_new = new.shape("ހަށި ނ")
    body = [heading("lakudi · ހަށި ނ", "the same line in the old font and the new one")]
    s = 0.3
    x0 = (W - max(w_old, w_new) * s) / 2 + 20
    for run, width, f, by, tag, how in ((r_old, w_old, old, 230, "old", "typed as “hwSi n”"),
                                        (r_new, w_new, new, 410, "converted", "typed in thaana")):
        body.append(label(36, by - 60, tag, cls="lbl strong"))
        body.append(label(36, by - 42, how))
        body.append(f'<path class="base" d="M{num(x0 - 20)} {by}H{num(x0 + width * s + 20)}"/>')
        body.append(run_svg(f, run, x0, by, s, "glyph solid"))
        body.append(dim(fid, x0, x0 + width * s, by + 34, f"{width} units"))
    for gx in sorted({round(gx) for _, gx, _ in r_new}):   # glyph by glyph, the two lines line up
        body.append(f'<path class="guide" d="M{num(x0 + gx * s)} 120V470"/>')
    body.append(label(W - 36, 500, f"difference: {abs(w_old - w_new)} units", "end", "lbl strong"))
    body.append(title_block(8, "tested against the old font"))
    return svg(fid, "".join(body), f"Lakudi: the same line in the old font ({w_old} units wide) and the converted one ({w_new} units wide), with every glyph in the same place.")


# ── 8. drawn back to front: the RVS fonts ─────────────────────────────────────────────────────────
def fig_mirror():
    fid = "f8"
    old = Font(os.path.join(ORIGINALS, "extra", "AKURH2RV.ttf"))
    new = Font(os.path.join(CONVERTED, "Akuru-Bold.ttf"))
    r_old, _ = old.shape("divehi basq", "ltr")       # typed the old way, in a left-to-right program
    r_new, _ = new.shape("ދިވެހި ބަސް")
    b_old, b_new = old.run_bounds(r_old), new.run_bounds(r_new)
    union = (min(b_old[0], b_new[0]), min(b_old[1], b_new[1]), max(b_old[2], b_new[2]), max(b_old[3], b_new[3]))
    bx, bw, bh = 300, W - 336, 130
    axis = bx + bw / 2
    s_ = fit_box(union, bx, 0, bw, bh)[2]            # one scale for both rows
    body = [heading("akuru", "drawn mirrored for left-to-right programs, then printed flipped")]
    body.append(f'<path class="guide" d="M{num(axis)} 112V496"/>')
    body.append(label(axis, 104, "mirror axis", "middle"))
    for run, f, b, top, tag, how in ((r_old, old, b_old, 128, "original, as typed", "a mirror image of the words"),
                                     (r_new, new, b_new, 352, "converted", "flipped back, right to left")):
        x = axis - (b[0] + b[2]) / 2 * s_
        y = top + (bh - (union[3] - union[1]) * s_) / 2 + union[3] * s_
        body.append(label(36, y - 18, tag, cls="lbl strong"))
        body.append(label(36, y, how))
        body.append(f'<path class="base" d="M{bx - 10} {num(y)}H{W - 36}"/>')
        body.append(run_svg(f, run, x, y, s_, "glyph solid"))
    body.append(flow(fid, f"M{num(axis - 46)} 312H{num(axis + 46)}", both=True))
    body.append(label(axis + 58, 316, "flipped"))
    body.append(title_block(6, "drawn back to front"))
    return svg(fid, "".join(body), "Akuru: the words ދިވެހި ބަސް typed in the original, which come out as a mirror image, and in the converted font, flipped back to read right to left.")

# ── hero: the word ތާނަ ("thaana") drawn from each font's file, on a drafting grid ─────────────────
HERO_WORD = "ތާނަ"


def fig_hero_one(path, family, n):
    fid = f"h{n}"
    f = Font(path)
    run, total = f.shape(HERO_WORD)
    b = f.run_bounds(run)
    x, y, s = fit_box(b, 116, 120, 530, 300, "center")   # clear columns either side for the labels
    body = [label(36, 52, family, cls="lbl strong"), label(36, 70, "ތާނަ · thaana · drawn from the font file")]
    top, bot = y - b[3] * s, y - b[1] * s
    # the letters' top and bottom are labelled at the right end of their lines, the baseline at the
    # left: a font whose letters end on or near the baseline would otherwise get two labels in one place
    # (and when the bottom line runs close to the baseline, the lower line's label goes under it, so
    # no label has a line through it)
    close = abs(bot - y) < 16
    body.append(f'<path class="guide" d="M0 {num(top)}H{W}"/>')
    body.append(label(W - 14, top - 7, f"ink top {round(b[3])}", "end"))
    body.append(f'<path class="guide" d="M0 {num(bot)}H{W}"/>')
    body.append(label(W - 14, bot + 13 if close and bot >= y else bot - 7, f"ink bottom {round(b[1])}", "end"))
    body.append(f'<path class="base" d="M0 {num(y)}H{W}"/>')
    body.append(label(14, y + 13 if close and bot < y else y - 7, "baseline 0", "start"))
    body.append(run_svg(f, run, x, y, s, "glyph hero"))
    points = sum(len(f.nodes(g, 0, 0, 1)[0]) for g, _, _ in run)
    if points <= 260:   # construction points, where there are few enough to read
        body.append('<g class="on">' + "".join(
            f'<rect x="{num(px - 2.4)}" y="{num(py - 2.4)}" width="4.8" height="4.8"/>'
            for g, gx, gy in run for px, py in f.nodes(g, x + gx * s, y - gy * s, s)[0]) + "</g>")
    body.append(dim(fid, x, x + total * s, bot + 40, f"{total} units"))
    body.append(title_block(f"{n + 1:02d}", f"specimen · {f.upm} units per em"))
    return svg(fid, "".join(body), f"The word ތާނަ (Thaana) in {family}, drawn from the font file on a drafting grid.")


def hero_plates():
    """[(file name, label, svg)] for every converted font, in file-name order. The label is the family,
    with the style added when it isn't Regular, since some families have more than one style here."""
    from fontTools.ttLib import TTFont as _T
    out = []
    files = [x for x in sorted(os.listdir(CONVERTED), key=str.lower) if x.lower().endswith((".otf", ".ttf"))]
    for n, name in enumerate(files):
        path = os.path.join(CONVERTED, name)
        nm = _T(path, lazy=True)["name"]
        family = nm.getDebugName(16) or nm.getDebugName(1)
        style = nm.getDebugName(17) or nm.getDebugName(2)
        lab = family if style == "Regular" else f"{family} {style}"
        out.append((name, lab, fig_hero_one(path, lab, n)))
    return out


HERO_FIRST = "Haleem Uivashaa"   # the one in the page itself; the rest load from hero.js


def fig_hero():
    name, family, plate = next(p for p in hero_plates() if p[1] == HERO_FIRST)
    return f'<div class="hp on" data-file="{esc(name)}">{plate}</div>'


# ── the site icon: ތ (the first letter of ތާނަ) from Bodukuru, paper on ink, on a faint baseline ──
def favicon_svg(rounded=True):
    f = Font(os.path.join(CONVERTED, "Bodukuru-Light.otf"))
    run, _ = f.shape("ތ")
    x, y, s = fit_box(f.run_bounds(run), 12, 12, 40, 36, "center")
    glyphs = "".join(f'<path d="{f.d(g, x + gx * s, y - gy * s, s)}"/>' for g, gx, gy in run)
    corner = ' rx="14"' if rounded else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            f'<rect width="64" height="64"{corner} fill="#0a0a0a"/>'
            f'<path d="M7 {num(y + 1)}H57" stroke="#fafafa" stroke-opacity=".3" stroke-width="1.4"/>'
            f'<g fill="#fafafa">{glyphs}</g></svg>\n')


FIGURES = {"keys": fig_keys, "boxes": fig_boxes, "anatomy": fig_anatomy, "swap": fig_swap,
           "built": fig_built, "clean": fig_clean, "mirror": fig_mirror, "test": fig_test, "hero": fig_hero}


def render_all():
    return {name: fn() for name, fn in FIGURES.items()}
