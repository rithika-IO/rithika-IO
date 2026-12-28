#!/usr/bin/env python3
"""The civilization scan: the opening picture of the Ascension theme (cosmos.py).

A scan beam crosses the picture every STEP seconds and uncovers the next of ten
civilization types, from a single planet (I) to everything there is (X). After
the tenth it starts again. No JavaScript is involved, because GitHub shows the
SVG as a plain image: all movement is SMIL, the animation tags built into SVG.

How one scene replaces another
    Every scene is always present, but each sits inside its own <clipPath>
    rectangle, a window. windows() opens one window from the left while closing
    the previous one, and beam() keeps a bright line on the edge between them.
    All of them share one timeline (LOOP seconds), so they cannot drift apart.

The galaxy, planet, cosmic web and black hole are small pictures in
assets/cosmos/, computed for this theme. Everything else is drawn here.
"""

from __future__ import annotations

import base64
import math
import random
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "cosmos"

W, SCAN_H = 900, 1090
BG, ICE, DIM, GOLD, WHITE = "#04050A", "#8FD8FF", "#5E88A6", "#FFC46B", "#F2F6FA"
DISP = "Michroma, 'Eurostile Extended', Verdana, sans-serif"
MONO = "'IBM Plex Mono', Menlo, Consolas, monospace"


def esc(value) -> str:
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def uri(name: str, kind: str) -> str:
    """A file from assets/cosmos/ as a data URI: an SVG in a README cannot load outside files."""
    return f"data:{kind};base64," + base64.b64encode((ASSETS / name).read_bytes()).decode("ascii")


def t(x, y, s, size, fill=WHITE, fam=MONO, anchor="start", ls=0, extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}" {extra}>{esc(s)}</text>'


# --- the scanner's own alphabet: every letter is a fixed set of strokes on a 3 x 4 grid
def glyph(ch):
    r = random.Random(ord(ch) * 7919 + 5)
    sx = r.choice((0, 1, 2))
    d = f"M{sx},0V{r.choice((3, 4))}"
    for _ in range(2):
        y = r.choice((0, 1, 2, 3))
        x2 = r.choice([k for k in (0, 1, 2) if k != sx])
        y2 = r.choice([k for k in (y - 1, y, y + 1, y + 2) if 0 <= k <= 4])
        d += f"M{sx},{y}L{x2},{y2}"
    if r.random() < 0.45:
        d += f"M{2 if sx == 0 else 0},{r.choice((0, 4))}h.01"
    return d


def alien(x, y, word, s=4, fill=ICE, op=0.8, gap=3.6):
    g = "".join(f'<path transform="translate({i*gap},0)" d="{glyph(c)}"/>' for i, c in enumerate(word.upper()) if c != " ")
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s})" fill="none" stroke="{fill}" stroke-width=".4" stroke-linecap="round" stroke-linejoin="round" opacity="{op}">{g}</g>'


alien_w = lambda word, s=4, gap=3.6: ((len(word) - 1) * gap + 2) * s


def stars():
    """The star field behind the scan; it leaves room for the text."""
    r, out = random.Random(8), []
    for i in range(420):
        x, y, m = r.uniform(0, W), r.uniform(0, SCAN_H), r.paretovariate(2.4)
        if (40 < y < 185 and 150 < x < 750) or (225 < y < 360 and (x < 300 or x > 650)) or y > 880 or y < 60:
            continue
        rad, op = min(0.45 * m, 1.5), min(0.22 + 0.2 * m, 0.95)
        c = r.choice(("#fff", "#fff", "#BFE0FF", "#FFE0B8"))
        tw = (
            f'<animate attributeName="opacity" values="{op:.2f};{op*.25:.2f};{op:.2f}" dur="{r.uniform(3,7):.1f}s" repeatCount="indefinite"/>'
            if i % 11 == 0
            else ""
        )
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad:.2f}" fill="{c}" opacity="{op:.2f}">{tw}</circle>')
    return "".join(out)


def header(name, tagline, login, date):
    """Name block at the top: plain text, with the same name in the alien alphabet above it."""
    n = name.upper()
    return (
        t(40, 48, f"SUBJECT  {login}", 12, DIM)
        + t(W - 40, 48, f"BEHELD  {date}", 12, DIM, anchor="end")
        + alien(W / 2 - alien_w(n) / 2, 66, n)
        + t(W / 2 + 3, 138, n, 42, WHITE, DISP, "middle", 6)
        + t(W / 2 + 3, 174, tagline.upper(), 14, GOLD, DISP, "middle", 6)
    )


