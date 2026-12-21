# Thaana fonts

Old Dhivehi (Thaana) fonts converted to Unicode, so they work with real Thaana text on current
systems. Download them at **https://fonts.oteltech.com**.

## Why

These fonts were made before computers supported Thaana. They drew Thaana letters in place of
English letters: typing `h` showed ހ, but the text underneath was the English letter "h". Today's
systems use real Thaana characters (Unicode U+0780 to U+07BF), and the old fonts contain none of
them, so Thaana typed in them shows as empty boxes or in another font.

The conversion:
- moves every letter and vowel sign (fili) onto its Unicode Thaana character;
- attaches each fili to its letter where the original drew it;
- fixes what was wrong in the originals: letters on each other's keys in 8 fonts, 3 missing letters
  built from each font's own parts, and overlapping outlines cleaned in 4 fonts.

The letter shapes are the original designers'. Every step, and how each font was checked, is in
[REPORT.md](REPORT.md).

## The fonts

| Font | Style | Original |
|---|---|---|
| Athu Casual | Regular | Athu Casual |
| Avas Thaana | Regular | Avas Thaana |
| Bodukuru | Light | BODUKURU |
| Faiy | Light | Faiy Light |
| Faseyha | Regular | A_Faseyha |
| Haleem Bolhu | Bold | A_Haleem Bolhu |
| Haleem Faseyha | Regular | A_Haleem faseyha |
| Haleem KB | Regular | A_Haleem KB |
| Haleem Kirudhooni | Regular | A_Haleem Kirudhooni |
| Haleem Mathi | Bold | A_Haleem Mathi |
| Haleem Raaveri | Regular | A_Haleem Raaveri |
| Haleem Riveli | Regular | A_Haleem Riveli |
| Haleem SH | Bold | A_Haleem SH |
| Haleem Thangi | Bold | A_Haleem Thangi |
| Haleem Thiki | Bold | A_Haleem Thiki |
| Haleem Uivashaa | Regular | A_Haleem Uivashaa |
| Koagannu | Regular | A_Koagannu |
| Lakudi | Regular | A_Lakudi |
| Lakudi College | Regular | A_Lakudi College |
| Nasr | Light | Nasr |
| Samee Avas Thaana | Regular | Samee Avas Thaana |

The font files are in [`converted/`](converted).

## What's here

| Path | What it is |
|---|---|
| `converted/` | The 21 converted fonts (OTF and TTF) |
| `thaana_unicode.py` | The converter: one legacy font in, one Unicode font out |
| `convert_all.py` | Converts all 21 with their per-font fixes; each fix has a comment saying why |
| `REPORT.md` | What was done to each font, why, and how it was tested |
| `site/` | The download site, fonts.oteltech.com (a static Cloudflare Worker) |

## Running it

You need Python 3 with `fontTools`. The outline clean-up also needs `skia-pathops`, and the site
build needs `brotli` and `uharfbuzz`.

The original legacy fonts are **not** in this repository. To rebuild, put them in
`all_fonts/ef` and `all_fonts/et` under the file names listed in `convert_all.py`, then:

```
python3 convert_all.py          # writes converted/
python3 site/build.py           # fills site/public/ from converted/
```

To convert another legacy font:

```
python3 thaana_unicode.py FONT.otf -o out/
```

It detects which of the two old key layouts the font uses. Add `--map KEY=HEX` to fix a letter on
the wrong key, and `--fix-outlines` for overlapping outlines.

To preview the site, open `site/public/index.html`. To publish it, run `npm run deploy` in
`site/`.

## Copyright

Every font here belongs to its original designer or publisher. The original copyright notice
inside each file is unchanged, and no ownership of any font is claimed. The fonts are shared free,
for personal use, as they are, with no warranty. Some notices say "All rights reserved"; for
anything beyond personal use, ask the owner.

If you made one of these fonts or hold its rights and want it removed or credited differently,
write to marcoazeem@gmail.com.

The conversion was done with the help of Claude, Anthropic's AI assistant. The site is set in
Clash Display and General Sans by Indian Type Foundry (ITF Free Font License).
