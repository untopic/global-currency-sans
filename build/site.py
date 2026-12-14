"""
Build the preview website into site/.

    site/index.html     the page (data inlined)
    site/fonts/*.woff2  web fonts (variable + four statics)
    site/download/*.ttf desktop fonts for the download links

Run after build.py and generate.py:  .venv/bin/python build/site.py
Preview with a local server (the page loads the fonts by relative URL).
"""
import datetime
import html
import json
import os
import shutil
import zipfile

from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
FONTS = os.path.join(ROOT, "fonts")
NEW = {"U+20C1", "U+20C2", "U+20C3", "U+20C4"}
STYLES = [(300, "Light"), (400, "Regular"), (700, "Bold"), (900, "Black")]
SITE_URL = "https://untopic.github.io/global-currency-sans/"
REPO_URL = "https://github.com/untopic/global-currency-sans"
TODAY = datetime.date.today().isoformat()
INDEXNOW_KEY = "d924980822c1477fadb0acbf3986966f"  # IndexNow (Bing, Yandex...): proves we own the site


def kb(path):
    return f"{os.path.getsize(path) / 1024:,.0f} KB"


def main():
    for d in ("fonts", "download"):
        os.makedirs(os.path.join(SITE, d), exist_ok=True)
    vf_woff2 = os.path.join(FONTS, "variable", "GlobalCurrencySans.woff2")
    shutil.copy(vf_woff2, os.path.join(SITE, "fonts", "GlobalCurrencySans-VF.woff2"))
    sizes = [("Variable (300–900)", kb(vf_woff2))]
    downloads = [("Variable font", "GlobalCurrencySans-VF.ttf",
                  os.path.join(FONTS, "variable", "GlobalCurrencySans.ttf"))]
    for w, s in STYLES:
        src = os.path.join(FONTS, "static", f"GlobalCurrencySans-{s}.woff2")
        shutil.copy(src, os.path.join(SITE, "fonts", os.path.basename(src)))
        sizes.append((f"{s} {w}", kb(src)))
        downloads.append((f"{s} {w}", f"GlobalCurrencySans-{s}.ttf",
                          os.path.join(FONTS, "static", f"GlobalCurrencySans-{s}.ttf")))
    for _, name, src in downloads:
        shutil.copy(src, os.path.join(SITE, "download", name))
    shutil.copy(os.path.join(ROOT, "OFL.txt"), os.path.join(SITE, "download", "OFL.txt"))
    zpath = os.path.join(SITE, "download", "GlobalCurrencySans.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(os.path.join(FONTS, "variable", "GlobalCurrencySans.ttf"),
                "GlobalCurrencySans/variable/GlobalCurrencySans.ttf")
        z.write(vf_woff2, "GlobalCurrencySans/variable/GlobalCurrencySans.woff2")
        for _, s in STYLES:
            for ext in ("ttf", "woff2"):
                z.write(os.path.join(FONTS, "static", f"GlobalCurrencySans-{s}.{ext}"),
                        f"GlobalCurrencySans/static/GlobalCurrencySans-{s}.{ext}")
        z.write(os.path.join(ROOT, "OFL.txt"), "GlobalCurrencySans/OFL.txt")

    vf = TTFont(os.path.join(FONTS, "variable", "GlobalCurrencySans.ttf"))
    glyph_count = len(vf.getGlyphOrder())
    cmap_count = len(vf.getBestCmap())

    d = json.load(open(os.path.join(ROOT, "data", "currency-symbols.json"), encoding="utf-8"))
    groups = [
        ("Unicode currency signs", [
            dict(c=r["symbol"], u=r["codepoints"], n=r["unicode_name"].title(), use=r["use"],
                 new=r["codepoints"] in NEW)
            for r in d["unicode_currency_symbols"] if r["in_font"]]),
        ("Other currency signs", [
            dict(c=r["symbol"], u=r["codepoints"], n=r["label"], use=r["use"])
            for r in d["other_currency_signs"] if r["in_font"]]),
        ("Figures", [dict(c=ch, u=f"U+{ord(ch):04X}", n=n, use="")
                     for ch, n in zip("0123456789.,%+−×÷=",
                                      ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven",
                                       "Eight", "Nine", "Full stop", "Comma", "Percent", "Plus",
                                       "Minus", "Multiply", "Divide", "Equals"])]),
    ]
    sc_total = len(d["unicode_currency_symbols"])
    sc_in = sum(r["in_font"] for r in d["unicode_currency_symbols"])
    iso_active = sum(1 for r in d["iso_4217"] if r["status"] == "active")

    data_js = json.dumps(dict(groups=groups), ensure_ascii=False)
    sizes_html = "".join(f"<tr><td>{html.escape(a)}</td><td>{b}</td></tr>" for a, b in sizes)
    dl_html = "".join(
        f'<a class="dl" href="download/{n}" download><span>{html.escape(label)}</span>'
        f'<span class="mute">{kb(src).replace(" KB", "")} KB TTF</span><span aria-hidden="true">↓</span></a>'
        for label, n, src in downloads)
    styles_html = "".join(
        f'<li style="font-weight:{w}"><span>{s}</span><span class="mute">{w}</span></li>' for w, s in STYLES)

    desc = (f"Free, open-source sans-serif font with every currency symbol: all {sc_in} Unicode 18.0 "
            f"currency signs (including the new UAE dirham, Saudi riyal, Omani rial and rufiyaa), "
            f"the symbols of all {iso_active} ISO 4217 currencies and the main crypto signs. "
            f"Variable font, weights 300–900. SIL Open Font License.")
    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@type": "SoftwareSourceCode",
        "name": "Global Currency Sans",
        "description": desc,
        "url": SITE_URL,
        "image": SITE_URL + "og.png",
        "codeRepository": REPO_URL,
        "license": "https://openfontlicense.org/open-font-license-official-text/",
        "isAccessibleForFree": True,
        "keywords": "currency font, currency symbols, Unicode 18.0, ISO 4217, variable font",
        "version": "1.000",
        "dateModified": TODAY,
        "author": {"@type": "Person", "name": "Miguel Medina", "url": "https://untopic.com"},
        "publisher": {"@type": "Organization", "name": "Untopic", "url": "https://untopic.com"},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    }, ensure_ascii=False).replace("</", "<\\/")

    page = TEMPLATE
    for k, v in {
        "%%DESC%%": html.escape(desc), "%%URL%%": SITE_URL, "%%REPO%%": REPO_URL, "%%JSONLD%%": jsonld,
        "%%DATA%%": data_js, "%%ZIP%%": kb(zpath), "%%SIZES%%": sizes_html, "%%DOWNLOADS%%": dl_html,
        "%%STYLES%%": styles_html, "%%GLYPHS%%": f"{glyph_count:,}", "%%CHARS%%": f"{cmap_count:,}",
        "%%SC_IN%%": str(sc_in), "%%SC_TOTAL%%": str(sc_total), "%%ISO%%": str(iso_active),
        "%%CAP%%": str(vf["OS/2"].sCapHeight), "%%XH%%": str(vf["OS/2"].sxHeight),
    }.items():
        page = page.replace(k, v)
    open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(page)
    print("site/index.html")

    # Search engines: social preview image and sitemap.
    og_src = os.path.join(ROOT, "docs", "screenshots", "hero.png")
    if os.path.exists(og_src):
        shutil.copy(og_src, os.path.join(SITE, "og.png"))
    open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{SITE_URL}</loc><lastmod>{TODAY}</lastmod></url>\n"
        f"  <url><loc>{SITE_URL}llms.txt</loc><lastmod>{TODAY}</lastmod></url>\n"
        "</urlset>\n")
    # GitHub Pages skips files starting with "_" or "." only under Jekyll; keep it off.
    open(os.path.join(SITE, ".nojekyll"), "w").close()
    # Favicon and touch icon, the same as untopic.com.
    for icon in ("favicon.png", "webclip.png"):
        shutil.copy(os.path.join(ROOT, "assets", icon), os.path.join(SITE, icon))
    open(os.path.join(SITE, f"{INDEXNOW_KEY}.txt"), "w").write(INDEXNOW_KEY)

    # AI models: llms.txt (https://llmstxt.org), a plain-Markdown summary of the site.
    others = ", ".join(r["symbol"] for r in d["other_currency_signs"] if r["in_font"])
    sc = " ".join(r["symbol"] for r in d["unicode_currency_symbols"] if r["in_font"])
    raw = REPO_URL.replace("github.com", "raw.githubusercontent.com") + "/main/"
    open(os.path.join(SITE, "llms.txt"), "w", encoding="utf-8").write(f"""# Global Currency Sans

> {desc}

Global Currency Sans is a neo-grotesque (Helvetica-style) sans-serif typeface by Miguel Medina (Untopic.com), 2026. It is made to set prices, invoices, tables and financial interfaces in any currency with one font. Latin, Greek, Cyrillic, figures and most currency signs come from Inter; signs and local abbreviations in other scripts (Arabic, Armenian, Bengali, Devanagari, Ethiopic, Georgian, Gujarati, Hebrew, Khmer, N'Ko, Sinhala, Tamil, Thaana, Thai, Wancho, CJK) come from Noto. The four newest Unicode currency signs were drawn for this font: U+20C1 Saudi riyal, U+20C2 Maldivian rufiyaa, U+20C3 UAE dirham and U+20C4 Omani rial. Most system fonts do not have them yet.

Key facts:

- Coverage: {sc_in} of {sc_total} Unicode 18.0 currency signs (General Category Sc; only the historic U+20A0 euro-currency sign is left out on purpose), the symbols and local abbreviations of all {iso_active} active ISO 4217 currencies, and crypto signs (₿ Ξ Ł ɱ).
- Formats: variable TTF and WOFF2 (weight axis 300–900), static Light 300, Regular 400, Bold 700, Black 900.
- License: SIL Open Font License 1.1. Free for personal and commercial use.
- Glyphs: {glyph_count:,}; mapped characters: {cmap_count:,}.
- Unicode currency signs in the font: {sc}
- Other currency signs in the font: {others}

## Use on the web

```css
@font-face {{
  font-family: "Global Currency Sans";
  src: url("GlobalCurrencySans-VF.woff2") format("woff2");
  font-weight: 300 900;
  font-display: swap;
}}
.price {{ font-family: "Global Currency Sans", sans-serif; }}
```

UAE dirham: `&#x20C3;` (U+20C3). Saudi riyal: `&#x20C1;` (U+20C1). Omani rial: `&#x20C4;` (U+20C4). Rufiyaa: `&#x20C2;` (U+20C2).

## Downloads

- [All fonts (zip)]({SITE_URL}download/GlobalCurrencySans.zip): variable and static, TTF and WOFF2, with the licence
- [Variable font, TTF]({SITE_URL}download/GlobalCurrencySans-VF.ttf)
- [Variable font, WOFF2]({SITE_URL}fonts/GlobalCurrencySans-VF.woff2)

## Docs

- [Website]({SITE_URL}): specimens, type tester, glyph inspector, downloads
- [Source code and README]({REPO_URL})
- [Complete list of currency symbols]({raw}CURRENCY_SYMBOLS.md): every symbol, code point, currency and whether the font draws it
- [Symbol data, JSON]({raw}data/currency-symbols.json)
- [Coverage check against public currency lists]({raw}SOURCE_COVERAGE.md)

## Optional

- [License]({SITE_URL}download/OFL.txt)
""")
    print("site/og.png, site/sitemap.xml, site/llms.txt")


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Global Currency Sans – free font with every currency symbol</title>
<meta name="description" content="%%DESC%%">
<meta name="author" content="Miguel Medina - Untopic.com">
<link rel="icon" type="image/png" sizes="32x32" href="favicon.png">
<link rel="apple-touch-icon" href="webclip.png">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="keywords" content="currency font, currency symbols font, money font, Unicode currency signs, ISO 4217, UAE dirham sign, Saudi riyal sign, Omani rial sign, rufiyaa sign, variable font, free font, OFL">
<link rel="canonical" href="%%URL%%">
<link rel="alternate" type="text/plain" title="LLM summary" href="%%URL%%llms.txt">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Global Currency Sans">
<meta property="og:title" content="Global Currency Sans – every currency symbol in one font">
<meta property="og:description" content="%%DESC%%">
<meta property="og:url" content="%%URL%%">
<meta property="og:image" content="%%URL%%og.png">
<meta property="og:image:width" content="1440">
<meta property="og:image:height" content="900">
<meta property="og:image:alt" content="Global Currency Sans set large above the dirham, dollar, euro, pound, yen, rupee, ruble and baht signs">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Global Currency Sans – every currency symbol in one font">
<meta name="twitter:description" content="%%DESC%%">
<meta name="twitter:image" content="%%URL%%og.png">
<script type="application/ld+json">%%JSONLD%%</script>
<script>
// apply the saved theme before first paint
try { const t = localStorage.getItem("gcs-theme"); if (t) document.documentElement.dataset.theme = t; } catch (e) {}
</script>
<style>
@font-face { font-family: "GCS"; src: url("fonts/GlobalCurrencySans-VF.woff2") format("woff2"); font-weight: 300 900; font-display: swap; }

