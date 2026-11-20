#!/usr/bin/env python3
"""Generate public/gear-pattern.svg, the tiling texture behind every slate surface.

Run:  python3 scripts/gen-gear-pattern.py

The tile is a scatter of machined shapes (gear, hex nut, bolt, washer, screw
head, chain link) drawn as thin outlines. Every shape is also drawn at the
eight neighbouring tile offsets, so anything crossing an edge continues
correctly on the opposite edge and the tile repeats without a seam.

Keep TILE in sync with background-size in app/globals.css.
"""

import math
import pathlib

TILE = 240.0
STROKE = 2.6
OPACITY = 0.09
FILLET_TIP = 1.8
FILLET_ROOT = 5.5


# ---------------------------------------------------------------- helpers

def polar(r, theta):
    return (r * math.cos(theta), r * math.sin(theta))


def norm(v):
    l = math.hypot(*v)
    return (v[0] / l, v[1] / l) if l else (0.0, 0.0)


def rounded_path(pts, radii, closed=True, eps=0.01):
    """Closed polygon with each corner replaced by a tangent circular arc."""
    out = []
    n = len(pts)
    entries, exits = [], []
    for i in range(n):
        p_prev = pts[i - 1]
        p = pts[i]
        p_next = pts[(i + 1) % n]
        v1 = norm((p_prev[0] - p[0], p_prev[1] - p[1]))
        v2 = norm((p_next[0] - p[0], p_next[1] - p[1]))
        dot = max(-1.0, min(1.0, v1[0] * v2[0] + v1[1] * v2[1]))
        ang = math.acos(dot)
        if ang < 1e-6 or abs(ang - math.pi) < 1e-6:
            entries.append(p)
            exits.append(p)
            continue
        t = radii[i] / math.tan(ang / 2.0)
        t = min(t, 0.45 * math.dist(p, p_prev), 0.45 * math.dist(p, p_next))
        entries.append((p[0] + v1[0] * t, p[1] + v1[1] * t))
        exits.append((p[0] + v2[0] * t, p[1] + v2[1] * t))

    def f(pt):
        return f"{pt[0]:.2f} {pt[1]:.2f}"

    for i in range(n):
        if i == 0:
            out.append(f"M {f(exits[-1] if closed else entries[i])}")
            if closed:
                out.append(f"L {f(entries[0])}")
        else:
            out.append(f"L {f(entries[i])}")

        e, x = entries[i], exits[i]
        if math.dist(e, x) < eps:
            continue

        p_prev, p, p_next = pts[i - 1], pts[i], pts[(i + 1) % n]
        d_in = (p[0] - p_prev[0], p[1] - p_prev[1])
        d_out = (p_next[0] - p[0], p_next[1] - p[1])
        cross = d_in[0] * d_out[1] - d_in[1] * d_out[0]
        sweep = 1 if cross > 0 else 0
        rad = radii[i]
        out.append(f"A {rad:.2f} {rad:.2f} 0 0 {sweep} {f(x)}")

    if closed:
        out.append("Z")
    return " ".join(out)


# ------------------------------------------------------------------ shapes
# Each shape returns a list of SVG child elements given a centre offset.

def gear(cx, cy, R, teeth=8, phase=0.0, body=0.78, wtip=0.16, wroot=0.30):
    r = R * body
    pts, radii = [], []
    for i in range(teeth):
        th = phase + i * 2 * math.pi / teeth
        a_t = wtip * math.pi / teeth
        a_r = wroot * math.pi / teeth
        nxt = th + 2 * math.pi / teeth
        for (rad, ang, fil) in ((R, th - a_t, FILLET_TIP),
                                (R, th + a_t, FILLET_TIP),
                                (r, th + a_r, FILLET_ROOT),
                                (r, nxt - a_r, FILLET_ROOT)):
            p = polar(rad, ang)
            pts.append((cx + p[0], cy + p[1]))
            radii.append(fil)
    els = [f'<path d="{rounded_path(pts, radii)}" />']
    hub = R * 0.21
    els.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{hub:.2f}" />')
    return els


def hexnut(cx, cy, R, hole=0.45):
    pts = [(cx + polar(R, math.pi / 6 + i * math.pi / 3)[0],
            cy + polar(R, math.pi / 6 + i * math.pi / 3)[1]) for i in range(6)]
    els = [f'<path d="{rounded_path(pts, [R * 0.16] * 6)}" />']
    els.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{R * hole:.2f}" />')
    return els


