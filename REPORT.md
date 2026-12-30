# Dhivehi (Thaana) fonts: what was done and why

Last updated: 30 December 2026.

## Summary

- **82 old fonts converted** to real Unicode Thaana fonts, in `converted/`: 21 from `all_fonts`
  first, 24 more from a second folder of fonts (section 2b), then 12 that had been held back, once
  permission was given (section 2c), then 25 from a fourth
  folder (section 2d). All 82 pass every check (section 4).
- **50 fonts in `all_fonts/df` were already fine.** They are real Unicode Thaana and work on macOS
  as they are.
- **13 fonts were held back** because their own notice forbids remapping or editing (7 from
  `all_fonts`, 6 from the second folder). With permission given on 26 December 2026, 12 were converted;
  the 13th, RVS AWaheed, is the same design as A_Waheed (section 2c).
- **2 fonts cannot be converted:** one is not a real text font, the other is a different script.
- The converted fonts were renamed to tidy names without a suffix (section 3f).
- All 82 are published for download at **https://fonts.oteltech.com** (section 6), the 25 newest since
  30 December 2026.
- The originals have not been modified.

## 1. Why the fonts are being updated

Many Dhivehi fonts made in the 1990s and 2000s were built before computers supported Thaana properly.
They work by a trick: the Thaana letters are drawn **in place of English letters**. Typing `h` shows
ހ and typing `w` shows ަ, but the text underneath is still the English letters "hw".

Modern systems (macOS, Windows, iPhone, Android, web browsers) use **real Thaana characters**: the
Unicode Thaana block, U+0780 to U+07BF, typed with the standard Thaana keyboard. These old fonts contain
no real Thaana characters at all. So when you type real Thaana and pick one of these fonts, the
system quietly draws the text in a different font (on macOS, Noto Sans Thaana). The old font
looks like it "does not work".

This was confirmed on macOS: typing "ދަރިވަރު" in the original A_Haleem Uivashaa drew 0 letters
in Uivashaa and all 8 in Noto Sans Thaana. After conversion, every converted font draws every test
character itself.

The old trick also handled the vowel signs (fili) in a way that only works for English-letter text.
Real Thaana text needs the font to say "this is a vowel sign, place it over the letter before it",
which these fonts never did.

### What the conversion changes

- Every Thaana letter and vowel sign is moved from its English key to its real Thaana character.
  The old fonts used two key layouts: "phonetic" (`ef` folder) and "accent" (the "A_" fonts, `et`
  folder). The converter detects which one each font uses.
- The vowel signs are marked as vowel signs and positioned over their letter, exactly where the
  original font drew them, including any small extra spacing the original gave them.
- The English letter keys are removed, so English text in these fonts falls back to a normal
  English font instead of showing random Thaana letters. Digits and punctuation are kept.
  The Thaana comma, semicolon and question mark (، ؛ ؟) are added, using the font's own , ; ? shapes.
- Pictures that sat on punctuation keys are moved to their proper characters, so typing `#` or
  `&` no longer produces a picture:
  - ﷲ goes to U+FDF2 and the Bismillah calligraphy to ﷽ (U+FDFD).
  - The Maldives state emblem has no standard character, so it goes to the private-use character
    U+E000. You can insert it from the macOS Character Viewer.
- The font gets a tidy new name (for example "Haleem Uivashaa" for "A_Haleem Uivashaa"; section 3f).
- Copyright and credit text inside the font is carried over unchanged.

### What it does not change

- **Letter shapes are not redrawn**, with four exceptions. Four fonts had their overlapping
  outlines cleaned (section 3b), eight letters that were missing were built from each font's own
  parts (section 3c), 17 fonts drawn as mirror images were flipped back (section 3d), and seven
  signs in Thaana Small were made smaller to match the rest of that font (section 2d). Every
  other outline is the original's, point for point.
- **The original files are never edited.** New files are written to `converted/`.
- **Old documents are not converted.** Documents typed with the old fonts contain English letters
  underneath. They still need the old font, or a text conversion.
- **ޱ (U+07B1, naa)** is in none of these fonts. It was added to Unicode later, so that one letter
  shows in a fallback font.

## 2. The fonts in `all_fonts` (80 fonts)

| Folder | Fonts | Status |
|---|---|---|
| `df` | 50 | Already real Unicode Thaana. All 50 draw every test character themselves on macOS. **No change needed.** |
| `ef` | 8 | 6 converted. A_Nishan and Dhives cannot be converted (below) |
| `et` | 15 | All 15 converted |
| `permission` | 7 (+6) | Held back (notice forbids remapping/editing) until permission was given; now converted (section 2c). Was `forbidden` |

