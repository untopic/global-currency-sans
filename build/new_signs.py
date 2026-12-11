"""
Parametric drawings of the four newest Unicode currency signs, which no Noto
font covers yet:

    U+20C1 SAUDI RIYAL SIGN   (Unicode 17.0)
    U+20C2 RUFIYAA SIGN       (Unicode 18.0)
    U+20C3 UAE DIRHAM SIGN    (Unicode 18.0)
    U+20C4 OMANI RIAL SIGN    (Unicode 18.0)

Each glyph is built from simple primitives (rectangles, parallelograms,
elliptical arcs, capsules). Stroke weights come from Noto Sans at the same
weight, so the signs sit with the rest of the font. Every master is built
with the same construction, so all masters have the same points in the same
order and can be interpolated into a variable font.

Overlapping contours are allowed (non-zero fill, OVERLAP_SIMPLE flag set).
"""
import math
from fontTools.pens.ttGlyphPen import TTGlyphPointPen

CAP = 714  # Noto Sans cap height

# Stroke weights from Noto Sans: stem = width of "l", bar = hyphen height
STEMS = {300: 57, 400: 88, 700: 151, 900: 191}
BARS = {300: 51.5, 400: 78, 700: 123, 900: 152}


# ---------------------------------------------------------------- helpers
class Contour(list):
    """List of (x, y, on_curve) points, closed."""


def poly(*pts):
    return Contour((x, y, True) for x, y in pts)


def _arc_points(cx, cy, rx, ry, a0, a1, n):
    """Off-curve points approximating an elliptical arc a0 -> a1 (degrees)
    with n quadratic segments. TrueType adds an on-curve point halfway
    between each pair of off-curve points, and that point lies exactly on the
    ellipse."""
    d = math.radians(a1 - a0) / n
    k = 1 / math.cos(d / 2)
    out = []
    for i in range(n):
        t = math.radians(a0) + d * (i + 0.5)
        out.append((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t), False))
    return out


def _pt(cx, cy, rx, ry, a):
    t = math.radians(a)
    return (cx + rx * math.cos(t), cy + ry * math.sin(t), True)


def arc(cx, cy, rx, ry, a0, a1, n):
    """On-curve start, off-curves, on-curve end."""
    return [_pt(cx, cy, rx, ry, a0)] + _arc_points(cx, cy, rx, ry, a0, a1, n) + [
        _pt(cx, cy, rx, ry, a1)
    ]


def area(c):
    s = 0
    for i in range(len(c)):
        x0, y0, _ = c[i]
        x1, y1, _ = c[(i + 1) % len(c)]
        s += x0 * y1 - x1 * y0
    return s / 2


def clockwise(c):
    """TrueType fills clockwise outer contours."""
    if area(c) > 0:
        c = Contour(reversed(c))
    return c


def counter_clockwise(c):
    if area(c) < 0:
        c = Contour(reversed(c))
    return c


def capsule(ax, ay, bx, by, r, n=4):
    """Stroke from A to B with round ends (radius r)."""
    phi = math.degrees(math.atan2(by - ay, bx - ax))
    pts = []
    pts += arc(bx, by, r, r, phi + 90, phi - 90, n)  # cap around B
    pts += arc(ax, ay, r, r, phi - 90, phi - 270, n)  # cap around A
    return clockwise(Contour(pts))


def band(cx0, cx1, yc, k, t, lean):
    """Slanted bar: centreline y = yc + k*(x - cx0), vertical thickness t,
    ends cut with a lean (dx per unit dy) through the centreline end points."""
    h = t / 2
    y = lambda x, off: yc + k * (x - cx0) + off
    # end-cut: bottom point at x - lean*h, top point at x + lean*h
    pts = [
        (cx0 - lean * h, y(cx0 - lean * h, -h)),
        (cx0 + lean * h, y(cx0 + lean * h, h)),
        (cx1 + lean * h, y(cx1 + lean * h, h)),
        (cx1 - lean * h, y(cx1 - lean * h, -h)),
    ]
    return clockwise(poly(*pts))