# --- the galaxy: one flat disc, tilted by the outer group and turned by the inner one
CX, CY, RAD, TILT, SQ, TURN = 450, 592, 408, -16, 0.46, 160


def on_disc(r, deg):
    a = math.radians(deg)
    x, y = r * math.cos(a), r * math.sin(a) * SQ
    b = math.radians(TILT)
    return CX + x * math.cos(b) - y * math.sin(b), CY + x * math.sin(b) + y * math.cos(b)


def galaxy():
    ticks = "".join(
        f'<path d="M{(RAD+8)*math.cos(a):.1f},{(RAD+8)*math.sin(a):.1f}L{(RAD+(22 if k%6==0 else 14))*math.cos(a):.1f},{(RAD+(22 if k%6==0 else 14))*math.sin(a):.1f}"/>'
        for k in range(72)
        for a in [math.radians(k * 5)]
    )
    return (
        f'<g transform="translate({CX},{CY}) rotate({TILT}) scale(1,{SQ})">'
        f'<circle r="{RAD*1.02}" fill="url(#haze)"/>'
        f'<g><use href="#gal"/>'
        f'<animateTransform attributeName="transform" type="rotate" from="0" to="-360" dur="{TURN}s" repeatCount="indefinite"/></g>'
        f'<g fill="none" stroke="{ICE}" stroke-width="1" opacity=".5"><circle r="{RAD+8}" stroke-width=".8"/>'
        f'<circle r="{RAD*.62}" stroke-dasharray="2 9" stroke-width="1.2"/>{ticks}</g></g>'
        f'<ellipse cx="{CX}" cy="{CY}" rx="120" ry="84" fill="url(#bulge)" transform="rotate({TILT} {CX} {CY})"/>'
    )


GAL = galaxy()
RIDE = [on_disc(250, 150 - 10 * k) for k in range(37)]
# ---------------------------------------------------------------- ten dominions
STEP, WIPE, N = 6.0, 1.3, 10  # seconds per type, seconds the scan beam takes to cross, number of types
LOOP = STEP * N
BEG = f'begin="-{WIPE}s"'  # start just after a wipe, so the page opens on a finished picture
X0, Y0, SW, SH = 24, 218, W - 48, 660  # survey area
CX, CY = 450, 572


def anim(attr, times, vals, extra=""):
    return f'<animate attributeName="{attr}" dur="{LOOP}s" {BEG} repeatCount="indefinite" keyTimes="{";".join(f"{x/LOOP:.5f}" for x in times)}" values="{";".join(str(v) for v in vals)}" {extra}/>'


def windows():
    """One clip window per type. The beam opens the next window while it closes the last one."""
    out = []
    for i in range(N):
        a = i * STEP
        b = a + STEP
        if i < N - 1:
            tx, vx = [0, b, b + WIPE, b + WIPE, LOOP], [X0, X0, X0 + SW, X0, X0]
            tw, vw = ([0, WIPE] if i == 0 else [0, a, a + WIPE]) + [b + WIPE, b + WIPE, LOOP], ([0, SW] if i == 0 else [0, 0, SW]) + [SW, 0, 0]
        else:
            tx, vx = [0, WIPE, WIPE, LOOP], [X0, X0 + SW, X0, X0]
            tw, vw = [0, WIPE, WIPE, a, a + WIPE, LOOP], [SW, SW, 0, 0, SW, SW]
        out.append(
            f'<clipPath id="w{i}"><rect x="{X0}" y="{Y0}" width="{SW if i == 0 else 0}" height="{SH}">{anim("x", tx, vx)}{anim("width", tw, vw)}</rect></clipPath>'
        )
    return "".join(out)


def beam():
    # the beam's line sits exactly on the edge between the two pictures
    t_, v_ = [], []
    for i in range(N):
        a = i * STEP
        t_ += [a, a + WIPE, a + WIPE]
        v_ += [f"{X0},0", f"{X0+SW},0", "-400,0"]
        if i < N - 1:
            t_.append((i + 1) * STEP)
            v_.append("-400,0")
    t_.append(LOOP)
    v_.append("-400,0")
    kt = ";".join(f"{x/LOOP:.5f}" for x in t_)
    return (
        f'<g clip-path="url(#survey)"><g transform="translate(-400,0)"><rect x="-120" y="{Y0}" width="120" height="{SH}" fill="url(#beam)"/><rect x="-1.2" y="{Y0}" width="2.4" height="{SH}" fill="url(#line)"/>'
        f'<animateTransform attributeName="transform" type="translate" dur="{LOOP}s" {BEG} repeatCount="indefinite" keyTimes="{kt}" values="{";".join(v_)}"/></g></g>'
    )