### Cannot be converted

- `ef/A_Nishan.ttf`: contains only 8 glyphs and is not a usable text font.
- `ef/Dhives.ttf`: Dhives Akuru, the older Maldivian script, not Thaana. (MIT licence.)

### Held back until permission was given (now in `all_fonts/permission`)

| Font | Notice inside the font |
|---|---|
| A_Kaani, A_Midhili, A_Uni | "1998 (c) Dr Hassan Hameed ... Font remapping not allowed." |
| A_Ilham | "... Completely revised by Hassan Hameed ... Font remapping is not allowed." |
| A_Waheed, A_Waheed_College | "Created by Hassan Shujau and Hassan Hameed. Key remapping and editing restricted." |
| utheem (A_Utheem) | "Created by Hassan Shujau and Hassan Hameed. Key remapping and editing restricted." |

Official Unicode versions already in `df`: **MV Waheed** (`MV_Waheed.otf`, `MVWaheed.otf`) and **MV
Midhili** (`midhilibold.ttf`); also MV Faseyha for A_Faseyha. The two MV Waheed files carry the same
"editing restricted" wording, but they already work and need no editing, so they were left in `df`.

## 2b. The second folder (added 24 December 2026)

A second folder of Dhivehi fonts was scanned for old fonts that had not been converted. 26 were
copied into `all_fonts/extra` (the folder itself was not changed) and 24 of them converted. Two
were exact copies of others and were left out: RVS Mohd Normal (the same outlines as RVS Ahamedey)
and a second copy of RVSCyp2.

Also found:

| Font | Why not |
|---|---|
| AammuFRasmy | Notice: "Modification restricted without written permission". Converted with permission (2c) |
| AammuFThedhu | Notice: "All rights reserved. Modification not allowed without written permission". Converted with permission (2c) |
| A_AammuFK | Notice: "Modification restricted without written permission". Converted with permission (2c) |
| A_Randhoo | Notice: "Key remapping and editing restricted". Converted with permission (2c) |
| RVS AWaheed | Notice: "Key remapping and editing restricted". The same design as A_Waheed: not converted twice (2c) |
| RVS Randhoo | A re-edit of A_Randhoo. Converted with permission (2c) |
| Akurub, Mv MAG Round Hollow | The files are damaged and cannot be read |
| Faiy, ILHAM, Waheed, avas, faseyha, utheem, Kaani | Copies of fonts already converted or held back |

A third folder of Dhivehi fonts (26 December 2026) had **no new fonts to convert**: its 70 old fonts were
copies of the ones above, the same 6 restricted fonts, or "P" and "T" versions of fonts already handled.
Faseyha P, Raadhavalhi P and Raadhavalhi FP are the converted Faseyha and Raadhavalhi designs on other keys,
so they would convert to the same fonts; Ilham P, Utheem P, AammuFK P, Aa_Randhoo P and T, and A_Bismillah
carry the same restrictions as their held-back originals.

A fourth folder of 808 mixed fonts (30 December 2026) was sorted, to separate the Dhivehi fonts from the rest:
**138 are Dhivehi**, 15 of them real Unicode Thaana and 123 old fonts on English keys. 46 are exact copies of
files already here. Compared by letter shape, 86 of the 123 old fonts are designs already converted (copies, other
key layouts, mirrored versions). The other **37 files are 25 new
designs**, as some are near-identical versions of each other: all 25 are now converted (section 2d). The folder also has
a readable copy of Mv MAG Round Hollow, which was damaged in the second folder.

## 2c. Converted with permission (26 December 2026)

The 13 held-back fonts' notices restrict remapping or editing. After permission was given, they were put
together in `all_fonts/permission` (the 7 from `all_fonts/forbidden`, which is gone, and copies of the 6
from the second folder) and checked like the rest: key layout, the dotted letters, punctuation keys,
overlapping outlines (none), mirroring.
- **RVS AWaheed** is A_Waheed: all 38 letters have the same width and size. Only A_Waheed is converted.
- **RVS Randhoo** is drawn mirrored, like the other RVS fonts, and flipped back (3d). It is its own
  drawing of Randhoo, not a copy (no glyph shares points or width), so it is kept, as Randhoo 2.
- **A_Uni**: the `q` key held a ގ without dots instead of ޤ. A_Uni has a second set of Thaana letters
  on Latin-1 keys, where ޤ is drawn correctly (on â); that one is used.
- **A_Kaani, A_Midhili, A_Uni**: that second set (on À-ÿ, œ, Ÿ, ›) is left out, so typing those
  characters doesn't show Thaana letters. Their real dashes, quotes and bullet are kept.
