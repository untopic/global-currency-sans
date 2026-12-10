"""Write specimen/index.html from data/currency-symbols.json."""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "data", "currency-symbols.json"), encoding="utf-8"))
NEW = {"U+20C1", "U+20C2", "U+20C3", "U+20C4"}


def cell(sym, cp, label, new=False):
    return (f'<figure class="g{" new" if new else ""}" title="{html.escape(cp)} {html.escape(label)}">'
            f'<span class="s">{html.escape(sym)}</span><figcaption><b>{html.escape(label)}</b>'
            f'<i>{html.escape(cp)}</i></figcaption></figure>')


# Embed the font so the page works when opened as a file or as a snapshot,
# not only from a web server.
# The page embeds a copy of the variable font cut down to the characters it
# uses (filled in below, once the page text exists).
import base64  # noqa: E402
import io  # noqa: E402
from fontTools import subset as _subset  # noqa: E402
from fontTools.ttLib import TTFont as _TTFont  # noqa: E402
FONT_B64 = "{FONT_B64}"


def page_font_b64(text):
    f = _TTFont(os.path.join(ROOT, "fonts", "variable", "GlobalCurrencySans.ttf"))
    o = _subset.Options()
    o.layout_features = ["*"]
    o.flavor = "woff2"
    o.name_IDs = ["*"]
    s = _subset.Subsetter(o)
    s.populate(text=text + "".join(chr(c) for c in range(0x20, 0x7F)))
    s.subset(f)
    f.flavor = "woff2"
    buf = io.BytesIO()
    f.save(buf)
    return base64.b64encode(buf.getvalue()).decode()

sc = "".join(cell(r["symbol"], r["codepoints"], r["label"], r["codepoints"] in NEW)
             for r in d["unicode_currency_symbols"] if r["in_font"])
other = "".join(cell(r["symbol"], r["codepoints"], r["label"]) for r in d["other_currency_signs"])
rows = "".join(
    f'<tr><td class="c">{r["code"]}</td><td>{html.escape(r["currency"])}'
    f'{" <em>withdrawn</em>" if r["status"] == "withdrawn" else ""}</td>'
    f'<td class="sy">{"".join(f"<span>{html.escape(s)}</span>" for s in r["symbols"])}</td></tr>'
    for r in d["iso_4217"])