:root {
  --bg: #ffffff; --fg: #0b0b0c; --mute: #77777e; --line: #e3e3e6; --soft: #f4f4f5;
  --accent: #0a7d5a; --hover: #00b877; --fab-hover: #3dffae; --sel-bg: #0b0b0c; --sel-fg: #ffffff;
  color-scheme: light;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #000000; --fg: #f4f4f2; --mute: #8b8b92; --line: #26262a; --soft: #121214;
    --accent: #4fd1a1; --hover: #3dffae; --fab-hover: #00a36a; --sel-bg: #f4f4f2; --sel-fg: #000000; color-scheme: dark;
  }
}
:root[data-theme="dark"] {
  --bg: #000000; --fg: #f4f4f2; --mute: #8b8b92; --line: #26262a; --soft: #121214;
  --accent: #4fd1a1; --hover: #3dffae; --fab-hover: #00a36a; --sel-bg: #f4f4f2; --sel-fg: #000000; color-scheme: dark;
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; scroll-padding-top: 64px; }
body { margin: 0; background: var(--bg); color: var(--fg); font: 400 15px/1.5 Helvetica, "Helvetica Neue", Arial, "GCS", sans-serif; -webkit-font-smoothing: antialiased; transition: background .2s, color .2s; }
a { color: inherit; }
/* the page is set in Helvetica; everything that previews the font uses it */
.hero, .styles ul, .axis-out, .spec .big, .tester, .para, .stage .glyph, .cells, #gc {
  font-family: "GCS", Helvetica, "Helvetica Neue", Arial, sans-serif;
}
button, select, input { font: inherit; color: inherit; }
.cells button { font-family: inherit; }
.mute { color: var(--mute); }
.wrap { padding: 0 20px; max-width: 1440px; margin: 0 auto; }
section { padding: 56px 0 24px; border-top: 1px solid var(--line); }
section > h2 { font-size: 15px; font-weight: 500; margin: 0 0 28px; }

