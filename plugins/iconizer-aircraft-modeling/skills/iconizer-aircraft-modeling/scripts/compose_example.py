"""WORKED EXAMPLE (E35L / Legacy 600): compose an upload drawing from a low-res ERJ 135 three-view.

The native coordinates, scales and gear/winglet geometry below are specific to that drawing. Copy this script into
the model's work/prep/ folder and re-measure everything for a new drawing.
Usage: python3 -I compose_example.py <source drawing> <output png> [layout json]


Input:  E35L/technical_drawing.jpg (770x455, greyscale, ERJ 135 airline three-view)
Output: E35L/drawing-upload.png and E35L/work/prep/layout.json

What it does
- Separates the three views by connected components (the front view's left wing
  sits inside the top view's bounding box in the original layout).
- Resamples every view to 40 px/m. Native scales, measured against each other:
    top   16.0  px/m  (nose 56 -> stab tip 473; fuselage 37 px; tailplane 121 px)
    side  15.81 px/m  (nose 64 -> fin-top bullet 480 = 417 px vs top 56 -> 477 = 422 px)
    front 17.25 px/m  (span 344 px and nacelle outer width 96 px are both 1.078x top;
                       its tailplane is only 1.041x, so trace the tailplane from top)
- Puts all tyres on one ground line. Ground: front row 206.5 (tyre bottoms),
  side row 119.4 (fin top 16 + 6.54 m; the drawn main-wheel disc bottom is 119).
- Draws gear that touches the body (side view had grey gear-up discs, front view
  had main tyres floating below the wing). Twin nose and twin main wheels (photo ref5).
  Tyre sizes from the drawing's discs, unverified: main 0.75 m, nose 0.56 m.
- Adds Legacy 600 winglets (not on the ERJ 135 drawing), sized from photos ref2/ref3
  (approximate): 1.42 m long, canted out so the span reaches the catalog 21.2 m,
  root chord = wing tip chord, LE sweep ~40 deg, tip chord ~0.34 m.
"""
import json, math, os, sys, collections
from PIL import Image, ImageDraw, ImageChops

SRC = sys.argv[1]
OUT = sys.argv[2]
LAYOUT = sys.argv[3] if len(sys.argv) > 3 else os.path.splitext(OUT)[0] + '-layout.json'
PPM = 40.0  # output px per metre
THR = 200

im = Image.open(SRC).convert('L')
W, H = im.size
px = im.load()

# ---------- separate views ----------
dark = [[px[x, y] < THR for x in range(W)] for y in range(H)]
lab = [[0] * W for _ in range(H)]
comps = []
for y in range(H):
    for x in range(W):
        if dark[y][x] and not lab[y][x]:
            n = len(comps) + 1
            q = collections.deque([(x, y)]); lab[y][x] = n; pts = []
            while q:
                cx, cy = q.popleft(); pts.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < W and 0 <= ny < H and dark[ny][nx] and not lab[ny][nx]:
                            lab[ny][nx] = n; q.append((nx, ny))
            comps.append(pts)
order = sorted(range(len(comps)), key=lambda i: -len(comps[i]))
big = {}
for i in order[:3]:
    xs = [p[0] for p in comps[i]]; ys = [p[1] for p in comps[i]]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    if cy > 200: big['top'] = i
    elif cx > 500: big['front'] = i
    else: big['side'] = i
assert set(big) == {'top', 'side', 'front'}, big

# multi-source BFS (Voronoi) from the three big components over the whole image
INF = 10 ** 9
dist = [[INF] * W for _ in range(H)]
own = [[None] * W for _ in range(H)]
q = collections.deque()
for v, i in big.items():
    for (x, y) in comps[i]:
        dist[y][x] = 0; own[y][x] = v; q.append((x, y))
while q:
    x, y = q.popleft()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < W and 0 <= ny < H and dist[ny][nx] == INF:
            dist[ny][nx] = dist[y][x] + 1; own[ny][nx] = own[y][x]; q.append((nx, ny))

# assign every small component to the view owning most of its pixels
view_of_comp = {}
for idx, pts in enumerate(comps):
    c = collections.Counter(own[y][x] for x, y in pts)
    view_of_comp[idx + 1] = c.most_common(1)[0][0]

# per-view ink mask, then keep light (anti-aliased) pixels within 3 px of that view's ink
ink = {v: [[False] * W for _ in range(H)] for v in big}
for y in range(H):
    for x in range(W):
        if lab[y][x]:
            ink[view_of_comp[lab[y][x]]][y][x] = True

def view_image(v):
    d = [[INF] * W for _ in range(H)]
    q = collections.deque()
    for y in range(H):
        for x in range(W):
            if ink[v][y][x]:
                d[y][x] = 0; q.append((x, y))
    while q:
        x, y = q.popleft()
        if d[y][x] >= 3: continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and d[ny][nx] == INF and not any(ink[o][ny][nx] for o in ink if o != v):
                d[ny][nx] = d[y][x] + 1; q.append((nx, ny))
    out = Image.new('L', (W, H), 255); o = out.load()
    xs, ys = [], []
    for y in range(H):
        for x in range(W):
            if d[y][x] <= 3:
                o[x, y] = px[x, y]
                if ink[v][y][x]: xs.append(x); ys.append(y)
    return out, (min(xs), min(ys), max(xs), max(ys))