def spin(body, dur, back=False):
    return f'<g>{body}<animateTransform attributeName="transform" type="rotate" from="0" to="{-360 if back else 360}" dur="{dur}s" repeatCount="indefinite"/></g>'


def dashes(shape, seg, gap, dur, back=False):
    return shape.replace(
        "/>",
        f' stroke-dasharray="{seg} {gap}"><animate attributeName="stroke-dashoffset" from="0" to="{(seg+gap) if back else -(seg+gap)}" dur="{dur}s" repeatCount="indefinite"/></{shape.split()[0][1:]}>',
    )


def s_planet():
    R = 232
    k = R * 1.12

    def orbit(rx, ry, rot, dur, n):
        path = f"M{-rx},0A{rx},{ry} 0 0 1 {rx},0A{rx},{ry} 0 0 1 {-rx},0"
        sats = "".join(
            f'<g><rect x="-3" y="-1.5" width="6" height="3" fill="{WHITE}"/><animateMotion dur="{dur}s" begin="-{dur*j/n:.2f}s" repeatCount="indefinite" path="{path}"/></g>'
            for j in range(n)
        )
        front = f'<path d="M{rx},0A{rx},{ry} 0 0 1 {-rx},0" fill="none" stroke="{ICE}" stroke-width="1" opacity=".7"/>'
        bk = f'<path d="M{-rx},0A{rx},{ry} 0 0 1 {rx},0" fill="none" stroke="{ICE}" stroke-width="1" opacity=".22"/>'
        return f'<g transform="rotate({rot})">{bk}</g>', f'<g transform="rotate({rot})">{front}{sats}</g>'

    o = [orbit(300, 58, -18, 24, 5), orbit(338, 96, 12, 34, 4)]
    return (
        f'<g transform="translate({CX},{CY+10})">{o[0][0]}{o[1][0]}<image href="{uri("planet.webp","image/webp")}" x="{-k:.0f}" y="{-k:.0f}" width="{2*k:.0f}" height="{2*k:.0f}"/>{o[0][1]}{o[1][1]}</g>',
        (CX + 18, CY + 34),
    )


def s_star():
    R = 96
    rings = [
        (138, 34, -20, 3.5),
        (160, 60, 38, 4),
        (182, 40, -62, 4.5),
        (206, 74, 12, 5),
        (228, 46, -34, 5),
        (250, 96, 58, 5.5),
        (270, 58, -8, 6),
        (292, 112, -48, 6),
        (314, 74, 26, 6.5),
        (334, 40, 4, 6.5),
    ]

    def half(rx, ry, rot, w, front, i):
        d = f"M{rx},0A{rx},{ry} 0 0 1 {-rx},0" if front else f"M{-rx},0A{rx},{ry} 0 0 1 {rx},0"
        p = dashes(
            f'<path d="{d}" fill="none" stroke="{"#FFD79A" if front else "#8A5A2C"}" stroke-width="{w}" opacity="{(.95-.04*i) if front else .6}"/>',
            5 + i * 0.35,
            2,
            0.5 + 0.1 * i,
        )
        return f'<g transform="rotate({rot})"><path d="{d}" fill="none" stroke="#120C07" stroke-width="{w+2}" opacity="{1 if front else 0}"/>{p}</g>'

    return (
        f'<g transform="translate({CX},{CY+8})"><circle r="302" fill="url(#corona)"/>'
        + "".join(half(*r, False, i) for i, r in enumerate(rings))
        + f'<circle r="{R*1.9}" fill="url(#corona2)"><animate attributeName="r" values="{R*1.8};{R*2.05};{R*1.8}" dur="4s" repeatCount="indefinite"/></circle><circle r="{R}" fill="url(#sun)"/>'
        + "".join(half(*r, True, i) for i, r in enumerate(rings))
        + "</g>",
        (CX + 204, CY - 96),
    )


def s_galaxy():
    return GAL, None