/* top bar */
header { position: sticky; top: 0; z-index: 20; background: var(--bg); transition: background .2s; }
header .wrap { display: flex; align-items: center; gap: 22px; height: 52px; }
header .name { font-weight: 500; text-decoration: none; white-space: nowrap; min-width: 0; overflow: hidden; text-overflow: ellipsis; }
header .pill { flex: none; }
header .crumb { color: var(--mute); white-space: nowrap; }
header .spacer { flex: 1; }
.globe { font-family: "GCS", sans-serif; font-variant-emoji: text; }
/* the globe is wider than the G: scale it to the G's width, centred on the capitals */
.hero h1 .globe { font-size: .87em; position: relative; top: -.054em; }
.pill { display: inline-flex; align-items: center; gap: 8px; min-height: 36px; padding: 6px 14px; border: 0; border-radius: 999px; background: var(--soft); color: var(--fg); text-decoration: none; white-space: nowrap; cursor: pointer; transition: background-color .12s ease-out; }
.pill:hover { background: var(--line); }
.pill svg { width: 16px; height: 16px; }
.theme { padding: 6px 10px; }
.pick { justify-content: space-between; }
.pick::after { content: ""; width: 7px; height: 7px; margin: -4px 2px 0 4px; border: solid currentColor; border-width: 0 1.3px 1.3px 0; transform: rotate(45deg); }
#jump { min-width: 126px; }
#gw { margin-left: 6px; }

