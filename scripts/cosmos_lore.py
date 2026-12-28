#!/usr/bin/env python3
"""The story told below the scan in the Ascension theme.

The two ages of the opening picture go on down the page: the Iron Faithful hold
the first sections, they fall in "Tidings from afar", the Shapers of Flesh hold
the rest, and one light returns at the end. This file adds only decoration.
The sections in cosmos.py draw the data and know nothing about the story.

    behind(key)   drawn under a section's data
    front(key)    drawn over it, always clear of the numbers
    sigil(key)    small mark beside the heading: a sun wheel or an eye

The lore lines themselves are in profile_content.json, under cosmos.lore.
"""

from __future__ import annotations

import math
import random

from cosmos_powers import BRASS, FLESH, SPORE, VIOLET, lancet
from cosmos_scan import BG, GOLD, SCAN_H, W

X0, X1 = 40, W - 40
IRON = ("signs", "origin", "light", "fires")  # tidings is the fall; everything after it is the second age


def pol(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def sway(shapes, dur):
    return f'<animate attributeName="d" dur="{dur}s" repeatCount="indefinite" values="{";".join([*shapes, shapes[0]])}"/>'


def candle(x, y, h, k):
    flame = "M0,0C-4,-3 -3,-8 0,-14C3,-8 4,-3 0,0Z"
    other = "M0,0C-4,-3 -2,-8 2,-13C4,-8 4,-3 0,0Z"
    return (
        f'<g transform="translate({x},{y})"><circle cy="{-h-6}" r="24" fill="url(#candle)"/><path d="M-4,0V{-h}q4,-3 8,0V0Z" fill="#D9C7A4"/><path d="M-4,{-h+2}v7q1.5,4 3,0v-5" fill="#F1E4C8"/>'
        f'<path transform="translate(0,{-h-2})" d="{flame}" fill="#FFD27A">{sway([flame, other], 0.9 + k * 0.17)}</path></g>'
    )


def sigil(key):
    x, y = X1 - 17, 46
    if key in IRON or key == "tidings":
        rays = "".join("M{:.1f},{:.1f}L{:.1f},{:.1f}".format(*pol(5, a), *pol(17, a)) for a in range(0, 360, 45))
        crack = f'<path d="M-6,-19L2,-6L-4,2L6,19" stroke="{BG}" stroke-width="3.4" fill="none"/>' if key == "tidings" else ""
        return f'<g transform="translate({x},{y})" fill="none" stroke="{BRASS}"><circle r="12" stroke-width="2"/><circle r="4" stroke-width="1.6"/><path d="{rays}" stroke-width="1.7"/>{crack}</g>'
    return (
        f'<g transform="translate({x},{y})"><circle r="22" fill="url(#cell)"/><path d="M-18,0Q0,-17 18,0Q0,17 -18,0Z" fill="#0A2A24" stroke="{FLESH}" stroke-width="1.8"/>'
        f'<ellipse rx="3.4" ry="8" fill="{SPORE}"><animate attributeName="ry" values="8;8;.6;8" keyTimes="0;.88;.93;1" dur="6s" repeatCount="indefinite"/></ellipse></g>'
    )


# ---------------------------------------------------------------- first age
def dials():
    out = []
    for x in (170, 450, 730):
        teeth = "".join(
            f'<path transform="rotate({a}) translate(0,-101)" d="{lancet(-3.5, 0, 7, 11)}" fill="{GOLD if a % 90 == 0 else "#3A2E22"}" stroke="{BRASS}" stroke-width=".9"/>'
            for a in range(0, 360, 30)
        )
        out.append(
            f'<g transform="translate({x},200) scale(.93)"><circle r="100" fill="none" stroke="{BRASS}" stroke-width="2"/><circle r="95" fill="none" stroke="{BRASS}" stroke-width=".7" opacity=".7"/>{teeth}</g>'
        )
    for x in (310, 590):
        out += [candle(x + d, 296, h, k) for k, (d, h) in enumerate(((-13, 20), (0, 34), (13, 26)))]
    return "".join(out)


def scroll():
    x0, x1, y0, y1 = 112, 788, 538, 648
    roll = "".join(
        f'<rect x="{x-9}" y="{y0-9}" width="18" height="{y1-y0+18}" rx="8" fill="#5A4630" stroke="{BRASS}" stroke-width="1.4"/><path d="M{x-3},{y0-4}V{y1+4}" stroke="#8A6D48" stroke-width="2"/><circle cx="{x}" cy="{y0-13}" r="5" fill="{BRASS}"/><circle cx="{x}" cy="{y1+13}" r="5" fill="{BRASS}"/>'
        for x in (x0, x1)
    )
    return f'<path d="M{x0},{y0}Q450,{y0+9} {x1},{y0}V{y1}Q450,{y1+9} {x0},{y1}Z" fill="#221A12" stroke="{BRASS}" stroke-width="1.3"/><path d="M{x0+20},{y0+9}Q450,{y0+17} {x1-20},{y0+9}M{x0+20},{y1-7}Q450,{y1+1} {x1-20},{y1-7}" fill="none" stroke="{BRASS}" stroke-width=".7" opacity=".6"/>{roll}'


def seal():
    r = random.Random(2)
    edge = [pol(25 + r.uniform(-2.4, 2.4), a) for a in range(0, 360, 24)]
    blob = (
        "M{:.1f},{:.1f}".format(*edge[0])
        + "".join(
            "Q{:.1f},{:.1f} {:.1f},{:.1f}".format(*[1.07 * q for q in a], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            for a, b in zip(edge[1:], edge[2:] + edge[:1])
        )
        + "Z"
    )
    rays = "".join("M{:.1f},{:.1f}L{:.1f},{:.1f}".format(*pol(4, a), *pol(13, a)) for a in range(0, 360, 45))
    return f'<g transform="translate(738,670)"><path d="{blob}" fill="#9C2A26" stroke="#5E1512" stroke-width="1.4"/><circle r="17" fill="#B5352E" stroke="#6E1A16"/><path d="{rays}" stroke="#F0B49A" stroke-width="1.8"/><circle r="9" fill="none" stroke="#F0B49A" stroke-width="1.6"/></g>'


def glazing():
    """Turns the spectrum strip into a row of cathedral windows by covering the corners between the arches."""
    n, y, h = 20, 112, 112
    w = (X1 - X0) / n
    cover = "".join(
        f"M{X0+k*w-.5:.1f},{y-1}H{X0+(k+1)*w+.5:.1f}V{y+34}Q{X0+(k+1)*w:.1f},{y+12} {X0+(k+.5)*w:.1f},{y}Q{X0+k*w:.1f},{y+12} {X0+k*w-.5:.1f},{y+34}Z"
        for k in range(n)
    )
    lead = "".join(
        f"M{X0+k*w:.1f},{y+h}V{y+34}Q{X0+k*w:.1f},{y+12} {X0+(k+.5)*w:.1f},{y}Q{X0+(k+1)*w:.1f},{y+12} {X0+(k+1)*w:.1f},{y+34}V{y+h}"
        for k in range(n)
    )
    return f'<path d="{cover}" fill="{BG}"/><path d="{lead}M{X0},{y+h}H{X1}" fill="none" stroke="{BRASS}" stroke-width="2"/><path d="M{X0},{y+70}H{X1}" stroke="{BG}" stroke-width="2"/>'


def fleet():
    out = []
    for x, y, k, dx, dur in ((232, 232, 0.5, 46, 34), (462, 186, 0.24, 34, 28), (560, 262, 0.17, 26, 24)):
        out.append(
            f'<g><animateTransform attributeName="transform" type="translate" values="{x-dx},{y};{x+dx},{y-6};{x-dx},{y}" dur="{dur}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/><use href="#ship" transform="scale({k})"/></g>'
        )
    return "".join(out)


# ---------------------------------------------------------------- the fall
def severed():
    """A brass line that breaks and goes on as something living."""
    y, r = 318, random.Random(11)
    shards = "".join(
        f'<path transform="translate({404+k*13},{y+r.uniform(-9,9):.0f}) rotate({r.uniform(0,90):.0f})" d="M-5,-2L4,-3L6,2L-3,3Z" fill="{BRASS}" opacity="{1-k*.13:.2f}"/>'
        for k in range(6)
    )

    def vine(ph, amp):
        return "M" + "L".join(f"{470+j*10},{y+amp*min(1,j/8)*math.sin(j*.55+ph):.1f}" for j in range(40))

    vines = "".join(
        f'<path d="{vine(p, a)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round">{sway([vine(p + q * math.pi / 2, a) for q in range(4)], 6)}</path>'
        for p, a, c, w in ((0, 7, FLESH, 2.2), (math.pi, 7, VIOLET, 2.2), (1.4, 4, SPORE, 0.9))
    )
    return f'<path d="M{X0},{y-3}H396M{X0},{y+3}H388" stroke="{BRASS}" stroke-width="1.6"/><path d="{"".join(lancet(X0 + 14 + k * 24, y - 3, 5, 10) for k in range(15))}" fill="none" stroke="{BRASS}"/>{shards}{vines}'


def tears():
    """Short bursts of a failing signal across the rows, every nine seconds."""
    r, out = random.Random(8), []
    for k in range(7):
        y, h, a = 104 + r.uniform(0, 176), r.uniform(3, 15), 0.3 + k * 0.012
        out.append(
            f'<rect x="{X0+r.uniform(0,300):.0f}" y="{y:.0f}" width="{r.uniform(180,500):.0f}" height="{h:.0f}" fill="{r.choice((FLESH, VIOLET, SPORE))}" opacity="0"><animate attributeName="opacity" dur="9s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;{a:.3f};{a+.012:.3f};{a+.03:.3f};{a+.04:.3f};1" values="0;.32;0;.24;0;0"/></rect>'
        )
    return "".join(out)


# ---------------------------------------------------------------- second age
def grasp(front_side):
    """Living arms that rise from below and close around each relic."""
    out = []
    for i in range(6):
        x, y = X0 + 820 / 6 + (i % 3) * 820 / 3, 200 + i // 3 * 262
        for q in (-1, 1):
            for k, (reach, top, col, w) in enumerate(((92, -58, "#2C8F7B", 5), (74, 4, "#3A2A6A", 4)) if not front_side else ((60, 34, FLESH, 2.4),)):

                def arm(d):
                    return f"M{q*14},88C{q*(reach+20+d)},{84} {q*(reach+24-d)},{top+40} {q*(reach-6)},{top+d}Q{q*(reach-22)},{top-16+d} {q*(reach-30)},{top+2+d}Q{q*(reach-30)},{top+14+d} {q*(reach-20)},{top+10+d}"

                out.append(
                    f'<g transform="translate({x:.0f},{y})"><path d="{arm(0)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" opacity=".9">{sway([arm(0), arm(6)], 6 + i * .5 + k)}</path></g>'
                )
    return "".join(out)


def watchers():
    def one(x, y, k, dur):
        return f'<g transform="translate({x},{y})"><g><animateTransform attributeName="transform" type="translate" values="0,0;-6,-12;0,0" dur="{dur}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/><use href="#shaper" transform="scale({k})"/></g></g>'

    return one(806, 156, 0.5, 8) + one(84, 880, 0.32, 7)


def last_light():
    """The one window lit again, above the closing words. Its light falters but does not go out."""
    pane = "M-24,34V-10Q-22,-30 0,-42Q22,-30 24,-10V34Z"
    return (
        f'<g transform="translate(450,62)"><circle r="120" fill="url(#candle)"><animate attributeName="opacity" values=".25;1;.8;1;.25" keyTimes="0;.3;.5;.85;1" dur="9s" repeatCount="indefinite"/></circle>'
        f'<path d="{pane}" fill="#0D1420"/><path d="{pane}" fill="#FFC46B"><animate attributeName="opacity" values=".15;1;.85;1;.15" keyTimes="0;.3;.5;.85;1" dur="9s" repeatCount="indefinite"/></path>'
        f'<path d="{pane}M0,-42V34M-24,-6H24M-24,14H24" fill="none" stroke="{BG}" stroke-width="2.6"/><path d="M-29,38V-11Q-26,-35 0,-49Q26,-35 29,-11V38Z" fill="none" stroke="{BRASS}" stroke-width="2.4"/></g>'
    )


BEHIND = {"signs": dials, "origin": scroll, "fires": fleet, "relics": lambda: grasp(False), "orrery": watchers}
FRONT = {"origin": seal, "light": glazing, "tidings": lambda: severed() + tears(), "relics": lambda: grasp(True), "end": last_light}


def behind(key):
    return BEHIND[key]() if key in BEHIND else ""


def front(key):
    return FRONT[key]() if key in FRONT else ""


def weather(fall_y, height):
    """Embers above the fall, spores below it."""
    r, out = random.Random(5), []
    for k in range(60):
        iron = k % 2 == 0
        x, d = r.uniform(10, W - 10), r.uniform(7, 14)
        y = r.uniform(SCAN_H + 160, fall_y) if iron else r.uniform(fall_y + 160, height - 40)
        col = r.choice(("#FF9A3C", "#FFC46B", "#FF6A2C") if iron else (FLESH, VIOLET, SPORE))
        out.append(
            f'<circle r="{r.uniform(.9, 2.2):.1f}" fill="{col}" opacity="0"><animateMotion dur="{d:.1f}s" begin="{-r.uniform(0, d):.1f}s" repeatCount="indefinite" path="M{x:.0f},{y:.0f}q{r.uniform(-40, 40):.0f},-70 {r.uniform(-20, 20):.0f},{-150 if iron else -70}"/><animate attributeName="opacity" values="0;.8;0" dur="{d / 2:.1f}s" repeatCount="indefinite"/></circle>'
        )
    return "".join(out)
