"""
Build Global Currency Sans.

    sources/Inter.ttf (Helvetica-style neo-grotesque, OFL; rescaled to 1000 UPM)
    + sources/*.ttf (Noto, OFL, for the other scripts and missing signs)
    ->  subset  ->  instance at 300/400/700/900
    -> merge scripts per weight -> add new signs U+20C1..U+20C4
    -> variable font (wght 300-900) -> static Light/Regular/Bold/Black

Run:  .venv/bin/python build/build.py
"""
import os
import sys
import shutil
import tempfile
from fontTools.ttLib import TTFont, newTable
from fontTools import subset
from fontTools.varLib import instancer
from fontTools.merge import Merger, Options as MergeOptions
from fontTools.designspaceLib import DesignSpaceDocument, SourceDescriptor, AxisDescriptor, InstanceDescriptor
from fontTools import varLib
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.pens.boundsPen import BoundsPen

sys.path.insert(0, os.path.dirname(__file__))
import new_signs  # noqa: E402
from new_signs import NEW_SIGNS, EXTRA_GLYPHS, build_glyph  # noqa: E402
from currency_data import EXCLUDED_FROM_FONT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sources")
OUT = os.path.join(ROOT, "fonts")
FAMILY = "Global Currency Sans"
PS = "GlobalCurrencySans"
VERSION = "1.000"
AUTHOR = "Miguel Medina - Untopic.com"
AUTHOR_URL = "https://untopic.com"
YEAR = 2026
UNICODE = "18.0"
WEIGHTS = {300: "Light", 400: "Regular", 700: "Bold", 900: "Black"}


def R(*ranges):
    s = set()
    for r in ranges:
        if isinstance(r, tuple):
            s.update(range(r[0], r[1] + 1))
        else:
            s.add(r)
    return s


# Order matters: earlier fonts win for a shared code point.
LATIN = R((0x20, 0x7E), (0xA0, 0x036F), (0x0370, 0x03FF), (0x0400, 0x052F),
          (0x1E00, 0x1EFF), (0x2000, 0x206F), (0x20A0, 0x20CF), (0x2100, 0x214F),
          0x2212, 0x2215, 0x25CC)