- **AammuFRasmy, AammuFThedhu**: a stray bar on œ and a brace on › are left out.
- The Aammu fonts draw ޠ's dot inside the lower loop rather than under it: their design.
- Each of the 12 is marked "Converted with permission" on the website.

## 2d. The 25 from the fourth folder (30 December 2026)

Permission was given for all of them, so all 25 designs were converted. Only Aammu FalaKathi's notice restricts
editing ("Modification not allowed without written permission"). The chosen files were copied to
`all_fonts/fonts2`; the folder they came from was not changed. Each was checked key by key, like the rest.

Seven designs came as several near-identical files. One file of each was converted:

| Design | Used | Same design, not used |
|---|---|---|
| Randhoo (Bold) | `pm_rb___` | `pm_randhoo_bold` (faulty outlines on ހ and ނ) |
| Thaana Slant | `kathiali` | `akkoital` (a stray mark on a key; its name, Athuakuru, is too close to Atuakuru) |
| Reethi | `REETHI` | `SITIMAVA`, `AJUMALU`, `REHENDHI`, `NASIR2` |
| Nasir | `NASIR3` | `NASIR`, `NASIR1` |
| Aisha | `AISHA` | `NASR`, `NOORU` (this NASR is not the Nasr converted earlier) |
| Haleem BT | `A_Haleem BTl` | `scasual0` (Sehga Casual) |
| Atuliyun | `atuliyun` | `risan` |

Three problems were new, and each needed its own fix in `convert_all.py`:
- **Akuru 2: a damaged character table** (`repair_cmap`). The table says it is longer than it is (1824 bytes
  in 480), so programs refuse to read the font. Its data is complete; only that length was put right.
- **Thaana Slant: a space with no width** (`space`). Words ran together. The space is now 410 units wide (of 2048).
- **Thaana Small: seven signs at the wrong size** (`refit`). The font is Akko made smaller (65% of the width, 60%
  of the height, 410 units lower), but ? : " < > _ | were left at Akko's size, so ؟ floated far above the line.
  They were made smaller by the same amounts.

**Bold and italic flags** (`style_flags`): several files say the wrong thing about themselves. Nasir, a light
upright font, was marked bold in one place and italic in another. Apps believe these flags, so in all 25 they
now match the style in the font's name. The letters are not affected.

**Signs left out.** Many of these fonts drew something else on a sign's key: a colon on `;`, a double quote on `'`,
a second % on `&`, spare fili on brackets. Those are left out, so typing the sign shows the real one from another
font. The spare letters some fonts had on accented characters are left out too, as in 2c.

## 3. The 82 converted fonts (in `converted/`)

Each new font is listed as the name you'll see in font menus, with its source file and what was fixed.

| New font name | From | What was fixed |
|---|---|---|
| Faseyha | `et/faseyha.otf` | Nothing needed. Notice: "All rights reserved" |
| Haleem Bolhu (Bold) | `et/A_Haleem_Bolhu__Bold.otf` | Outlines cleaned (3b) |
| Haleem Faseyha | `et/A_Haleem_faseyha.otf` | Outlines cleaned (3b) |
| Haleem KB | `et/A_Haleem_KB.otf` | ޘ and ޡ were on each other's keys |
| Haleem Kirudhooni | `et/A_Haleem__Kirudhooni.otf` | Nothing needed |
| Haleem Mathi (Bold) | `et/A_Haleem_Mathi_Bold.otf` | ޙ and ޚ were on each other's keys |
| Haleem Raaveri | `et/A_Haleem_Raaveri.otf` | Nothing needed |
| Haleem Riveli | `et/A_Haleem_Riveli.otf` | Nothing needed (dots are drawn as square blocks, by design) |
| Haleem SH (Bold) | `et/A_Haleem_SH_Bold_Italic.otf` | Nothing needed (some dots are white notches, by design) |
| Haleem Thangi (Bold) | `et/A_Haleem_Thangi_Bold.otf` | ޠ and ޡ swapped. **ޚ was missing**: built (3c) |
| Haleem Thiki (Bold) | `et/A_Haleem_Thiki_Bold.otf` | ޙ/ޚ swapped, and ޠ/ޡ swapped |
| Haleem Uivashaa | `et/A_Haleem_Uivashaa.otf` | Outlines cleaned (3b) |
| Koagannu | `et/A_Koagannu.TTF` | ޘ and ޠ were on each other's keys |
| Lakudi College | `et/A_Lakudi_College.otf` | Outlines cleaned (3b) |
| Lakudi | `et/A_Lakudi.otf` | Nothing needed |
| Athu Casual | `ef/Athu_Casual.otf` | Bismillah (key `P`) put on ﷽, and the × sign (key `x`) on ×. Neither would otherwise have a character |
| Avas Thaana | `ef/Avas_Thaana.otf` | ޞ and ޟ were on each other's keys. Bismillah (key `P`) put on ﷽ |
| Bodukuru (Light) | `ef/BODUKURU_Light.otf` | Letters on unusual keys: ޘ on `Z`, ޡ on `F`, ޞ/ޟ swapped, spare ތ on `X` left out. Pictures moved: ﷲ (`#`), Bismillah (`*`), emblem (`&`) |
| Faiy (Light) | `ef/Faiy_Light.otf` | Pictures moved: emblem (`&`), Bismillah (`|`) |
| Nasr (Light) | `ef/Nasr_Light.otf` | **ޘ and ޟ were missing**: built (3c). Pictures moved: ﷲ (`#`), emblem (`&`) |
| Samee Avas Thaana | `ef/Samee_Avas_Thaana.ttf` | Bismillah (key `~`) put on ﷽. Notice: "Nexus Maldives Pvt. Ltd. 1999, 2020. All Rights Reserved": **personal use only** |

