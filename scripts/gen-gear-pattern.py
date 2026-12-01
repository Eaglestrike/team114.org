#!/usr/bin/env python3
"""Generate the tiling textures behind every slate surface.

Run:  python3 scripts/gen-gear-pattern.py

One texture comes out of this, painted by .bg-slate-900 in globals.css. The
constants below are the single source of truth for size, count and seed;
don't repeat those numbers here or they drift.

Why one layer, and why that size. A small tile repeats on a visible grid, and
one shape sitting at the same relative spot every N pixels reads as a lattice.
So the tile is large (a screen holds barely one repeat) and the motifs inside
it are scattered by a seeded sampler rather than placed by hand.

The strokes are fully opaque, so any two motifs that touch read as a mistake
rather than as depth. That is why there is one layer and not two: two
independently placed layers can always cross, and the sampler can only enforce
clearance within the set it places. `scatter` therefore guarantees a minimum
gap between every pair (measured across the tile edges, so the guarantee holds
at the seam too), and `build` re-checks it before writing anything.

Keep the tile size in sync with background-size in app/globals.css.

The scatter is deterministic: same SEED, same layout. Change SEED to re-roll
the arrangement, or MOTIF_SOURCES to change the mix and weighting.
"""

import math
import pathlib
import random

TILE = 907
COUNT = 30
SEED = 114

STROKE = 2.6
# Fully opaque, but not white. Pure white at full strength shouts on top of the
# slate (contrast ratio against #111729 is about 19:1); a muted slate blue sits
# in the same family as the surface and reads as a texture rather than as
# content. Solid, not translucent: alpha over a dark background just looks
# grey and washed out, and where two lines cross the overlap would show as a
# brighter patch. Change the tint here, not the alpha.
#
# Bluer and dimmer than a plain slate: #6d84b0 keeps a 4.7:1 separation, which
# is enough to read the hardware without the edge feeling sharp against the
# surface. Hue 219, where the slate family sits. Going lighter washes the blue
# out and going darker turns it to a grey outline.
STROKE_COLOR = "#6d84b0"
OPACITY = 1.0
FILLET_TIP = 1.8
FILLET_ROOT = 5.5

# Minimum empty space between the outer edges of any two motifs, as a fraction
# of the tile. Doubled at very small tile sizes if it does not fit.
GAP_FRAC = 0.030
# Hard floor, in pixels anywhere in the final field.
MIN_GAP_PX = 10.0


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
# Each shape takes (cx, cy, R, **opts) and returns SVG child elements.
# `extent` is the fraction of R the drawing reaches, used for spacing and for
# culling copies that fall entirely outside the tile.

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