def s_web():
    return f'<image href="{uri("web.webp","image/webp")}" x="{CX-450}" y="{CY-320}" width="900" height="640"/>', (CX + 108, CY - 52)


def s_bubbles():
    r0 = random.Random(5)
    B = [
        (450, 585, 150, 0),
        (206, 640, 96, 70),
        (690, 690, 108, 200),
        (705, 455, 82, 130),
        (330, 425, 66, 260),
        (560, 800, 50, 20),
        (330, 795, 56, 310),
        (96, 480, 44, 100),
        (812, 585, 40, 40),
        (205, 470, 28, 0),
        (800, 800, 34, 0),
        (560, 400, 30, 0),
        (100, 790, 30, 0),
    ]
    out = []
    for i, (x, y, r, rot) in enumerate(B):
        g = (
            f'<g transform="rotate({rot}) scale({r/470:.3f},{r/470*.55:.3f})"><use href="#gal"/></g>'
            if r > 38
            else f'<circle r="{r*.22:.1f}" fill="#FFE3B0" opacity=".7"/>'
        )
        dy = r0.uniform(5, 11) * r0.choice((-1, 1))
        out.append(
            f'<g transform="translate({x},{y})"><g><animateTransform attributeName="transform" type="translate" values="0,0;0,{dy:.1f};0,0" dur="{r0.uniform(6,10):.1f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
            f'<circle r="{r}" fill="url(#bub{i%3})"/>{g}<circle r="{r}" fill="none" stroke="url(#rim{i%3})" stroke-width="{1+r/70:.1f}"/>'
            f'<path d="M{-r*.72:.1f},{-r*.42:.1f}A{r*.84:.1f},{r*.84:.1f} 0 0 1 {-r*.3:.1f},{-r*.78:.1f}" fill="none" stroke="#fff" stroke-width="{1+r/45:.1f}" stroke-linecap="round" opacity=".55"/></g></g>'
        )
    return "".join(out), (450 + 106, 585 - 106)


def s_time():
    r0 = random.Random(21)
    lines = []

    def grow(x, y, ang, w, depth, key):
        if depth == 0 or x > 830:
            return
        ang = max(-0.72, min(0.72, ang))
        L = r0.uniform(95, 165) * (1 if depth > 3 else 0.85)
        a2 = ang + r0.uniform(-0.14, 0.14)
        x2, y2 = min(x + L * math.cos(a2), 868), y + L * math.sin(a2)
        if not 384 < y2 < 852 or (x2 > 560 and y2 < 392):
            return
        lines.append(
            (
                f"M{x:.0f},{y:.0f}C{x+L*.45*math.cos(ang):.0f},{y+L*.45*math.sin(ang):.0f} {x2-L*.4*math.cos(a2):.0f},{y2-L*.4*math.sin(a2):.0f} {x2:.0f},{y2:.0f}",
                w,
                key,
                depth,
                x2,
                y2,
            )
        )
        if key:
            grow(x2, y2, r0.uniform(-0.2, 0.2), w * 0.93, depth - 1, True)
        for s_ in ((1, -1) if key else (r0.choice((1, -1)),)):
            grow(x2, y2, a2 + s_ * r0.uniform(0.26, 0.5), w * 0.62, depth - 1, False)
            if not key:
                grow(x2, y2, a2 - s_ * r0.uniform(0.08, 0.3), w * 0.7, depth - 1, False)

    grow(40, 610, 0, 4.2, 7, True)
    cols = ["#57D6C8", "#6FA8FF", "#A98BFF", "#FF8FB1"]
    out = []
    spot = None
    for i, (d, w, key, dep, x2, y2) in enumerate(lines):
        c = GOLD if key else cols[(i * 7) % 4]
        out.append(
            f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w*3.2:.1f}" opacity=".12" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{c}" stroke-width="{max(w*.55,.8):.1f}" opacity="{1 if key else .75}" stroke-linecap="round"/>'
        )
        if key or i % 3 == 0:
            out.append(
                f'<circle r="{2.6 if key else 1.8}" fill="#fff"><animateMotion dur="{1.6 if key else 2.4}s" begin="-{(i*.37)%2.4:.2f}s" repeatCount="indefinite" path="{d}"/></circle>'
            )
        out.append(f'<circle cx="{x2:.0f}" cy="{y2:.0f}" r="{3.2 if key else 1.7}" fill="{c}"/>')
        if key and spot is None and x2 > 330:
            spot = (x2, y2)
    return "".join(out), spot