The 24 from the second folder (all TrueType):

| New font name | From | What was fixed |
|---|---|---|
| Aammu Hima Thedhu | `extra/Aahthedu.ttf` | Nothing needed. Notice: "All rights reserved" (Hassan Hameed with Hassan Shujau) |
| Raadhavalhi | `extra/Raadha.ttf` | Nothing needed |
| Raadhavalhi (Bold) | `extra/Radafala.ttf` | Nothing needed |
| Akko | `extra/Akko.ttf` | **ޘ was missing**: built (3c). Bismillah (`~`) put on ﷽; a second % on `&` left out |
| Thaana Bold | `extra/Thaana.ttf` | **ޘ was missing**: built (3c). Bismillah (`~`) put on ﷽; a second % on `&` left out. ޫ and ޭ keep the extra room the original gives them (3e) |
| Thaana Bold 2 (Bold) | `extra/Thanabuw.ttf` | Nothing needed |
| Novel 1 (Bold) | `extra/Athiri03.ttf` | ހ was on key `x`, and `h` held a stray caret. A credit mark (`|`) and two filler boxes (`F`, `~`) left out |
| Novel 2 (Bold), Novel 3 (Bold), Novel 4 | `extra/Athiri02.ttf`, `Athiri01.ttf`, `Athiri.ttf` | A "© 1994 Paul R. Beam" mark on `|` left out |
| Ahamedey, Akuru (Bold), Akuru 1, Akuru Lined (Bold), Akuru Lined 2 (Bold), Akuru Outline (Bold), Akuru Out (Black), Akuru Out 1, Cyprea (Regular, Bold, Thin), Cyprea 1, Cyprea 2, Mohd | the 14 "RVS" files | **Drawn mirrored**: every glyph flipped back (3d). Bismillah (`~`) put on ﷽, × (`x`) on × |

The 12 converted with permission (2c):

| New font name | From | What was fixed |
|---|---|---|
| Ilham | `permission/A_Ilham.TTF` | Nothing needed |
| Kaani | `permission/A_Kaani.otf` | Second set of letters on Latin-1 left out |
| Midhili | `permission/A_Midhili.otf` | Second set of letters on Latin-1 left out |
| Uni | `permission/A_Uni.otf` | **ޤ was wrong on `q`** (a dotless ގ): taken from the second set. Second set left out |
| Waheed | `permission/A_Waheed.otf` | Nothing needed |
| Waheed College | `permission/A_Waheed_College.otf` | Nothing needed |
| Utheem | `permission/utheem.otf` | Nothing needed |
| Aammu F Rasmy | `permission/Aafrasmy.ttf` | Stray signs on œ and › left out |
| Aammu F Thedhu | `permission/Aafthedu.ttf` | Stray signs on œ and › left out |
| Aammu FK | `permission/Amufk2.ttf` | Nothing needed |
| Randhoo | `permission/Randhoo.ttf` | Nothing needed |
| Randhoo 2 | `permission/RVSRAND0.TTF` | **Drawn mirrored**: flipped back (3d) |

The 25 from the fourth folder (2d), all TrueType:

| New font name | From | What was fixed |
|---|---|---|
| Aammu F Kathi | `fonts2/AAFKATHI.TTF` | A + sign on `&` and a stray bar left out |
| Aisha (Light) | `fonts2/AISHA.TTF` | ޞ/ޟ swapped, ޘ on `Z`, ޡ on `x`. ﷲ (`#`), Bismillah (`*`), emblem (`&`) moved |
| Akuru 2 | `fonts2/AKURU.TTF` | **Damaged character table** repaired (2d) |
| Arabithaana | `fonts2/rev_arabithaana.TTF` | **Drawn mirrored**: flipped back (3d). ޤ and ﷲ were on each other's keys. Bismillah (`M`), emblem (`P`), ﷺ and "radi allahu anhu" (U+FD41) moved; other pictures left out |
| Areenum (Light) | `fonts2/areenum.TTF` | **ޘ was missing**: built (3c). ޞ/ޟ swapped. ﷲ (`#`), emblem (`&`) moved |
| Atuakuru (Light) | `fonts2/atuakuru.TTF` | ޞ/ޟ swapped, ޘ on `Z`, ޡ on `F`. ﷲ (`#`), emblem (`&`) moved |
| Atuliyun (Light) | `fonts2/atuliyun.TTF` | The same as Atuakuru |
| Funa (Bold) | `fonts2/funab.ttf` | × was on `&`. A second set of letters on accented characters left out |
| Haleem Blood (Bold) | `fonts2/a_hameed blood bold.TTF` | ޠ and ޡ were on each other's keys |
| Haleem Boom (Bold) | `fonts2/a_hameed boom.TTF` | Nothing needed |
| Haleem BT | `fonts2/A_Haleem BTl.TTF` | Bismillah (`P`) put on ﷽ |
| Haleem Hiyani | `fonts2/a_hameed hiyani.TTF` | A tiny credit mark on the full stop left out, so the font has no full stop of its own |
| Hiyala (Light) | `fonts2/HIYALA.TTF` | ޞ/ޟ swapped, ޘ on `Z`, ޡ on `F`. ﷲ (`#`), Bismillah (`*`), emblem (`&`) moved |
| Hiyala 1 (Light) | `fonts2/HIYALA1.TTF` | ޞ/ޟ swapped, ޘ on `Z`, ޡ on `x`. ﷲ (`#`), Bismillah (`+`) moved. Spare fili on signs left out |
| Nasir (Light) | `fonts2/NASIR3.TTF` | ޞ/ޟ swapped, ޘ on `Z`, ޡ on `x`. Bismillah (`+`) moved. Spare fili on signs left out |
| Nasir 4 (Light), Nasir 5 (Light) | `fonts2/NASIR4.TTF`, `NASIR5.TTF` | The same as Nasir, and the emblem (`:`) moved. In Nasir 5 the colon was on `;` |
| Nayaa (Light) | `fonts2/NAYAA.TTF` | ޞ/ޟ swapped, ޘ on `Z`, ޡ on `x`. ﷲ (`#`), Bismillah (`*`), emblem (`&`) moved. The signs : ½ ¼ ¾ < = were on neighbouring keys |
| Noos | `fonts2/NOOS.TTF` | Bismillah (`P`) put on ﷽, × (`x`) on × |
| Radafati (Light) | `fonts2/RADAFATI.TTF` | The same as Hiyala |
| Randhoo (Bold) | `fonts2/pm_rb___.TTF` | **Drawn mirrored**: flipped back (3d). × was on `&`; quotes and dashes on the wrong characters left out |
| Reethi (Light) | `fonts2/REETHI.TTF` | ޟ on `X`, ޞ on `M`, ޘ on `Z`, ޡ on `x`. Bismillah (`B`) put on ﷽ |
| Thaana Slant | `fonts2/kathiali.TTF` | **ޘ was missing**: built (3c). **The space had no width** (2d). Bismillah (`~`) put on ﷽. ޫ and ޭ keep their extra room (3e) |
| Thaana Small | `fonts2/thaana-s.TTF` | **ޘ was missing**: built (3c). **Seven signs at the wrong size** (2d). Bismillah (`~`) put on ﷽ |
| Thana (Bold) | `fonts2/THAANAB.TTF` | ޝ was on `x`. × (`&`), emblem (`` ` ``), Bismillah (`~`) moved |

### 3a. How the wrong keys were found

Every font was checked letter by letter against the standard font Faruma. The most error-prone
letters are the 14 that differ from another letter only by their dots (ޘ ޙ ޚ ޛ ޜ ޝ ޞ ޟ ޠ ޡ ޢ ޣ ޤ ޥ).
Those were enlarged and checked for where their dots sit (above or below, one or three). In 8 of
the first 21 fonts, the original designer had put some of these letters on each other's keys; in
the second folder, one font (Novel 1) had ހ on the wrong key; and A_Uni had a dotless ގ on ޤ's key. In the
fourth folder, 15 of the 25 fonts had letters on other keys, 12 of them made in the same program (Fontographer 3.5) with the same habits. A plain
conversion would carry those mistakes into the new font, so each one is corrected with a fix that
sends the right letter to the right character. The final check is in section 4.

### 3b. Why four fonts had their outlines cleaned

A_Haleem Uivashaa, A_Haleem Bolhu, A_Haleem faseyha and A_Lakudi College draw their letters with
overlapping outlines. Those only look right under one particular fill rule ("even-odd"). Different
systems fill them differently, so the same letter comes out solid on one system and hollow on
another. On macOS:

| Font | Letters drawn wrongly |
|---|---|
| Uivashaa | 28 |
| faseyha | 32 or more (for example the hollow letters with shadow came out as solid black blobs) |
| Bolhu | 6 to 16 (the white highlight in each letter's ball came and went) |
| Lakudi College | 1 (a double-outline vowel sign came out solid in some renderers) |

The converted fonts have the same shapes redrawn as clean, non-overlapping outlines, following
the even-odd look, which is the one the designs consistently show. All four now render identically
in CoreText (macOS), FreeType nonzero and FreeType even-odd: 0 letters differ. For Uivashaa,
the cleaned shapes were measured against the original at 1200 pixels per em, and no letter
differs by more than 1.7%.

### 3c. Letters that were missing and were built

In seven fonts, a letter did not exist at all: its key held a duplicate of another letter.

| Font | Missing letter | How it was built |
|---|---|---|
| Nasr | ޘ (key `X` held a plain ތ) | Nasr's own ތ + Nasr's own three dots (from ޝ), placed where Nasr's ޡ has its dot |
| Nasr | ޟ (key `M` held a second ޞ) | Nasr's own ސ + Nasr's own dot (from ޞ), placed above, where Faiy and Athu (same style) put it |
| A_Haleem Thangi | ޚ (key `K` held a second ޙ) | Thangi's own ހ + Thangi's own dot (from ޙ), placed above, where sister font Thiki puts it |
| Akko | ޘ (key `X` held a plain ތ) | Akko's own ތ + Akko's own three dots (from ޝ), placed where Akko's ޡ has its dot |
| Thaana Bold | ޘ (key `X` held a plain ތ) | The same, from Thaana Bold's own shapes |
| Areenum, Thaana Slant, Thaana Small | ޘ (key `X` held a plain ތ) | The same, each from its own shapes |

No new drawing was made: only the font's own shapes were reused. These eight are the only letters
in the whole set that did not exist in the original. In the TrueType fonts (all but Nasr and Thangi) the
built letter has no hinting of its own; the other letters keep theirs. Each of these fonts also says so in its
description field.

### 3d. Fonts that were drawn mirrored

The 15 fonts whose names begin "RVS" (14, plus RVS Randhoo, now Randhoo 2) draw every glyph as its mirror image: letters, vowel signs,
digits and punctuation. They were made for programs that could only run text left to right. You
typed the letters in order, the line came out as a mirror image, and the page was printed flipped
(for example on film), which made it read right to left.

Measured in the files: each letter sits inside its own width, but each vowel sign hangs to the
*left* of its starting point (Akuru 1's abafili from −761 to −299 units), over the letter before it
in a left-to-right line. Normal fonts draw it to the right (Akko's from 244 to 604).

So each glyph is flipped left to right within its own width (`mirror_glyphs` in `convert_all.py`).
The letters then read the right way round, and the vowel signs land over their letter the same way
as in every other font, so the normal conversion works from there. Each of these fonts says in its
description field that it was flipped.

The flip keeps every point and every width: checked point by point against the original, flipped
(section 4). Two things do not carry over:
- **Hinting.** 9 of the 15 originals had TrueType hinting (instructions that adjust letters at
  small sizes on Windows). Hints refer to points by number and direction, which the flip changes,
  so they would distort the letters; they are left out. macOS ignores hinting, and Windows draws
  unhinted fonts smoothly.
- **One stray point.** Cyprea 2's ޓ has a contour made of a single point, which draws nothing. It is
  dropped.

Two fonts from the fourth folder, Randhoo (Bold) and Arabithaana, were drawn the same way and flipped back the
same way, which makes 17. The bold Randhoo had hinting, which is left out; Arabithaana had none.

### 3e. Extra room after two vowel signs (Thaana Bold, Thaana Slant)

In Thaana Bold and Thaana Slant, ޫ and ޭ have a small width of their own (205 and 164 units of 2048). That adds a
little room after the letter, so the wide sign doesn't touch the next letter. The converter normally
refuses a font whose vowel signs have width. For these two it is allowed (`wide_fili` in
`convert_all.py`): the vowel signs get zero width like every other, and the extra room is added to
the letter before them, as for the other fonts' smaller extra spacing (section 1).

### 3f. The new names

The converted fonts were renamed so the names read cleanly:
- **The `A_` prefix is dropped.** It marked the old English-key ("accent") layout, which these fonts no
  longer use. The official Unicode versions dropped it too (A_Waheed became MV Waheed).
- **Normal capitals:** BODUKURU became Bodukuru, and "faseyha" became Faseyha.
- **The original style is kept.** Bodukuru, Faiy and Nasr are Light again; the first conversion had
  turned them into Regular.
- **No suffix.** At first each name ended in "Unicode" so old and new could be installed side by
  side; the final names have none.
- **Second folder:** "RVS" (it marked the mirrored fonts) and "PRB" are dropped, so "RVS Akuru PRB"
  became Akuru. The four "Novel" fonts are numbered from the files' own names (Novel01 to Novel04),
  and the two "Thaana" fonts are Thaana Bold (from "Thaana - BOLD") and Thaana Bold 2 (from "Thaana -
  Bold"). The Thin and Black styles get the right weights.
- **Fourth folder:** "A_" and "PM_" are dropped. Akuru became Akuru 2 (Akuru and Akuru 1 are other designs), NASIR3
  became Nasir, "Thaana - SMALL" and "Thaana - SLANT" became Thaana Small and Thaana Slant, and PM_Randoo Bold
  joined Randhoo as its bold. Funa is called Bold because it is one.

Without the suffix, 18 fonts now have their original's name: Athu Casual, Avas Thaana,
Bodukuru, Faiy (Light), Nasr, Samee Avas Thaana, Akko (the original is "AKKO"; menus usually
match names regardless of capitals), and from the fourth folder Aisha, Areenum, Atuakuru, Atuliyun, Hiyala,
Nayaa, Noos, Radafati and Reethi. Aammu Hima Thedhu and Thana Bold share only the original's full name, which is
enough to clash on some systems. If the old version of one of these is installed,
it should be removed first. Otherwise there are two fonts with one name, and documents typed with the
old version may switch to the new one, which has no English letters. The website's install section
lists all 18.

Each font's description field still names the original font it came from, for example "Unicode
Thaana conversion of the legacy font 'A_Haleem Uivashaa'". The names are set in `convert_all.py`
(`NAMES`). File names follow the PostScript name, for example `HaleemUivashaa-Regular.otf`.

## 4. Checks run on every converted font

All 82 pass all of these:

1. Glyph count unchanged, and every letter on the right Thaana character, including the fixes in
   section 3.
2. No English letters left. Only Unicode character maps.
3. All 11 vowel signs have zero width and are marked as vowel signs, with mark positioning for Thaana.
4. The font declares Thaana support, and the copyright text is unchanged.
5. Every outline is identical to the original, point for point, except:
   - the four cleaned fonts, which were checked by rendering instead (3b);
   - the eight built letters (3c);
   - the seven signs made smaller in Thaana Small (2d);
   - the 17 mirrored fonts: every point is the original's, flipped, and every width is the same
     (one stray point that draws nothing is dropped, 3d).
6. Every letter's width is unchanged. (Thaana Slant's space and Thaana Small's seven signs were changed on purpose, 2d.)
   Converting twice gives byte-identical files.
7. **HarfBuzz** (the engine used by Chrome, Firefox and Android): all 418 letter and vowel-sign
   pairs are laid out right to left, with the vowel sign exactly where the original put it.
   Error: 0 units.
8. **macOS CoreText**:
   - every character is drawn by the font itself, with 0 from a fallback font;
   - all 418 vowel signs are at the original position;
   - every test line is exactly as wide as in the original font.
9. **Final visual check**: the 14 dotted letters of all 82 fonts, looked up by their real Thaana
   characters, compared with Faruma. Every dot is on the correct side. For the first 15 mirrored fonts, the
   word ދިވެހި ބަސް typed in the original and flipped is exactly the same as in the converted font.
10. **Earlier fonts unchanged:** after the 25 were added, a full re-run gave the first 57 byte for byte.

## 5. Re-running the conversion

```
python3 convert_all.py                       # all 82 fonts into converted/
python3 convert_all.py --only Nasr Thangi    # just some of them
python3 thaana_unicode.py FONT... [-o OUT] [--map KEY=HEX|KEY=none ...] [--fix-outlines]
```

They need the Python `fontTools` package, and the outline clean-up also needs `skia-pathops`.
- `--map KEY=HEX` moves the glyph on a key to a character, for example `--map B=079F`.
- `--map KEY=none` leaves a spare key out.
- `--fix-outlines` cleans overlapping outlines. It works on .otf (CFF) fonts only.
- Mirroring (`mirror=True`) and building a missing letter (`build=[...]`) are per-font settings in
  `convert_all.py`, and so are `repair_cmap`, `space`, `refit` and `style_flags` (2d). They write a patched copy
  first; `--keep-patched DIR` keeps it for checking.

The converter refuses to touch a font that already contains Thaana.

## 6. The download website: https://fonts.oteltech.com

A one-page site to download the converted fonts (82 since 30 December 2026). It's published at **https://fonts.oteltech.com**
(first deployed 21 December 2026). The source is `site/`.

**Look:** the Fellowty site's style:
- paper and ink;
- Clash Display over General Sans;
- spaced-out capital labels, hairlines and an ink band;
- plain, descriptive headings.

The graphics are drafting plates: each font drawn from its own file on a
grid, by `site/graphics.py`. The motion:
- **Hero specimen:** the word ތާނަ ("Thaana") in one font, with its letter top, baseline, bottom
  and width marked. The outline traces itself, fills, then shows its construction points. Every few
  seconds it moves to the next font, in step with the tester; a click moves it on. The first drawing
  is in the page; the others load from `hero.js`.
- **Tester box:** what you type, in the font shown, sized from the font's own measurements so tall
  or wide fonts fit (Bodukuru, Faiy, Haleem SH, Nasr and Samee used to spill out). Dashed guides for
  the letters' top, baseline and bottom glide to each font's values.
- **The conversion lines:** inside the tester, rows of Dhivehi sentences slide right to left. Right
  of a line they show as an old font shows them today: an empty box for every character, and a small
  one above for each fili. Left of it they are the real sentence, shaped, in the current font. The
  line follows the pointer. The sentences ("now it works", "Thaana letters", "Dhivehi is our
  language", "welcome", "thank you", "the Maldives", "peace be upon you") are in `SENTENCES` in
  index.html.
- **Font list:** every preview is sized to the same letter height. Hovering a row shows the outline
  view, with the letters as drawn and their baseline.
- **Scrolling, the same way as Fellowty's:**
  - over the first screen the hero specimen tilts back and recedes, and a "Scroll to explore" cue
    fades;
  - the tester rises into place in 3D and tilts back as it leaves;
  - the Why section is a tour, with steps scrolling on the left and a pinned stage on the right;
  - the stage shows the plate for the step being read, and the plate draws as you scroll through
    that step (lines, then fills, then labels; it rewinds if you scroll back);
  - headings slide in with the scroll.
- **Reduced motion:** for visitors who have turned motion off, everything stays still and fully
  drawn.

The eight plates in the tour:
1. the key, the text and the letter, before and now;
2. the old font today as empty boxes;
3. one letter and its fili (Athu Casual);
4. swapped keys (Koagannu);
5. a missing letter built (Nasr);
6. drawn back to front: Akuru typed in the original (a mirror image) and converted;
7. overlaps cleaned (Haleem Uivashaa);
8. old and new Lakudi measured: 1958 units each, 0 apart.

**What's on it:**
- **Each font as a row:** its name, its original name where that differs ("Was A_Haleem Uivashaa"),
  the fixes made, a live preview and a download link.
- **Pages:** the font list and the credits show 12 fonts at a time (since 30 December 2026: with 82 fonts the
  list was about 23 screens long on a computer). The list has page numbers above and below it, with the first and last font
  of the page; its page is kept in the address (`#fonts-3`), so a reload or a shared link opens the same one.
- **The type tester and the hero specimen,** described above.
- **Download all:** a 1.8 MB zip with every font and a copyright note.
- **Why they were converted:** taken from this report.
- **How to install** on Mac and Windows, including the note about the 18 fonts that share their
  original's name.
- **Copyright and credits:** every original font, what its file says about who made it, and its
  original notice word for word. It also says:
  - no ownership is claimed;
  - the fonts are shared free for personal use, as is, with no warranty or liability;
  - "All rights reserved" fonts need the owner's permission beyond personal use;
  - owners can ask for removal at marcoazeem@gmail.com.
- **A credit:** "Converted with the help of Claude", in the footer, the "Why" section and the zip.

**How to update and publish:**
- `python3 site/build.py` rebuilds the downloads, previews, font list, plates and `hero.js` from `converted/`.
  It needs fontTools, brotli and uharfbuzz.
- Add a font's file name to `SKIP` in `site/build.py` to leave it off the site.
- Run `npm run deploy` in `site/` to publish. Nothing deploys on its own.
