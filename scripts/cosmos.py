#!/usr/bin/env python3
"""Ascension: draws the profile as the survey of a civilization among the stars.

Presentation only, like codex.py and dashboard.py: build_panels.py fetches the
data and calls build(). The opening picture lives in cosmos_scan.py; this file
draws the sections below it and puts the page together. All wording that is
likely to change is in profile_content.json, in the "cosmos" block.

Sections, top to bottom:
    scan        ten civilization types, changing every six seconds, and the two powers
                that hold them (cosmos_powers.py)
    vitals      contributions this year, streak, grade
    origin      star map: four interests, and the name in binary
    spectrum    languages as bands of starlight
    energy      the last 60 days as flares on a star
    worlds      every public repo as a planet
    signals     recent activity, then rotating messages
    artifacts   six trophies as turning relics
    elements    the tech stack as a periodic table
    orbit       the past year around the sun
    motto       closing line and build time

Each section function returns (svg, height) and draws from y = 0; build() stacks
them. A section that needs a gradient or clip shape adds it to `defs`.
"""

from __future__ import annotations

import datetime as dt
import math
import random
import re

import cosmos_powers
from codex import shorten, title_lines
from cosmos_scan import BG, DISP, GOLD, ICE, SCAN_H, W, WHITE, alien, alien_w, esc, fonts, header, scan, scan_defs, stars, t, uri

SOFT = "#9DBDD2"
X0, X1 = 40, W - 40
GAP = 56
defs: list[str] = []  # filled by the sections, emptied by build()


def pol(cx, cy, r, deg):
    """The point at distance r and angle deg from a centre."""
    return cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))


def plural(n: int, word: str) -> str:
    return f"{n:,} {word}" if n == 1 else f"{n:,} {word}s"


def number_word(n: int) -> str:
    words = "Zero One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen Fifteen Sixteen Seventeen Eighteen Nineteen Twenty".split()
    return words[n] if n < len(words) else str(n)


def gridlines(peak: int) -> list[int]:
    """One or two round numbers below the peak, for the guide lines of the energy chart."""
    step = next((s for s in (1, 2, 5, 10, 25, 50, 100, 250, 500, 1000) if peak / s <= 3), 2500)
    return [v for v in (step, 2 * step) if v < peak]


def head(title, sub):
    """A section heading: alien line, title, one line of text."""
    return alien(X0, 8, title, 3.4) + t(X0, 58, title.upper(), 26, WHITE, DISP, ls=2) + t(X0, 84, sub, 13, SOFT)


def spin(dur):
    return f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{dur}s" repeatCount="indefinite"/>'


def arc(cx, cy, r, a, b):
    (x, y), (p, q) = pol(cx, cy, r, a), pol(cx, cy, r, b)
    return f"M{x:.1f},{y:.1f}A{r},{r} 0 {int(b-a > 180)} 1 {p:.1f},{q:.1f}"


