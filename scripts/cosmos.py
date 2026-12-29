#!/usr/bin/env python3
"""Ascension: draws the profile as the survey of a civilization among the stars.

Presentation only, like codex.py and dashboard.py: build_panels.py fetches the
data and calls build(). The opening picture lives in cosmos_scan.py; this file
draws the sections below it and puts the page together. All wording that is
likely to change is in profile_content.json, in the "cosmos" block.

Sections, top to bottom:
    scan        ten civilization types, changing every nine seconds, and the two powers
                that hold them (cosmos_powers.py)
    vitals      contributions this year, current streak, longest streak
    origin      four chapel windows for the four interests, above the oath scroll
    spectrum    languages as bands of starlight
    energy      the last 60 days as flares on a star
    signals     recent activity, then rotating messages
    artifacts   six trophies as turning relics
    orrery      the tech stack as five turning rings of logos, no names
    devourer    the contribution chart as lit windows, eaten by a serpent
    motto       closing line and build time

Each section function returns (heading, body, height) and draws from y = 0; build()
stacks them and puts the story around each one (cosmos_lore.py). A section that needs a gradient or clip shape adds it to `defs`.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import random
import re

import cosmos_lore
import cosmos_powers
from codex import shorten
from cosmos_powers import BRASS, lancet
from cosmos_scan import ASSETS, BG, DISP, GOLD, ICE, SCAN_H, W, WHITE, alien, alien_w, esc, fonts, header, scan, scan_defs, stars, t

SOFT = "#9DBDD2"
X0, X1 = 40, W - 40
GAP = 56
LORE_H = 38  # room for the lore line under each heading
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
    """A section heading: alien line, title, one line that explains the data."""
    return alien(X0, 8, title, 3.4) + t(X0, 58, title.upper(), 26, WHITE, DISP, ls=2) + t(X0, 84, sub, 13, SOFT)


def spin(dur):
    return f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{dur}s" repeatCount="indefinite"/>'


def arc(cx, cy, r, a, b):
    (x, y), (p, q) = pol(cx, cy, r, a), pol(cx, cy, r, b)
    return f"M{x:.1f},{y:.1f}A{r},{r} 0 {int(b-a > 180)} 1 {p:.1f},{q:.1f}"


def vitals(year_total, streaks):
    """Three gauges: this year's contributions, the current streak, and the longest streak ever held."""
    goal = 1000 * (year_total // 1000 + 1)
    current, longest = streaks["current"], streaks["longest"]
    now, best = current["length"], longest["length"]
    since = f'burning since {current["start"]:%d %b}' if now else "it waiteth to be kindled"
    held = f'{longest["start"]:%d %b} unto {longest["end"]:%d %b %Y}' if best else "none is yet recorded"
    gauges = [
        (year_total / goal, f"{year_total:,}", "contributions wrought this year", f"reckoned against {goal:,}", GOLD),
        (now / max(best, 1), now, "days of toil, yet unbroken" if now else "the fire sleepeth for now", since, ICE),
        (1 if best else 0, best, "days, the longest ever held", held, "#D3A4FF"),
    ]
    heading, out = head("The signs of life", "Thus burneth this civilization, even unto this very hour"), []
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
    return heading, "".join(out), 370


def emblem(k, c):
    """The four craft signs, about 84 units across: a cog with stores, storeys, a shield, a net of thoughts."""
    if k == 0:
        teeth = "".join(f'<rect x="-5" y="-41" width="10" height="11" transform="rotate({a})" fill="{c}"/>' for a in range(0, 360, 36))
        stores = "".join(
            f'<path d="M-15,{y}v7c0,7 30,7 30,0v-7" fill="{BG}" stroke="{c}" stroke-width="2.4"/><ellipse cy="{y}" rx="15" ry="5" fill="{BG}" stroke="{c}" stroke-width="2.4"/>'
            for y in (8, -2, -12)
        )
        return f'{teeth}<circle r="32" fill="{BG}" stroke="{c}" stroke-width="4"/>{stores}'
    if k == 1:
        return "".join(
            f'<path d="M0,{y-15}L36,{y}L0,{y+15}L-36,{y}Z" fill="{c}" fill-opacity="{o}" stroke="{c}" stroke-width="2.6" stroke-linejoin="round"/>'
            for y, o in ((18, 0.12), (0, 0.3), (-18, 0.75))
        )
    if k == 2:
        return (
            f'<path d="M0,-40L32,-28V2C32,22 16,34 0,42C-16,34 -32,22 -32,2V-28Z" fill="{c}" fill-opacity=".16" stroke="{c}" stroke-width="3.4"/>'
            f'<path d="M-15,0L-4,12L17,-13" fill="none" stroke="{c}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    layers = [(-32, y) for y in (-20, 6, 30)], [(0, y) for y in (-33, -10, 13, 36)], [(32, y) for y in (-8, 18)]
    links = "".join(f"M{x},{y}L{p},{q}" for a, b in zip(layers, layers[1:]) for x, y in a for p, q in b)
    nodes = "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{BG}" stroke="{c}" stroke-width="2.6"/>' for layer in layers for x, y in layer)
    return f'<path d="{links}" stroke="{c}" stroke-width="1" opacity=".55"/>{nodes}'


def origin(full_name, role_line, focus, oath):
    """Four stained-glass windows, one for each interest, above the scroll with the name."""
    heading, out = head("Whence I came", "Mark well whence this signal riseth, and of what stuff it is wrought"), []
    r = random.Random(4)
    w, foot, tall = 172, 442, 300
    top, hub = foot - tall, foot - tall + 165
    step = (X1 - X0 - w) / 3
    for k, (craft, c) in enumerate(zip(focus[:4], ("#FFB04A", "#5FB4FF", "#6FE0A0", "#D08BFF"))):
        x, cx = X0 + k * step, X0 + k * step + w / 2

        def arch(m):
            return (
                f"M{x+m:.1f},{foot-m}V{top+95}C{x+m:.1f},{top+48} {cx-26:.1f},{top+18} {cx:.1f},{top+m}"
                f"C{cx+26:.1f},{top+18} {x+w-m:.1f},{top+48} {x+w-m:.1f},{top+95}V{foot-m}Z"
            )

        defs.append(
            f'<clipPath id="wn{k}"><path d="{arch(8)}"/></clipPath><radialGradient id="wl{k}" gradientUnits="userSpaceOnUse" cx="{cx:.1f}" cy="{hub}" r="190">'
            f'<stop offset="0" stop-color="{c}" stop-opacity=".55"/><stop offset="1" stop-color="{c}" stop-opacity=".08"/></radialGradient>'
        )
        shards = ""
        for a in range(0, 360, 20):
            corners = pol(cx, hub, 58, a), pol(cx, hub, 58, a + 20), pol(cx, hub, 230, a + 20), pol(cx, hub, 230, a)
            shards += f'<path d="M{"L".join(f"{p:.0f},{q:.0f}" for p, q in corners)}Z" fill="{c}" fill-opacity="{r.uniform(.03, .34):.2f}" stroke="{BG}" stroke-width="2.6"/>'
        out.append(
            f'<g clip-path="url(#wn{k})"><rect x="{x:.1f}" y="{top}" width="{w}" height="{tall}" fill="#0A0D18"/><rect x="{x:.1f}" y="{top}" width="{w}" height="{tall}" fill="url(#wl{k})"><animate attributeName="opacity" values="1;.6;1" dur="{5+k}s" repeatCount="indefinite"/></rect>'
            f'{shards}<g fill="none" stroke="{BG}" stroke-width="2.6"><circle cx="{cx:.1f}" cy="{hub}" r="96"/><circle cx="{cx:.1f}" cy="{hub}" r="134"/></g></g>'
            f'<circle cx="{cx:.1f}" cy="{hub}" r="57" fill="{BG}" stroke="{BRASS}" stroke-width="2.4"/><g transform="translate({cx:.1f},{hub})">{emblem(k, c)}</g>'
            f'<path d="{arch(0)}" fill="none" stroke="{BRASS}" stroke-width="4"/><path d="{arch(8)}" fill="none" stroke="{BRASS}" stroke-width="1.2"/><circle cx="{cx:.1f}" cy="{top-7}" r="5" fill="{GOLD}"/>'
        )
        words = craft.split(" ")  # two lines, split where they are most even
        cut = min(range(1, len(words)), key=lambda n: max(len(" ".join(words[:n])), len(" ".join(words[n:])))) if len(words) > 1 else 1
        for n, line in enumerate((" ".join(words[:cut]), " ".join(words[cut:]))):
            out.append(t(cx, foot + 34 + 20 * n, line, 15, WHITE, anchor="middle", extra='font-weight="500"'))
        if k < 3:  # a buttress between two windows
            b = x + (w + step) / 2
            lights = "".join(lancet(b - 2.5, top + h, 5, 18) for h in (130, 190, 250))
            out.append(
                f'<path d="M{b-7:.1f},{foot}V{top+70}L{b:.1f},{top+22}L{b+7:.1f},{top+70}V{foot}Z" fill="#1E1922" stroke="{BRASS}" stroke-width="1.4"/><path d="{lights}" fill="#FFB85A"/>'
            )
    out.append(
        t(450, 588, full_name, 21, WHITE, DISP, "middle")
        + t(450, 616, role_line, 14, GOLD, anchor="middle")
        + t(450, 640, oath, 12.5, SOFT, anchor="middle")
    )
    return heading, "".join(out), 706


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
    heading, out = head("The sundered light", "Cleave a star's light, and thou shalt know its substance. Thus is my code divided."), []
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
    return heading, "".join(out), 350


def energy(D60, today):
    """The last 60 days as flares standing on the edge of a star."""
    R, cx, base = 1500, 450, 372
    cy = base + R
    half = math.degrees(math.asin(392 / R))
    peak = max(max(D60), 1)
    L = 210
    A = lambda i: -90 - half + 2 * half * (i + 0.5) / 60
    heading, out = head("The fires of toil", f"{plural(sum(D60), "contribution")} in threescore days, risen as flames from the brow of a star"), []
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
    return heading, "".join(out), 500


def signals(EVENTS, SIGNALS):
    """Recent public activity, then rotating messages shown in both alphabets."""
    heading, out = head("Tidings from afar", "Such tidings as my repositories have lately sent abroad"), []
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
    return heading, "".join(out), 480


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
    heading, out = head("Relics of the deep", "Treasures won through long labour, one for each craft"), []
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
    return heading, "".join(out), 660


def orrery(rings):
    """The tech stack as a turning star chart: five rings of logos, no names. Each logo turns
    back by the same angle as its ring, so it always stays upright."""
    icons = json.loads((ASSETS / "icons.json").read_text(encoding="utf-8"))
    heading = head("The great orrery", "The arts and instruments that circle this star")
    cx, cy, out = 450, 520, []
    radii = [104 + 72 * k for k in range(len(rings))]
    out.append(
        f'<circle cx="{cx}" cy="{cy}" r="160" fill="url(#corona)"/><circle cx="{cx}" cy="{cy}" r="74" fill="url(#corona2)"><animate attributeName="r" values="70;80;70" dur="5s" repeatCount="indefinite"/></circle><circle cx="{cx}" cy="{cy}" r="34" fill="url(#sun)"/>'
    )
    for k, (ring, r) in enumerate(zip(rings, radii)):
        n, size = len(ring["icons"]), 44 if k else 42
        way = 1 if k % 2 == 0 else -1
        ticks = "".join(
            "M{:.1f},{:.1f}L{:.1f},{:.1f}".format(*pol(0, 0, r - 3, a), *pol(0, 0, r + 3, a))
            for a in [360 / (n * 4) * q for q in range(n * 4)]
            if round(a / (360 / (n * 4))) % 4 == 2
        )
        items = []
        for q, (name, key) in enumerate(ring["icons"]):
            x, y = pol(0, 0, r, 360 * (q + 0.5) / n - 90)
            icon = icons[key]
            s = size / icon["box"]
            back = f'<animateTransform attributeName="transform" type="rotate" from="0" to="{-360 * way}" dur="{ring["turn"]}s" repeatCount="indefinite"/>'
            items.append(
                f'<g transform="translate({x:.1f},{y:.1f})"><circle r="{size * 0.72:.0f}" fill="{BG}"/><g>{back}<path transform="translate({-size / 2},{-size / 2}) scale({s:.4f})" d="{icon["d"]}" fill="{icon["colour"]}"/></g></g>'
            )
        out.append(
            f'<g transform="translate({cx},{cy})"><circle r="{r}" fill="none" stroke="#B8925A" stroke-width="1.2" stroke-opacity=".55"/><g><animateTransform attributeName="transform" type="rotate" from="0" to="{360 * way}" dur="{ring["turn"]}s" repeatCount="indefinite"/><path d="{ticks}" stroke="#B8925A" stroke-width="1.4" stroke-opacity=".8"/>{"".join(items)}</g></g>'
        )
    return heading, "".join(out), 950


def glass(v, peak):
    """Window light for a day: ember red for a little work, almost white for the busiest day."""
    stops = ("#8E3A24", "#D9642A", "#FFB04A", "#FFF1CC")
    k = min(1, (v / peak) ** 0.5) * (len(stops) - 1)
    i = min(int(k), len(stops) - 2)
    return "#" + "".join(f"{round(int(stops[i][q:q+2], 16) * (1 - k + i) + int(stops[i+1][q:q+2], 16) * (k - i)):02x}" for q in (1, 3, 5))


def devourer(YEAR, today):
    """The contribution chart as a wall of windows, eaten light by light.

    The year is split over two halves so the windows stay large on a phone. The serpent follows one
    path through every lit window: left to right above, right to left below. Each part of its body runs
    along the same path a moment later, so the body bends exactly where the head has been. A window goes
    dark at the moment the head reaches it, and all are lit again while the serpent is out of sight.
    """
    heading, out = head("The devourer of days", "Each window is a day of the year, and the serpent cometh for every light."), []
    n, peak, first = len(YEAR), max(max(YEAR), 1), today - dt.timedelta(days=len(YEAR) - 1)
    shift = (first.weekday() + 1) % 7  # weeks start on Sunday, as on GitHub
    weeks = (n + shift - 1) // 7 + 1
    half, cell = math.ceil(weeks / 2), 820 / math.ceil(weeks / 2)
    tops = (142, 142 + 7 * cell + 62)

    def spot(i):
        w, d = divmod(i + shift, 7)
        part = w // half
        return part, w % half, X0 + (w % half + 0.5) * cell, tops[part] + (d + 0.5) * cell

    # the route: column by column, entering each column from its nearer end
    route = [(-70.0, tops[0] + 3.5 * cell)]
    for part in (0, 1):
        columns = {}
        for i, v in enumerate(YEAR):
            p, w, x, y = spot(i)
            if v and p == part:
                columns.setdefault(w, []).append((x, y))
        for w in sorted(columns, reverse=part == 1):
            spots = sorted(columns[w], key=lambda s: s[1])
            if abs(spots[-1][1] - route[-1][1]) < abs(spots[0][1] - route[-1][1]):
                spots.reverse()
            route += [(spots[0][0], route[-1][1]), *spots]
        side = X1 + 14 if part == 0 else -430.0  # turn round at the right edge, then leave on the left
        route.append((side, route[-1][1]))
        if part == 0:
            route.append((side, tops[1] + 3.5 * cell))
    route = [p for k, p in enumerate(route) if k == 0 or math.dist(p, route[k - 1]) > 0.5]

    # round the corners, then measure the way so every window knows when its turn comes
    way = [route[0]]
    for a, b, c in zip(route, route[1:], route[2:]):
        la, lc = math.dist(a, b), math.dist(b, c)
        r = min(cell * 0.45, la / 2, lc / 2)
        p, q = (b[0] + (a[0] - b[0]) * r / la, b[1] + (a[1] - b[1]) * r / la), (b[0] + (c[0] - b[0]) * r / lc, b[1] + (c[1] - b[1]) * r / lc)
        way += [tuple((1 - u) ** 2 * p[z] + 2 * u * (1 - u) * b[z] + u * u * q[z] for z in (0, 1)) for u in (0, 0.25, 0.5, 0.75, 1)]
    way.append(route[-1])
    walked = [0.0]
    for a, b in zip(way, way[1:]):
        walked.append(walked[-1] + math.dist(a, b))
    length = walked[-1]
    travel = max(16.0, length / 190)  # seconds on the move, at an even speed
    loop, rest = travel + 2.6, travel / (travel + 2.6)
    defs.append(
        f'<path id="hunt" d="M{"L".join(f"{x:.1f},{y:.1f}" for x, y in way)}"/><radialGradient id="lamp"><stop offset="0" stop-color="#FFB04A" stop-opacity=".55"/><stop offset="1" stop-color="#FFB04A" stop-opacity="0"/></radialGradient>'
    )

    s = cell / 30
    frame = f"M{-10*s:.1f},{12*s:.1f}V{-3*s:.1f}Q{-9*s:.1f},{-9*s:.1f} 0,{-13*s:.1f}Q{9*s:.1f},{-9*s:.1f} {10*s:.1f},{-3*s:.1f}V{12*s:.1f}Z"
    defs.append(
        f'<path id="pane" d="{frame}"/><path id="lead" d="M0,{-13*s:.1f}V{12*s:.1f}M{-10*s:.1f},{1*s:.1f}H{10*s:.1f}" stroke="{BG}" stroke-width="1.4" fill="none"/>'
    )
    for i, v in enumerate(YEAR):
        part, w, x, y = spot(i)
        out.append(f'<use href="#pane" x="{x:.1f}" y="{y:.1f}" fill="#0D1420" stroke="#5B4A34" stroke-width=".9"/>')
        if v:
            near = min(range(len(way)), key=lambda k: math.dist(way[k], (x, y)))
            at = min(max((walked[near] - cell * 0.35) / length * rest, 0.002), 0.95)
            fade = f'<animate attributeName="opacity" dur="{loop:.2f}s" repeatCount="indefinite" keyTimes="0;{at:.4f};{at + 0.004:.4f};{rest + 0.02:.4f};{rest + 0.045:.4f};1" values="1;1;0;0;1;1"/>'
            glow = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{cell * 0.95:.1f}" fill="url(#lamp)"/>' if v >= peak * 0.3 else ""
            out.append(
                f'<g>{fade}{glow}<use href="#pane" x="{x:.1f}" y="{y:.1f}" fill="{glass(v, peak)}"/></g>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="none" stroke="#D6FFF0" stroke-width="2" opacity="0"><animate attributeName="r" dur="{loop:.2f}s" repeatCount="indefinite" keyTimes="0;{at:.4f};{at + 0.018:.4f};1" values="4;4;{cell * 0.8:.0f};{cell * 0.8:.0f}"/><animate attributeName="opacity" dur="{loop:.2f}s" repeatCount="indefinite" keyTimes="0;{at:.4f};{at + 0.001:.4f};{at + 0.018:.4f};1" values="0;0;.9;0;0"/></circle>'
            )
        out.append(f'<use href="#lead" x="{x:.1f}" y="{y:.1f}"/>')
        day = first + dt.timedelta(days=i)
        if day.day == 1:
            out.append(t(min(x, X1 - 26) - 10, tops[part] - 12, f"{day:%b}", 14, SOFT))

    # the serpent, tail first so that the head lies on top
    def follow(gap):
        return f'<animateMotion dur="{loop:.2f}s" begin="{gap / 190 - loop:.3f}s" repeatCount="indefinite" rotate="auto" calcMode="linear" keyPoints="0;1;1" keyTimes="0;{rest:.4f};1"><mpath href="#hunt"/></animateMotion>'

    joints = 34
    for k in range(joints, 0, -1):
        r = (14.5 * (1 - (k / joints) ** 1.7) + 2.6) * s
        fin = (
            f'<path d="M{3*s:.1f},{-r:.1f}L{-7*s:.1f},{-r-7*s:.1f}L{-5*s:.1f},{-r+1:.1f}ZM{3*s:.1f},{r:.1f}L{-7*s:.1f},{r+7*s:.1f}L{-5*s:.1f},{r-1:.1f}Z" fill="#B47CFF"/>'
            if k % 4 == 2 and k < joints - 5
            else ""
        )
        out.append(
            f'<g>{follow(k * 9 * s)}{fin}<ellipse rx="{r * 0.92:.1f}" ry="{r:.1f}" fill="{"#11463C" if k % 2 else "#1C6B5B"}" stroke="#5FE8BE" stroke-width="1.1"/>'
            + (f'<circle r="{r * 0.26:.1f}" fill="#D6FFF0" opacity=".85"/>' if k % 4 == 0 else "")
            + "</g>"
        )
    skull = (
        f'<g transform="scale({s * 1.12:.3f})"><circle r="40" fill="url(#shglow)"/>'
        + "".join(
            f'<path d="M{-6 - 2 * abs(q)},{q * 5}Q{-22},{q * 11} {-32 + 3 * abs(q)},{q * 13}" fill="none" stroke="#B47CFF" stroke-width="2" stroke-linecap="round"/>'
            for q in (-2, -1, 1, 2)
        )
        + "".join(
            f'<path d="M12,{q * 7}Q28,{q * 15} 33,{q * 3}" fill="none" stroke="#8FF5D6" stroke-width="3" stroke-linecap="round"><animate attributeName="d" dur=".42s" repeatCount="indefinite" values="M12,{q * 7}Q28,{q * 15} 33,{q * 3};M12,{q * 7}Q27,{q * 21} 34,{q * 13};M12,{q * 7}Q28,{q * 15} 33,{q * 3}"/></path>'
            for q in (-1, 1)
        )
        + '<path d="M24,0C18,-11 4,-16 -8,-13C-18,-10 -18,10 -8,13C4,16 18,11 24,0Z" fill="#0E3A33" stroke="#5FE8BE" stroke-width="1.6"/>'
        + "".join(
            f'<g transform="translate({x},{y}) rotate({a})"><ellipse rx="5.4" ry="2.5" fill="#03100C" stroke="#D6FFF0" stroke-width=".9"/><ellipse rx="3.6" ry="1" fill="#F2FFF9"/></g>'
            for x, y, a in ((8, -6, 24), (8, 6, -24), (-4, -7.5, 12), (-4, 7.5, -12))
        )
        + "</g>"
    )
    out.append(f"<g>{follow(0)}{skull}</g>")

    foot = tops[1] + 7 * cell + 40
    if max(YEAR):
        best = first + dt.timedelta(days=YEAR.index(peak))
        out.append(
            t(
                450,
                foot,
                f"{plural(sum(YEAR), 'contribution')} in a twelvemonth. Brightest window: {best:%d %b}, with {peak}",
                14,
                GOLD,
                anchor="middle",
            )
        )
    # hide the serpent beyond the page edges
    return heading, f'<g clip-path="url(#pagew)">{"".join(out)}</g>', foot + 14


def closing(motto, synced, last_line):
    m = re.sub(r"[^A-Za-z ]", "", motto["latin"])
    lines = (
        t(450, 146, last_line, 16, GOLD, anchor="middle")
        + alien(450 - alien_w(m, 4.4) / 2, 196, m, 4.4, GOLD)
        + t(450, 262, motto["latin"], 26, WHITE, DISP, "middle")
        + t(450, 290, motto["english"], 13.5, SOFT, anchor="middle")
        + t(450, 346, f"Last beheld {synced} · the heavens are searched anew every 12 hours", 12.5, SOFT, anchor="middle")
    )
    return cosmos_lore.front("end") + lines, 372


def backdrop(height, fall_y):
    """Faint nebulas and stars below the scan: ember red above the fall, green and violet after it."""
    r = random.Random(6)
    for k, col in enumerate(("#A8501E", "#8A2A34", "#1C8F7A", "#7A3AA8")):
        defs.append(
            f'<radialGradient id="neb{k}"><stop offset="0" stop-color="{col}" stop-opacity=".17"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
        )
    clouds = "".join(
        f'<ellipse cx="{90+720*(j % 2)}" cy="{1500+j*720}" rx="520" ry="420" fill="url(#neb{(0 if 1500 + j * 720 < fall_y else 2) + j % 2})"/>'
        for j in range((height - 1500) // 720 + 1)
    )
    sky = "".join(
        f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(SCAN_H, height):.0f}" r="{r.choice((.5, .6, .8, 1.1))}" fill="#fff" opacity="{r.uniform(.12, .5):.2f}"/>'
        for _ in range(520)
    )
    return clouds + sky + cosmos_lore.weather(fall_y, height)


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
    defs.append(f'<clipPath id="pagew"><rect width="{W}" height="2000"/></clipPath>')
    year_total = sum(year)
    cosmos_powers.configure(cosmos["ages"])
    opening = scan(cosmos["types"], cosmos_powers)

    lore, words = cosmos["lore"], {"languages": number_word(len(stats["languages"]))}
    parts, y, fall_y = [], SCAN_H + 40, 0
    for key, (heading, body, height) in {
        "signs": vitals(year_total, streaks),
        "origin": origin(name, cosmos["role_line"], cosmos["focus"], cosmos["oath"]),
        "light": spectrum(stats["languages"]),
        "fires": energy(year[-60:], today),
        "tidings": signals(events, cosmos["signals"]),
        "relics": artifacts(cosmos["relics"]),
        "orrery": orrery(cosmos["rings"]),
        "devourer": devourer(year, today),
    }.items():
        fall_y = y if key == "tidings" else fall_y
        line = t(X0, 114, lore[key].format(**words), 15, GOLD)
        story = f'<g transform="translate(0,{LORE_H})">{cosmos_lore.behind(key)}{body}{cosmos_lore.front(key)}</g>'
        parts.append(f'<g transform="translate(0,{y})">{heading}{cosmos_lore.sigil(key)}{line}{story}</g>')
        y += round(height) + LORE_H + GAP
    end, height = closing(cosmos["motto"], synced, lore["end"])
    parts.append(f'<g transform="translate(0,{y})">{end}</g>')
    height = y + height + GAP - 20
    behind = backdrop(height, fall_y)
    summary = (
        f'{name}, {cosmos["tagline"].lower()}. {year_total:,} contributions this year, {stats["commits"]} commits, {stats["prs"]} pull requests, '
        f'{stats["stars"]} stars, current streak {plural(streaks["current"]["length"], "day")}, longest streak {plural(streaks["longest"]["length"], "day")}. Languages: '
        + ", ".join(f'{lang["name"]} {lang["percent"]:.0f}%' for lang in stats["languages"][:3])
        + ". Projects: "
        + ", ".join(c["title"] for c in cards)
        + ". Tools: "
        + ", ".join(name for ring in cosmos["rings"] for name, _ in ring["icons"])
        + "."
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" aria-label="{esc(summary)}">\n'
        f'<title>{esc(summary)}</title>\n<defs><style>{fonts()}</style>{scan_defs()}{cosmos_powers.defs()}{"".join(defs)}</defs>\n'
        f'<rect width="{W}" height="{height}" fill="{BG}"/>{behind}{stars()}\n{opening}\n{header(name, cosmos["tagline"])}\n'
        + "\n".join(parts)
        + "\n</svg>\n"
    )
