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
- fixes what was wrong in the originals: letters on the wrong keys in 25 fonts, 8 missing letters
  built from each font's own parts, overlapping outlines cleaned in 4 fonts, and 17 fonts that were
  drawn mirrored (for left-to-right programs) flipped back.

Thirteen of the fonts carry notices that restrict remapping or editing. They were converted only
after permission was given.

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
| Aammu Hima Thedhu | Regular | Aammu HimaThedhu |
| Ahamedey | Regular | RVS Ahamedey PRB |
| Akko | Regular | AKKO |
| Akuru | Bold | RVS Akuru PRB |
| Akuru 1 | Regular | RVS Akuru 1 |
| Akuru Lined | Bold | RVS Akuru PRB Lined |
| Akuru Lined 2 | Bold | RVS Akuru PRB Lined2 |
| Akuru Out | Black | RVSAkuruOUT |
| Akuru Out 1 | Regular | RVSAkuruOut1 |
| Akuru Outline | Bold | RVS Akuru PRB Outline |
| Cyprea | Regular, Bold, Thin | RVS Cyprea PRB |
| Cyprea 1 | Regular | RVSCyp1 |
| Cyprea 2 | Regular | RVSCyp2 |
| Mohd | Regular | RVS Mohd |
| Novel 1 | Bold | Novel01 |
| Novel 2 | Bold | Novel02 |
| Novel 3 | Bold | Novel03 |
| Novel 4 | Regular | Novel04 |
| Raadhavalhi | Regular | A_Raadhavalhi |
| Raadhavalhi | Bold | A_Raadhavalhi B |
| Thaana Bold | Regular | Thaana - BOLD |
| Thaana Bold 2 | Bold | Thaana - Bold |
| Ilham | Regular | A_Ilham |
| Kaani | Regular | A_Kaani |
| Midhili | Regular | A_Midhili |
| Uni | Regular | A_Uni |
| Waheed | Regular | A_Waheed |
| Waheed College | Regular | A_Waheed College |
| Utheem | Regular | A_Utheem |
| Aammu F Rasmy | Regular | AammuFRasmy |
| Aammu F Thedhu | Regular | AammuFThedhu |
| Aammu FK | Regular | A_AammuFK |
| Randhoo | Regular | A_Randhoo |
| Randhoo 2 | Regular | RVS Randhoo |
| Aammu F Kathi | Regular | AammuFKathi |
| Aisha | Light | AISHA |
| Akuru 2 | Regular | Akuru |
| Arabithaana | Regular | PM_Arabithaana |
| Areenum | Light | Areenum |
| Atuakuru | Light | Atuakuru |
| Atuliyun | Light | ATULIYUN |
| Funa | Bold | A_Funa |
| Haleem Blood | Bold | A_Haleem Blood |
| Haleem Boom | Bold | A_Haleem Boom |
| Haleem BT | Regular | A_Haleem BT |
| Haleem Hiyani | Regular | A_Haleem Hiyani |
| Hiyala | Light | HIYALA |
| Hiyala 1 | Light | HIYALA1 |
| Nasir | Light | NASIR3 |
| Nasir 4 | Light | NASIR4 |
| Nasir 5 | Light | NASIR5 |
| Nayaa | Light | NAYAA |
| Noos | Regular | Noos |
| Radafati | Light | RADAFATI |
| Randhoo | Bold | PM_Randoo |
| Reethi | Light | REETHI |
| Thaana Slant | Regular | Thaana - SLANT |
| Thaana Small | Regular | Thaana - SMALL |
| Thana | Bold | Thana Bold |

The font files are in [`converted/`](converted).

## What's here

| Path | What it is |
|---|---|
| `converted/` | The 82 converted fonts (OTF and TTF) |
| `thaana_unicode.py` | The converter: one legacy font in, one Unicode font out |
| `convert_all.py` | Converts all 82 with their per-font fixes; each fix has a comment saying why |
| `REPORT.md` | What was done to each font, why, and how it was tested |
| `site/` | The download site, fonts.oteltech.com (a static Cloudflare Worker) |

## Running it

You need Python 3 with `fontTools`. The outline clean-up also needs `skia-pathops`, and the site
build needs `brotli` and `uharfbuzz`.

The original legacy fonts are **not** in this repository. To rebuild, put them in
`all_fonts/ef`, `all_fonts/et`, `all_fonts/extra`, `all_fonts/permission` and `all_fonts/fonts2` under the file names listed in
`convert_all.py`, then:

```
python3 convert_all.py          # writes converted/
python3 site/build.py           # fills site/public/ from converted/
```

To convert another legacy font:

```
python3 thaana_unicode.py FONT.otf -o out/
```

It detects which of the two old key layouts the font uses. Add `--map KEY=HEX` to fix a letter on
the wrong key, and `--fix-outlines` for overlapping outlines. (Mirrored fonts and missing letters
are handled in `convert_all.py`: see `mirror_glyphs` and `build_letter`.)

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
