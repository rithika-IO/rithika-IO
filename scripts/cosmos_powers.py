#!/usr/bin/env python3
"""The two ages of the opening scan in the Ascension theme.

First age    a gothic star empire holds Types I to V: cathedral ships, a brass
             frame with towers, candles and embers.
Second age   living gene-shapers hold Types VI to X: a breathing frame with
             eyes, drifting creatures, strands of life and silent monoliths.

The change happens inside Type V. break_in() tears the picture, floods it with
the alien script and shows one line, while frames() fades one frame into the
other. gate() keeps both on the same timeline as the scan (cosmos_scan.LOOP).

Every ship, creature and symbol here is an original design for this theme.
The wording comes from "ages" in the cosmos block of profile_content.json and
is set once per build with configure().
"""

from __future__ import annotations

import math
import random
import re

from cosmos_scan import BEG, BG, DISP, FALLS_AT, GOLD, LOOP, STEP, SH, SW, W, WHITE, WIPE, X0, Y0, alien, alien_w, anim, t

BRASS, IRON, EMBER = "#B8925A", "#15121A", "#FF9A3C"
FLESH, VIOLET, SPORE = "#5FE8BE", "#B47CFF", "#D6FFF0"
FALL = FALLS_AT * STEP - 3.1  # when the break-in starts: late in its scene, so the summary can be read first
Y1 = 1066
WORDS = {"first": "", "second": "", "message": ""}


def configure(ages):
    """Take the names of the two ages and the break-in line from profile_content.json."""
    WORDS.update({key: ages[key] for key in WORDS})


pol = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def gate(on):
    """Opacity over the loop: True for what belongs to the first age, False for the second."""
    a, b = (1, 0) if on else (0, 1)
    return anim("opacity", [0, WIPE * 0.4, WIPE, FALL + 0.9, FALL + 1.5, LOOP], [b, b, a, a, b, b])


# ------------------------------------------------------------------ the empire
def lancet(x, y, w, h):
    return f"M{x:.1f},{y:.1f}v{-h*.55:.1f}q0,{-h*.3:.1f} {w/2:.1f},{-h*.45:.1f}q{w/2:.1f},{h*.15:.1f} {w/2:.1f},{h*.45:.1f}v{h*.55:.1f}z"