crypto = "".join(
    f'<tr><td class="c">{r["code"]}</td><td>{html.escape(r["currency"])}</td>'
    f'<td class="sy">{"".join(f"<span>{html.escape(s)}</span>" for s in r["symbols"])}</td></tr>'
    for r in d["crypto"])

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Global Currency Sans</title>
<style>
@font-face {{ font-family: "GCS"; src: url("data:font/woff2;base64,{FONT_B64}") format("woff2"); font-weight: 300 900; font-display: block; }}
:root {{ --bg:#fbfaf7; --fg:#16161a; --mute:#6b6b74; --line:#e4e2dc; --card:#fff; --accent:#0a7d5a; --w:400; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#121214; --fg:#f2f1ee; --mute:#9a9aa3; --line:#2a2a2f; --card:#1a1a1e; --accent:#4fd1a1; }} }}
:root[data-theme="dark"] {{ --bg:#121214; --fg:#f2f1ee; --mute:#9a9aa3; --line:#2a2a2f; --card:#1a1a1e; --accent:#4fd1a1; }}
* {{ box-sizing: border-box; }}
body {{ margin:0; background:var(--bg); color:var(--fg); font:15px/1.5 "GCS", system-ui, sans-serif; font-weight:400; }}
main {{ max-width:1180px; margin:0 auto; padding:40px 16px 80px; }}
h1 {{ font-size:clamp(36px,7vw,76px); line-height:1; margin:0 0 12px; font-weight:var(--w); letter-spacing:-.02em; }}
h2 {{ font-size:22px; margin:56px 0 6px; font-weight:700; }}
p.lede {{ color:var(--mute); max-width:62ch; margin:0 0 28px; }}
.sub {{ color:var(--mute); margin:0 0 18px; }}
.bar {{ position:sticky; top:0; z-index:5; background:var(--bg); border-bottom:1px solid var(--line); padding:12px 0; display:flex; flex-wrap:wrap; gap:10px 18px; align-items:center; }}
.bar button {{ font:inherit; border:1px solid var(--line); background:var(--card); color:var(--fg); padding:6px 12px; border-radius:999px; cursor:pointer; }}
.bar button[aria-pressed="true"] {{ background:var(--fg); color:var(--bg); border-color:var(--fg); }}
.bar label {{ display:flex; gap:10px; align-items:center; color:var(--mute); }}
.bar input[type=range] {{ width:180px; accent-color:var(--accent); }}
output {{ font-variant-numeric:tabular-nums; min-width:3ch; color:var(--fg); }}
.hero {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:28px 0 0; }}
.hero div {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px 14px 12px; text-align:center; }}
.hero .big {{ font-size:clamp(64px,11vw,128px); line-height:1.1; font-weight:var(--w); }}
.hero small {{ display:block; color:var(--mute); }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(104px,1fr)); gap:8px; }}
.g {{ margin:0; background:var(--card); border:1px solid var(--line); border-radius:10px; padding:10px 6px 8px; text-align:center; min-width:0; }}
.g.new {{ border-color:var(--accent); box-shadow:inset 0 0 0 1px var(--accent); }}
.g .s {{ display:block; font-size:44px; line-height:1.25; font-weight:var(--w); }}
.g figcaption b {{ display:block; font-size:11px; font-weight:500; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
.g figcaption i {{ display:block; font-size:10px; font-style:normal; color:var(--mute); }}
.weights {{ display:grid; gap:2px; }}
.weights div {{ display:flex; gap:16px; align-items:baseline; border-bottom:1px solid var(--line); padding:8px 0; overflow:hidden; }}
.weights span:first-child {{ width:84px; flex:none; color:var(--mute); font-size:13px; }}
.weights span:last-child {{ font-size:clamp(26px,4vw,44px); white-space:nowrap; }}
table {{ width:100%; border-collapse:collapse; }}
td {{ border-bottom:1px solid var(--line); padding:7px 8px 7px 0; vertical-align:baseline; }}
td.c {{ font-variant-numeric:tabular-nums; color:var(--mute); width:56px; font-size:13px; }}
td.sy span {{ display:inline-block; font-size:22px; font-weight:var(--w); margin-right:14px; }}
em {{ color:var(--mute); font-size:12px; }}
.tablewrap {{ overflow-x:auto; }}
@media (max-width:640px) {{ .hero {{ grid-template-columns:repeat(2,1fr); }} td.sy span {{ font-size:18px; margin-right:10px; }} }}
</style>
</head>
<body>
<main>
<h1>Global Currency Sans</h1>
<p class="lede">Every currency symbol in Unicode 18.0, plus the letter, script and ideograph symbols used for each ISO 4217 currency, in one sans-serif. It's a variable font (weight 300–900) with Light, Regular, Bold and Black statics.</p>
<div class="bar" role="group" aria-label="Weight">
  <button data-w="300">Light</button><button data-w="400" aria-pressed="true">Regular</button><button data-w="700">Bold</button><button data-w="900">Black</button>
  <label>Weight <input id="wr" type="range" min="300" max="900" step="1" value="400"><output id="wo">400</output></label>
</div>
<div class="hero">
  <div><span class="big">⃃</span><small>U+20C3 UAE dirham</small></div>
  <div><span class="big">⃁</span><small>U+20C1 Saudi riyal</small></div>
  <div><span class="big">⃄</span><small>U+20C4 Omani rial</small></div>
  <div><span class="big">⃂</span><small>U+20C2 Rufiyaa</small></div>
</div>
<h2>The four weights</h2>
<div class="weights">
  <div><span>Light 300</span><span style="font-weight:300">⃃ 1,250 $ € £ ¥ ₹ ₽ ₿ ₩ ₪ ₺ ₴</span></div>
  <div><span>Regular 400</span><span style="font-weight:400">⃃ 1,250 $ € £ ¥ ₹ ₽ ₿ ₩ ₪ ₺ ₴</span></div>
  <div><span>Bold 700</span><span style="font-weight:700">⃃ 1,250 $ € £ ¥ ₹ ₽ ₿ ₩ ₪ ₺ ₴</span></div>
  <div><span>Black 900</span><span style="font-weight:900">⃃ 1,250 $ € £ ¥ ₹ ₽ ₿ ₩ ₪ ₺ ₴</span></div>
</div>
<h2>Unicode currency signs</h2>
<p class="sub">The characters with General Category Sc in Unicode 18.0 (all 67 except U+20A0 ₠, left out on purpose). The outlined cells are new signs drawn for this font.</p>
<div class="grid">{sc}</div>
<h2>Other currency signs</h2>
<p class="sub">Letters, ideographs and marks used as currency signs that Unicode files under other categories.</p>
<div class="grid">{other}</div>
<h2>ISO 4217 currencies</h2>
<p class="sub">Every active currency and the symbols in use for it, including local-script abbreviations.</p>
<div class="tablewrap"><table>{rows}</table></div>
<h2>Cryptocurrencies</h2>
<div class="tablewrap"><table>{crypto}</table></div>
</main>
<script>
const root=document.documentElement, wr=document.getElementById('wr'), wo=document.getElementById('wo');
const btns=[...document.querySelectorAll('.bar button')];
function setW(w){{ root.style.setProperty('--w',w); wr.value=w; wo.textContent=w; btns.forEach(b=>b.setAttribute('aria-pressed', String(+b.dataset.w===+w))); }}
btns.forEach(b=>b.addEventListener('click',()=>setW(b.dataset.w)));
wr.addEventListener('input',()=>setW(wr.value));
</script>
</body>
</html>
"""
os.makedirs(os.path.join(ROOT, "specimen"), exist_ok=True)
page = page.replace("{FONT_B64}", page_font_b64(html.unescape(page)))
open(os.path.join(ROOT, "specimen", "index.html"), "w", encoding="utf-8").write(page)
print("specimen/index.html")