/* dropdown panel: a popover, placed under the button that opens it */
.panel { width: min(240px, 100vw - 32px); padding: 10px; border: 0; border-radius: 20px; background: var(--bg); color: var(--fg); box-shadow: 0 0 0 1px var(--line), 0 16px 48px #00000018; }
.panel a, .panel button { display: flex; gap: 14px; width: 100%; padding: 9px 12px; border: 0; border-radius: 12px; background: none; text-align: left; text-decoration: none; cursor: pointer; }
.panel :is(a, button):is(:hover, [aria-current]) { background: var(--soft); }
.panel span { color: var(--mute); font-variant-numeric: tabular-nums; }
/* without anchor positioning the browser centres the panel on the screen */
@supports (position-area: bottom) {
  .panel { inset: auto; margin: 8px 0; position-area: bottom span-right; }
  #jumpPanel { position-area: bottom span-left; }
}
@media (prefers-reduced-motion: no-preference) {
  .panel { transition: opacity .14s ease-out, transform .14s ease-out; }
  @starting-style { .panel:popover-open { opacity: 0; transform: translateY(-6px); } }
}
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }

/* hero */
.hero { padding: 40px 0 56px; }
.hero h1 { font-size: clamp(52px, 11.5vw, 200px); line-height: .92; font-weight: 700; letter-spacing: -.03em; margin: 0; }
.hero .signs { font-size: clamp(64px, 15vw, 260px); line-height: 1.05; font-weight: 400; letter-spacing: .02em; margin: 18px 0 0; white-space: nowrap; overflow: hidden; }
.hero .signs span { display: inline-block; animation: w 6s ease-in-out infinite alternate; }
@keyframes w { from { font-weight: 300; } to { font-weight: 900; } }
@media (prefers-reduced-motion: reduce) { .hero .signs span { animation: none; } }

/* information */
.info { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; }
.info p { font-size: clamp(20px, 2.2vw, 28px); line-height: 1.3; margin: 0; max-width: 34ch; }
details { border-top: 1px solid var(--line); }
details:last-of-type { border-bottom: 1px solid var(--line); }
summary { list-style: none; cursor: pointer; padding: 12px 0; display: flex; gap: 10px; align-items: center; }
summary::-webkit-details-marker { display: none; }
summary::before { content: "▸"; font-size: 11px; transition: transform .15s; }
details[open] summary::before { transform: rotate(90deg); }
details .body { padding: 0 0 16px 21px; color: var(--mute); }
details table { border-collapse: collapse; width: 100%; max-width: 420px; }
details td { padding: 3px 0; border-bottom: 1px solid var(--line); }
details td + td { text-align: right; color: var(--fg); font-variant-numeric: tabular-nums; }
.links { display: flex; gap: 24px; flex-wrap: wrap; margin-top: 18px; }
.links a { text-decoration: none; }
.links a:hover { color: var(--hover); }

/* styles */
.styles { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; }
.styles ul { list-style: none; margin: 0; padding: 0; font-size: clamp(30px, 4vw, 52px); line-height: 1.15; }
.styles li { display: flex; justify-content: space-between; align-items: baseline; border-bottom: 1px solid var(--line); padding: 6px 0; }
.styles li .mute { font-size: 15px; font-weight: 400; }
.styles .note { color: var(--mute); max-width: 44ch; }
.axis { margin-top: 18px; display: flex; align-items: center; gap: 12px; }
.axis input { flex: 1; max-width: 360px; accent-color: var(--fg); }
.axis-out { font-size: clamp(40px, 6vw, 84px); line-height: 1.1; margin-top: 12px; }

/* specimens */
.spec { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 20px; }
.spec figure { margin: 0; border-top: 1px solid var(--line); padding: 10px 0 26px; min-width: 0; }
.spec figcaption { font-size: 13px; color: var(--mute); }
.spec .big { font-size: clamp(56px, 9vw, 150px); line-height: 1.05; white-space: nowrap; overflow: hidden; text-overflow: clip; }

/* tester */
.controls { display: flex; flex-wrap: wrap; gap: 12px 24px; align-items: center; margin-bottom: 16px; color: var(--mute); }
.controls label { display: inline-flex; gap: 10px; align-items: center; }
.controls input[type=range] { width: 160px; accent-color: var(--fg); }
.controls output { color: var(--fg); min-width: 4ch; font-variant-numeric: tabular-nums; }
.seg { display: inline-flex; gap: 2px; padding: 3px; border: 1px solid var(--line); border-radius: 999px; }
.seg button { background: transparent; border: 0; padding: 7px 18px; border-radius: 999px; cursor: pointer; }
.seg button[aria-pressed="true"] { background: var(--sel-bg); color: var(--sel-fg); }
.tester .row { border-top: 1px solid var(--line); padding: 8px 0 14px; }
.tester .row .lbl { font-size: 13px; color: var(--mute); display: block; }
.tester [contenteditable] { outline: none; line-height: 1.12; overflow-wrap: anywhere; }
.tester [contenteditable]:focus { caret-color: var(--accent); }
.para { columns: 2 320px; column-gap: 40px; font-size: 17px; line-height: 1.55; margin-top: 30px; }