def _currency_chars():
    """Every character used by a currency symbol in data/currency-symbols.json,
    plus the Unicode Sc category."""
    import json
    import unicodedata
    out = {c for c in range(0x20A0, 0x20D0)}
    out |= {c for c in range(0x10000) if unicodedata.category(chr(c)) == "Sc"}

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "symbol" and isinstance(v, str):
                    out.update(ord(ch) for ch in v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    p = os.path.join(ROOT, "data", "currency-symbols.json")
    if os.path.exists(p):
        walk(json.load(open(p, encoding="utf-8")))
    out |= {0x2133}  # ℳ
    return out


CURRENCY_CHARS = _currency_chars()
SOURCES = [
    # Inter first: Latin, Greek, Cyrillic, figures and most currency signs in a
    # Helvetica-style design. Noto Sans fills the signs Inter lacks.
    ("Inter-1000.ttf", LATIN),
    # Noto Sans only for currency signs Inter lacks (U+20xx, ℳ ...): no
    # other Latin, Greek, Cyrillic or punctuation from Noto.
    ("Latin.ttf", LATIN & CURRENCY_CHARS),
    ("Arabic.ttf", R((0x0600, 0x06FF), (0x0750, 0x077F), (0x0890, 0x0891), (0x08A0, 0x08FF),
                     (0xFB50, 0xFDFF), (0xFE70, 0xFEFF), (0x200C, 0x200F), 0x25CC)),
    ("Hebrew.ttf", R((0x0590, 0x05FF), (0xFB1D, 0xFB4F))),
    ("Armenian.ttf", R((0x0530, 0x058F), (0xFB13, 0xFB17))),
    ("Georgian.ttf", R((0x10A0, 0x10FF), (0x1C90, 0x1CBF), (0x2D00, 0x2D2F))),
    ("Devanagari.ttf", R((0x0900, 0x097F), (0xA830, 0xA839), (0xA8E0, 0xA8FF), (0x1CD0, 0x1CFF))),
    ("Bengali.ttf", R((0x0980, 0x09FF))),
    ("Gujarati.ttf", R((0x0A80, 0x0AFF))),
    ("Tamil.ttf", R((0x0B80, 0x0BFF))),
    ("TamilSupp.ttf", R((0x11FC0, 0x11FFF))),
    ("Sinhala.ttf", R((0x0D80, 0x0DFF), (0x111E0, 0x111FF))),
    ("Thai.ttf", R((0x0E00, 0x0E7F))),
    ("Ethiopic.ttf", R((0x1200, 0x139F))),
    ("Thaana.ttf", R((0x0780, 0x07BF))),
    ("Khmer.ttf", R((0x1780, 0x17FF), (0x19E0, 0x19FF))),
    ("NKo.ttf", R((0x07C0, 0x07FF))),
    ("Wancho.ttf", R((0x1E2C0, 0x1E2FF))),
    ("Siyaq.ttf", R((0x1EC70, 0x1ECBF))),
    ("Symbols2.ttf", R(0x1F10F)),
    # CJK: currency ideographs and full-width / small currency forms
    ("JP.ttf", R(0x5143, 0x5186, 0x5713, 0x92AD, 0xFE69, 0xFF04, 0xFFE0, 0xFFE1, 0xFFE5, 0xFFE6)),
    ("KR.ttf", R(0xC6D0, 0xC804)),
    ("SC.ttf", R(0x5706, 0x5757, 0x89D2)),
]


def log(*a):
    print(*a, flush=True)


def subset_source(path, unicodes, out):
    f = TTFont(path)
    # drop weight-dependent glyph swaps so every master keeps the same glyphs
    for tag in ("GSUB", "GPOS"):
        if tag in f and getattr(f[tag].table, "FeatureVariations", None):
            log(f"   stripping {tag} FeatureVariations from", os.path.basename(path))
            f[tag].table.FeatureVariations = None
            f[tag].table.Version = 0x00010000
    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.name_IDs = []
    opts.name_legacy = False
    opts.notdef_outline = True
    opts.glyph_names = True
    opts.hinting = False
    opts.layout_scripts = ["*"]
    opts.drop_tables += ["vhea", "vmtx", "VORG", "BASE", "MATH", "DSIG", "meta", "STAT", "MVAR", "JSTF", "kern"]
    s = subset.Subsetter(opts)
    s.populate(unicodes=unicodes)
    s.subset(f)
    f.save(out)
    return set(f.getBestCmap())


def instance(path, wght, out):
    f = TTFont(path)
    if "fvar" in f:
        loc = {}
        for a in f["fvar"].axes:
            if a.axisTag == "wght":
                loc["wght"] = wght
            elif a.axisTag == "wdth":
                loc["wdth"] = 100
            else:
                loc[a.axisTag] = a.defaultValue
        f = instancer.instantiateVariableFont(f, loc, overlap=instancer.OverlapMode.KEEP_AND_SET_FLAGS)
    for t in ("STAT", "avar", "cvar", "fpgm", "prep", "cvt ", "gasp", "hdmx", "LTSH", "VDMX"):
        if t in f:
            del f[t]
    f.save(out)


def add_new_signs(font, wght):
    glyf, hmtx = font["glyf"], font["hmtx"]
    order = font.getGlyphOrder()
    for cp, (name, fn) in {**NEW_SIGNS, **EXTRA_GLYPHS}.items():
        g, adv, lsb = build_glyph(fn, wght)
        if name not in glyf.glyphs:
            order.append(name)
        glyf.glyphs[name] = g
        g.recalcBounds(glyf)
        hmtx.metrics[name] = (adv, g.xMin)
        for t in font["cmap"].tables:
            if t.isUnicode() and (cp <= 0xFFFF or t.format in (10, 12, 13)):
                t.cmap[cp] = name
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    font["maxp"].numGlyphs = len(order)


# Full-width forms redrawn from their ASCII / Latin-1 counterpart so they
# match the Helvetica-style design: same outline, centred in a 1000-unit box.
FULLWIDTH_FROM = {0xFF04: 0x24}  # ＄ <- $


def add_fullwidth(font):
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.transformPen import TransformPen
    cmap = font.getBestCmap()
    gs, glyf, hmtx = font.getGlyphSet(), font["glyf"], font["hmtx"]
    for fw, src in FULLWIDTH_FROM.items():
        name, sname = cmap[fw], cmap[src]
        adv = 1000
        dx = (adv - hmtx[sname][0]) / 2
        pen = TTGlyphPen(gs)
        gs[sname].draw(TransformPen(pen, (1, 0, 0, 1, dx, 0)))
        g = pen.glyph()
        if g.numberOfContours > 0:
            g.flags[0] |= 0x40  # OVERLAP_SIMPLE: the outline may overlap
        glyf.glyphs[name] = g
        g.recalcBounds(glyf)
        hmtx.metrics[name] = (adv, g.xMin)


def set_metrics(font, cap, xh):
    """Vertical metrics roomy enough for every script, and the same in
    every master."""
    asc, desc = 1069, -293  # Noto Sans
    win_asc, win_desc = 1200, 500
    os2, hhea = font["OS/2"], font["hhea"]
    hhea.ascent, hhea.descent, hhea.lineGap = asc, desc, 0
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = asc, desc, 0
    os2.usWinAscent, os2.usWinDescent = win_asc, win_desc
    os2.fsSelection |= 1 << 7  # USE_TYPO_METRICS
    os2.sCapHeight, os2.sxHeight = cap, xh
    os2.version = max(os2.version, 4)


def set_names(font, family, style, typo_family=None, typo_style=None, ps=None, full=None):
    name = font["name"]
    name.names = []
    # OFL 1.1 requires the source fonts' copyright notices to be kept.
    copyright_ = (f"Copyright {YEAR} {AUTHOR}. Copyright 2020 The Inter Project Authors "
                  "(https://github.com/rsms/inter). Copyright 2022 The Noto Project Authors "
                  "(https://github.com/notofonts).")
    recs = {
        0: copyright_,
        1: family,
        2: style,
        3: f"{VERSION};{ps}",
        8: AUTHOR,
        9: AUTHOR,
        10: (f"{FAMILY}: every currency sign in Unicode {UNICODE}, by {AUTHOR}, {YEAR}. "
             "Latin, figures and symbols in a neo-grotesque, Helvetica-style design."),
        11: AUTHOR_URL,
        12: AUTHOR_URL,
        4: full or f"{family} {style}".replace(" Regular", ""),
        5: f"Version {VERSION}",
        6: ps,
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
            "This license is available with a FAQ at: https://openfontlicense.org",
        14: "https://openfontlicense.org",
    }
    if typo_family:
        recs[16] = typo_family
    if typo_style:
        recs[17] = typo_style
    for nid, s in recs.items():
        name.setName(s, nid, 3, 1, 0x409)
        name.setName(s, nid, 1, 0, 0)


def prepare_inter(tmp):
    """Pin Inter's optical-size axis to text (14), rescale 2048 -> 1000 UPM
    so it merges with Noto, and return its metrics for the new signs."""
    f = TTFont(os.path.join(SRC, "Inter.ttf"))
    f = instancer.instantiateVariableFont(f, {"opsz": 14})
    scale_upem(f, 1000)
    out = os.path.join(tmp, "Inter-1000.ttf")
    f.save(out)
    stems, bars = {}, {}
    for w in WEIGHTS:
        g = instancer.instantiateVariableFont(TTFont(out), {"wght": w})
        gs, cm = g.getGlyphSet(), g.getBestCmap()

        def bb(ch):
            p = BoundsPen(gs)
            gs[cm[ord(ch)]].draw(p)
            return p.bounds
        l, hy = bb("l"), bb("-")
        stems[w], bars[w] = round(l[2] - l[0], 1), round(hy[3] - hy[1], 1)
    os2 = f["OS/2"]
    return out, dict(cap=os2.sCapHeight, xh=os2.sxHeight, stems=stems, bars=bars)


def main():
    os.makedirs(os.path.join(OUT, "variable"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "static"), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="gcs-")
    log("work dir", tmp)
    inter_path, m = prepare_inter(tmp)
    log(" Inter metrics:", m)
    new_signs.CAP, new_signs.STEMS, new_signs.BARS = m["cap"], m["stems"], m["bars"]
    src = lambda fn: inter_path if fn == "Inter-1000.ttf" else os.path.join(SRC, fn)  # noqa: E731

    # 1. subset each source to its own code points
    covered = set()
    subs = []
    for fname, wanted in SOURCES:
        f = TTFont(src(fname))
        cmap = set(f.getBestCmap())
        own = (wanted & cmap) - covered - set(EXCLUDED_FROM_FONT)
        if fname == "Arabic.ttf":  # Arabic shaping needs its own joiners
            own |= wanted & cmap & {0x200C, 0x200D, 0x200E, 0x200F, 0x25CC}
        if not own:
            log(" skip", fname)
            continue
        out = os.path.join(tmp, "sub-" + fname)
        got = subset_source(src(fname), own, out)
        covered |= got
        subs.append(out)
        log(f" subset {fname}: {len(own)} code points")

    # 2. instance + merge per weight
    masters = {}
    for w in WEIGHTS:
        parts = []
        for p in subs:
            o = p.replace("sub-", f"w{w}-")
            instance(p, w, o)
            parts.append(o)
        mo = MergeOptions()
        mo.drop_tables = ["vhea", "vmtx", "VORG"]
        merged = Merger(options=mo).merge(parts)
        add_new_signs(merged, w)
        add_fullwidth(merged)
        set_metrics(merged, m["cap"], m["xh"])
        merged["OS/2"].usWeightClass = w
        mp = os.path.join(tmp, f"master-{w}.ttf")
        merged.save(mp)
        masters[w] = mp
        log(f" master {w}: {len(merged.getGlyphOrder())} glyphs")

    # 3. variable font
    ds = DesignSpaceDocument()
    ax = AxisDescriptor()
    ax.tag, ax.name, ax.minimum, ax.default, ax.maximum = "wght", "Weight", 300, 400, 900
    ds.addAxis(ax)
    for w, p in masters.items():
        s = SourceDescriptor()
        s.path, s.location, s.styleName = p, {"Weight": w}, WEIGHTS[w]
        if w == 400:
            s.copyInfo = s.copyLib = s.copyFeatures = s.copyGroups = True
        ds.addSource(s)
    named = {300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold",
             700: "Bold", 800: "ExtraBold", 900: "Black"}
    for w, st in named.items():
        i = InstanceDescriptor()
        i.familyName, i.styleName, i.location = FAMILY, st, {"Weight": w}
        ds.addInstance(i)
    vf, _, _ = varLib.build(ds)
    set_names(vf, FAMILY, "Regular", ps=PS, full=FAMILY)
    # fvar instance names
    name = vf["name"]
    for inst in vf["fvar"].instances:
        w = inst.coordinates["wght"]
        inst.subfamilyNameID = name.addMultilingualName({"en": named[int(w)]}, mac=False)
        inst.postscriptNameID = name.addMultilingualName({"en": f"{PS}-{named[int(w)]}"}, mac=False)
    buildStatTable(vf, [dict(tag="wght", name="Weight", values=[
        dict(value=w, name=n, **({"flags": 0x2, "linkedValue": 700} if w == 400 else {}))
        for w, n in named.items()])])
    vf["head"].fontRevision = float(VERSION)
    vf["post"].formatType = 2.0
    vf["post"].extraNames = []
    vf["post"].mapping = {}
    vp = os.path.join(OUT, "variable", f"{PS}.ttf")
    vf.save(vp)
    log(" variable:", vp)

    # 4. static instances from the variable font
    for w, style in WEIGHTS.items():
        f = instancer.instantiateVariableFont(TTFont(vp), {"wght": w})
        os2 = f["OS/2"]
        os2.usWeightClass = w
        if style in ("Regular", "Bold"):
            set_names(f, FAMILY, style, ps=f"{PS}-{style}")
        else:
            set_names(f, f"{FAMILY} {style}", "Regular", typo_family=FAMILY, typo_style=style,
                      ps=f"{PS}-{style}", full=f"{FAMILY} {style}")
        sel = os2.fsSelection & ~0b1100001  # clear italic, bold, regular
        if style == "Bold":
            sel |= 1 << 5
            f["head"].macStyle = 1
        else:
            sel |= 1 << 6
            f["head"].macStyle = 0
        os2.fsSelection = sel
        sp = os.path.join(OUT, "static", f"{PS}-{style}.ttf")
        f.save(sp)
        log(" static:", sp)

    # 5. web fonts
    for d in ("variable", "static"):
        for fn in os.listdir(os.path.join(OUT, d)):
            if fn.endswith(".ttf"):
                f = TTFont(os.path.join(OUT, d, fn))
                f.flavor = "woff2"
                f.save(os.path.join(OUT, d, fn[:-4] + ".woff2"))
    shutil.rmtree(tmp)
    log("done")


if __name__ == "__main__":
    main()
