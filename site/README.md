# thaana fonts (site)

A one-page site to download the converted Thaana fonts in `../converted`. It's built like
fellowty-site: a Cloudflare Worker serving the static files in `public/`. There's no framework, and
the only build step is `build.py`.

- **Page:** `public/index.html`, with Fellowty's look: paper and ink, Clash Display over General Sans.
  Asset paths are relative, so it also works opened straight from Finder.
- **Fonts on the page:** run `python3 build.py` (needs fontTools, brotli and uharfbuzz) whenever `../converted`
  changes. It fills `public/download/` (the fonts plus one zip with a copyright note), `public/fonts/web/`
  (woff2 copies for the previews) and `public/fonts.js` (the list the page draws).
  - To leave a font off the site, add its file name to `SKIP` in build.py.
  - Per-font notes (`FIXES`) and makers (`MAKER`) are also in build.py.
- **Pages:** the font list and the credits show 12 fonts at a time (`PER` in index.html).
- **Preview:** open `public/index.html`, or `npm run dev`.
- **Live at https://fonts.oteltech.com** (route in `wrangler.jsonc`). Publish with `npm run deploy`.
  Nothing deploys on its own. If wrangler says "Not logged in", run `npx wrangler login` and retry.
- **Plates:** `graphics.py` draws them from the font files:
  - the seven tour plates, which build.py puts into index.html between `<!-- fig:NAME -->` markers;
  - the hero specimen for each font: the first is in the page, the rest go in `public/hero.js`.

  Edit graphics.py, not the SVG in the page. `python3 build.py --assets FOLDER` also saves every
  plate and specimen as a standalone SVG (styling included) in `FOLDER/Plates` and `FOLDER/Specimens`,
  plus clear-background specimens (no paper, no grid) in `FOLDER/Specimens (transparent)`.
- **Favicon:** ތ from Bodukuru, paper on ink with a faint baseline. build.py writes `public/favicon.svg`
  from the font (`graphics.favicon_svg`). `favicon.png` (32 px), `apple-touch-icon.png` (180 px,
  square) and `favicon.ico` (16/32/48) were rendered from it; render them again if it changes.
- **Motion:** the scroll scene in index.html sets the transforms and each tour plate's drawing
  progress (`--p` lines, `--pb` boxes, `--pf` fills, `--pt` labels) from the scroll position. The
  wave is a canvas, and the hero specimen uses a CSS animation. Everything respects
  `prefers-reduced-motion`.
- **Testing motion:** headless Chrome's `--screenshot` and `--dump-dom` modes draw only a couple of
  frames and fire no scroll events, so scroll effects and animations can't be checked that way.
  Drive Chrome over its DevTools protocol instead (`--remote-debugging-port`, real time, then
  `window.scrollTo` and `Page.captureScreenshot`).
- Why the fonts were converted, and every fix made: `../REPORT.md`.
- Clash Display and General Sans: Indian Type Foundry, ITF Free Font License (`public/fonts/FONTS.txt`).
