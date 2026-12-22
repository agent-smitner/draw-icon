#!/usr/bin/env python3
"""Draw an icon's construction sheet: the finished SVG on the left, on the right the same file as
outlines with the circles, centres, axes and shared radii it is built from.

Everything on the right is read from the SVG, nothing is passed in, so the sheet cannot show a
construction the icon does not have: a curve that is no circular arc is drawn red and counted.

  construction_sheet.py icon.svg -o sheet.svg [--upright] [--grid 64]
  construction_sheet.py --sizes a.svg [b.svg ...] -o sizes.html     # 256 to 16 px, light and dark
"""
import argparse, base64, math, re, sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
TOKEN = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|" + NUM.pattern)
SHARED = ["#7a4fd0", "#d0661b", "#12867a", "#c2307a", "#5b7a12"]
SINGLE, FREE, AXIS = "#3d6fe0", "#e5484d", "#e5484d"


def mul(m, n):
    a, b, c, d, e, f = m
    g, h, i, j, k, l = n
    return (a*g + c*h, b*g + d*h, a*i + c*j, b*i + d*j, a*k + c*l + e, b*k + d*l + f)


def at(m, x, y):
    return m[0]*x + m[2]*y + m[4], m[1]*x + m[3]*y + m[5]


def transform(text, upright, turned):
    m = (1, 0, 0, 1, 0, 0)
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", text or ""):
        v = [float(n) for n in NUM.findall(args)]
        if name == "translate":
            n = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale":
            n = (v[0], 0, 0, v[-1], 0, 0)
        elif name == "matrix":
            n = tuple(v)
        elif name == "rotate":
            if upright:
                turned.add(v[0])
                continue
            r = math.radians(v[0])
            c, s, (x, y) = math.cos(r), math.sin(r), (v[1:] or (0, 0))
            n = (c, s, -s, c, x - c*x + s*y, y - s*x - c*y)
        else:
            sys.exit(f"construction_sheet: transform {name}() is not supported")
        m = mul(m, n)
    return m


class Reader:
    def __init__(self, root, upright, digits):
        self.digits = digits
        self.ids = {e.get("id"): e for e in root.iter() if e.get("id")}
        self.upright, self.turned = upright, set()
        self.circles = {}          # (x, y, r) rounded -> exact
        self.outlines, self.free = [], []

    def scale(self, m):
        sx, sy = math.hypot(m[0], m[1]), math.hypot(m[2], m[3])
        return sx if abs(sx - sy) < 1e-6 * max(sx, sy) and abs(m[0]*m[2] + m[1]*m[3]) < 1e-6 else None

    def circle(self, m, x, y, r):
        k = self.scale(m)
        if k is None:
            return False
        c = (*at(m, x, y), r * k)
        self.circles.setdefault(tuple(round(v, self.digits) for v in c), c)
        return True

    def walk(self, e, m):
        tag = e.tag.split("}")[-1]
        if tag in ("defs", "title", "desc", "clipPath", "mask", "text", "style"):
            return  # what is only defined is drawn where it is used
        m = mul(m, transform(e.get("transform"), self.upright, self.turned))
        f = lambda k, d=0.0: float(e.get(k, d))
        if tag == "use":
            ref = self.ids[(e.get("href") or e.get("{http://www.w3.org/1999/xlink}href"))[1:]]
            self.walk(ref, mul(m, (1, 0, 0, 1, f("x"), f("y"))))
        elif tag in ("circle", "ellipse"):
            rx, ry = (f("r"), f("r")) if tag == "circle" else (f("rx"), f("ry"))
            x, y = f("cx"), f("cy")
            self.path(f"M{x-rx} {y}A{rx} {ry} 0 0 1 {x+rx} {y}A{rx} {ry} 0 0 1 {x-rx} {y}Z", m)
        elif tag == "rect":
            x, y, w, h = f("x"), f("y"), f("width"), f("height")
            r = min(f("rx", e.get("ry", 0)), w/2, h/2)
            corner = f"A{r} {r} 0 0 1" if r else "L"
            self.path(f"M{x+r} {y}H{x+w-r}{corner} {x+w} {y+r}V{y+h-r}{corner} {x+w-r} {y+h}"
                      f"H{x+r}{corner} {x} {y+h-r}V{y+r}{corner} {x+r} {y}Z", m)
        elif tag == "line":
            self.path(f"M{f('x1')} {f('y1')}L{f('x2')} {f('y2')}", m)
        elif tag in ("polygon", "polyline"):
            self.path("M" + e.get("points") + ("Z" if tag == "polygon" else ""), m)
        elif tag == "path":
            self.path(e.get("d"), m)
        for child in e:
            self.walk(child, m)

    def path(self, d, m):
        toks, i, cmd = TOKEN.findall(d), 0, ""
        x = y = sx = sy = 0.0
        last, bend = "", (0.0, 0.0)
        out = []
        p = lambda a, b: "{:.2f} {:.2f}".format(*at(m, a, b))
        need = dict(M=2, L=2, H=1, V=1, C=6, S=4, Q=4, T=2, A=7, Z=0)
        while i < len(toks):
            if toks[i].isalpha():
                cmd, i = toks[i], i + 1
            elif cmd in "Mm":
                cmd = "L" if cmd == "M" else "l"
            up, rel = cmd.upper(), cmd.islower()
            v = [float(t) for t in toks[i:i + need[up]]]
            i += need[up]
            ox, oy = (x, y) if rel else (0, 0)
            if up == "Z":
                x, y = sx, sy
                out.append("Z")
            elif up in "ML":
                x, y = v[0] + ox, v[1] + oy
                if up == "M":
                    sx, sy = x, y
                out.append(up + p(x, y))
            elif up in "HV":
                x, y = (v[0] + ox, y) if up == "H" else (x, v[0] + oy)
                out.append("L" + p(x, y))
            elif up == "A":
                if len(v) < 7 or v[3] not in (0, 1) or v[4] not in (0, 1):
                    sys.exit("construction_sheet: put spaces round the arc flags (a minified path)")
                nx, ny = v[5] + ox, v[6] + oy
                c = centre(x, y, *v[:5], nx, ny)
                if c and abs(c[2] - c[3]) < 1e-6 and self.circle(m, *c[:3]):
                    out.append("A{0:.3f} {0:.3f} 0 {1:.0f} {2:.0f} ".format(
                        c[2] * self.scale(m), v[3], v[4] if m[0]*m[3] > m[1]*m[2] else 1 - v[4]) + p(nx, ny))
                elif c:  # an ellipse: true outline, but no circle to show
                    pts = [p(*ellipse(c, k / 24)) for k in range(1, 25)]
                    self.free.append(f"M{p(x, y)}L" + " ".join(pts))
                    out.append("L" + " ".join(pts))
                else:
                    out.append("L" + p(nx, ny))
                x, y = nx, ny
            else:
                pts = [(v[k] + ox, v[k + 1] + oy) for k in range(0, len(v), 2)]
                if up in "ST":  # the first control point mirrors the last one of the curve before
                    pts.insert(0, (2*x - bend[0], 2*y - bend[1]) if last in ("CS" if up == "S" else "QT") else (x, y))
                bend = pts[-2]
                seg = {"S": "C", "T": "Q"}.get(up, up) + " ".join(p(*q) for q in pts)
                self.free.append(f"M{p(x, y)}{seg}")
                out.append(seg)
                x, y = pts[-1]
            last = up
        self.outlines.append("".join(out))


