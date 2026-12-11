# Global Currency Sans

**One sans-serif font for every currency symbol in the world.**

**[Live preview & type tester →](https://untopic.github.io/global-currency-sans/)**

<a href="https://untopic.github.io/global-currency-sans/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/hero-dark.png">
    <img src="docs/screenshots/hero.png" alt="Global Currency Sans website: a globe and the family name set large above the dirham, dollar, euro, pound, yen, rupee, ruble and baht signs">
  </picture>
</a>

![License: OFL 1.1](https://img.shields.io/badge/license-OFL%201.1-blue)
![Unicode 18.0](https://img.shields.io/badge/Unicode-18.0-informational)
![Symbols: 294](https://img.shields.io/badge/currency%20symbols-294-success)
![Weights: 300–900](https://img.shields.io/badge/weights-300%E2%80%93900-lightgrey)

```
$ € £ ¥ ₹ ₩ ₽ ₺ ₪ ₦ ₫ ₱ ₴ ₸ ₼ ₾ ₿ ⃁ ⃂ ⃃ ⃄ ৳ ฿ ៛ ֏ ؋ ﷼  د.إ  лв  ден  रु  රු  ብር  円 元 원
```

Global Currency Sans is a neo-grotesque (Helvetica-style) sans that draws every
currency sign you are likely to meet in prices, tables and financial UIs, in four
weights and one variable font:

- **All Unicode 18.0 currency signs** (General Category `Sc`), including the newest
  ones: ⃁ Saudi riyal, ⃂ Maldivian rufiyaa, ⃃ UAE dirham and ⃄ Omani rial
- **All 155 active ISO 4217 currencies** (plus 8 recently withdrawn), with every
  local symbol and abbreviation in use, in its own script: `د.إ`, `лв`, `ден`,
  `रु`, `රු`, `ብር`, `ރ.`, `円 元 원` …
- **Main cryptocurrency signs**: ₿ Ξ Ł ɱ …

In total, **295 distinct symbol strings, 294 rendered** (the one left out is
explained [below](#not-included)). Every symbol is checked by shaping it with
HarfBuzz in every weight.

The full list is in [`CURRENCY_SYMBOLS.md`](CURRENCY_SYMBOLS.md), and as data in
[`data/currency-symbols.json`](data/currency-symbols.json) and
[`data/currency-symbols.csv`](data/currency-symbols.csv).

## Download

| File | Weight |
|---|---|
| [`fonts/variable/GlobalCurrencySans.ttf`](fonts/variable/GlobalCurrencySans.ttf) / [`.woff2`](fonts/variable/GlobalCurrencySans.woff2) | Variable, `wght` 300–900 (named instances Light → Black) |
| [`fonts/static/GlobalCurrencySans-Light.ttf`](fonts/static/GlobalCurrencySans-Light.ttf) / [`.woff2`](fonts/static/GlobalCurrencySans-Light.woff2) | 300 Light |
| [`fonts/static/GlobalCurrencySans-Regular.ttf`](fonts/static/GlobalCurrencySans-Regular.ttf) / [`.woff2`](fonts/static/GlobalCurrencySans-Regular.woff2) | 400 Regular |
| [`fonts/static/GlobalCurrencySans-Bold.ttf`](fonts/static/GlobalCurrencySans-Bold.ttf) / [`.woff2`](fonts/static/GlobalCurrencySans-Bold.woff2) | 700 Bold |
| [`fonts/static/GlobalCurrencySans-Black.ttf`](fonts/static/GlobalCurrencySans-Black.ttf) / [`.woff2`](fonts/static/GlobalCurrencySans-Black.woff2) | 900 Black |

All of them in one archive: [`site/download/GlobalCurrencySans.zip`](site/download/GlobalCurrencySans.zip).

**Desktop:** install the `.ttf` files (double-click on macOS / Windows).
**Web:** use the `.woff2` files, as below.

## Use on the web

```css
@font-face {
  font-family: "Global Currency Sans";
  src: url("fonts/variable/GlobalCurrencySans.woff2") format("woff2");
  font-weight: 300 900;
  font-display: swap;
}

.price {
  font-family: "Global Currency Sans", sans-serif;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}
```

```html
<span class="price">&#x20C3; 1,250.00</span>   <!-- UAE dirham, U+20C3 -->
<span class="price">&#x20C1; 499</span>        <!-- Saudi riyal, U+20C1 -->
```

The Unicode 18.0 signs (U+20C1–U+20C4) are too new for most system fonts, so they
only show correctly where this font is loaded.

## What's inside

- **Base design.** Latin, Greek, Cyrillic, figures, punctuation, symbols and most
  currency signs come from [Inter](https://rsms.me/inter/), rescaled to 1000 UPM
  and set at its text optical size.
- **Other scripts.** Signs and abbreviations in Arabic, Armenian, Bengali,
  Devanagari, Ethiopic, Georgian, Gujarati, Hebrew, Khmer, N'Ko, Sinhala, Tamil,
  Thaana, Thai, Wancho, Indic Siyaq and CJK come from the
  [Noto](https://fonts.google.com/noto) fonts, with their OpenType shaping kept.
- **New drawings.** U+20C1 Saudi riyal, U+20C2 Rufiyaa, U+20C3 UAE dirham and
  U+20C4 Omani rial are drawn parametrically in
  [`build/new_signs.py`](build/new_signs.py) after the official central bank
  designs, with stems and bars measured from the base design at each weight, so
  they interpolate across the variable axis.
- **Globe.** U+1F310 🌐 GLOBE WITH MERIDIANS is drawn as a monoline icon after
  the [Lucide](https://lucide.dev/icons/globe) globe (ISC licence), at cap height
  in every weight. Add U+FE0E after it (`&#x1F310;&#xFE0E;`) so browsers use the
  font instead of a colour emoji.

### Not included

- **₠ U+20A0 EURO-CURRENCY SIGN** (the historic ECU sign) is left out on purpose.
- **Colour money emoji** (💲 💰 💵 …) are listed in `CURRENCY_SYMBOLS.md` for
  reference only.

### Coverage checks

[`SOURCE_COVERAGE.md`](SOURCE_COVERAGE.md) checks the font against the currency
lists of GlyphView, Wise, symbl.cc, type.today, Google Noto, Font Awesome and
`changecoin/currency-font`. Every symbol on every list renders.

## Preview

The website is live at **https://untopic.github.io/global-currency-sans/**, with a
link back to this repository in its top bar.

**Specimens:** prices in every weight, from Light to Black.

![Specimens: prices set in Light, Regular, Bold and Black](docs/screenshots/specimens.png)

**Type tester:** edit any line, set the size and alignment.

![Type tester with sample lines in four weights and a paragraph mixing many currencies](docs/screenshots/tester.png)

**Glyphs:** every currency sign, with an inspector showing metrics and outlines in each weight.

![Glyph inspector showing the UAE dirham sign next to the grid of all currency signs](docs/screenshots/glyphs.png)

**Download:** every font file, the licence and a ready-to-copy `@font-face` rule.

![Download list with the variable and static fonts, next to a CSS snippet](docs/screenshots/download.png)

### Files

- [`specimen/index.html`](specimen/index.html): a single-file specimen with a weight
  slider. The font is embedded, so it opens straight from disk.
- [`site/`](site): the preview website, with a type tester, glyph inspector, in-use
  mock-ups, downloads and light/dark mode. It is static: upload the folder as-is to
  any static host (GitHub Pages, Vercel, Netlify). It loads its fonts by relative
  URL, so preview it through a web server:

```bash
python3 -m http.server 8766 --directory site
```

Then open http://localhost:8766.

## Build from source

Requires Python 3 and `curl`.

```bash
python3 -m venv .venv
.venv/bin/pip install fonttools brotli uharfbuzz
build/fetch_sources.sh               # download the OFL source fonts into sources/
.venv/bin/python build/build.py      # build the fonts into fonts/
.venv/bin/python build/generate.py   # write the symbol list and run the coverage check
.venv/bin/python build/specimen.py   # write specimen/index.html
.venv/bin/python build/site.py       # write the preview website into site/
```

`generate.py` exits with status 1 if any symbol is missing from any weight, so it
works as a test.

### Project layout

```
build/
  build.py           subset, instance and merge the sources -> fonts/
  new_signs.py       parametric drawings of U+20C1–U+20C4 and the U+1F310 globe
  currency_data.py   the currency symbol list (Unicode, ISO 4217, crypto)
  generate.py        CURRENCY_SYMBOLS.md, data/, SOURCE_COVERAGE.md + coverage check
  specimen.py        specimen/index.html
  site.py            site/
  fetch_sources.sh   download the source fonts
data/                symbol list as JSON / CSV, plus the Unicode and Wise source data
fonts/               built fonts (variable + static, TTF + WOFF2)
sources/             OFL source fonts (Inter, Noto)
specimen/            single-file specimen
site/                preview website
```

## License

Copyright 2026 Miguel Medina – [Untopic.com](https://untopic.com).

Licensed under the [SIL Open Font License 1.1](OFL.txt): free to use, modify and
redistribute, including commercially, as long as the font itself is not sold on its
own. `OFL.txt` also carries the copyright notices of the Inter and Noto source
fonts, as that licence requires.