def washer(cx, cy, R):
    els = [f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{R:.2f}" />']
    els.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{R * 0.52:.2f}" />')
    return els


def screwhead(cx, cy, R):
    els = [f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{R:.2f}" />']
    k = R * 0.55
    els.append(f'<path d="M {cx - k:.2f} {cy - k:.2f} L {cx + k:.2f} {cy + k:.2f}" />')
    els.append(f'<path d="M {cx + k:.2f} {cy - k:.2f} L {cx - k:.2f} {cy + k:.2f}" />')
    return els


def chainlink(cx, cy, R, angle=0.0):
    """Two end circles joined by tangent rails, like an inline chain link."""
    half = R * 0.95
    ra = R * 0.42
    c1 = (cx - math.cos(angle) * half, cy - math.sin(angle) * half)
    c2 = (cx + math.cos(angle) * half, cy + math.sin(angle) * half)
    els = [f'<circle cx="{c1[0]:.2f}" cy="{c1[1]:.2f}" r="{ra:.2f}" />',
           f'<circle cx="{c2[0]:.2f}" cy="{c2[1]:.2f}" r="{ra:.2f}" />']
    # tangent rails
    nx, ny = -math.sin(angle), math.cos(angle)
    for s in (-1, 1):
        ax = c1[0] + nx * ra * s
        ay = c1[1] + ny * ra * s
        bx = c2[0] + nx * ra * s
        by = c2[1] + ny * ra * s
        els.append(f'<path d="M {ax:.2f} {ay:.2f} L {bx:.2f} {by:.2f}" />')
    return els


def bolt(cx, cy, R, angle=0.0):
    """Hex head with a shank, seen from the side."""
    ca, sa = math.cos(angle), math.sin(angle)
    hx, hy = R * 0.62, R * 0.52   # half length of head along axis, half width

    def to_world(u, v):
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)

    head = [to_world(-hx, -hy), to_world(hx, -hy), to_world(hx, hy), to_world(-hx, hy)]
    els = [f'<path d="{rounded_path(head, [R * 0.14] * 4)}" />']
    # shank
    L = R * 1.55
    sw = R * 0.22
    p1, p2 = to_world(hx, -sw), to_world(hx + L, -sw)
    p3, p4 = to_world(hx + L, sw), to_world(hx, sw)
    els.append(f'<path d="M {p1[0]:.2f} {p1[1]:.2f} L {p2[0]:.2f} {p2[1]:.2f} '
               f'L {p3[0]:.2f} {p3[1]:.2f} L {p4[0]:.2f} {p4[1]:.2f}" />')
    # threads
    for i in range(2):
        u = hx + L * (0.45 + 0.28 * i)
        a, b = to_world(u, -sw), to_world(u + R * 0.10, sw)
        els.append(f'<path d="M {a[0]:.2f} {a[1]:.2f} L {b[0]:.2f} {b[1]:.2f}" />')
    return els


def sprocket(cx, cy, R):
    """Ring with slot cut-outs, read as a pulley wheel."""
    els = [f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{R:.2f}" />',
           f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{R * 0.62:.2f}" />']
    for i in range(4):
        th = math.pi / 4 + i * math.pi / 2
        a = (cx + math.cos(th) * R * 0.62, cy + math.sin(th) * R * 0.62)
        b = (cx + math.cos(th) * R, cy + math.sin(th) * R)
        els.append(f'<path d="M {a[0]:.2f} {a[1]:.2f} L {b[0]:.2f} {b[1]:.2f}" />')
    return els


# ------------------------------------------------------------------ layout

# Positions are tuned so no two shapes touch, including across tile edges, where
# a shape near the right or bottom edge sits ~TILE from one near the left or top.
MOTIFS = [
    (0.240, 0.230, lambda x, y: gear(x, y, TILE * 0.185, teeth=8, phase=0.10)),
    (0.700, 0.400, lambda x, y: gear(x, y, TILE * 0.085, teeth=6, phase=0.40)),
    (0.930, 0.070, lambda x, y: hexnut(x, y, TILE * 0.072)),
    (0.470, 0.760, lambda x, y: washer(x, y, TILE * 0.064)),
    (0.810, 0.830, lambda x, y: chainlink(x, y, TILE * 0.068, angle=0.70)),
    (0.130, 0.880, lambda x, y: bolt(x, y, TILE * 0.070, angle=0.62)),
]


def build():
    body = []
    for fx, fy, fn in MOTIFS:
        cx, cy = fx * TILE, fy * TILE
        # Draw at every neighbouring tile offset so edge-crossing shapes wrap.
        for ox in (-TILE, 0.0, TILE):
            for oy in (-TILE, 0.0, TILE):
                body.extend(fn(cx + ox, cy + oy))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{TILE:g}" height="{TILE:g}" '
        f'viewBox="0 0 {TILE:g} {TILE:g}">\n'
        f'  <!-- Generated by scripts/gen-gear-pattern.py. Edit that, not this file. -->\n'
        f'  <g fill="none" stroke="#fff" stroke-opacity="{OPACITY:g}" '
        f'stroke-width="{STROKE:g}" stroke-linejoin="round" stroke-linecap="round">\n'
        + "".join(f"    {el}\n" for el in body)
        + "  </g>\n</svg>\n"
    )


if __name__ == "__main__":
    out = pathlib.Path(__file__).resolve().parent.parent / "public" / "gear-pattern.svg"
    out.write_text(build())
    print(f"wrote {out} ({out.stat().st_size} bytes, tile {TILE:g}px)")