def centre(x1, y1, rx, ry, phi, large, sweep, x2, y2):
    """The centre of an SVG arc (the standard's appendix B.2.4), its radii and its angles."""
    if not rx or not ry or (x1, y1) == (x2, y2):
        return None
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    a, b = c*dx + s*dy, -s*dx + c*dy
    grow = math.sqrt(max(1, (a/rx)**2 + (b/ry)**2))
    rx, ry = rx * grow, ry * grow
    q = max(0, (rx*ry)**2 - (rx*b)**2 - (ry*a)**2) / ((rx*b)**2 + (ry*a)**2)
    k = math.sqrt(q) * (1 if large != sweep else -1)
    u, w = k*rx*b/ry, -k*ry*a/rx
    t1 = math.atan2((b - w)/ry, (a - u)/rx)
    sweep_by = (math.atan2((-b - w)/ry, (-a - u)/rx) - t1) % (2*math.pi)
    if not sweep and sweep_by:
        sweep_by -= 2*math.pi
    return c*u - s*w + (x1+x2)/2, s*u + c*w + (y1+y2)/2, rx, ry, t1, sweep_by, c, s


def ellipse(c, k):
    x, y, rx, ry, t, by, cos, sin = c
    u, w = rx*math.cos(t + by*k), ry*math.sin(t + by*k)
    return x + cos*u - sin*w, y + sin*u + cos*w


def axis(centres, i, digits):
    """The line most centres lie on or mirror each other about, when at least two thirds do."""
    pts, step = {tuple(round(v, digits) for v in c) for c in centres}, 1.01 * 10**-digits
    tries = Counter(round((a[i] + b[i]) / 2, digits + 1) for a in pts for b in pts if a[2] == b[2] and a[1-i] == b[1-i])
    best = (0, None)
    for v in tries:
        near = lambda p: any(abs(q[i] - (2*v - p[i])) <= step and abs(q[1-i] - p[1-i]) <= step and q[2] == p[2] for q in pts)
        best = max(best, (sum(map(near, pts)), v))
    return (best[1], best[0], len(pts)) if pts and best[0] * 3 >= len(pts) * 2 else None