/* glyphs */
.gtools { display: flex; flex-wrap: wrap; gap: 12px 22px; align-items: center; margin-bottom: 20px; color: var(--mute); }
.switch { display: inline-flex; align-items: center; gap: 10px; cursor: pointer; }
.switch input { appearance: none; width: 34px; height: 20px; border-radius: 999px; background: var(--line); position: relative; cursor: pointer; margin: 0; transition: background .15s; }
.switch input::after { content: ""; position: absolute; top: 2px; left: 2px; width: 16px; height: 16px; border-radius: 50%; background: var(--bg); transition: transform .15s; }
.switch input:checked { background: var(--fg); }
.switch input:checked::after { transform: translateX(14px); }
.gl { display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); gap: 28px; align-items: start; }
.inspect { position: sticky; top: 72px; border: 1px solid var(--line); border-radius: 4px; padding: 14px 16px; }
.inspect .meta { display: flex; gap: 8px; align-items: center; justify-content: flex-end; }
.inspect .meta span { border: 1px solid var(--line); border-radius: 3px; padding: 1px 7px; font-size: 13px; font-variant-numeric: tabular-nums; }
.stage { position: relative; height: 0; padding-bottom: 92%; overflow: hidden; }
.stage .glyph { position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%); text-align: center; font-size: var(--gs); line-height: 1.362; white-space: nowrap; }
.stage .glyph.outline { color: transparent; -webkit-text-stroke: 1.5px var(--fg); }
.stage .m { position: absolute; left: 0; right: 0; border-top: 1px solid var(--line); font-size: 11px; color: var(--mute); display: flex; justify-content: space-between; }
.stage .m span { transform: translateY(-120%); background: var(--bg); padding: 0 4px; }
.inspect h3 { font-size: 17px; font-weight: 500; margin: 6px 0 2px; }
.inspect p { margin: 0; color: var(--mute); }
.gset h4 { font-size: 13px; font-weight: 400; color: var(--mute); margin: 18px 0 8px; }
.gset h4:first-child { margin-top: 0; }
.cells { display: grid; grid-template-columns: repeat(auto-fill, minmax(46px, 1fr)); border-left: 1px solid var(--line); border-top: 1px solid var(--line); }
.cells button { aspect-ratio: 1; border: 0; border-right: 1px solid var(--line); border-bottom: 1px solid var(--line); background: transparent; font-size: 22px; cursor: pointer; padding: 0; position: relative; }
.cells button:hover { background: var(--soft); }
.cells button[aria-pressed="true"] { background: var(--sel-bg); color: var(--sel-fg); }
.cells button.new::after { content: ""; position: absolute; top: 4px; right: 4px; width: 5px; height: 5px; border-radius: 50%; background: var(--accent); }
.legend { font-size: 13px; color: var(--mute); margin-top: 12px; display: flex; align-items: center; gap: 8px; }
.legend i { width: 6px; height: 6px; border-radius: 50%; background: var(--accent); display: inline-block; }

/* floating download button */
.fab { position: fixed; right: max(20px, env(safe-area-inset-right)); bottom: max(20px, env(safe-area-inset-bottom)); z-index: 50;
  display: inline-flex; align-items: center; gap: 10px; padding: 13px 20px 13px 16px; border-radius: 999px;
  background: var(--fg); color: var(--bg); text-decoration: none; font-size: 15px; font-weight: 700;
  box-shadow: 0 10px 30px -10px rgba(0,0,0,.45); transition: transform .15s ease, box-shadow .15s ease, color .15s ease; }
.fab:hover { color: var(--fab-hover); box-shadow: 0 14px 34px -10px rgba(0,0,0,.5); }
.fab:active { transform: translateY(0) scale(.97); }
.fab:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
.fab svg { width: 18px; height: 18px; flex: none; }
.fab small { font-weight: 400; opacity: .7; font-size: 12px; }
@media (max-width: 480px) { .fab small { display: none; } .fab { padding: 12px 16px 12px 14px; } }
@media (prefers-reduced-motion: reduce) { .fab { transition: none; }  }

/* downloads */
.dls { display: grid; grid-template-columns: 1fr 1fr; gap: 40px; }
.dl { display: grid; grid-template-columns: 1fr auto 24px; gap: 16px; text-decoration: none; border-top: 1px solid var(--line); padding: 12px 0; font-size: 20px; align-items: baseline; }
.dl:last-child { border-bottom: 1px solid var(--line); }
.dl .mute { font-size: 13px; }
.dl:hover { color: var(--hover); }
pre { background: var(--soft); padding: 16px; border-radius: 4px; overflow-x: auto; font: 13px/1.5 ui-monospace, SFMono-Regular, Menlo, monospace; margin: 0; }
footer { border-top: 1px solid var(--line); padding: 28px 0 96px; color: var(--mute); font-size: 13px; display: flex; flex-wrap: wrap; gap: 12px 28px; justify-content: space-between; }
footer a { text-decoration: none; } footer a:hover { color: var(--fg); }

