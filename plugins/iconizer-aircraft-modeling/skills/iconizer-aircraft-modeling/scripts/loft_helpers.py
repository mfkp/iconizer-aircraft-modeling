"""Helpers for writing iconizer part payloads (cropped view pixels). Import from a per-step generator script:

    import sys; sys.path.insert(0, '<this scripts folder>')
    from loft_helpers import *

All coordinates are cropped, oriented view pixels. Get the view-to-view mappings from `model_project` overview
(calibration.mappings) and wrap them, e.g.  T2S = lambda ty: (ty - b) / a  for  top.y = a * side.x + b.
"""
import math

r = lambda v: round(v, 1)


def lin(tab, x):
    """Piecewise-linear lookup in a sorted [(x, y), ...] table, clamped at the ends."""
    for (x0, y0), (x1, y1) in zip(tab, tab[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return tab[0][1] if x < tab[0][0] else tab[-1][1]


def naca(c0, c1, mid, half, n=22, along='y'):
    """Closed NACA-00xx-style loftProfile, cosine-spaced, closed trailing edge; only its shape matters.
    along='y': chord along y, thickness along x about `mid` (fin y-loft, top-view coords).
    along='x': chord along x, thickness along y about `mid` (wing / tailplane x-loft, side-view coords)."""
    k = n // 2 - 1
    xs = [(1 - math.cos(math.pi * i / (k + 1))) / 2 for i in range(k + 2)]
    t = lambda u: 10 * (0.2969 * math.sqrt(u) - 0.1260 * u - 0.3516 * u ** 2 + 0.2843 * u ** 3 - 0.1036 * u ** 4)
    up = [(c0 + (c1 - c0) * u, mid - half * t(u)) for u in xs]
    lo = [(c0 + (c1 - c0) * u, mid + half * t(u)) for u in xs[1:-1]][::-1]
    pts = [[r(a), r(b)] for a, b in up + lo]
    return [[b, a] for a, b in pts] if along == 'y' else pts


def bezier(p0, p1, p2, n=9):
    """Quadratic Bezier samples, e.g. a dorsal fillet from the fuselage top (p0) to the fin LE (p2), p1 on the LE line."""
    return [[r((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]),
             r((1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])] for t in [i / (n - 1) for i in range(n)]]


def body(cx, hw, up, lo, inf, top_to_side=lambda y: y):
    """z-loft traces (fuselage, nacelle, fairing, cap). hw = [(top y, half-width px)]; up/lo = side upper/lower edge
    tables by side x. Sections are sampled at each hw station; widths and half-heights (about each station's own
    mid-line) are divided by `inf` to offset NURBS inflation (fuselage ~1.055, nacelles ~1.03-1.055).
    Returns (top_trace, side_trace)."""
    left = [[r(cx - h / inf), y] for y, h in hw]
    top = left + [[r(2 * cx - x), y] for x, y in left[::-1]]
    U, L = [], []
    for y, _ in hw:
        x = top_to_side(y)
        u, l = lin(up, x), lin(lo, x)
        m, h = (u + l) / 2, (l - u) / 2 / inf
        U.append([r(x), r(m - h)]); L.append([r(x), r(m + h)])
    return top, U + L[::-1]


# 24-point circle for tyre loftProfile (loftAxis x); only the shape matters.
CIRC = [[r(200 + 100 * math.cos(math.radians(15 * k))), r(200 + 100 * math.sin(math.radians(15 * k)))] for k in range(24)]


def dumbbell(t_out, t_in, ylo, yhi, neck_frac=0.28):
    """Twin-tyre dumbbell trace: (x0, x1) of each tyre, vertical extent ylo..yhi; a neck joins them at mid height."""
    (a0, a1), (b0, b1) = t_out, t_in
    h = yhi - ylo; mid = (ylo + yhi) / 2; nh = h * neck_frac / 2
    up = [[a0, ylo + 2], [a0 + 1.5, ylo], [a1 - 1, ylo], [a1, ylo + 2], [a1, mid - nh], [b0, mid - nh],
          [b0, ylo + 2], [b0 + 1, ylo], [b1 - 1.5, ylo], [b1, ylo + 2]]
    lo = [[x, 2 * mid - y] for x, y in up[::-1]]
    return [[r(x), r(y)] for x, y in up + lo]


def cut_sides(radius_px, tol=1.5):
    """Most sides N for a round cut whose points stay > tol px off their neighbours' chord: r(1 - cos(360/N)) > tol."""
    n = 3
    while radius_px * (1 - math.cos(2 * math.pi / (n + 1))) > tol:
        n += 1
    return n


def circle(cx, cy, radius_px, n):
    """Closed n-gon starting at the top, for a negative part's front trace."""
    return [[r(cx + radius_px * math.cos(2 * math.pi * k / n + math.pi / 2)),
             r(cy - radius_px * math.sin(2 * math.pi * k / n + math.pi / 2))] for k in range(n)]
