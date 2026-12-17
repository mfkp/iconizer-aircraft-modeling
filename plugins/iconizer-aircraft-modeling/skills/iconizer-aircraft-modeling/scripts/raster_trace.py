#!/usr/bin/env python3
"""Trace a view outline from a raster drawing for iconizer `view_set_outline` (cropped, oriented pixels).

Silhouette: threshold -> optional erase/fill -> dilate (close small gaps) -> flood fill from outside -> erode back
-> optional opening (removes specks, but also thin parts: use --open 0 for views with thin winglets/fins/struts)
-> Moore boundary trace of the first blob -> Douglas-Peucker, raising epsilon until under --target points.

Example (top view rotated one quarter clockwise, as view_orient quarterTurns=1):
  python3 raster_trace.py drawing-upload.png --crop 45,448,1086,879 --rotate 1 --out work/step2/top.json \
      --overlay work/step2/top_ov.png
Check the overlay, and compare the polygon area with the filled silhouette (printed) to catch hollow traces.
Moore tracing keeps only the first blob: join detached gear to the body with --fill polygons first.
"""
import argparse
import json
from PIL import Image, ImageDraw, ImageFilter


def silhouette(im, thr, dil, opn, erase=(), fill=()):
    w, h = im.size
    m = im.point(lambda v: 255 if v < thr else 0)
    d = ImageDraw.Draw(m)
    for r in erase:
        d.rectangle(r, fill=0)
    for poly in fill:
        d.polygon([tuple(p) for p in poly], fill=255)
    if dil:
        m = m.filter(ImageFilter.MaxFilter(2 * dil + 1))
    pad = Image.new('L', (w + 2, h + 2), 0)
    pad.paste(m, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128, thresh=0)
    inside = pad.point(lambda v: 0 if v == 128 else 255).crop((1, 1, w + 1, h + 1))
    if dil:
        inside = inside.filter(ImageFilter.MinFilter(2 * dil + 1))
    if opn:
        inside = inside.filter(ImageFilter.MinFilter(2 * opn + 1)).filter(ImageFilter.MaxFilter(2 * opn + 1))
    return inside


def contour(mask):
    w, h = mask.size
    px = mask.load()

    def on(x, y):
        return 0 <= x < w and 0 <= y < h and px[x, y] > 0
    start = next(((x, y) for y in range(h) for x in range(w) if on(x, y)), None)
    if start is None:
        raise SystemExit('empty silhouette')
    dirs = [(-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1)]
    pts = [start]; cur = start; back = 0
    while len(pts) < 200000:
        for i in range(8):
            k = (back + 1 + i) % 8
            nx, ny = cur[0] + dirs[k][0], cur[1] + dirs[k][1]
            if on(nx, ny):
                back = (k + 4) % 8; cur = (nx, ny); break
        else:
            break
        if cur == start and len(pts) > 2:
            break
        pts.append(cur)
    return pts


def dp(pts, eps):
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (ax, ay), (bx, by) = pts[a], pts[b]
        dx, dy = bx - ax, by - ay
        L = (dx * dx + dy * dy) ** .5 or 1
        best, bi = -1, a
        for i in range(a + 1, b):
            dist = abs(dy * (pts[i][0] - ax) - dx * (pts[i][1] - ay)) / L
            if dist > best:
                best, bi = dist, i
        if best > eps:
            keep[bi] = True; stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]


def area(p):
    return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('image')
    ap.add_argument('--crop', required=True, help='x,y,w,h in image pixels (same as view_set_crop)')
    ap.add_argument('--rotate', type=int, default=0, help='clockwise quarter turns, as view_orient')
    ap.add_argument('--thr', type=int, default=170, help='ink threshold (grey < thr is ink)')
    ap.add_argument('--dil', type=int, default=3, help='gap-closing radius px')
    ap.add_argument('--open', type=int, default=2, help='opening radius px (0 keeps thin parts)')
    ap.add_argument('--target', type=int, default=190, help='max points after simplification (iconizer halts over 220)')
    ap.add_argument('--erase', default='[]', help='JSON list of [x0,y0,x1,y1] rectangles (oriented crop px) to blank')
    ap.add_argument('--fill', default='[]', help='JSON list of polygons (oriented crop px) to fill as ink')
    ap.add_argument('--out', required=True, help='output JSON of [[x,y],...]')
    ap.add_argument('--overlay', help='optional PNG with the outline drawn over the crop')
    a = ap.parse_args()
    x, y, w, h = [float(v) for v in a.crop.split(',')]
    im = Image.open(a.image).convert('L').crop((int(x), int(y), int(x + w), int(y + h)))
    for _ in range(a.rotate % 4):
        im = im.transpose(Image.ROTATE_270)
    m = silhouette(im, a.thr, a.dil, a.open, json.loads(a.erase), json.loads(a.fill))
    pts = contour(m)
    half = len(pts) // 2; eps = 1.2
    while True:
        simp = dp(pts[:half + 1], eps)[:-1] + dp(pts[half:] + [pts[0]], eps)[:-1]
        if len(simp) <= a.target:
            break
        eps += 0.2
    out = [[int(px), int(py)] for px, py in simp]
    json.dump(out, open(a.out, 'w'))
    sil = sum(m.histogram()[1:])
    xs = [p[0] for p in out]; ys = [p[1] for p in out]
    print(f'points {len(out)} eps {eps:.1f} bbox {min(xs)},{min(ys)},{max(xs)},{max(ys)} size {im.size} '
          f'area ratio {area(out) / sil:.3f}')
    if a.overlay:
        ov = Image.merge('RGB', (im, im, im))
        ImageDraw.Draw(ov).line([tuple(p) for p in out] + [tuple(out[0])], fill=(255, 0, 0), width=2)
        ov.save(a.overlay)


if __name__ == '__main__':
    main()
