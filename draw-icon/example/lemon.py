#!/usr/bin/env python3
"""Write lemon.svg and lemon-small.svg beside this file: an icon built from circles and tangent arcs.
Copy `ends` and `grin` for your own icon; they do the two joins that are tedious by hand."""
from math import hypot, sqrt
from pathlib import Path

X, CY = 512, 512                      # the axis, and the height of the body's centres
BODY, APART, HOLLOW = 288, 48, 192    # the radius of each half of the body, how far its centre is from the
                                      # axis, and the radius all four hollows share
TOP, BOTTOM = (184, 56), (840, 48)    # the end circles: centre height, radius
INK = "#2a1a12"


def n(*v):
    return " ".join(f"{x:.1f}".rstrip("0").rstrip(".") for x in v)


def mirror(p):
    return 2 * X - p[0], p[1]


def arc(r, sweep, p):
    return f"A{r} {r} 0 0 {sweep} {n(*p)}"


def touch(y, r):
    """Where the hollow's circle, tangent to the body's right half and to the end circle at `y`, touches each."""
    a, b, h = BODY + HOLLOW, r + HOLLOW, abs(y - CY)
    d = hypot(APART, h)
    along = (a*a - b*b + d*d) / (2*d)
    aside = sqrt(a*a - along*along)
    cx = X + APART + (h * aside - APART * along) / d
    cy = CY + (h * along + APART * aside) / d * (1 if y > CY else -1)
    on = lambda ox, oy, o: (ox + (cx - ox) * o / (o + HOLLOW), oy + (cy - oy) * o / (o + HOLLOW))
    return on(X + APART, CY, BODY), on(X, y, r)


def ends():
    """A body of two halves with a small circle at each end, all joined by hollows of one radius."""
    (tb, te), (bb, be) = touch(*TOP), touch(*BOTTOM)
    return (f"M{n(*mirror(te))}{arc(TOP[1], 1, te)}{arc(HOLLOW, 0, tb)}{arc(BODY, 1, bb)}{arc(HOLLOW, 0, be)}"
            f"{arc(BOTTOM[1], 1, mirror(be))}{arc(HOLLOW, 0, mirror(bb))}{arc(BODY, 1, mirror(tb))}{arc(HOLLOW, 0, mirror(te))}Z")


def grin(y, r, corner):
    """Half a circle under a straight lip at `y`, its two corners rounded."""
    cx = X + sqrt((r - corner)**2 - corner**2)
    p, q = (cx, y), (X + (cx - X) * r / (r - corner), y + corner * r / (r - corner))
    return f"M{n(*mirror(p))}H{n(cx)}{arc(corner, 1, q)}{arc(r, 1, mirror(q))}{arc(corner, 1, mirror(p))}Z"


def arch(x, y, r):
    """Half a ring, open below."""
    return f"M{x - r} {y}{arc(r, 1, (x + r, y))}"


def icon(small):
    eye_y, stroke = (440, 64) if small else (448, 56)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
  <defs>
    <path id="mouth" d="{grin(512, 256, 48)}"/>
    <clipPath id="lips"><use href="#mouth"/></clipPath>
  </defs>
  <rect x="100" y="100" width="824" height="824" rx="186" fill="#18694b"/>
  <path fill="#ffd426" d="{ends()}"/>
  <use href="#mouth" fill="{INK}"/>
  <circle clip-path="url(#lips)" cx="{X}" cy="768" r="128" fill="#ff6f61"/>
  <path fill="none" stroke="{INK}" stroke-width="{stroke}" stroke-linecap="round" d="{arch(X - 128, eye_y, 64)}{arch(X + 128, eye_y, 64)}"/>
</svg>
'''


here = Path(__file__).parent
for name, small in (("lemon", False), ("lemon-small", True)):
    (here / f"{name}.svg").write_bytes(icon(small).encode())