def sheet(src, upright, grid):
    raw = src.read_bytes()
    root = ET.fromstring(raw)
    x0, y0, w, h = (float(v) for v in (root.get("viewBox") or f"0 0 {root.get('width')} {root.get('height')}").replace(",", " ").split())
    digits = max(0, math.ceil(math.log10(1000 / max(w, h))))  # an 18-unit icon needs finer steps
    r = Reader(root, upright, digits)
    r.walk(root, (1, 0, 0, 1, 0, 0))
    u = max(w, h) / 1024  # one unit of line weight, whatever the icon's own size
    circles = sorted(r.circles.values(), key=lambda c: -c[2])
    by_radius = defaultdict(list)
    for c in circles:
        by_radius[round(c[2], digits)].append(c)
    shared = [k for k, v in by_radius.items() if len(v) > 1]
    colour = {k: SHARED[shared.index(k) % len(SHARED)] if k in shared else SINGLE for k in by_radius}
    g = []
    if grid:
        lines = "".join(f"M{x0 + i*grid} {y0}v{h}" for i in range(int(w // grid) + 1))
        lines += "".join(f"M{x0} {y0 + i*grid}h{w}" for i in range(int(h // grid) + 1))
        g.append(f'<path d="{lines}" stroke="#8a8fa8" stroke-opacity=".3" stroke-width="{1.5*u}"/>')
    for d in r.outlines:
        g.append(f'<path d="{d}" fill="#20242e" fill-opacity=".05" stroke="#20242e" stroke-width="{5*u}" stroke-linejoin="round"/>')
    for x, y, rad in circles:
        g.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{rad:.2f}" fill="none" stroke="{colour[round(rad, digits)]}" stroke-width="{2.5*u}"/>')
        g.append(f'<path d="M{x-7*u:.2f} {y:.2f}h{14*u}M{x:.2f} {y-7*u:.2f}v{14*u}" stroke="{colour[round(rad, digits)]}" stroke-width="{2.5*u}"/>')
    for d in r.free:
        g.append(f'<path d="{d}" fill="none" stroke="{FREE}" stroke-width="{8*u}"/>')
    found = []
    for i, name in ((0, "x"), (1, "y")):
        a = axis(circles, i, digits)
        if a:
            found.append(f"axis {name}={a[0]:g} ({a[1]} of {a[2]} centres)")
            line = f"M{a[0]} {y0}v{h}" if i == 0 else f"M{x0} {a[0]}h{w}"
            g.append(f'<path d="{line}" stroke="{AXIS}" stroke-width="{3*u}" stroke-dasharray="{14*u} {10*u}"/>')
    legend, lx = [], 0
    for k in sorted(by_radius, reverse=True):
        text = f"r {k:g}" + (f" ×{len(by_radius[k])}" if k in shared else "")
        legend.append(f'<circle cx="{lx + 8}" cy="-6" r="7" fill="none" stroke="{colour[k]}" stroke-width="3"/>'
                      f'<text x="{lx + 22}" fill="#3a3f4b">{text}</text>')
        lx += 40 + 10 * len(text)
    note = f"drawn upright; the icon is turned {'°, '.join(f'{t:g}' for t in sorted(r.turned))}°" if r.turned else ""
    fit = min(1, 1040 / max(lx, 1))
    png = base64.b64encode(raw).decode()
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 600" width="1120" height="600" font-family="Helvetica,Arial,sans-serif" font-size="17">
<rect width="1120" height="600" fill="#f4f4f6"/>
<image href="data:image/svg+xml;base64,{png}" x="30" y="20" width="510" height="510"/>
<svg x="580" y="20" width="510" height="510" viewBox="{x0} {y0} {w} {h}">
{chr(10).join(g)}
</svg>
<g transform="translate(40 566) scale({fit:.3f})">{"".join(legend)}</g>
<text x="1080" y="590" text-anchor="end" font-size="13" fill="#6b7080">{note}</text>
</svg>
'''
    says = f"circles={len(circles)} radii={len(by_radius)} shared={len(shared)} free_curves={len(r.free)}"
    return svg, "; ".join([says, *found])


def sizes(files):
    rows = ""
    for bg in ("#ffffff", "#17181c"):
        for f in files:
            src = "data:image/svg+xml;base64," + base64.b64encode(f.read_bytes()).decode()
            rows += f'<div style="background:{bg};padding:12px;display:flex;gap:24px;align-items:center">'
            rows += "".join(f'<img src="{src}" width="{n}">' for n in (256, 128, 64, 32, 16)) + "</div>"
    return f'<!doctype html><meta charset="utf-8"><body style="margin:0">{rows}'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("svg", nargs="+", type=Path)
    ap.add_argument("-o", "--out", type=Path, required=True)
    ap.add_argument("--upright", action="store_true", help="leave rotate() out on the right, and say so on the sheet")
    ap.add_argument("--grid", type=float, default=0, help="the grid's step in the icon's units")
    ap.add_argument("--sizes", action="store_true", help="write the page of real sizes instead")
    a = ap.parse_args()
    if a.sizes:
        a.out.write_bytes(sizes(a.svg).encode())
        print(f"sizes: ok files={len(a.svg)} wrote={a.out}")
        return
    if len(a.svg) != 1:
        ap.error("a construction sheet takes one SVG")
    svg, says = sheet(a.svg[0], a.upright, a.grid)
    a.out.write_bytes(svg.encode())
    print(f"sheet: ok {says}; wrote={a.out}")


main()