# ---------- native view frames ----------
# metric frame per view:
#   top:   X aft of nose (m), Y lateral (m, + = image down)
#   side:  X aft of nose (m), Z up from ground (m)
#   front: Xl lateral (m, + = image right), Z up from ground (m)
NAT = {
    'top':   dict(ppm=16.0,  x0=56.0,  y0=288.5),   # nose x, centreline y
    'side':  dict(ppm=15.81, x0=64.0,  g=119.4),    # nose x, ground row (417 px nose->fin-top bullet = top's 422 px)
    'front': dict(ppm=17.25, xc=560.5, g=206.5),    # centre x, ground row
}

MARGIN = 60
# canvas placement (canvas px of the metric origin)
SIDE_LEN_M = (480 - 64 + 1) / 15.81
SIDE_TOP_Z = (119.4 - 16) / 15.81
FRONT_HALF = 10.6 + 0.3
FRONT_TOP_Z = (206.5 - 93) / 17.25
TOP_HALF = 10.6 + 0.3
side_org = (MARGIN + 0.0, MARGIN + SIDE_TOP_Z * PPM + 10)                 # (nose x, ground y)
front_org = (side_org[0] + SIDE_LEN_M * PPM + 120 + FRONT_HALF * PPM,     # (centre x, ground y)
             side_org[1])
top_org = (MARGIN + 0.0, side_org[1] + 120 + TOP_HALF * PPM)             # (nose x, centreline y)
CW = int(front_org[0] + FRONT_HALF * PPM + MARGIN)
CH = int(top_org[1] + TOP_HALF * PPM + MARGIN)

def nat_to_canvas(v, x, y):
    n = NAT[v]; k = PPM / n['ppm']
    if v == 'top':
        return top_org[0] + (x - n['x0']) * k, top_org[1] + (y - n['y0']) * k
    if v == 'side':
        return side_org[0] + (x - n['x0']) * k, side_org[1] + (y - n['g']) * k
    return front_org[0] + (x - n['xc']) * k, front_org[1] + (y - n['g']) * k

def m_top(X, Y):   return top_org[0] + X * PPM, top_org[1] + Y * PPM
def m_side(X, Z):  return side_org[0] + X * PPM, side_org[1] - Z * PPM
def m_front(X, Z): return front_org[0] + X * PPM, front_org[1] - Z * PPM

canvas = Image.new('L', (CW, CH), 255)
boxes = {}
for v in ('top', 'side', 'front'):
    vim, (bx0, by0, bx1, by1) = view_image(v)
    boxes[v] = (bx0, by0, bx1, by1)
    x0, y0, x1, y1 = bx0 - 4, by0 - 4, bx1 + 5, by1 + 5
    crop = vim.crop((x0, y0, x1, y1))
    k = PPM / NAT[v]['ppm']
    big_crop = crop.resize((round((x1 - x0) * k), round((y1 - y0) * k)), Image.LANCZOS)
    cx, cy = nat_to_canvas(v, x0, y0)
    # paste with darken so white margins never cover other ink
    tile = Image.new('L', (CW, CH), 255)
    tile.paste(big_crop, (round(cx), round(cy)))
    canvas = ImageChops.darker(canvas, tile)

d = ImageDraw.Draw(canvas)
INK = 25

def rect_m(f, xa, za, xb, zb, fill):
    (ax, ay), (bx, by) = f(xa, za), f(xb, zb)
    d.rectangle([min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)], fill=fill)

def erase_native(v, xa, ya, xb, yb):
    (ax, ay), (bx, by) = nat_to_canvas(v, xa, ya), nat_to_canvas(v, xb, yb)
    d.rectangle([ax, ay, bx, by], fill=255)

def tyre_side(Xc, dia):
    (cx, cy) = m_side(Xc, dia / 2); r = dia / 2 * PPM
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)

def tyre_front(Xc, width, dia):
    (ax, ay) = m_front(Xc - width / 2, dia); (bx, by) = m_front(Xc + width / 2, 0)
    d.rounded_rectangle([ax, ay, bx, by], radius=min(width, dia) * PPM * 0.3, fill=INK)

# ---------- gear ----------
MAIN_D, NOSE_D = 0.75, 0.56
NOSE_X = (99.5 - 64) / 15.81      # side-view grey disc centres
MAIN_X = (295.0 - 64) / 15.81
# side: erase the old grey discs below the body, draw tyres on the ground and legs into the body
erase_native('side', 92, 105.5, 108, 122)
erase_native('side', 286, 106.8, 304, 122)
rect_m(m_side, NOSE_X - 0.07, NOSE_D / 2, NOSE_X + 0.07, 1.80, INK)          # nose leg into body (belly z 1.46)
rect_m(m_side, MAIN_X - 0.08, MAIN_D / 2, MAIN_X + 0.08, 1.40, INK)          # main leg into fairing (bottom z 0.9-1.0)
tyre_side(NOSE_X, NOSE_D)
tyre_side(MAIN_X, MAIN_D)