def ship():
    """A cathedral with engines, 420 units long, facing right."""
    r = random.Random(3)
    o = []

    def tower(x, base, w, h, sp):
        lit = "".join(
            f'<path d="{lancet(x-w/2+w*(k+.5)/n-1.3, base-6-row*13, 2.6, 9)}" fill="{r.choice(("#FFD890", "#FFB85A", "#FFB85A", "#5A3B1E"))}"/>'
            for n in [max(1, int(w // 7))]
            for row in range(int((h - 8) // 13))
            for k in range(n)
        )
        butt = "".join(
            f'<path d="M{x+q*w/2:.1f},{base-h*.9:.1f}l{q*3},-9l{q*3},9v{h*.9:.1f}h{-q*6}z" fill="#211C26" stroke="{BRASS}" stroke-width=".5" stroke-opacity=".7"/>'
            for q in (-1, 1)
        )
        return (
            f'{butt}<path d="M{x-w/2},{base}V{base-h}H{x+w/2}V{base}Z" fill="url(#hullg)" stroke="{BRASS}" stroke-width=".6" stroke-opacity=".6"/>'
            f'<path d="M{x-w/2-1.5},{base-h}L{x},{base-h-sp}L{x+w/2+1.5},{base-h}Z" fill="#2A2430" stroke="{BRASS}" stroke-width=".8"/><path d="M{x},{base-h-sp}v-9" stroke="{BRASS}" stroke-width="1"/><circle cx="{x}" cy="{base-h-sp-10}" r="1.7" fill="#FFE3A8"/>{lit}'
        )

    for i, y in enumerate((-8, 4, 16)):
        o.append(
            f'<ellipse cx="-222" cy="{y}" rx="34" ry="7" fill="url(#jet)"><animate attributeName="rx" values="34;{44+i*3};30;34" dur="{.7+i*.13:.2f}s" repeatCount="indefinite"/></ellipse><path d="M-204,{y-6}h16v12h-16l-5,3v-18z" fill="#2A2430" stroke="{BRASS}" stroke-width=".6"/>'
        )
    # keel spires hang below the hull
    for x, h in ((-120, 24), (-84, 34), (-48, 26), (-8, 20), (34, 15), (72, 11)):
        o.append(f'<path d="M{x-7},24L{x},{24+h}L{x+7},24Z" fill="#1B1720" stroke="{BRASS}" stroke-width=".6" stroke-opacity=".7"/>')
    for x, w, h, sp in (
        (-172, 18, 40, 30),
        (-40, 18, 44, 34),
        (-6, 14, 30, 26),
        (24, 12, 24, 22),
        (50, 11, 18, 19),
        (74, 10, 13, 16),
        (96, 9, 9, 13),
    ):
        o.append(tower(x, -12, w, h, sp))
    o.append(tower(-142, -12, 24, 66, 42) + tower(-72, -12, 24, 66, 42) + tower(-107, -12, 38, 84, 62))
    o.append(
        f'<circle cx="-107" cy="-78" r="11" fill="#3A2412" stroke="{BRASS}"/><circle cx="-107" cy="-78" r="8.5" fill="url(#rose)"/><path d="'
        + "".join("M-107,-78l{:.1f},{:.1f}".format(*pol(9, a)) for a in range(0, 360, 30))
        + f'" stroke="{IRON}" stroke-width=".9"/>'
    )
    o.append(f'<path d="M-190,-14H118L150,-22L212,4L150,26L112,24H-150L-190,18Z" fill="url(#hullg)" stroke="{BRASS}" stroke-width="1"/>')
    o.append(f'<path d="M-190,-14H118M-184,4H128M-160,18H118" stroke="{BRASS}" stroke-width="1.1" fill="none" stroke-opacity=".75"/>')
    # ram prow with a sun wheel
    o.append(
        f'<path d="M124,-24L156,-34L226,4L156,36L124,28L136,3Z" fill="#30272E" stroke="{BRASS}" stroke-width="1.4"/><path d="M142,-24L206,4L142,28" fill="none" stroke="#E8C88E" stroke-width=".8" stroke-opacity=".8"/><circle cx="158" cy="2" r="9" fill="none" stroke="#E8C88E" stroke-width="1.4"/><path d="'
        + "".join(
            "M{:.1f},{:.1f}L{:.1f},{:.1f}".format(158 + pol(3, a)[0], 2 + pol(3, a)[1], 158 + pol(13, a)[0], 2 + pol(13, a)[1])
            for a in range(0, 360, 45)
        )
        + '" stroke="#E8C88E" stroke-width="1.2"/>'
    )
    for row, y in ((0, 1), (1, 15)):
        for k in range(37 if row == 0 else 31):
            o.append(
                f'<path d="{lancet(-178+k*8+row*18, y, 3.2, 10)}" fill="{r.choice(("#FFD890", "#FFB85A", "#FFB85A", "#FF9A3C", "#4A3018", "#4A3018"))}"/>'
            )
    return "".join(o)


def fly(i, x, y, k, dx, dim=1, flip=False):
    """A ship crossing scene i slowly, placed so that it is at (x, y) in the middle of the scene."""
    a, b = i * STEP, (i + 1) * STEP + WIPE
    b = min(b, LOOP)
    p = [f"{x-dx/2:.0f},{y}", f"{x+dx/2:.0f},{y}"]
    tt, vv = ([0, a, b, LOOP], [p[0], p[0], p[1], p[1]]) if a else ([0, b, LOOP], [p[0], p[1], p[0]])
    return (
        f'<g transform="translate({x},{y})"><animateTransform attributeName="transform" type="translate" dur="{LOOP}s" {BEG} repeatCount="indefinite" keyTimes="{";".join(f"{q/LOOP:.5f}" for q in tt)}" values="{";".join(vv)}"/>'
        f'<use href="#ship" transform="scale({-k if flip else k},{k})" opacity="{dim}"/></g>'
    )


def empire_scene(i):
    return {
        0: fly(0, 330, 772, 0.92, 110) + fly(0, 742, 700, 0.3, 40, 0.9) + fly(0, 812, 742, 0.2, 26, 0.8),
        1: fly(1, 590, 800, 0.8, 120) + fly(1, 230, 742, 0.34, 50, 0.95) + fly(1, 150, 792, 0.24, 36, 0.85),
        2: fly(2, 280, 815, 0.66, 120)
        + fly(2, 560, 832, 0.36, 80, 0.95)
        + fly(2, 690, 800, 0.26, 60, 0.9)
        + fly(2, 790, 826, 0.2, 44, 0.85)
        + fly(2, 130, 760, 0.22, 60, 0.85),
        3: fly(3, 450, 800, 0.74, 90) + fly(3, 165, 730, 0.26, 40, 0.9) + fly(3, 740, 745, 0.26, 40, 0.9),
        4: "",
    }.get(i, "")


def gothic_frame():
    x0, x1, y0, y1 = 24, W - 24, 216, Y1
    o = []
    n = 30
    w = (x1 - x0 - 20) / n
    arc = "".join(f"M{x0+10+k*w:.1f},{y0+15}q0,-9 {w/2:.1f},-12q{w/2:.1f},3 {w/2:.1f},12" for k in range(n))
    o.append(
        f'<path d="M{x0},{y0}H{x1}V{y1}H{x0}Z" fill="none" stroke="{BRASS}" stroke-width="2.4"/><path d="M{x0+6},{y0+17}H{x1-6}V{y1-6}H{x0+6}Z" fill="none" stroke="{BRASS}" stroke-width=".9" opacity=".7"/><path d="{arc}" fill="none" stroke="{BRASS}" stroke-width="1.2"/>'
    )
    for k in range(1, n):
        x = x0 + 10 + k * w
        o.append(f'<circle cx="{x:.1f}" cy="{y0+6}" r="1.3" fill="{BRASS}"/>')
    for x, q in ((x0, 1), (x1, -1)):  # corner towers and foot rosettes
        for dx, h, ww in ((0, 58, 13), (13 * q, 34, 9), (23 * q, 20, 7)):
            c = x + dx
            o.append(
                f'<path d="M{c-ww/2},{y0+4}V{y0-h*.45:.1f}L{c},{y0-h}L{c+ww/2},{y0-h*.45:.1f}V{y0+4}Z" fill="#1E1922" stroke="{BRASS}" stroke-width="1.2"/><path d="M{c},{y0-h}v-7" stroke="{BRASS}" stroke-width="1.2"/><path d="{lancet(c-1.6, y0-2, 3.2, 13 if dx == 0 else 9)}" fill="#FFB85A"/>'
            )
        o.append(
            f'<g transform="translate({x},{y1})"><circle r="13" fill="#1E1922" stroke="{BRASS}" stroke-width="1.8"/>'
            + "".join(
                '<circle cx="{:.1f}" cy="{:.1f}" r="4" fill="none" stroke="{}" stroke-width="1.1"/>'.format(*pol(6, a), BRASS)
                for a in (0, 90, 180, 270)
            )
            + f'<circle r="2" fill="{GOLD}"/></g>'
        )
        for j, (dx, h) in enumerate(((26, 22), (37, 14), (47, 18), (57, 9))):  # candles
            c = x + dx * q
            y = y1 - 7
            o.append(
                f'<g transform="translate({c},{y})"><circle cy="{-h-6}" r="17" fill="url(#candle)"/><path d="M-4,0V{-h}q4,-3 8,0V0Z" fill="#D9C7A4"/><path d="M-4,{-h+2}v8q1.5,4 3,0v-5" fill="#F1E4C8"/><path d="M0,{-h-1}v-3" stroke="#2A1C10" stroke-width="1"/>'
                f'<path transform="translate(0,{-h-3})" d="M0,0C-4,-3 -3,-8 0,-14C3,-8 4,-3 0,0Z" fill="#FFD27A"><animate attributeName="d" dur="{.9+j*.17+(q+1)*.08:.2f}s" repeatCount="indefinite" values="M0,0C-4,-3 -3,-8 0,-14C3,-8 4,-3 0,0Z;M0,0C-4,-3 -2,-8 2,-13C4,-8 4,-3 0,0Z;M0,0C-4,-3 -4,-7 -1.5,-15C3,-8 4,-3 0,0Z;M0,0C-4,-3 -3,-8 0,-14C3,-8 4,-3 0,0Z"/></path></g>'
            )
    r = random.Random(9)
    for k in range(34):  # embers
        x = r.uniform(40, W - 40)
        d = r.uniform(5, 11)
        dx = r.uniform(-60, 60)
        o.append(
            f'<circle r="{r.uniform(.8,2):.1f}" fill="{r.choice((EMBER, "#FFC46B", "#FF6A2C"))}" opacity="0"><animateMotion dur="{d:.1f}s" begin="{-r.uniform(0,d):.1f}s" repeatCount="indefinite" path="M{x:.0f},{r.uniform(1000,1060):.0f}q{dx:.0f},-160 {dx*.3:.0f},-{r.uniform(280,560):.0f}"/><animate attributeName="opacity" values="0;.95;.6;0" dur="{r.uniform(1.6,3.4):.1f}s" repeatCount="indefinite"/></circle>'
        )
    o.append(t(W / 2, 1046, WORDS["first"], 14, "#E8C88E", anchor="middle"))
    return "".join(o)


# ------------------------------------------------------------------ the gene-shapers
def shaper():
    """An original creature: a ribbed lantern body, a crown of eyes and trailing threads. About 260 units tall."""
    F = 6
    o = []

    def thread(x, L, amp, ph, w, col, op):
        fr = []
        for f in range(F):
            u = 2 * math.pi * f / F
            P = [(x * (1 + j * 0.11) + amp * (j / 7) * math.sin(j * 0.85 + ph - u), 24 + L * j / 7) for j in range(8)]
            d = f"M{P[0][0]:.0f},{P[0][1]:.0f}"
            for a, b in zip(P[1:], P[2:]):
                d += f"Q{a[0]:.0f},{a[1]:.0f} {(a[0]+b[0])/2:.0f},{(a[1]+b[1])/2:.0f}"
            fr.append(d + f"L{P[-1][0]:.0f},{P[-1][1]:.0f}")
        return f'<path d="{fr[0]}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"><animate attributeName="d" dur="5s" repeatCount="indefinite" values="{";".join(fr+fr[:1])}"/></path>'

    o.append('<circle cy="-20" r="120" fill="url(#shglow)"/>')
    for k in range(13):
        x = -15 + k * 2.5
        o.append(thread(x, 95 + 45 * math.sin(k * 1.7) ** 2, 15, k * 0.9, 1.1, FLESH if k % 2 else VIOLET, 0.75))
    for x, ph in ((-9, 0), (0, 2), (9, 4)):
        o.append(thread(x, 150, 24, ph, 2.8, "#8FF5D6", 0.9))
    body = "M0,-150C16,-140 30,-96 33,-54C36,-22 24,-6 15,18C10,34 4,44 0,50C-4,44 -10,34 -15,18C-24,-6 -36,-22 -33,-54C-30,-96 -16,-140 0,-150Z"
    b2 = "M0,-153C14,-142 27,-97 30,-55C33,-23 26,-4 17,20C11,37 4,48 0,54C-4,48 -11,37 -17,20C-26,-4 -33,-23 -30,-55C-27,-97 -14,-142 0,-153Z"
    for q in (-1, 1):  # two pairs of jointed arms, each ending in three long fingers
        for (ax, ay), (bx, by), (cx, cy), w in (((26, -30), (74, -92), (104, -22), 3), ((20, 0), (62, -26), (84, 44), 2.4)):
            sw = f'<animateTransform attributeName="transform" type="rotate" values="0;{-4*q};0" dur="{5+w}s" repeatCount="indefinite"/>'
            o.append(
                f'<g>{sw}<path d="M{q*ax},{ay}Q{q*(ax+bx)/2:.0f},{by-6} {q*bx},{by}Q{q*(bx+14)},{(by+cy)/2:.0f} {q*cx},{cy}" fill="none" stroke="#2C8F7B" stroke-width="{w+2}" stroke-linecap="round"/><path d="M{q*ax},{ay}Q{q*(ax+bx)/2:.0f},{by-6} {q*bx},{by}Q{q*(bx+14)},{(by+cy)/2:.0f} {q*cx},{cy}" fill="none" stroke="{FLESH}" stroke-width="1.1" stroke-linecap="round"/><circle cx="{q*bx}" cy="{by}" r="{w+.8}" fill="#0C2B25" stroke="{FLESH}"/>'
                + "".join(
                    f'<path d="M{q*cx},{cy}q{q*fx},{fy} {q*gx},{gy}" fill="none" stroke="#8FF5D6" stroke-width="1.6" stroke-linecap="round"/>'
                    for fx, fy, gx, gy in ((-7, 14, -3, 34), (3, 16, 7, 36), (12, 10, 17, 28))
                )
                + "</g>"
            )
    for k in range(-3, 4):
        o.append(
            f'<path d="M{k*7},{-118+abs(k)*13}Q{k*13},{-160+abs(k)*6} {k*19},{-182+abs(k)*15}" fill="none" stroke="{VIOLET}" stroke-width="{2.2-abs(k)*.3:.1f}" stroke-linecap="round"/><circle cx="{k*19}" cy="{-182+abs(k)*15}" r="1.8" fill="{SPORE}"/>'
        )
    o.append(
        f'<path d="{body}" fill="url(#shbody)" stroke="{FLESH}" stroke-width="1.5"><animate attributeName="d" dur="5s" repeatCount="indefinite" values="{body};{b2};{body}"/></path>'
    )
    o.append(
        '<path d="'
        + "".join(f"M0,-146Q{q*(6+k*10)},{-60} 0,{44}" for q in (-1, 1) for k in range(4))
        + f'M0,-146V44" fill="none" stroke="{SPORE}" stroke-width=".7" opacity=".32"/>'
    )
    for a, y, h in ((-19, -66, 11), (19, -66, 11), (-11, -44, 8), (11, -44, 8), (0, -86, 14)):  # slit eyes that never blink together
        o.append(
            f'<g transform="translate({a},{y}) rotate({a*.9:.0f})"><ellipse rx="9" ry="{h+7}" fill="url(#cell)"/><ellipse rx="3.6" ry="{h}" fill="#03100C" stroke="{SPORE}" stroke-width=".9"/><ellipse rx="1.3" ry="{h*.72:.1f}" fill="#F2FFF9"><animate attributeName="ry" values="{h*.72:.1f};{h*.72:.1f};.3;{h*.72:.1f}" keyTimes="0;.9;.94;1" dur="{5+abs(a)*.13+h*.1:.1f}s" repeatCount="indefinite"/></ellipse></g>'
        )
    return "".join(o)


def drift(x, y, k, dur, back=False, dim=1):
    return f'<g transform="translate({x},{y})" opacity="{dim}"><g><animateTransform attributeName="transform" type="translate" values="0,0;{8 if back else -8},-14;0,0" dur="{dur}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/><use href="#shaper" transform="scale({k})"/></g></g>'


def monoliths():
    """Curved ribs of something enormous, standing silent below the black hole."""
    o = []
    for i, (x, h, w, lean) in enumerate(
        ((90, 150, 34, 26), (170, 205, 40, 22), (262, 128, 30, 12), (640, 128, 30, -12), (730, 205, 40, -22), (812, 150, 34, -26))
    ):
        b = 878
        d = f"M{x-w/2},{b}C{x-w/2},{b-h*.5:.0f} {x+lean-w*.2:.0f},{b-h*.8:.0f} {x+lean*1.8:.0f},{b-h}C{x+lean+w*.5:.0f},{b-h*.72:.0f} {x+w/2},{b-h*.45:.0f} {x+w/2},{b}Z"
        o.append(f'<path d="{d}" fill="url(#monof)" stroke="url(#monos)" stroke-width="1.3"/>')
        for k in range(1, 6):
            y = b - h * k / 7
            o.append(
                f'<circle cx="{x+lean*(k/7)**1.6:.0f}" cy="{y:.0f}" r="{4.2-k*.5:.1f}" fill="{FLESH}"><animate attributeName="opacity" values=".2;1;.2" dur="4s" begin="{-(i*.6+k*.35):.2f}s" repeatCount="indefinite"/></circle>'
            )
    return "".join(o)


def helix(x, y0, y1, amp, dur):
    """A standing strand of life; it turns because the two waves slide past each other."""
    F, n = 8, 34
    a, b, r = [], [], []
    for f in range(F + 1):
        u = 2 * math.pi * f / F
        pa = [(x + amp * math.sin(j * 0.42 + u), y0 + (y1 - y0) * j / n) for j in range(n + 1)]
        pb = [(2 * x - p, q) for p, q in pa]
        a.append("M" + "L".join(f"{p:.0f},{q:.0f}" for p, q in pa))
        b.append("M" + "L".join(f"{p:.0f},{q:.0f}" for p, q in pb))
        r.append("".join(f"M{p[0]:.0f},{p[1]:.0f}L{q[0]:.0f},{q[1]:.0f}" for p, q in list(zip(pa, pb))[1::2]))
    pth = (
        lambda v, c, w, op: f'<path d="{v[0]}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{op}" stroke-linejoin="round" stroke-linecap="round"><animate attributeName="d" dur="{dur}s" repeatCount="indefinite" values="{";".join(v)}"/></path>'
    )
    return pth(r, SPORE, 1.2, 0.45) + pth(a, FLESH, 3, 0.9) + pth(b, VIOLET, 3, 0.9)


def spores(seed, n=26):
    r = random.Random(seed)
    return "".join(
        f'<circle r="{r.uniform(1,3):.1f}" fill="{r.choice((FLESH, VIOLET, SPORE))}" opacity=".7"><animateMotion dur="{d:.1f}s" begin="{-r.uniform(0,d):.1f}s" repeatCount="indefinite" path="M{r.uniform(40,860):.0f},{r.uniform(420,860):.0f}q{r.uniform(-50,50):.0f},{r.uniform(-50,0):.0f} {r.uniform(-40,40):.0f},{r.uniform(-70,0):.0f}q{r.uniform(-40,40):.0f},{r.uniform(0,50):.0f} 0,0"/><animate attributeName="opacity" values="0;.8;0" dur="{d:.1f}s" begin="{-r.uniform(0,d):.1f}s" repeatCount="indefinite"/></circle>'
        for _ in range(n)
        for d in [r.uniform(5, 10)]
    )


def shaper_scene(i):
    return {
        5: spores(1) + drift(140, 752, 0.7, 7) + drift(290, 806, 0.3, 6, True, 0.8),
        6: spores(2) + drift(112, 560, 0.6, 7) + drift(788, 560, 0.6, 8, True),
        7: helix(70, 400, 862, 24, 9) + helix(838, 400, 862, 20, 9) + spores(3, 14),
        8: monoliths() + drift(450, 792, 0.42, 7) + spores(4, 16),
        9: drift(118, 742, 0.74, 8) + drift(782, 742, 0.74, 7, True) + spores(5),
    }.get(i, "")


def living_frame():
    x0, x1, y0, y1, R = 27, W - 27, 219, Y1 - 3, 34
    pts = []

    def add(x, y, nx, ny):
        pts.append((x, y, nx, ny))

    st = 13
    for k in range(int((x1 - x0 - 2 * R) / st)):
        add(x0 + R + k * st, y0, 0, 1)
    for a in range(-90, 0, 18):
        add(x1 - R + R * math.cos(math.radians(a)), y0 + R + R * math.sin(math.radians(a)), -math.cos(math.radians(a)), -math.sin(math.radians(a)))
    for k in range(int((y1 - y0 - 2 * R) / st)):
        add(x1, y0 + R + k * st, -1, 0)
    for a in range(0, 90, 18):
        add(x1 - R + R * math.cos(math.radians(a)), y1 - R + R * math.sin(math.radians(a)), -math.cos(math.radians(a)), -math.sin(math.radians(a)))
    for k in range(int((x1 - x0 - 2 * R) / st)):
        add(x1 - R - k * st, y1, 0, -1)
    for a in range(90, 180, 18):
        add(x0 + R + R * math.cos(math.radians(a)), y1 - R + R * math.sin(math.radians(a)), -math.cos(math.radians(a)), -math.sin(math.radians(a)))
    for k in range(int((y1 - y0 - 2 * R) / st)):
        add(x0, y1 - R - k * st, 1, 0)
    for a in range(180, 270, 18):
        add(x0 + R + R * math.cos(math.radians(a)), y0 + R + R * math.sin(math.radians(a)), -math.cos(math.radians(a)), -math.sin(math.radians(a)))
    n = len(pts)
    o = []
    for c, w, op, m, ph, amp in (
        ("#123B33", 9, 0.95, 9, 0, 2.5),
        (FLESH, 2.2, 0.95, 23, 0, 5),
        (VIOLET, 2.2, 0.9, 23, math.pi, 5),
        ("#E8FFF7", 0.9, 0.7, 41, 1, 4),
    ):
        fr = [
            "M"
            + "L".join(
                f"{x+nx*q:.0f},{y+ny*q:.0f}"
                for j, (x, y, nx, ny) in enumerate(pts)
                for q in [amp * math.sin(2 * math.pi * (m * j / n) + ph - 2 * math.pi * f / 5)]
            )
            + "Z"
            for f in range(5)
        ]
        o.append(
            f'<path d="{fr[0]}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{op}" stroke-linejoin="round"><animate attributeName="d" dur="6s" repeatCount="indefinite" values="{";".join(fr+fr[:1])}"/></path>'
        )
    for j in range(6, n, n // 17):  # cells, some of which look back
        x, y, nx, ny = pts[j]
        if 232 < y < 372:
            continue  # the text lives here
        eye = (j // (n // 17)) % 3 == 1
        rr = 10 if eye else 5.5
        o.append(
            f'<g transform="translate({x:.0f},{y:.0f})"><circle r="{rr+7}" fill="url(#cell)"/><circle r="{rr}" fill="#0A2A24" stroke="{FLESH}" stroke-width="1.6"><animate attributeName="r" values="{rr};{rr*1.18:.1f};{rr}" dur="{3+j%4*.5}s" repeatCount="indefinite"/></circle>'
            + (
                f'<ellipse rx="3" ry="6.5" fill="{SPORE}"><animate attributeName="ry" values="6.5;6.5;.5;6.5" keyTimes="0;.88;.93;1" dur="{5+j%3}s" repeatCount="indefinite"/></ellipse><ellipse rx="1.2" ry="4" fill="#04110D"/>'
                if eye
                else f'<circle r="2" fill="{SPORE}"/>'
            )
            + "</g>"
        )
    r = random.Random(4)
    for x, q in ((x0, 1), (x1, -1)):  # roots creep along the foot of the frame
        for k in range(8):
            L = 118 - k * 13 + r.uniform(-6, 6)
            h = 5 + k * 3.4
            ex, ey = x + q * (16 + L), y1 - h
            o.append(
                f'<path d="M{x+q*8},{y1-6}Q{x+q*(14+L*.35):.0f},{y1-h*1.5:.0f} {ex:.0f},{ey:.0f}" fill="none" stroke="{FLESH if k%2 else VIOLET}" stroke-width="1.5" stroke-linecap="round" opacity=".8"/><circle cx="{ex:.0f}" cy="{ey:.0f}" r="2" fill="{SPORE}"/>'
            )
    o.append(t(W / 2, 1040, WORDS["second"], 14, "#A9F5DC", anchor="middle"))
    return "".join(o)


# ------------------------------------------------------------------ the break-in at Type V
def break_in():
    """Type V is seized: torn strips, a flood of script, then one line in both alphabets."""
    a = FALL
    r = random.Random(7)
    o = []
    st = lambda times, vals: anim("opacity", [0] + [a + q for q in times] + [LOOP], [0] + vals + [0], 'calcMode="discrete"')
    for k in range(9):  # torn strips of the picture
        y = Y0 + r.uniform(120, SH - 60)
        h = r.uniform(14, 52)
        dx = r.choice((-1, 1)) * r.uniform(24, 80)
        q = r.uniform(0, 0.5)
        o.append(
            f'<clipPath id="tear{k}"><rect x="{X0}" y="{y:.0f}" width="{SW}" height="{h:.0f}"/></clipPath><g clip-path="url(#tear{k})" opacity="0">{st([q, q+.12, q+.25, q+.42], [1, 0, 1, 0])}<rect x="{X0}" y="{y:.0f}" width="{SW}" height="{h:.0f}" fill="{BG}"/><use href="#multiverse" x="{dx:.0f}"/><rect x="{X0}" y="{y:.0f}" width="{SW}" height="{h:.0f}" fill="{r.choice((FLESH, VIOLET))}" opacity=".16"/></g>'
        )
    o.append(
        f'<rect x="{X0}" y="{Y0}" width="{SW}" height="{SH}" fill="#020806" opacity="0">{anim("opacity", [0, a+.35, a+.95, LOOP], [0, 0, .93, .93])}</rect>'
    )
    words = "thy form was but a draft we shall amend it flesh is a page and we the hand that writes ".split()
    for k in range(17):  # their script floods the picture
        y = 366 + k * 29
        line = " ".join(r.choice(words) for _ in range(14))[:62]
        if 510 < y < 660:
            continue
        o.append(
            f'<g opacity="0">{anim("opacity", [0, a+.5+k*.05, a+.62+k*.05, LOOP], [0, 0, .5, .5])}{alien(48, y, line, 3.55, FLESH if k % 2 else VIOLET, .8)}</g>'
        )
    m = WORDS["message"]
    w = re.sub(r"[^a-z ]", "", m.lower())
    k = min(6, 800 / alien_w(w, 1))
    o.append(
        f'<g opacity="0">{anim("opacity", [0, a+1.15, a+1.45, LOOP], [0, 0, 1, 1])}<circle cx="450" cy="585" r="300" fill="url(#shglow)" opacity=".5"/>{alien(450-alien_w(w, k)/2, 530, w, k, FLESH, 1)}{t(450, 615, m, min(30, 780/len(m)/.75), WHITE, DISP, "middle")}</g>'
    )
    o.append(
        f'<rect x="{X0}" y="{Y0}" width="{SW}" height="{SH}" fill="{SPORE}" opacity="0">{st([.02, .08, .3, .35, .62, .66], [.55, 0, .35, 0, .25, 0])}</rect>'
    )
    return "".join(o)


def defs():
    return (
        f'<linearGradient id="hullg" x2="0" y2="1"><stop offset="0" stop-color="#463A42"/><stop offset=".45" stop-color="#262029"/><stop offset="1" stop-color="#121017"/></linearGradient><radialGradient id="jet" cx=".85"><stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="#FFC27A" stop-opacity=".9"/><stop offset="1" stop-color="#FF6A1C" stop-opacity="0"/></radialGradient><radialGradient id="rose"><stop offset="0" stop-color="#FFF3CF"/><stop offset=".6" stop-color="#FF9A4A"/><stop offset="1" stop-color="#C2342A"/></radialGradient>'
        f'<radialGradient id="candle"><stop offset="0" stop-color="#FFB85A" stop-opacity=".42"/><stop offset="1" stop-color="#FFB85A" stop-opacity="0"/></radialGradient><radialGradient id="shglow"><stop offset="0" stop-color="{FLESH}" stop-opacity=".34"/><stop offset="1" stop-color="{FLESH}" stop-opacity="0"/></radialGradient><linearGradient id="shbody" x2="0" y2="1"><stop offset="0" stop-color="#6A3FB0" stop-opacity=".95"/><stop offset=".5" stop-color="#0E3A33" stop-opacity=".95"/><stop offset="1" stop-color="#2FA58C" stop-opacity=".8"/></linearGradient><radialGradient id="cell"><stop offset="0" stop-color="{FLESH}" stop-opacity=".5"/><stop offset="1" stop-color="{FLESH}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="monof" gradientUnits="userSpaceOnUse" x1="0" y1="670" x2="0" y2="874"><stop offset="0" stop-color="#0E3A33"/><stop offset=".6" stop-color="#071512"/><stop offset="1" stop-color="#04050A"/></linearGradient><linearGradient id="monos" gradientUnits="userSpaceOnUse" x1="0" y1="670" x2="0" y2="874"><stop offset="0" stop-color="{FLESH}"/><stop offset="1" stop-color="{FLESH}" stop-opacity="0"/></linearGradient>'
        f'<g id="ship">{ship()}</g><g id="shaper">{shaper()}</g>'
    )


def frames():
    return f'<g>{gate(True)}{gothic_frame()}</g><g opacity="0">{gate(False)}{living_frame()}</g>'