def vitals(year_total, streaks, grade, percentile):
    """Three gauges: this year's contributions, the current streak against the longest one, and the grade."""
    goal = 1000 * (year_total // 1000 + 1)
    now, best = streaks["current"]["length"], streaks["longest"]["length"]
    top = max(1, round(percentile))
    gauges = [
        (year_total / goal, f"{year_total:,}", "contributions wrought this year", f"reckoned against {goal:,}", GOLD),
        (
            now / max(best, 1),
            now,
            "days of toil, yet unbroken" if now else "the fire sleepeth for now",
            f"the longest hitherto: {plural(best, 'day')}",
            ICE,
        ),
        ((100 - percentile) / 100, grade, "the grade GitHub doth bestow", f"amongst the foremost {top} in 100", "#D3A4FF"),
    ]
    out = [head("The signs of life", "Thus burneth this civilization, even unto this very hour")]
    for i, (frac, big, l1, l2, col) in enumerate(gauges):
        x, y, r = 170 + i * 280, 200, 74
        frac = min(max(frac, 0.004), 0.996)
        ticks = "".join(
            "M{:.1f},{:.1f}L{:.1f},{:.1f}".format(*pol(x, y, r + 9, a), *pol(x, y, r + (15 if a % 45 == 0 else 12), a)) for a in range(0, 360, 9)
        )
        px, py = pol(0, 0, r, -90 + 360 * frac)
        out.append(
            f'<circle cx="{x}" cy="{y}" r="{r+34}" fill="url(#mg{i})"/><path d="{ticks}" stroke="{col}" stroke-width="1" opacity=".4"/><circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{col}" stroke-opacity=".2" stroke-width="5"/>'
            f'<path d="{arc(x, y, r, -90, -90+360*frac)}" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round"/><circle cx="{x+px:.1f}" cy="{y+py:.1f}" r="7" fill="{WHITE}"/><circle cx="{x+px:.1f}" cy="{y+py:.1f}" r="7" fill="none" stroke="{WHITE}"><animate attributeName="r" values="7;18" dur="2.6s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" dur="2.6s" repeatCount="indefinite"/></circle>'
            + t(x, y + 15, big, 40 if len(str(big)) < 4 else 28, WHITE, DISP, "middle")
            + t(x, y + 122, l1, 14, WHITE, anchor="middle")
            + t(x, y + 143, l2, 12.5, SOFT, anchor="middle")
        )
        defs.append(
            f'<radialGradient id="mg{i}"><stop offset="0" stop-color="{col}" stop-opacity=".2"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
        )
    return "".join(out), 370


def origin(full_name, role_line, focus):
    """A star map: gold rays for the four interests, blue rays that spell the name in binary."""
    name = "".join(ch for ch in full_name.upper() if ch.isascii() and ch.isalpha())
    cx, cy, N = 450, 330, len(name) + len(focus)
    ang = [k * 360 / N + 4 for k in range(N)]
    longs = {}
    for a, f in zip((205, 335, 155, 25), focus):
        longs[min((k for k in range(N) if k not in longs), key=lambda k: abs(ang[k] - a))] = f
    out, li = [head("Whence I came", "Mark well whence this signal riseth, and of what stuff it is wrought")], 0

    def bits(s, a, r0):
        """ASCII letters as tick marks across a ray: tall is 1, short is 0."""
        d1 = ""
        for j, b in enumerate("".join(f"{ord(ch):08b}" for ch in s)):
            p = pol(cx, cy, r0 + j * 8, a)
            h = 5.5 if b == "1" else 2
            q1, q2 = pol(*p, h, a + 90), pol(*p, h, a - 90)
            d1 += f"M{q1[0]:.1f},{q1[1]:.1f}L{q2[0]:.1f},{q2[1]:.1f}"
        return d1

    for k in range(N):
        a = ang[k]
        if k in longs:
            f = longs[k]
            init = "".join(w[0] for w in re.split(r"[ -]", f) if w[:1].isalpha())[:2]
            p, q = pol(cx, cy, 24, a), pol(cx, cy, 262, a)
            right = q[0] > cx
            # numbered end point, then the label on a short level line
            up = q[1] < cy
            ly = q[1] + (-16 if up else 26)
            out.append(
                f'<path d="M{p[0]:.1f},{p[1]:.1f}L{q[0]:.1f},{q[1]:.1f}" stroke="{GOLD}" stroke-width="1.6"/><path d="{bits(init, a, 120)}" stroke="{GOLD}" stroke-width="1.5"/><circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="5" fill="{GOLD}"/><circle r="3" fill="{WHITE}"><animateMotion path="M{q[0]:.1f},{q[1]:.1f}L{p[0]:.1f},{p[1]:.1f}" dur="4s" begin="{-li*.7:.1f}s" repeatCount="indefinite"/></circle>'
            )
            out.append(t(X1 if right else X0, ly, f, 15, WHITE, anchor="end" if right else "start"))
        else:
            r1 = (178, 152, 190, 164)[li % 4]
            p, q = pol(cx, cy, 24, a), pol(cx, cy, r1, a)
            out.append(
                f'<path d="M{p[0]:.1f},{p[1]:.1f}L{q[0]:.1f},{q[1]:.1f}" stroke="{ICE}" stroke-width="1" opacity=".55"/><path d="{bits(name[li], a, r1-66)}" stroke="{ICE}" stroke-width="1.3"/>'
            )
            li += 1
    out.append(
        f'<circle cx="{cx}" cy="{cy}" r="60" fill="url(#mg0)"/><circle cx="{cx}" cy="{cy}" r="10" fill="{WHITE}"/><circle cx="{cx}" cy="{cy}" r="20" fill="none" stroke="{GOLD}" stroke-width="1.2"/>'
    )
    out.append(
        t(cx, 574, full_name, 21, WHITE, DISP, "middle")
        + t(cx, 602, role_line, 14, GOLD, anchor="middle")
        + t(
            cx,
            626,
            f"{number_word(len(name))} blue rays do spell my name in binary: the tall mark is 1, the short is 0.",
            12.5,
            SOFT,
            anchor="middle",
        )
    )
    return "".join(out), 670


STOPS = [
    (0, "#7A4BFF"),
    (0.18, "#3F6BFF"),
    (0.36, "#28BFFF"),
    (0.5, "#2FE0A6"),
    (0.63, "#B9EE4E"),
    (0.75, "#FFD648"),
    (0.87, "#FF8E3C"),
    (1, "#FF4356"),
]


def hue(f):
    """The spectrum's colour at position f (0 to 1)."""
    for (a, p), (b, q) in zip(STOPS, STOPS[1:]):
        if f <= b:
            k = (f - a) / (b - a)
            return "#" + "".join(f"{round(int(p[i:i+2],16)*(1-k)+int(q[i:i+2],16)*k):02x}" for i in (1, 3, 5))


def spectrum(languages):
    """Languages as bands of one spectrum; each band is as wide as its share of the code."""
    LANG = [(l["name"], l["percent"]) for l in languages] or [("Unknown", 100)]
    defs.append(
        '<linearGradient id="rain">'
        + "".join(f'<stop offset="{a}" stop-color="{b}"/>' for a, b in STOPS)
        + '</linearGradient><linearGradient id="strip" x2="0" y2="1"><stop offset="0" stop-color="#04050A" stop-opacity=".75"/><stop offset=".25" stop-color="#04050A" stop-opacity="0"/><stop offset=".75" stop-color="#04050A" stop-opacity="0"/><stop offset="1" stop-color="#04050A" stop-opacity=".75"/></linearGradient><linearGradient id="gleam"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><clipPath id="specclip"><rect x="40" y="112" width="820" height="112"/></clipPath>'
    )
    w, y, h, r = X1 - X0, 112, 112, random.Random(12)
    out = [head("The sundered light", "Cleave a star's light, and thou shalt know its substance. Thus is my code divided.")]
    out.append(
        f'<rect x="{X0}" y="{y}" width="{w}" height="{h}" fill="url(#rain)"/><g stroke="{BG}">'
        + "".join(
            f'<path d="M{r.uniform(X0+3,X1-3):.1f},{y}v{h}" stroke-width="{r.choice((.6,.8,1.2)):.1f}" opacity="{r.uniform(.12,.42):.2f}"/>'
            for _ in range(110)
        )
        + f'</g><rect x="{X0}" y="{y}" width="{w}" height="{h}" fill="url(#strip)"/><g clip-path="url(#specclip)"><rect x="-160" y="{y}" width="150" height="{h}" fill="url(#gleam)"><animate attributeName="x" values="-160;900" dur="9s" repeatCount="indefinite"/></rect></g>'
    )
    acc, tot, col = 0, sum(v for _, v in LANG), w / len(LANG)
    for i, (n, v) in enumerate(LANG):
        a, b = X0 + w * acc / tot, X0 + w * (acc + v) / tot
        acc += v
        m = (a + b) / 2
        lx = X0 + col * i + col / 2
        f = (m - X0) / w
        k = hue(f)
        if i:
            out.append(f'<path d="M{a:.1f},{y-8}v{h+16}" stroke="{BG}" stroke-width="3.4"/>')
        out.append(
            f'<path d="M{min(a+2.5, m-.5):.1f},{y+h+6}v6H{max(b-2.5, m+.5):.1f}v-6M{m:.1f},{y+h+12}V{y+h+18}L{lx:.1f},{y+h+50}v8" fill="none" stroke="{k}" stroke-width="1.2" stroke-linejoin="round"/>'
            + t(lx, y + h + 82, f"{v:.0f}%" if v >= 99.95 else f"{v:.1f}%", 17 if v >= 10 else 15, WHITE, DISP, "middle")
            + t(lx, y + h + 103, n, min(13.5, (col - 6) / len(n) / 0.602), k, anchor="middle")
        )
    return "".join(out), 350


def energy(D60, today):
    """The last 60 days as flares standing on the edge of a star."""
    R, cx, base = 1500, 450, 372
    cy = base + R
    half = math.degrees(math.asin(392 / R))
    peak = max(max(D60), 1)
    L = 210
    A = lambda i: -90 - half + 2 * half * (i + 0.5) / 60
    out = [head("The fires of toil", f"{plural(sum(D60), "contribution")} in threescore days, risen as flames from the brow of a star")]
    defs.append(
        f'<radialGradient id="limb" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{R}"><stop offset=".925" stop-color="#FF7A1F" stop-opacity="0"/><stop offset=".975" stop-color="#FF8A2C" stop-opacity=".32"/><stop offset="1" stop-color="#FFD88A" stop-opacity=".95"/></radialGradient><radialGradient id="flare" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{R+L}"><stop offset="{R/(R+L):.4f}" stop-color="#FF9A3C"/><stop offset="{(R+45)/(R+L):.4f}" stop-color="#FFC46B"/><stop offset="1" stop-color="#FFF9EA"/></radialGradient><linearGradient id="limbx"><stop offset="0" stop-color="#000"/><stop offset=".07" stop-color="#fff"/><stop offset=".93" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="limbm" maskUnits="userSpaceOnUse" x="0" y="300" width="900" height="240"><rect y="300" width="900" height="240" fill="url(#limbx)"/></mask>'
    )
    for v in gridlines(peak):
        r = R + L * v / peak
        h2 = half + 0.3
        out.append(f'<path d="{arc(cx, cy, r, -90-h2, -90+h2)}" fill="none" stroke="{ICE}" stroke-width=".8" stroke-dasharray="2 7" opacity=".45"/>')
        p = pol(cx, cy, r, -90 - h2)
        out.append(t(p[0] + 2, p[1] - 7, v, 12, SOFT))
    out.append(f'<g mask="url(#limbm)"><circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#limb)"/></g>')
    for i, v in enumerate(D60):
        a = A(i)
        if v:
            r1 = R + 4 + (L - 4) * v / peak
            w = 0.165
            (x0, y0), (x1, y1), (x2, y2) = (
                pol(cx, cy, R - 2, a - w),
                pol(cx, cy, r1, a),
                pol(cx, cy, R - 2, a + w),
            )
            m1, m2 = pol(cx, cy, r1 - (r1 - R) * 0.12, a - w * 0.62), pol(cx, cy, r1 - (r1 - R) * 0.12, a + w * 0.62)
            out.append(
                f'<path d="M{x0:.1f},{y0:.1f}L{m1[0]:.1f},{m1[1]:.1f}Q{x1:.1f},{y1:.1f} {m2[0]:.1f},{m2[1]:.1f}L{x2:.1f},{y2:.1f}Z" fill="url(#flare)"><animate attributeName="opacity" values="1;.72;1" dur="{2.4+(i*7%5)*.5:.1f}s" repeatCount="indefinite"/></path>'
            )
        else:
            p = pol(cx, cy, R + 5, a)
            out.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="1.3" fill="#FFC46B" opacity=".55"/>')
    d0 = today - dt.timedelta(days=59)
    if max(D60):
        k = D60.index(peak)
        p = pol(cx, cy, R + L + 4, A(k))
        side, an = (-1, "end") if k >= 30 else (1, "start")
        out.append(
            f'<path d="M{p[0]+8*side:.1f},{p[1]+8:.1f}h{26*side}" stroke="{WHITE}" stroke-width="1"/>'
            + t(p[0] + 42 * side, p[1] + 7, f"Fiercest flame: {d0+dt.timedelta(days=k):%d %b}", 13, WHITE, anchor=an)
            + t(p[0] + 42 * side, p[1] + 27, plural(peak, "contribution"), 13, GOLD, anchor=an)
        )
    for i in (0, 15, 30, 45, 59):
        q = pol(cx, cy, R - 30, A(i))
        out.append(t(q[0], q[1], "This day" if i == 59 else f"{d0+dt.timedelta(days=i):%d %b}", 12.5, WHITE, anchor="middle"))
    return "".join(out), 500


DEFAULT_WORLD = ("#D5E3EC", "#5F7F93")
WORLD_COLOURS = {  # lit side, dark side
    "TypeScript": ("#8CC8FF", "#2C6FC0"),
    "C++": ("#FFB3C8", "#B0446C"),
    "Go": ("#9FF3FF", "#1590AE"),
    "Python": ("#FFE79A", "#C08A22"),
    "C#": ("#CDB6FF", "#6A45C8"),
    "Java": ("#FFC792", "#C25F1E"),
    "JavaScript": ("#FFF3A0", "#B79A12"),
    "Rust": ("#FFC9A8", "#A8522A"),
    "PHP": ("#C3CCF2", "#5A66A8"),
    "Kotlin": ("#E6B8FF", "#8A3FD0"),
    "HTML": ("#FFB59A", "#C8421C"),
    "Jupyter Notebook": ("#FFCB94", "#C9600F"),
}


def worlds(cards):
    """Every public repo as a planet, six to a row, newest push first."""
    out = [head("The charted worlds", "Behold every public work yet discovered; its hue betrayeth its chief language.")]
    cols, cw = 6, (X1 - X0) / 6
    langs = list(dict.fromkeys(c["language"] for c in cards))
    for k, lang in enumerate(langs):
        a, b = WORLD_COLOURS.get(lang, DEFAULT_WORLD)
        defs.append(
            f'<radialGradient id="pl{k}" cx=".34" cy=".3" r=".85"><stop offset="0" stop-color="{a}"/><stop offset=".5" stop-color="{b}"/><stop offset="1" stop-color="#05070E"/></radialGradient>'
        )
    defs.append('<clipPath id="ball"><circle r="35"/></clipPath>')
    for i, card in enumerate(cards):
        x, y = X0 + cw * (i % cols) + cw / 2, 158 + i // cols * 196
        lang = card["language"]
        a, _ = WORLD_COLOURS.get(lang, DEFAULT_WORLD)
        r = random.Random(card["title"])
        tl = r.uniform(-26, 26)  # the name seeds the look, so a world keeps its face
        bands = "".join(
            f'<ellipse cx="{r.uniform(-10,10):.0f}" cy="{yy}" rx="46" ry="{r.uniform(2,5):.1f}" fill="{r.choice((a,"#05070E"))}" opacity="{r.uniform(.16,.34):.2f}"/>'
            for yy in range(-26, 30, 11)
        )
        ring = i % 4 == 1
        rg = lambda s: f'<path d="M-56,0A56,13 0 0 {s} 56,0" fill="none" stroke="{a}" stroke-width="4" stroke-opacity=".55"/>' if ring else ""
        moon = (
            ""
            if ring
            else f'<circle r="3.4" fill="#E8F2F8"><animateMotion path="M-50,0A50,14 0 0 0 50,0" dur="{7+i%5}s" begin="{-i}s" repeatCount="indefinite"/></circle>'
        )
        out.append(
            f'<g transform="translate({x:.1f},{y}) rotate({tl:.0f})">{rg(1)}<circle r="35" fill="url(#pl{langs.index(lang)})"/><g clip-path="url(#ball)">{bands}</g>{rg(0)}{moon}</g>'
        )
        lines = title_lines(card["title"], 20)
        ty = y + 66
        for line in lines:
            out.append(t(x, ty, line, min(13, (cw - 6) / len(line) / 0.602), WHITE, anchor="middle", extra='font-weight="500"'))
            ty += 15
        out.append(
            t(x, ty + 3, card["kind"], min(11.5, (cw - 6) / len(card["kind"]) / 0.602), SOFT, anchor="middle")
            + t(x, ty + 20, lang, min(11.5, (cw - 6) / len(lang) / 0.602), a, anchor="middle")
        )
    return "".join(out), 88 + 196 * max(1, math.ceil(len(cards) / cols))


def signals(EVENTS, SIGNALS):
    """Recent public activity, then rotating messages shown in both alphabets."""
    out = [head("Tidings from afar", "Such tidings as my repositories have lately sent abroad")]
    if not EVENTS:
        out.append(t(450, 200, "The heavens are silent; no tidings are come of late.", 15, SOFT, anchor="middle"))
    for i, e in enumerate(EVENTS[:5]):
        when, repo, what = e["time"], shorten(e["repo"], 20), e["status"]
        y = 126 + i * 36
        r = random.Random(i * 5 + 1)
        wave = "".join(
            f"M{300+j*7},{y-4-h:.1f}v{2*h:.1f}"
            for j in range(44)
            for h in [1 + 9 * abs(math.sin(j * 0.35 + i)) * r.uniform(0.25, 1) * math.sin(math.pi * (j + 0.5) / 44)]
        )
        out.append(
            t(X0, y, when, 13, SOFT)
            + t(116, y, repo, 15, WHITE, extra='font-weight="500"')
            + f'<path d="{wave}" stroke="{ICE}" stroke-width="2" stroke-linecap="round" opacity=".55"><animate attributeName="opacity" values=".55;1;.55" dur="3s" begin="{-i*.6}s" repeatCount="indefinite"/></path>'
            + t(X1, y, what, 14, GOLD, anchor="end")
            + f'<path d="M{X0},{y+14}H{X1}" stroke="{ICE}" stroke-opacity=".14"/>'
        )
    y, n, S = 336, len(SIGNALS), 6
    out.append(t(450, y + 14, "A voice from the void, herein rendered into English", 13, SOFT, anchor="middle"))
    for i, s in enumerate(SIGNALS):
        a = i * S / (n * S)
        b = (i + 1) * S / (n * S)
        f = 0.4 / (n * S)
        kt, vv = (
            ([0, b - f, b, 1 - f, 1], [1, 1, 0, 0, 1])
            if i == 0
            else ([0, a - f, a, b - f, b, 1], [0, 0, 1, 1, 0, 0]) if i < n - 1 else ([0, a - f, a, 1 - f, 1], [0, 0, 1, 1, 0])
        )
        word = re.sub(r"[^A-Za-z ]", "", s)
        sc = min(4.4, 820 / alien_w(word, 1))
        out.append(
            f'<g opacity="{int(i==0)}"><animate attributeName="opacity" dur="{n*S}s" repeatCount="indefinite" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" values="{";".join(map(str, vv))}"/>{alien(450-alien_w(word, sc)/2, y+40, word, sc)}{t(450, y+96, s, min(19, 820/len(s)/.602), WHITE, anchor="middle")}</g>'
        )
    return "".join(out), 480


def solids():
    """Six wire shapes as lists of 3D lines: (outer part, inner part) for each relic."""
    P = (1 + 5**0.5) / 2
    ed = lambda V, k=1.02: [(i, j) for i in range(len(V)) for j in range(i) if math.dist(V[i], V[j]) < k * min(math.dist(V[0], v) for v in V[1:])]
    nm = lambda V, s=1: [tuple(s * q / math.hypot(*v) for q in v) for v in V]
    ico = nm([v for a in (-1, 1) for b in (-P, P) for v in ((0, a, b), (a, b, 0), (b, 0, a))])
    octa = nm([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)])
    cube = nm([(a, b, d) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)])
    dod = nm(
        [(a, b, d) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
        + [v for a in (-1 / P, 1 / P) for b in (-P, P) for v in ((0, a, b), (a, b, 0), (b, 0, a))]
    )
    sc = lambda V, k: [tuple(k * q for q in v) for v in V]
    seg = lambda V, k=1.02: [[V[i], V[j]] for i, j in ed(V, k)]
    ring = lambda ax, r: [
        [
            tuple(q)
            for q in (
                [(0, r * math.cos(u), r * math.sin(u)), (r * math.cos(u), 0, r * math.sin(u)), (r * math.cos(u), r * math.sin(u), 0)][ax]
                for u in [2 * math.pi * k / 28 for k in range(29)]
            )
        ]
    ]
    knot = [
        [
            ((0.68 + 0.3 * math.cos(3 * u)) * math.cos(2 * u), 0.34 * math.sin(3 * u), (0.68 + 0.3 * math.cos(3 * u)) * math.sin(2 * u))
            for u in [2 * math.pi * k / 90 for k in range(91)]
        ]
    ]
    tet = nm([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)])
    tet2 = [tuple(-q for q in v) for v in tet]
    return [
        (seg(ico), seg(sc(ico, 0.45))),
        (knot, ring(1, 1.02)),
        (seg(cube), seg(sc(cube, 0.55)) + [[a, tuple(0.55 * q for q in a)] for a in cube]),
        (seg(dod), seg(sc(octa, 0.5))),
        (ring(0, 1) + ring(1, 0.82) + ring(2, 0.64), seg(sc(octa, 0.3))),
        (seg(tet) + seg(tet2), ring(1, 1.1)),
    ]