# front: erase drawn tyres, redraw twins with a clear gap, legs up into wing / belly
TRACK_HALF = (596.0 - 560.5) / 17.25
erase_native('front', 516, 191, 534, 208)
erase_native('front', 587, 191, 605, 208)
erase_native('front', 553, 190.6, 568, 208)
for s in (-1, 1):
    xc = s * TRACK_HALF
    rect_m(m_front, xc - 0.075, MAIN_D / 2, xc + 0.075, 1.50, INK)            # leg into the wing (underside z ~1.36)
    rect_m(m_front, xc - 0.30, MAIN_D / 2 - 0.05, xc + 0.30, MAIN_D / 2 + 0.05, INK)  # axle
    for t in (-1, 1):
        tyre_front(xc + t * 0.225, 0.25, MAIN_D)
rect_m(m_front, -0.06, NOSE_D / 2, 0.06, 1.12, INK)                           # nose leg (belly z 0.99)
rect_m(m_front, -0.22, NOSE_D / 2 - 0.04, 0.22, NOSE_D / 2 + 0.04, INK)
for t in (-1, 1):
    tyre_front(t * 0.165, 0.18, NOSE_D)

# ---------- winglets (Legacy 600; from photos, approximate) ----------
WL_OUT, WL_UP = 0.63, 1.29                  # lateral and vertical extent of the winglet
L = math.hypot(WL_OUT, WL_UP)
TIP_LE, TIP_TE = 15.50, 16.65               # wing tip chord, metres aft of nose (top view rows 129-131)
TIP_Y = (129 - 288.5) / 16.0                # -9.97 m
LE_AFT, TE_AFT = L * math.tan(math.radians(40)), L * math.tan(math.radians(15.5))
WFILL = 120
for s in (-1, 1):
    yr = s * (abs(TIP_Y) - 0.12); yt = s * (abs(TIP_Y) + WL_OUT)
    poly = [m_top(TIP_LE, yr), m_top(TIP_TE, yr), m_top(TIP_TE + TE_AFT, yt), m_top(TIP_LE + LE_AFT, yt)]
    d.polygon(poly, fill=WFILL, outline=INK)
# front: tip at x = +-10.0 m, z 2.06..2.23
nx, nz = WL_UP / L, WL_OUT / L              # unit normal (inboard/up) for the left winglet
for s in (-1, 1):
    rc = (s * 9.93, 2.145); tc = (s * (9.93 + WL_OUT), 2.145 + WL_UP)
    n = (-s * nx, nz)                       # inboard-up normal
    pts = [(rc[0] + 0.09 * n[0] + s * 0.10, rc[1] + 0.09 * n[1]),    # inner root, slightly inboard on the wing top
           (tc[0] + 0.04 * n[0], tc[1] + 0.04 * n[1]),
           (tc[0] - 0.04 * n[0], tc[1] - 0.04 * n[1]),
           (rc[0] - 0.09 * n[0], rc[1] - 0.09 * n[1])]
    d.polygon([m_front(*p) for p in pts], fill=WFILL, outline=INK)
# side: near-side winglet over the fuselage
WR_Z = 2.15
d.polygon([m_side(TIP_LE, WR_Z), m_side(TIP_TE, WR_Z), m_side(TIP_TE + TE_AFT, WR_Z + WL_UP),
           m_side(TIP_LE + LE_AFT, WR_Z + WL_UP)], fill=WFILL, outline=INK)

canvas.save(OUT)

layout = {
    'source': 'technical_drawing.jpg (ERJ 135 three-view)',
    'output': os.path.basename(OUT), 'size': [CW, CH], 'px_per_m': PPM,
    'native': NAT, 'native_ink_boxes': boxes,
    'origins_canvas_px': {'side_nose_ground': side_org, 'front_centre_ground': front_org,
                          'top_nose_centreline': top_org},
    'frames': {'top': 'X aft of nose, Y lateral (+ image down)', 'side': 'X aft of nose, Z up from ground',
               'front': 'X lateral (+ image right), Z up from ground'},
    'gear': {'main_d': MAIN_D, 'nose_d': NOSE_D, 'nose_x': NOSE_X, 'main_x': MAIN_X, 'track_half': TRACK_HALF,
             'main_tyre_width': 0.25, 'main_gap': 0.2, 'nose_tyre_width': 0.18, 'nose_gap': 0.15},
    'winglet': {'out': WL_OUT, 'up': WL_UP, 'length': L, 'root_le': TIP_LE, 'root_te': TIP_TE,
                'tip_le': TIP_LE + LE_AFT, 'tip_te': TIP_TE + TE_AFT, 'root_z': WR_Z,
                'span_m': 2 * (abs(TIP_Y) + WL_OUT)},
}
json.dump(layout, open(LAYOUT, 'w'), indent=1)
print(json.dumps({k: layout[k] for k in ('size', 'gear', 'winglet')}, indent=1))