def washer(cx, cy, R, inner=0.52):
    els = [f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{R:.2f}" />']
    els.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{R * inner:.2f}" />')
    return els


def screwhead(cx, cy, R, slot=0.0):
    els = [f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{R:.2f}" />']
    k = R * 0.55
    dx, dy = math.cos(slot) * k, math.sin(slot) * k
    els.append(f'<path d="M {cx - dx:.2f} {cy - dy:.2f} L {cx + dx:.2f} {cy + dy:.2f}" />')
    return els


def chainlink(cx, cy, R, angle=0.0):
    """Two end circles joined by tangent rails, like an inline chain link."""
    half = R * 0.95
    ra = R * 0.42
    c1 = (cx - math.cos(angle) * half, cy - math.sin(angle) * half)
    c2 = (cx + math.cos(angle) * half, cy + math.sin(angle) * half)
    els = [f'<circle cx="{c1[0]:.2f}" cy="{c1[1]:.2f}" r="{ra:.2f}" />',
           f'<circle cx="{c2[0]:.2f}" cy="{c2[1]:.2f}" r="{ra:.2f}" />']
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
    hx, hy = R * 0.62, R * 0.52

    def to_world(u, v):
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)

    head = [to_world(-hx, -hy), to_world(hx, -hy), to_world(hx, hy), to_world(-hx, hy)]
    els = [f'<path d="{rounded_path(head, [R * 0.14] * 4)}" />']
    L = R * 1.55
    sw = R * 0.22
    p1, p2 = to_world(hx, -sw), to_world(hx + L, -sw)
    p3, p4 = to_world(hx + L, sw), to_world(hx, sw)
    els.append(f'<path d="M {p1[0]:.2f} {p1[1]:.2f} L {p2[0]:.2f} {p2[1]:.2f} '
               f'L {p3[0]:.2f} {p3[1]:.2f} L {p4[0]:.2f} {p4[1]:.2f}" />')
    for i in range(2):
        u = hx + L * (0.45 + 0.28 * i)
        a, b = to_world(u, -sw), to_world(u + R * 0.10, sw)
        els.append(f'<path d="M {a[0]:.2f} {a[1]:.2f} L {b[0]:.2f} {b[1]:.2f}" />')
    return els


def sprocket(cx, cy, R, slots=4):
    """Ring with slot cut-outs, read as a pulley wheel."""
    els = [f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{R:.2f}" />',
           f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{R * 0.62:.2f}" />']
    for i in range(slots):
        th = math.pi / slots + i * 2 * math.pi / slots
        a = (cx + math.cos(th) * R * 0.62, cy + math.sin(th) * R * 0.62)
        b = (cx + math.cos(th) * R, cy + math.sin(th) * R)
        els.append(f'<path d="M {a[0]:.2f} {a[1]:.2f} L {b[0]:.2f} {b[1]:.2f}" />')
    return els


# ------------------------------------------------------------------ motifs
# (draw, extent, weight, radius range as a fraction of the tile)
# Weights steer the mix: a few big gears, more of the small hardware.

def draw_gear(rng, big):
    teeth = rng.choice([7, 8, 9, 10]) if big else rng.choice([6, 7, 8])
    phase = rng.uniform(0, 2 * math.pi)
    def fn(x, y, R):
        return gear(x, y, R, teeth=teeth, phase=phase)
    return fn


def motif_gear_big(rng):
    return (draw_gear(rng, True), 1.00, 1.0, (0.030, 0.037))


def motif_gear_small(rng):
    return (draw_gear(rng, False), 1.00, 2.0, (0.019, 0.026))


def motif_hexnut(rng):
    return (lambda x, y, R: hexnut(x, y, R), 1.00, 1.6, (0.019, 0.027))


def motif_washer(rng):
    return (lambda x, y, R: washer(x, y, R), 1.00, 1.2, (0.016, 0.022))


def motif_chainlink(rng):
    angle = rng.uniform(0, math.pi)
    return (lambda x, y, R: chainlink(x, y, R, angle=angle), 1.40, 1.2, (0.017, 0.023))


def motif_bolt(rng):
    angle = rng.uniform(0, 2 * math.pi)
    return (lambda x, y, R: bolt(x, y, R, angle=angle), 2.35, 1.1, (0.014, 0.019))


def motif_screwhead(rng):
    slot = rng.uniform(0, math.pi)
    return (lambda x, y, R: screwhead(x, y, R, slot=slot), 1.00, 0.7, (0.017, 0.023))


MOTIF_SOURCES = [
    motif_gear_big,
    motif_gear_small,
    motif_hexnut,
    motif_washer,
    motif_chainlink,
    motif_bolt,
    motif_screwhead,
]


# ------------------------------------------------------------------ scatter

def torus_dx(a, b, T):
    d = abs(a - b)
    return min(d, T - d)


def ink_radius(e):
    """Radius including half the stroke, which is the extent that actually inks."""
    return e + STROKE / 2.0


def tile_gap(T):
    """Clear space required between any two motifs on a tile of size T."""
    return max(GAP_FRAC * T, MIN_GAP_PX)


def scatter(T, count, seed):
    """Place motifs on the tile as a torus so edge spacing holds across the seam.

    Best-candidate sampling: for each slot try a batch of random points and take
    the one furthest from everything already placed. Deterministic for a seed.

    Every pair of motifs keeps at least `tile_gap(T)` of clear space between its
    stroke edges, measured on the torus, so the guarantee also holds where the
    tile meets its own copy.
    """
    rng = random.Random(seed)
    weights = [src(rng)[2] for src in MOTIF_SOURCES]
    gap = tile_gap(T)
    placed = []  # (x, y, ink radius, fn, R)

    def clearance(x, y, r):
        slack = 1e9
        for px, py, pr, _f, _r in placed:
            d = math.hypot(torus_dx(x, px, T), torus_dx(y, py, T))
            slack = min(slack, d - r - pr - gap)
        return slack

    attempts = 0
    while len(placed) < count and attempts < count * 400:
        attempts += 1
        src = rng.choices(MOTIF_SOURCES, weights=weights, k=1)[0]
        fn, extent_mult, _w, rrange = src(rng)
        R = rng.uniform(*rrange) * T
        r = ink_radius(extent_mult * R)

        # A motif must clear its own wrapped copy too, or it collides with
        # itself across the seam.
        if 2 * r + gap > T:
            continue

        best = None
        for _ in range(80):
            x, y = rng.uniform(0, T), rng.uniform(0, T)
            slack = clearance(x, y, r)
            if best is None or slack > best[2]:
                best = (x, y, slack, fn, R)
        if best[2] < 0:
            continue

        x, y, _s, fn, R = best
        placed.append((x, y, r, fn, R))

    if len(placed) < count:
        print(f"  (tile {T}: fit {len(placed)} of {count} motifs at gap {gap:.1f}px)")
    return placed


def build(T, count, seed, out_name):
    placed = scatter(T, count, seed)
    gap = tile_gap(T)

    # Re-check every final pair, including across the seam. This is the claim
    # that matters: nothing inks over anything else. Fail loudly rather than
    # ship a tile with a crossing.
    for i in range(len(placed)):
        for j in range(i + 1, len(placed)):
            ax, ay, ar, _f, _r = placed[i]
            bx, by, br, _g, _s = placed[j]
            d = math.hypot(torus_dx(ax, bx, T), torus_dx(ay, by, T))
            if d - ar - br < gap - 1e-6:
                raise SystemExit(
                    f"{out_name}: motifs {i} and {j} overlap or crowd "
                    f"({d - ar - br:.2f}px clear, need {gap:.2f}px)")

    body = []
    for (x, y, r, fn, R) in placed:
        e = r - STROKE / 2.0
        for ox in (-T, 0.0, T):
            for oy in (-T, 0.0, T):
                # Skip copies that cannot reach into the tile.
                if x + ox + e < 0 or x + ox - e > T:
                    continue
                if y + oy + e < 0 or y + oy - e > T:
                    continue
                body.extend(fn(x + ox, y + oy, R))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{T:g}" height="{T:g}" '
        f'viewBox="0 0 {T:g} {T:g}">\n'
        f'  <!-- Generated by scripts/gen-gear-pattern.py. Edit that, not this file. -->\n'
        f'  <g fill="none" stroke="{STROKE_COLOR}" stroke-opacity="{OPACITY:g}" '
        f'stroke-width="{STROKE:g}" stroke-linejoin="round" stroke-linecap="round">\n'
        + "".join(f"    {el}\n" for el in body)
        + "  </g>\n</svg>\n"
    ), len(placed)


if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent.parent / "public"
    # background-size has to name this tile, or the page quietly keeps painting
    # the old size and every guarantee here is about the wrong field.
    css = (root.parent / "app" / "globals.css").read_text()
    if f"background-size: {TILE}px {TILE}px;" not in css:
        raise SystemExit(
            f"globals.css does not say `background-size: {TILE}px {TILE}px;`. "
            f"The generator and the stylesheet disagree about the tile size.")

    out = root / "gear-pattern.svg"
    svg, n = build(TILE, COUNT, SEED, out.name)
    out.write_text(svg)
    print(f"wrote {out} ({out.stat().st_size:,} bytes, tile {TILE}px, {n} motifs)")