def artifacts(relics):
    """The relics, turning slowly. Each frame is a flat drawing of the 3D shape at one angle."""
    out = [head("Relics of the deep", "Treasures won through long labour, one for each craft")]
    F = 24

    def frame(paths, th, s=64, tilt=0.42):
        d = ""
        for p in paths:
            q = []
            for x, y, z in p:
                X, Z = x * math.cos(th) + z * math.sin(th), -x * math.sin(th) + z * math.cos(th)
                Y, Z = y * math.cos(tilt) - Z * math.sin(tilt), y * math.sin(tilt) + Z * math.cos(tilt)
                k = 4.2 / (4.2 - Z)
                q.append(f"{X*s*k:.0f},{Y*s*k:.0f}")
            d += "M" + "L".join(q)
        return d

    for i, (relic, (a, b)) in enumerate(zip(relics, solids())):
        n, tech, col = relic["name"], relic["tech"], relic["colour"]
        x, y = X0 + 820 / 6 + (i % 3) * 820 / 3, 200 + i // 3 * 262
        defs.append(
            f'<radialGradient id="ar{i}"><stop offset="0" stop-color="{col}" stop-opacity=".34"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
        )
        an = lambda ps, sgn: (frame(ps, 0.3), ";".join(frame(ps, 0.3 + sgn * 2 * math.pi * k / F) for k in range(F + 1)))
        (d1, v1), (d2, v2) = an(a, 1), an(b, -1)
        out.append(
            f'<ellipse cx="{x:.0f}" cy="{y+82}" rx="62" ry="9" fill="url(#ar{i})"/><g transform="translate({x:.0f},{y})"><circle r="98" fill="url(#ar{i})"/><path d="{d2}" fill="none" stroke="{WHITE}" stroke-width="1.2" stroke-opacity=".8" stroke-linejoin="round"><animate attributeName="d" values="{v2}" dur="24s" repeatCount="indefinite"/></path><path d="{d1}" fill="none" stroke="{col}" stroke-width="1.7" stroke-linejoin="round"><animate attributeName="d" values="{v1}" dur="24s" repeatCount="indefinite"/></path></g>'
            + t(x, y + 122, n, min(16, 262 / len(n) / 0.78), WHITE, DISP, "middle")
            + t(x, y + 145, tech, 13, col, anchor="middle")
        )
    return "".join(out), 660