@media (max-width: 860px) {
  .info, .styles, .dls, .gl { grid-template-columns: 1fr; }
  .spec { grid-template-columns: 1fr; }
  .inspect { position: static; }
}
@media (max-width: 480px) {
  .wrap { padding: 0 16px; }
  header .wrap { gap: 8px; }
  header .crumb { display: none; }
  .gh .lbl { display: none; }
  .gh { padding: 6px 10px; }
}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <a class="name" href="#top">Global Currency Sans</a>
    <span class="crumb">Variable font | 4 weights</span>
    <span class="spacer"></span>
    <a class="pill gh" href="%%REPO%%" aria-label="Source code on GitHub">
      <svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0 0 16 8c0-4.42-3.58-8-8-8z"/></svg>
      <span class="lbl">GitHub</span>
    </a>
    <button class="pill pick" id="jump" type="button" popovertarget="jumpPanel" aria-label="Sections">Sections</button>
    <nav class="panel" id="jumpPanel" popover aria-label="Sections">
      <a href="#information">Information</a>
      <a href="#styles">Styles</a>
      <a href="#specimens">Specimens</a>
      <a href="#tester">Type tester</a>
      <a href="#glyphs">Glyphs</a>
      <a href="#download">Download</a>
    </nav>
    <button class="pill theme" id="theme" type="button" aria-label="Switch to dark mode">
      <svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg>
    </button>
  </div>
</header>