def s_weave():
    """A sheet of space being pulled into shape: a wavy net in perspective, drawn at four moments and blended."""
    F, NX, NZ = 6, 25, 21

    def pt(u, v, ph):
        r = math.hypot(u * 1.35, v * 1.35)
        h = 0.62 * math.cos(r * 6.2 - ph) * math.exp(-r * 1.5) + 0.07 * math.sin(u * 5 + ph) * math.cos(v * 4 - ph)
        y3, z3 = v * 0.80 - h * 0.60, 3.1 + v * 0.60 + h * 0.80
        f = 246 * 3.1 / z3
        return CX + u * 1.28 * f, CY + 6 - y3 * f * 1.12

    def line(us, ph):
        return "M" + "L".join(f"{x:.0f},{y:.0f}" for x, y in (pt(u, v, ph) for u, v in us))

    out = []

    def add(us, col, w, op):
        fr = [line(us, 2 * math.pi * k / F) for k in range(F)]
        fr.append(fr[0])
        out.append(
            f'<path d="{fr[0]}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}" stroke-linejoin="round"><animate attributeName="d" dur="7s" repeatCount="indefinite" values="{";".join(fr)}"/></path>'
        )

    for j in range(NZ):
        v = 1 - 2 * j / (NZ - 1)
        add([(-1 + 2 * i / 38, v) for i in range(39)], "#C79BFF" if j % 2 else ICE, 0.8 + 1.1 * j / NZ, 0.35 + 0.6 * j / NZ)
    for i in range(NX):
        u = -1 + 2 * i / (NX - 1)
        add([(u, 1 - 2 * j / 18) for j in range(19)], GOLD if i % 24 == 0 else "#7C8CFF", 1.4 if i % 24 == 0 else 0.9, 0.9 if i % 24 == 0 else 0.5)
    return "".join(out), (CX + 4, CY - 150)


def s_tesseract():
    V = [(a, b, c, d) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1) for d in (-1, 1)]
    E = [(i, j) for i in range(16) for j in range(i + 1, 16) if sum(V[i][k] != V[j][k] for k in range(4)) == 1]
    F = 40

    def proj(p, th):
        x, y, z, w = p
        c, s_ = math.cos(th), math.sin(th)
        x, w = x * c - w * s_, x * s_ + w * c
        c, s_ = math.cos(0.5), math.sin(0.5)
        y, z = y * c - z * s_, y * s_ + z * c
        c, s_ = math.cos(0.62), math.sin(0.62)
        x, z = x * c - z * s_, x * s_ + z * c
        k = 2.35 / (3.1 - w)
        x, y, z = x * k, y * k, z * k
        m = 5 / (5 - z)
        return CX + x * m * 132, CY + 26 + y * m * 132

    fr = [[proj(p, math.pi / 2 * k / F * 1) for p in V] for k in range(F + 1)]

    # a quarter turn maps the shape onto itself, so a 90 degree loop looks endless
    def path(es):
        return [("".join(f"M{P[i][0]:.0f},{P[i][1]:.0f}L{P[j][0]:.0f},{P[j][1]:.0f}" for i, j in es)) for P in fr]

    out = [f'<circle cx="{CX}" cy="{CY+14}" r="300" fill="url(#hyper)"/>']
    for ax, col in ((0, "#7CF0E0"), (1, ICE), (2, "#A9A4FF"), (3, "#FF9AD5")):
        P = path([(i, j) for i, j in E if V[i][ax] != V[j][ax]])
        for w, op in ((8, 0.13), (1.8, 0.95)):
            out.append(
                f'<path d="{P[0]}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}" stroke-linecap="round"><animate attributeName="d" dur="10s" {BEG} repeatCount="indefinite" values="{";".join(P)}"/></path>'
            )
    D = ["".join(f"M{x:.0f},{y:.0f}h.01" for x, y in P) for P in fr]
    out.append(
        f'<path d="{D[0]}" stroke="#fff" stroke-width="7" stroke-linecap="round"><animate attributeName="d" dur="10s" {BEG} repeatCount="indefinite" values="{";".join(D)}"/></path>'
    )
    ok = [i for i in range(16) if max(P[i][0] for P in fr) < 655]
    best = max(ok, key=lambda i: min(P[i][0] for P in fr))
    return "".join(out), [P[best] for P in fr]