# ---------------------------------------------------------------- glyphs
def dirham(w):
    """U+20C3 UAE DIRHAM SIGN - a D crossed by two horizontal bars that
    extend past the stem on the left and past the bowl on the right
    (Central Bank of the UAE design, 2025), drawn as a sans."""
    S = STEMS[w]
    T = BARS[w]
    H = CAP
    Tb = 0.8 * T  # bar thickness
    gap = 58 - 0.1 * T  # gap between the two bars
    ext_l = 0.75 * S + 50  # bars extend left of the stem
    ext_r = 0.3 * S + 34  # ... and right of the bowl
    width = 0.86 * H + 0.25 * S  # D width (stem left edge -> bowl right edge)
    rx = H * 0.47 + 0.1 * S
    x0 = ext_l
    xa = x0 + width - rx  # where the bowl curve starts
    ry = H / 2
    cy = H / 2
    Tv = T * (0.98 if w < 900 else 0.92)  # bowl top/bottom thickness
    Sr = S * 1.06  # bowl thickness at the right
    n = 3
    outer = Contour(
        [(x0, 0, True), (x0, H, True), (xa, H, True)]
        + _arc_points(xa, cy, rx, ry, 90, 0, n)
        + [(xa + rx, cy, True)]
        + _arc_points(xa, cy, rx, ry, 0, -90, n)
        + [(xa, 0, True)]
    )
    irx, iry = rx - Sr, ry - Tv
    inner = Contour(
        [(x0 + S, Tv, True), (xa, Tv, True)]
        + _arc_points(xa, cy, irx, iry, -90, 0, n)
        + [(xa + irx, cy, True)]
        + _arc_points(xa, cy, irx, iry, 0, 90, n)
        + [(xa, H - Tv, True), (x0 + S, H - Tv, True)]
    )
    mid = H * 0.5
    xl, xr = x0 - ext_l, xa + rx + ext_r
    c1 = mid + (Tb + gap) / 2
    c2 = mid - (Tb + gap) / 2
    bars = [
        poly((xl, c - Tb / 2), (xl, c + Tb / 2), (xr, c + Tb / 2), (xr, c - Tb / 2))
        for c in (c1, c2)
    ]
    return [clockwise(outer), counter_clockwise(inner)] + [clockwise(b) for b in bars]


def saudi_riyal(w):
    """U+20C1 SAUDI RIYAL SIGN - two vertical stems and four slanted bars,
    after the Saudi Central Bank design (2025). Built in the reference
    1124 x 1256 grid (y down) from stroke centrelines, then scaled to cap
    height."""
    S = STEMS[w]
    f = CAP / 1256.39
    Sr = {300: 88, 400: 132, 700: 210, 900: 262}[w]  # stem width, ref units
    Tr = {300: 86, 400: 132, 700: 192, 900: 218}[w]  # bar thickness, ref units
    k = -0.21268  # bars rise to the right (y down)
    lean = -0.268  # end-cut lean (y down)
    cL = 462.8
    dx = max(0.0, Sr + 78 - 264.5)  # push the right half over at heavy weights
    cR = 727.3 + dx
    h = Tr / 2

    def line(x0, y0):
        return lambda x, off=0: y0 + k * (x - x0) + off

    # centrelines (y down)
    mid = line(528.94, 676.19)
    b3 = line(793.45 + dx, 890.36)
    bL = line(38.39, 1085.88)
    bB = line(699.62 + dx, 1180.62)
    topL = lambda x: 55.5 + 0.839 * (cL - x)
    topR = lambda x: 121.6 + 0.839 * (cR - x)

    def end(cx, yfn):
        """bottom & top points of an end cut through the centreline at cx"""
        xb, xt = cx + lean * -h, cx + lean * h
        return (xb, yfn(xb, h)), (xt, yfn(xt, -h))

    xLl, xLr = cL - Sr / 2, cL + Sr / 2
    xRl, xRr = cR - Sr / 2, cR + Sr / 2
    right_end = 1104.9 + dx
    ch = 1.17 * Sr  # chamfer size at the bottom of the left stem

    # left stem + lower-left bar
    bl_bot, bl_top = end(19.2, bL)
    stemL = [
        (xLr, topL(xLr)),
        (xLr, bL(xLr, h) - ch),
        (xLr - ch, bL(xLr - ch, h)),
        bl_bot,
        bl_top,
        (xLl, bL(xLl, -h)),
        (xLl, topL(xLl)),
    ]
    # right stem + lower-right bar
    b3_bot, b3_top = end(right_end, b3)
    stemR = [
        (xRr, topR(xRr)),
        (xRr, b3(xRr, -h)),
        b3_top,
        b3_bot,
        (xRl, b3(xRl, h)),
        (xRl, topR(xRl)),
    ]
    # middle bar, full width
    m0b, m0t = end(81.57, mid)
    m1b, m1t = end(right_end, mid)
    midbar = [m0b, m0t, m1t, m1b]
    # bottom bar
    bb0b, bb0t = end(680.42 + dx, bB)
    bb1b, bb1t = end(right_end, bB)
    botbar = [bb0b, bb0t, bb1t, bb1b]

    def tx(pts):  # ref (y down) -> font units (y up)
        return poly(*[(x * f, (1256.39 - y) * f) for x, y in pts])

    return [clockwise(tx(p)) for p in (stemL, stemR, midbar, botbar)]


