# Split a merged GLB into connected parts (by shared vertex positions) and measure them in drawing-pixel coordinates.
import sys, math
sys.path.insert(0, __import__('os').path.dirname(__file__))
from glb_closeup import load
def components(tris, nd=4):
    key = lambda p: (round(p[0], nd), round(p[1], nd), round(p[2], nd))
    parent = {}
    def find(a):
        while parent.setdefault(a, a) != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for t in tris:
        k = [key(p) for p in t]
        for o in k[1:]:
            ra, rb = find(k[0]), find(o)
            if ra != rb: parent[ra] = rb
    groups = {}
    for t in tris: groups.setdefault(find(key(t[0])), []).append(t)
    return list(groups.values())
def bbox(ts):
    xs = [p[0] for t in ts for p in t]; ys = [p[1] for t in ts for p in t]; zs = [p[2] for t in ts for p in t]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
def raster_rows(ts, proj, step=0.25):
    """Rasterise projected triangles (proj -> (u,v) in px); return {row: (umin, umax)} at 1/step px resolution."""
    rows = {}
    for t in ts:
        P = [proj(p) for p in t]
        vmin, vmax = min(q[1] for q in P), max(q[1] for q in P)
        r0, r1 = math.ceil(vmin / step), math.floor(vmax / step)
        for r in range(r0, r1 + 1):
            v = r * step; xs = []
            for a, b in ((P[0], P[1]), (P[1], P[2]), (P[2], P[0])):
                if (a[1] - v) * (b[1] - v) <= 0 and a[1] != b[1]:
                    xs.append(a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]))
            if xs:
                lo, hi = min(xs), max(xs); cur = rows.get(r)
                rows[r] = (min(lo, cur[0]), max(hi, cur[1])) if cur else (lo, hi)
    return {r * step: v for r, v in rows.items()}