COLS, TW, TH, TGAP = 9, 86.6, 80, 5


def name_lines(n):
    """A tool's name on one line, or split over two at the most even break."""
    if len(n) <= 13 or " " not in n:
        return [n]
    w = n.split(" ")
    k = min(range(1, len(w)), key=lambda k: max(len(" ".join(w[:k])), len(" ".join(w[k:]))))
    return [" ".join(w[:k]), " ".join(w[k:])]


def tile(x, y, num, sym, name, col, delay, total):
    L = name_lines(name)
    fs = min(10.8, (TW - 6) / max(map(len, L)) / 0.602)
    glow = f'<rect width="{TW}" height="{TH}" fill="{col}" opacity="0"><animate attributeName="opacity" begin="{delay:.2f}s" dur="{total}s" repeatCount="indefinite" values="0;.3;0;0" keyTimes="0;.012;.07;1"/></rect>'
    return (
        f'<g transform="translate({x:.1f},{y:.1f})"><rect width="{TW}" height="{TH}" fill="{BG}"/><rect width="{TW}" height="{TH}" fill="{col}" fill-opacity=".07" stroke="{col}" stroke-opacity=".5"/>{glow}'
        + t(6, 14, num, 9.5, col, extra='opacity=".75"')
        + t(TW / 2, 43 if len(L) == 1 else 39, sym, 21, WHITE, DISP, "middle")
        + "".join(t(TW / 2, (65 if len(L) == 1 else 60) + i * 12, s, f"{fs:.1f}", "#C9DCE8", anchor="middle") for i, s in enumerate(L))
        + "</g>"
    )