def omani_rial(w):
    """U+20C4 OMANI RIAL SIGN - two slanted bars with the Arabic letter
    ain (the first letter of the currency name) rising from them, after the
    Central Bank of Oman design (2025). Built in a ~800 x 440 reference
    grid (y down), then flipped and scaled."""
    sc = 1.15
    S = STEMS[w] / sc
    T = BARS[w]
    Tb = (0.9 * T + 22) / sc  # bar thickness
    gap = 52 - 0.05 * Tb
    lean = 0.55
    up_top = 210.0  # top of the upper bar (y down)
    up_bot = up_top + Tb
    lo_top = up_bot + gap
    lo_bot = lo_top + Tb

    def bar(x_top_l, x_top_r, yt, yb):
        d = lean * (yb - yt)
        return [(x_top_l, yt), (x_top_r, yt), (x_top_r - d, yb), (x_top_l - d, yb)]

    shapes = [bar(126.8, 788.0, up_top, up_bot), bar(56.1 + 0.4 * (gap + Tb - 128), 717.0, lo_top, lo_bot)]

    # connector between the bars (tail of the ain), overlapping both bars
    a = 0.35 * (S - 70)
    ym0, ym1 = up_top + Tb * 0.5, lo_top + Tb * 0.5
    shapes.append([(300 - a, ym0), (440 + a, ym0), (545 + a, ym1), (335 - a, ym1)])

    # head of the ain: crescent arch standing on the upper bar
    t_left, t_top, t_right = 0.45 * S + 8, 0.8 * S + 14, 0.85 * S + 22
    o_left, o_top = 283.0 - 0.1 * S, 10 - 0.3 * S
    o_right = 527 + 0.35 * S
    ocx, ocy = (o_left + o_right) / 2, 130.0
    orx, ory = (o_right - o_left) / 2, ocy - o_top
    i_left, i_top, i_right = o_left + t_left, o_top + t_top, o_right - t_right
    icx, icy = (i_left + i_right) / 2, 165.0
    irx, iry = (i_right - i_left) / 2, icy - i_top
    a_end = -28
    n = 4
    yb = up_top + Tb * 0.5  # feet end inside the bar

    def flip(pts):
        return [(x, -y) for x, y in pts]

    head = Contour()
    head += [(o_left, -yb, True), (o_left, -ocy, True)]
    head += arc(ocx, -ocy, orx, ory, 180, a_end, n)
    head += arc(icx, -icy, irx, iry, a_end, 180, n)
    head += [(i_left, -yb, True)]

    out = []
    for p in shapes:
        out.append(clockwise(poly(*[(x * sc, (lo_bot - y) * sc) for x, y in p])))
    head = Contour((x * sc, (lo_bot + y) * sc, on) for x, y, on in head)
    out.append(clockwise(head))
    return out