def s_hole():
    return f'<image href="{uri("hole.webp","image/webp")}" x="{CX-430}" y="{CY-260}" width="860" height="520"/>', (CX + 118, CY - 122)


def s_omega():
    cy = CY + 4
    rays = "".join(
        f'<path d="M0,-{70}L{w},-{L}L-{w},-{L}Z" transform="rotate({a})"/>'
        for k in range(72)
        for a, L, w in [(k * 5, (300, 190, 246, 170)[k % 4], (3.4, 1.2, 2, 1)[k % 4])]
    )
    pol = (
        lambda n, r, rot=0: "M"
        + "L".join(f"{r*math.sin(math.radians(rot+360*k/n)):.1f},{-r*math.cos(math.radians(rot+360*k/n)):.1f}" for k in range(n))
        + "Z"
    )
    seeds = "".join(f'<circle cx="{124*math.sin(math.radians(60*k)):.1f}" cy="{-124*math.cos(math.radians(60*k)):.1f}" r="124"/>' for k in range(6))
    return (
        f'<g transform="translate({CX},{cy})"><circle r="306" fill="url(#omega)"/>'
        + spin(f'<g fill="url(#ray)">{rays}</g>', 90)
        + spin(f'<g fill="none" stroke="{GOLD}" stroke-width="1.1" opacity=".8"><circle r="124"/>{seeds}<circle r="248"/></g>', 60, True)
        + spin(
            f'<g fill="none" stroke="#fff" stroke-width="1.2" opacity=".85"><path d="{pol(3,248)}"/><path d="{pol(3,248,180)}"/><path d="{pol(12,276)}"/></g>',
            80,
        )
        + f'<circle r="96" fill="url(#omega2)"><animate attributeName="r" values="88;112;88" dur="5s" repeatCount="indefinite"/></circle><circle r="26" fill="#fff"/></g>',
        (CX + 215, cy - 124),
    )


def mark(x, y, name, kind):
    k, an = (-1, "end") if x + 30 + max(len(kind) * 7.2, len(name) * 8.7) > W - 40 else (1, "start")
    return (
        f'<g transform="translate({x:.0f},{y:.0f})"><circle r="8" fill="{BG}" opacity=".7"/><circle r="2.6" fill="{GOLD}"/><circle r="8" fill="none" stroke="{GOLD}" stroke-width="1.2"/><circle r="8" fill="none" stroke="{GOLD}"><animate attributeName="r" values="8;20" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" dur="2s" repeatCount="indefinite"/></circle>'
        f'<path d="M{6*k},-6L{20*k},-20H{28*k}" fill="none" stroke="{GOLD}" stroke-width="1.2"/><g paint-order="stroke" stroke="{BG}" stroke-width="5" stroke-linejoin="round">'
        + t(33 * k, -17, name, 15, WHITE, anchor=an, extra='font-weight="500"')
        + t(33 * k, 0, kind, 12, GOLD, anchor=an)
        + "</g></g>"
    )


def ride(r, deg, name, kind):
    pts = RIDE
    return f'<g><animateTransform attributeName="transform" type="translate" dur="{TURN}s" repeatCount="indefinite" values="{";".join(f"{x:.0f},{y:.0f}" for x, y in pts)}"/>{mark(0, 0, name, kind)}</g>'


def follow(pts, name, kind):
    return f'<g><animateTransform attributeName="transform" type="translate" dur="10s" {BEG} repeatCount="indefinite" values="{";".join(f"{x:.0f},{y:.0f}" for x, y in pts)}"/>{mark(0, 0, name, kind)}</g>'


def scenes(types, repos):
    """All ten pictures, each inside its own clip window, with one project marked on each."""
    out = []
    for i, f in enumerate((s_planet, s_star, s_galaxy, s_web, s_bubbles, s_time, s_weave, s_tesseract, s_hole, s_omega)):
        body, spot = f()
        num, name, line_ = types[i]["numeral"], types[i]["name"], types[i]["line"]
        w = "TYPE " + num
        out.append(
            f'<g clip-path="url(#w{i})">{body}{follow(spot, *repos[i % len(repos)]) if isinstance(spot, list) else mark(*spot, *repos[i % len(repos)]) if spot else ride(250, 150, *repos[i % len(repos)])}'
            f'<g paint-order="stroke" stroke="{BG}" stroke-width="5" stroke-linejoin="round">{t(46, 300, w, 34, WHITE, DISP, ls=2)}{t(48, 328, name, 15, GOLD)}{t(48, 350, line_, 13, "#8FB3CB")}</g>{alien(48, 244, w, 3.6)}</g>'
        )
    return "".join(out)