<main class="wrap" id="top">
  <div class="hero">
    <h1><span class="globe" aria-hidden="true">&#x1F310;&#xFE0E;</span> Global Currency Sans</h1>
    <p class="signs" aria-label="Currency signs in a weight animation"><span>⃃$€£¥₹₽₿</span></p>
  </div>

  <section id="information">
    <h2>Information</h2>
    <div class="info">
      <p>A sans serif for money. It draws every currency sign in Unicode 18.0, including the new UAE dirham, Saudi riyal, Omani rial and rufiyaa, plus the letters, scripts and ideographs that %%ISO%% currencies use to write their symbols.</p>
      <div>
        <details>
          <summary>Technical details</summary>
          <div class="body"><table>
            <tr><td>Format</td><td>Variable TTF / WOFF2, static TTF / WOFF2</td></tr>
            <tr><td>Weight axis</td><td>300–900</td></tr>
            <tr><td>Static weights</td><td>Light, Regular, Bold, Black</td></tr>
            <tr><td>Glyph count</td><td>%%GLYPHS%%</td></tr>
            <tr><td>Characters</td><td>%%CHARS%%</td></tr>
            <tr><td>Unicode currency signs</td><td>%%SC_IN%% of %%SC_TOTAL%%</td></tr>
            <tr><td>Units per em</td><td>1000</td></tr>
          </table></div>
        </details>
        <details>
          <summary>Script support</summary>
          <div class="body">Latin, Greek, Cyrillic, Arabic, Hebrew, Armenian, Georgian, Devanagari, Bengali, Gujarati, Tamil, Sinhala, Thai, Khmer, Ethiopic, Thaana, N'Ko, Wancho, Indic Siyaq numbers, Tamil supplement, plus Japanese, Korean and Chinese currency characters (元 円 圓 圆 원 銭 角 块).</div>
        </details>
        <details>
          <summary>Web font file sizes</summary>
          <div class="body"><table>%%SIZES%%</table></div>
        </details>
        <details>
          <summary>Credits & licence</summary>
          <div class="body"><table><tr><td>Design</td><td><a href="https://untopic.com">Miguel Medina - Untopic.com</a></td></tr><tr><td>Year</td><td>2026</td></tr><tr><td>Licence</td><td>SIL Open Font License 1.1</td></tr></table><p style="margin:10px 0 0">The signs U+20C1–U+20C4 were drawn for this font after the official central bank designs.</p></div>
        </details>
        <div class="links"><a href="#download">Download fonts ↓</a><a href="#glyphs">See all glyphs ↓</a></div>
      </div>
    </div>
  </section>

  <section id="styles">
    <h2>4 styles + variable</h2>
    <div class="styles">
      <ul>%%STYLES%%</ul>
      <div>
        <p class="note">The variable font covers every weight from 300 to 900. Drag to try any value in between.</p>
        <div class="axis"><span class="mute">wght</span><input id="axis" type="range" min="300" max="900" value="550" aria-label="Weight"><output id="axisOut">550</output></div>
        <div class="axis-out" id="axisDemo" style="font-weight:550">⃃ 4,980.50</div>
      </div>
    </div>
  </section>

  <section id="specimens">
    <h2>Specimens</h2>
    <div class="spec">
      <figure><figcaption>Light</figcaption><div class="big" style="font-weight:300">€1,250</div></figure>
      <figure><figcaption>Regular</figcaption><div class="big" style="font-weight:400">⃃ 899</div></figure>
      <figure><figcaption>Bold</figcaption><div class="big" style="font-weight:700">¥36,000</div></figure>
      <figure><figcaption>Black</figcaption><div class="big" style="font-weight:900">₹7,450</div></figure>
      <figure><figcaption>Light</figcaption><div class="big" style="font-weight:300">⃁ 120.00</div></figure>
      <figure><figcaption>Regular</figcaption><div class="big" style="font-weight:400">£48.99</div></figure>
      <figure><figcaption>Bold</figcaption><div class="big" style="font-weight:700">₿0.042</div></figure>
      <figure><figcaption>Black</figcaption><div class="big" style="font-weight:900">$2.5M</div></figure>
    </div>
  </section>

  <section id="tester">
    <h2>Type tester</h2>
    <div class="controls">
      <label>Size <input id="size" type="range" min="16" max="160" value="64"><output id="sizeOut">64 px</output></label>
      <span class="seg" role="group" aria-label="Alignment">
        <button type="button" data-al="left" aria-pressed="true">Left</button><button type="button" data-al="center" aria-pressed="false">Centre</button><button type="button" data-al="right" aria-pressed="false">Right</button>
      </span>
      <span>Click any line to type</span>
    </div>
    <div class="tester" id="tester-box">
      <div class="row"><span class="lbl">Light 300</span><div contenteditable="true" spellcheck="false" style="font-weight:300">Prices from ⃃ 1,250 or € 299 a month</div></div>
      <div class="row"><span class="lbl">Regular 400</span><div contenteditable="true" spellcheck="false" style="font-weight:400">Total due: ₹ 24,580.75 (incl. ₹ 3,750 tax)</div></div>
      <div class="row"><span class="lbl">Bold 700</span><div contenteditable="true" spellcheck="false" style="font-weight:700">Exchange $ £ € ¥ ₩ ₪ ₺ ₴ ₸ ₼ ₾</div></div>
      <div class="row"><span class="lbl">Black 900</span><div contenteditable="true" spellcheck="false" style="font-weight:900">SALE ⃁ 49&emsp;⃄ 12&emsp;⃂ 340</div></div>
    </div>
    <div class="para" contenteditable="true" spellcheck="false">Invoices, price lists and dashboards rarely stay in one currency. A booking in Dubai is quoted in dirhams (⃃ 1,840), paid by card in euros (€ 432.10) and reported in dollars ($ 501.27). A grocery receipt in Riyadh now shows the new riyal sign (⃁ 86.50); a bill in Muscat, the Omani rial (⃄ 3.200); a guesthouse in Malé, the rufiyaa (⃂ 1,540). Local abbreviations sit alongside them: د.إ for the dirham, лв for the old lev, रु in Nepal, රු in Sri Lanka, ብር in Ethiopia, 円 in Japan and 원 in Korea. Every one of these is set in the same sans, with the same figures, at every weight from Light to Black.</div>
  </section>

  <section id="glyphs">
    <h2>Glyphs</h2>
    <div class="gtools">
      <span>Weight <button class="pill pick" id="gw" type="button" popovertarget="gwPanel" aria-label="Glyph weight: Regular">Regular</button></span>
      <div class="panel" id="gwPanel" popover role="group" aria-label="Glyph weight">
        <button type="button" value="300" popovertarget="gwPanel" popovertargetaction="hide"><span>300</span>Light</button>
        <button type="button" value="400" popovertarget="gwPanel" popovertargetaction="hide" aria-current="true"><span>400</span>Regular</button>
        <button type="button" value="700" popovertarget="gwPanel" popovertargetaction="hide"><span>700</span>Bold</button>
        <button type="button" value="900" popovertarget="gwPanel" popovertargetaction="hide"><span>900</span>Black</button>
      </div>
      <label class="switch"><input type="checkbox" id="outline"> Show outlines</label>
    </div>
    <div class="gl">
      <div class="inspect" aria-live="polite">
        <div class="meta"><span id="gu">U+20C3</span><span id="gc">⃃</span></div>
        <div class="stage" id="stage">
          <div class="m" data-v="1069"><span>Ascender</span><span>1069</span></div>
          <div class="m" data-v="%%CAP%%"><span>Cap height</span><span>%%CAP%%</span></div>
          <div class="m" data-v="%%XH%%"><span>x-height</span><span>%%XH%%</span></div>
          <div class="m" data-v="0"><span>Baseline</span><span>0</span></div>
          <div class="m" data-v="-293"><span>Descender</span><span>−293</span></div>
          <div class="glyph" id="gbig">⃃</div>
        </div>
        <h3 id="gn">UAE Dirham Sign</h3>
        <p id="guse">AED (Unicode 18.0)</p>
      </div>
      <div class="gset" id="gset"></div>
    </div>
  </section>

  <section id="download">
    <h2>Download</h2>
    <div class="dls">
      <div>%%DOWNLOADS%%<a class="dl" href="download/OFL.txt" download><span>Licence</span><span class="mute">SIL OFL 1.1</span><span aria-hidden="true">↓</span></a></div>
      <div>
        <p class="mute" style="margin-top:0">Use on the web</p>
<pre>@font-face {
  font-family: "Global Currency Sans";
  src: url("GlobalCurrencySans-VF.woff2")
       format("woff2");
  font-weight: 300 900;
  font-display: swap;
}
.price {
  font-family: "Global Currency Sans";
  font-weight: 700;
}

/* UAE dirham: &amp;#x20C3; → ⃃ */</pre>
      </div>
    </div>
  </section>

  <footer>
    <span>Global Currency Sans © 2026 <a href="https://untopic.com">Miguel Medina - Untopic.com</a></span>
    <span>SIL Open Font License 1.1</span>
    <a href="#top">Back to top ↑</a>
  </footer>
</main>