def rufiyaa(w):
    """U+20C2 RUFIYAA SIGN - after the Maldives Monetary Authority design:
    a long stroke rising to the right, starting from a short lead-in at the
    lower left, crossed by two parallel short strokes that slope down to the
    right. Monoline with round ends, like the official sign.

    The skeleton is taken from the official outline (277 x 176 grid, y down)
    and scaled to the font; stroke widths follow Noto Sans at each weight."""
    S = STEMS[w]
    sc = 2.67

    def P(x, y):  # reference (y down) -> font units (y up)
        return (x * sc, (176 - y) * sc + 10)

    r_main = (0.72 * S + 16) / 2
    r_bar = r_main * (0.72 if w < 900 else 0.64)
    lead0, lead1, top = P(10, 158), P(46, 148), P(263, 13)
    out = [capsule(*lead0, *lead1, r_main), capsule(*lead1, *top, r_main)]
    # two crossbars, parallel, sloping down to the right
    # crossbars grow longer with weight so they stay visible past the stem
    grow = 1 + max(0.0, S - 88) / 190
    for a, b in (((110, 73), (191, 111)), ((162, 36), (241, 77))):
        (ax, ay), (bx, by) = P(*a), P(*b)
        mx, my = (ax + bx) / 2, (ay + by) / 2
        ax, ay = mx + (ax - mx) * grow, my + (ay - my) * grow
        bx, by = mx + (bx - mx) * grow, my + (by - my) * grow
        out.append(capsule(ax, ay, bx, by, r_bar))
    return out


def globe(w):
    """U+1F310 GLOBE WITH MERIDIANS - a monoline globe after the Lucide
    "globe" icon (ISC licence): a circle, a lens-shaped meridian and an
    equator. The circle is cap height (with overshoot); the stroke follows
    the font's stems."""
    S = STEMS[w]
    t = 0.5 * S + 30  # stroke (grows slower than the stems so the globe stays open)
    Ro = CAP / 2 + 12  # outer radius, with round overshoot
    Rc = Ro - t / 2  # ring centreline
    cx, cy = Ro, CAP / 2
    n = 8
    ring_out = Contour(_arc_points(cx, cy, Ro, Ro, 0, 360, n))
    ring_in = Contour(_arc_points(cx, cy, Ro - t, Ro - t, 0, 360, n))
    # equator, running into the ring on both sides
    e0, e1 = cx - Rc, cx + Rc
    equator = poly((e0, cy - t / 2), (e0, cy + t / 2), (e1, cy + t / 2), (e1, cy - t / 2))
    # meridian lens: two arcs of radius rho through the poles (Lucide: 14.5 / 10)
    rho = 1.45 * Rc
    d = math.sqrt(rho * rho - Rc * Rc)
    a = math.degrees(math.atan2(Rc, d))  # half-angle of each arc
    out = [clockwise(ring_out), counter_clockwise(ring_in), clockwise(equator)]
    for ox, base in ((cx - d, 0), (cx + d, 180)):  # right arc, left arc
        band = Contour(
            arc(ox, cy, rho + t / 2, rho + t / 2, base - a, base + a, 3)
            + arc(ox, cy, rho - t / 2, rho - t / 2, base + a, base - a, 3)
        )
        out.append(clockwise(band))
    return out


# Non-currency glyphs drawn for the font (not counted as currency signs).
EXTRA_GLYPHS = {
    0x1F310: ("u1F310", globe),
}

NEW_SIGNS = {
    0x20C1: ("uni20C1", saudi_riyal),
    0x20C2: ("uni20C2", rufiyaa),
    0x20C3: ("uni20C3", dirham),
    0x20C4: ("uni20C4", omani_rial),
}

SIDEBEARING = 40


def build_glyph(fn, w):
    """Returns (glyph, advance, lsb)."""
    contours = fn(w)
    xs = [p[0] for c in contours for p in c]
    shift = SIDEBEARING - min(xs)
    pen = TTGlyphPointPen(None)
    for c in contours:
        pen.beginPath()
        n = len(c)
        for i, (x, y, on) in enumerate(c):
            if on:
                prev_on = c[i - 1][2]
                seg = "line" if prev_on else "qcurve"
            else:
                seg = None
            pen.addPoint((round(x + shift), round(y)), segmentType=seg)
        pen.endPath()
    g = pen.glyph()
    g.flags[0] |= 0x40  # OVERLAP_SIMPLE
    adv = round(max(xs) + shift + SIDEBEARING)
    return g, adv, SIDEBEARING