def frame():
    x0, y0, x1, y1, L = 24, 216, W - 24, 1066, 26
    c = "".join(f'<path d="M{x},{y+dy*L}V{y}H{x+dx*L}"/>' for x, y, dx, dy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)))
    return f'<g fill="none" stroke="{ICE}" stroke-width="1.6" opacity=".8">{c}</g>'


def readouts(d):
    """Live numbers in the top right corner: a list of (label, value)."""
    out = []
    for i, (k, v) in enumerate(d):
        y = 250 + i * 24
        out.append(
            f'<path d="M{W-122},{y-4}H{W-102}" stroke="{ICE}" stroke-width="1" opacity=".45"/>'
            + t(W - 134, y, k, 12.5, "#8FB3CB", anchor="end")
            + t(W - 48, y, v, 17, WHITE, anchor="end", extra='font-weight="500"')
        )
    return f'<g paint-order="stroke" stroke="{BG}" stroke-width="4" stroke-linejoin="round">{"".join(out)}</g>'


def ladder(types):
    """The ten steps under the picture; a gold line fills up as the scan climbs."""
    y, x0, x1 = 950, 74, W - 74
    st = (x1 - x0) / (N - 1)
    xs = [x0 + i * st for i in range(N)]
    tt, vv, vl = [0], [xs[-1]], [xs[-1] - x0]
    for i in range(N):
        a = i * STEP
        tt += [a + WIPE, a + STEP]
        vv += [xs[i]] * 2
        vl += [xs[i] - x0] * 2
    fm = lambda v: [f"{q:.1f}" for q in v]
    out = [
        f'<path d="M{x0},{y}H{x1}" stroke="{DIM}" stroke-width="1.2" stroke-dasharray="2 5"/>',
        f'<rect x="{x0}" y="{y-1.2}" width="0" height="2.4" fill="{GOLD}">{anim("width", tt, fm(vl))}</rect>',
    ]
    for i, x in enumerate(xs):
        a = i * STEP + WIPE
        on = lambda off, yes: anim("fill", [0, a, a, LOOP] if i else [0, WIPE * 0.8, WIPE * 0.8, LOOP], [off, off, yes, yes])
        base = [f'<path d="M{x:.1f},{y-7}l7,7l-7,7l-7,-7z" stroke="{GOLD}" stroke-width="1.3" fill="{BG}">{on(BG, GOLD)}</path>']
        b = (i + 1) * STEP
        cur = anim(
            "opacity",
            [0, a - 0.01, a, b, b + 0.3, LOOP] if i < N - 1 else [0, 0.3, a - 0.01, a, LOOP],
            [0, 0, 1, 1, 0, 0] if i < N - 1 else [1, 0, 0, 1, 1],
        )
        base.append(t(x, y + 38, types[i]["numeral"], 13, "#8FB3CB", DISP, "middle") + t(x, y + 60, types[i]["word"], 12, DIM, anchor="middle"))
        base.append(
            f'<g opacity="{1 if i == 0 else 0}">{cur}<rect x="{x-42:.1f}" y="{y+22}" width="84" height="46" fill="{BG}"/>{t(x, y+38, types[i]["numeral"], 15, WHITE, DISP, "middle")}{t(x, y+60, types[i]["word"], 12, GOLD, anchor="middle")}</g>'
        )
        out += base
    out.append(
        f'<g><circle cx="{x0}" cy="{y}" r="5" fill="{WHITE}">{anim("cx", tt, fm(vv))}</circle><circle cx="{x0}" cy="{y}" r="5" fill="none" stroke="{WHITE}">{anim("cx", tt, fm(vv))}<animate attributeName="r" values="5;17" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="2s" repeatCount="indefinite"/></circle></g>'
    )
    return "".join(out)


def fonts() -> str:
    faces = (("Michroma", 400, "michroma-400.woff2"), ("IBM Plex Mono", 400, "plex-mono-400.woff2"), ("IBM Plex Mono", 500, "plex-mono-500.woff2"))
    return "".join(f'@font-face{{font-family:"{f}";font-weight:{w};src:url({uri(p, "font/woff2")}) format("woff2")}}' for f, w, p in faces)