def elements(groups):
    """The tech stack as a periodic table. A soft glow walks through the tiles, one loop every 24 seconds."""
    total = sum(len(g["items"]) for g in groups)
    loop, n, y = 24, 0, 118
    out = [head("The known elements", f"{total} arts and instruments which this civilization hath discovered")]
    for g in groups:
        cat, col = g["category"], g["colour"]
        out.append(t(X0, y + 14, cat, 15, col, DISP) + alien(X1 - alien_w(cat, 3), y + 3, cat, 3, col, 0.55))
        y += 28
        for i, (symbol, name) in enumerate(g["items"]):
            n += 1
            out.append(tile(X0 + (i % COLS) * (TW + TGAP), y + (i // COLS) * (TH + TGAP), n, symbol, name, col, n * loop / total - loop, loop))
        y += ((len(g["items"]) - 1) // COLS + 1) * (TH + TGAP) + 26
    return "".join(out), y


def orbit(YEAR, today):
    """The past year as one orbit: a mark per day, today at the top."""
    cx, cy, r, n = 450, 430, 218, len(YEAR)
    peak = max(max(YEAR), 1)
    first = today - dt.timedelta(days=n - 1)
    out = [head("One turn of the sun", "Each mark is a day; the longer the mark, the more contributions were wrought therein.")]
    ang = lambda i: -90 + i / n * 360
    out.append(f'<circle cx="{cx}" cy="{cy}" r="200" fill="url(#corona)"/><circle cx="{cx}" cy="{cy}" r="112" fill="url(#sun)"/>')
    for i, v in enumerate(YEAR):
        a = ang(i)
        if v:
            k = min(1, v / peak)
            p, q = pol(cx, cy, r, a), pol(cx, cy, r + 9 + 58 * k, a)
            out.append(
                f'<path d="M{p[0]:.1f},{p[1]:.1f}L{q[0]:.1f},{q[1]:.1f}" stroke="{WHITE if v == peak else GOLD}" stroke-width="2.4" stroke-linecap="round"/>'
            )
        else:
            p = pol(cx, cy, r + 2, a)
            out.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="1" fill="{ICE}" opacity=".5"/>')
        d = first + dt.timedelta(days=i)
        if d.day == 1:
            p, q, l = pol(cx, cy, r - 4, a), pol(cx, cy, r - 14, a), pol(cx, cy, r + 88, a)
            out.append(
                f'<path d="M{p[0]:.1f},{p[1]:.1f}L{q[0]:.1f},{q[1]:.1f}" stroke="{ICE}" stroke-width="1.5"/>'
                + t(l[0], l[1] + 5, f"{d:%b}", 14, SOFT, anchor="middle")
            )
    ro = 176
    out.append(
        f'<circle cx="{cx}" cy="{cy}" r="{ro}" fill="none" stroke="{ICE}" stroke-width="1" stroke-dasharray="2 6" opacity=".5"/><g transform="translate({cx},{cy})"><g>{spin(60)}<path d="{arc(0, 0, ro, -132, -92)}" fill="none" stroke="{ICE}" stroke-width="2" opacity=".5"/><g transform="translate(0,-{ro})"><circle r="19" fill="{ICE}" opacity=".16"/><image href="{uri("planet.webp", "image/webp")}" x="-17" y="-17" width="34" height="34"/></g></g></g>'
    )
    ink = "#3A1E06"
    out.append(
        t(cx, cy + 8, f"{sum(YEAR):,}", 42, ink, DISP, "middle")
        + t(cx, cy + 34, "contributions", 14, ink, anchor="middle", extra='font-weight="500"')
        + t(cx, cy + 54, "in a twelvemonth", 14, ink, anchor="middle", extra='font-weight="500"')
    )
    if max(YEAR):
        b = YEAR.index(peak)
        out.append(
            t(
                cx,
                788,
                f"Brightest of all days: {first+dt.timedelta(days=b):%d %b}, whereon {plural(peak, 'contribution')} {'was' if peak == 1 else 'were'} wrought",
                14,
                WHITE,
                anchor="middle",
            )
        )
    return "".join(out), 830


def closing(motto, synced):
    m = re.sub(r"[^A-Za-z ]", "", motto["latin"])
    return (
        alien(450 - alien_w(m, 4.4) / 2, 0, m, 4.4, GOLD)
        + t(450, 66, motto["latin"], 26, WHITE, DISP, "middle")
        + t(450, 94, motto["english"], 13.5, SOFT, anchor="middle")
        + t(450, 150, f"Last beheld {synced} · the heavens are searched anew every 12 hours", 12.5, SOFT, anchor="middle")
    ), 176


def backdrop(height):
    """Faint nebulas and stars behind everything below the scan."""
    r = random.Random(6)
    for k, col in enumerate(("#3A4FC0", "#7A3AA8", "#1C7F95")):
        defs.append(
            f'<radialGradient id="neb{k}"><stop offset="0" stop-color="{col}" stop-opacity=".17"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
        )
    clouds = "".join(
        f'<ellipse cx="{90+720*(j % 2)}" cy="{1500+j*720}" rx="520" ry="420" fill="url(#neb{j % 3})"/>' for j in range((height - 1500) // 720 + 1)
    )
    sky = "".join(
        f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(SCAN_H, height):.0f}" r="{r.choice((.5, .6, .8, 1.1))}" fill="#fff" opacity="{r.uniform(.12, .5):.2f}"/>'
        for _ in range(520)
    )
    return clouds + sky


def build(
    content: dict,
    stats: dict,
    streaks: dict,
    grade: str,
    percentile: float,
    year: list[int],
    events: list[dict],
    synced: str,
    today: dt.date,
    login: str,
    **_unused,
) -> str:
    """The whole page. `year` is contributions per day for the last 365 days, oldest first."""
    cosmos, name, cards = content["cosmos"], content["profile"]["full_name"], content.get("repo_cards", [])
    if len(cosmos["types"]) != 10:
        raise ValueError("cosmos.types in profile_content.json must list exactly ten civilization types")
    defs.clear()
    year_total = sum(year)
    numbers = [
        ("contributions", f"{year_total:,}"),
        ("commits sworn", f'{stats["commits"]:,}'),
        ("pull requests", f'{stats["prs"]:,}'),
        ("stars bestowed", f'{stats["stars"]:,}'),
        ("days unbroken", streaks["current"]["length"]),
    ]
    cosmos_powers.configure(cosmos["ages"])
    opening = scan(cosmos["types"], numbers, cosmos_powers)

    parts, y = [], SCAN_H + 40
    for part, height in (
        vitals(year_total, streaks, grade, percentile),
        origin(name, cosmos["role_line"], cosmos["focus"]),
        spectrum(stats["languages"]),
        energy(year[-60:], today),
        worlds(cards),
        signals(events, cosmos["signals"]),
        artifacts(cosmos["relics"]),
        elements(cosmos["elements"]),
        orbit(year, today),
        closing(cosmos["motto"], synced),
    ):
        parts.append(f'<g transform="translate(0,{y})">{part}</g>')
        y += round(height) + GAP
    height = y - 20
    behind = backdrop(height)
    summary = (
        f'{name}, {cosmos["tagline"].lower()}. {year_total:,} contributions this year, {stats["commits"]} commits, {stats["prs"]} pull requests, '
        f'{stats["stars"]} stars, current streak {plural(streaks["current"]["length"], "day")}, grade {grade}. Languages: '
        + ", ".join(f'{lang["name"]} {lang["percent"]:.0f}%' for lang in stats["languages"][:3])
        + ". Projects: "
        + ", ".join(c["title"] for c in cards)
        + ". Tools: "
        + "; ".join(f'{g["category"]}: {", ".join(item[1] for item in g["items"])}' for g in cosmos["elements"])
        + "."
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" aria-label="{esc(summary)}">\n'
        f'<title>{esc(summary)}</title>\n<defs><style>{fonts()}</style>{scan_defs()}{cosmos_powers.defs()}{"".join(defs)}</defs>\n'
        f'<rect width="{W}" height="{height}" fill="{BG}"/>{behind}{stars()}\n{opening}\n{header(name, cosmos["tagline"], login, synced[:10])}\n'
        + "\n".join(parts)
        + "\n</svg>\n"
    )