<a class="fab" href="download/GlobalCurrencySans.zip" download aria-label="Download all fonts (zip, %%ZIP%%)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11m0 0l-4.5-4.5M12 15l4.5-4.5M5 19.5h14"/></svg>Download fonts <small>%%ZIP%%</small></a>
<script>
const DATA = %%DATA%%;
const root = document.documentElement;

/* theme: follows the system until the visitor picks one */
const themeBtn = document.getElementById("theme");
const mq = matchMedia("(prefers-color-scheme: dark)");
const isDark = () => root.dataset.theme ? root.dataset.theme === "dark" : mq.matches;
function paintThemeBtn() {
  themeBtn.setAttribute("aria-label", `Switch to ${isDark() ? "light" : "dark"} mode`);
}
themeBtn.addEventListener("click", () => {
  root.dataset.theme = isDark() ? "light" : "dark";
  try { localStorage.setItem("gcs-theme", root.dataset.theme); } catch (e) {}
  paintThemeBtn();
});
mq.addEventListener("change", paintThemeBtn);
paintThemeBtn();

/* section jump */
const jump = document.getElementById("jump"), jumpPanel = document.getElementById("jumpPanel");
const jumpLinks = [...jumpPanel.querySelectorAll("a")];
const spySections = jumpLinks.map(a => document.querySelector(a.hash));
jumpPanel.addEventListener("click", e => { if (e.target.closest("a")) jumpPanel.hidePopover(); });
/* the button shows the section being read: the last one whose top has
   passed a line just under the sticky header ("Sections" above the first) */
function spy() {
  const line = document.querySelector("header").offsetHeight + innerHeight * 0.25;
  let cur = "";
  for (const sec of spySections) if (sec.getBoundingClientRect().top <= line) cur = sec.id;
  if (innerHeight + scrollY >= document.documentElement.scrollHeight - 2) cur = spySections.at(-1).id;
  const link = jumpLinks.find(a => a.hash === "#" + cur), name = link ? link.textContent : "Sections";
  if (jump.textContent === name) return;
  jump.textContent = name;
  jump.setAttribute("aria-label", link ? `Go to section, now at ${name}` : "Sections");
  for (const a of jumpLinks) a === link ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current");
}
let spyQueued = false;
addEventListener("scroll", () => {
  if (!spyQueued) { spyQueued = true; requestAnimationFrame(() => { spyQueued = false; spy(); }); }
}, { passive: true });
addEventListener("resize", spy);
spy();

/* weight axis */
const axis = document.getElementById("axis");
axis.addEventListener("input", () => {
  document.getElementById("axisOut").textContent = axis.value;
  document.getElementById("axisDemo").style.fontWeight = axis.value;
});

/* tester */
const tester = document.getElementById("tester-box"), size = document.getElementById("size");
function setSize() { tester.style.fontSize = size.value + "px"; document.getElementById("sizeOut").textContent = size.value + " px"; }
size.addEventListener("input", setSize); setSize();
document.querySelectorAll(".seg button").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll(".seg button").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
  tester.style.textAlign = b.dataset.al;
}));

/* glyphs */
const gset = document.getElementById("gset"), gbig = document.getElementById("gbig"), stage = document.getElementById("stage");
let current = null;
function select(g, btn) {
  if (current) current.setAttribute("aria-pressed", "false");
  btn.setAttribute("aria-pressed", "true"); current = btn;
  gbig.textContent = g.c;
  document.getElementById("gc").textContent = g.c;
  document.getElementById("gu").textContent = g.u;
  document.getElementById("gn").textContent = g.n;
  document.getElementById("guse").textContent = g.use || " ";
}
let first = null;
DATA.groups.forEach(([title, items]) => {
  const h = document.createElement("h4"); h.textContent = title; gset.append(h);
  const box = document.createElement("div"); box.className = "cells";
  items.forEach(g => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = g.c; b.title = `${g.u} ${g.n}`;
    b.setAttribute("aria-label", `${g.n}, ${g.u}`); b.setAttribute("aria-pressed", "false");
    if (g.new) b.classList.add("new");
    b.addEventListener("click", () => select(g, b));
    box.append(b);
    if (g.u === "U+20C3") first = [g, b];
  });
  gset.append(box);
});
const lg = document.createElement("div"); lg.className = "legend"; lg.innerHTML = "<i></i> Drawn for this font: U+20C1–U+20C4"; gset.append(lg);
if (first) select(...first);

// place metric lines: glyph box is 1.362em tall (ascender 1069 + descender 293)
function layoutStage() {
  const h = stage.clientHeight, fs = h * 0.56;
  stage.style.setProperty("--gs", fs + "px");
  const boxTop = h / 2 - fs * 1.362 / 2, base = boxTop + fs * 1.069;
  stage.querySelectorAll(".m").forEach(m => { m.style.top = (base - (+m.dataset.v) * fs / 1000) + "px"; });
}
new ResizeObserver(layoutStage).observe(stage);
document.getElementById("gwPanel").addEventListener("click", e => {
  const b = e.target.closest("button"), gw = document.getElementById("gw");
  if (!b) return;
  gbig.style.fontWeight = gset.style.fontWeight = b.value;
  gw.textContent = b.lastChild.textContent;
  gw.setAttribute("aria-label", `Glyph weight: ${gw.textContent}`);
  e.currentTarget.querySelector("[aria-current]").removeAttribute("aria-current");
  b.setAttribute("aria-current", "true");
});
document.getElementById("outline").addEventListener("change", e => gbig.classList.toggle("outline", e.target.checked));
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