def scan_defs() -> str:
    """Gradients, masks and clip windows used by the scan."""
    return f"""<radialGradient id="haze"><stop offset="0" stop-color="#5B7FC0" stop-opacity=".22"/><stop offset=".6" stop-color="#3A5AA0" stop-opacity=".1"/><stop offset="1" stop-color="#3A5AA0" stop-opacity="0"/></radialGradient>
<radialGradient id="bulge"><stop offset="0" stop-color="#FFF6E0"/><stop offset=".16" stop-color="#FFE3A8" stop-opacity=".85"/><stop offset=".45" stop-color="#FFB95E" stop-opacity=".3"/><stop offset="1" stop-color="#FF9A3C" stop-opacity="0"/></radialGradient>
<linearGradient id="beam"><stop offset="0" stop-color="{ICE}" stop-opacity="0"/><stop offset="1" stop-color="{ICE}" stop-opacity=".22"/></linearGradient>
<linearGradient id="line" x2="0" y2="1"><stop offset="0" stop-color="{ICE}" stop-opacity="0"/><stop offset=".12" stop-color="{ICE}"/><stop offset=".88" stop-color="{ICE}"/><stop offset="1" stop-color="{ICE}" stop-opacity="0"/></linearGradient>
<radialGradient id="corona"><stop offset="0" stop-color="#FF9A3C" stop-opacity=".5"/><stop offset=".5" stop-color="#E0561C" stop-opacity=".14"/><stop offset="1" stop-color="#E0561C" stop-opacity="0"/></radialGradient>
<radialGradient id="corona2"><stop offset=".3" stop-color="#FFE0A0"/><stop offset=".55" stop-color="#FFB04A" stop-opacity=".5"/><stop offset="1" stop-color="#FF8A2C" stop-opacity="0"/></radialGradient>
<radialGradient id="sun"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#FFF1CC"/><stop offset=".92" stop-color="#FFC765"/><stop offset="1" stop-color="#FF9E3A"/></radialGradient>
<radialGradient id="hyper"><stop offset="0" stop-color="#5A6BFF" stop-opacity=".28"/><stop offset="1" stop-color="#5A6BFF" stop-opacity="0"/></radialGradient>
<radialGradient id="omega"><stop offset="0" stop-color="#FFF3D0" stop-opacity=".75"/><stop offset=".4" stop-color="#FFC868" stop-opacity=".25"/><stop offset="1" stop-color="#FF9A3C" stop-opacity="0"/></radialGradient>
<radialGradient id="ray" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="300"><stop offset=".25" stop-color="#FFF0CC" stop-opacity=".75"/><stop offset="1" stop-color="#FFC868" stop-opacity="0"/></radialGradient>
<radialGradient id="omega2"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#FFF3D0" stop-opacity=".8"/><stop offset="1" stop-color="#FFD98C" stop-opacity="0"/></radialGradient>
{"".join(f'<radialGradient id="bub{i}"><stop offset=".55" stop-color="{c}" stop-opacity=".05"/><stop offset="1" stop-color="{c}" stop-opacity=".38"/></radialGradient><linearGradient id="rim{i}" x2="1" y2="1"><stop offset="0" stop-color="{c}"/><stop offset=".5" stop-color="{d}"/><stop offset="1" stop-color="{e}"/></linearGradient>' for i,(c,d,e) in enumerate((("#6FB8FF","#B58BFF","#FF9AC8"),("#57E0CC","#6FA8FF","#C08BFF"),("#FFB46B","#FF7FA8","#8F9BFF"))))}
{windows()}<linearGradient id="fy" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset=".3" stop-color="#fff"/><stop offset=".7" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="fadeY" maskUnits="userSpaceOnUse" x="0" y="230" width="{W}" height="640"><rect y="230" width="{W}" height="640" fill="url(#fy)"/></mask>
<clipPath id="survey"><rect x="{X0}" y="{Y0}" width="{SW}" height="{SH}"/></clipPath><image id="gal" href="{uri("galaxy.webp", "image/webp")}" x="-{RAD}" y="-{RAD}" width="{RAD*2}" height="{RAD*2}"/>"""


def scan(types: list[dict], repos: list[tuple[str, str]], numbers: list[tuple[str, object]]) -> str:
    """The whole opening picture. `repos` is (name, "kind · language"), one per type."""
    repos = repos or [("uncharted", "no projects yet")]
    return scenes(types, repos) + beam() + frame() + readouts(numbers) + ladder(types)
