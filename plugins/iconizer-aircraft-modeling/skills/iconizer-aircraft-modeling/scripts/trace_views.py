#!/usr/bin/env python3
"""Trace clean silhouettes from a model's CAD geometry for iconizer.

Run boeing_3views.py render first. Crops are the same rectangles given to
view_set_crop, in drawing-clean.png pixels:

  trace_views.py B38M --top 1400,10,2600,1400 --side 1400,1900,2650,450 \
      --front 20,1900,1750,450 --turn top=1 --drop-below 0.0

Options:
  --turn top=1        Clockwise quarter turns, matching view_orient.
  --flip side         Mirror a view left to right, matching view_orient's flip.
  --eps top=2.2       Point spacing tolerance for a view (default 1.5).
  --drop-x-above U    Ignore segments reaching past this drawing X in drawing units.
  --drop-below U      Ignore segments reaching below this drawing Y.
  --drop-long-flat L  Ignore near-horizontal lines over L drawing units in the
                      lowest 15% of a view (ground lines, which may slope by up
                      to about 1.7 degrees). 0 turns this off.
  --erase side=x,y,w,h  Blank a rectangle in one view, in cropped pixels after any
                      turn. Repeatable. Use it for centre lines, stray marks and
                      deployed airstairs. --drop-below and --drop-x-above apply
                      to every view, so prefer this.
  --gap N             Pixels of line thickening used to close gaps (default 7).

Writes <folder>/trace/: lines_<view>.png to read coordinates from, sil_<view>.png,
and outlines.json with points in cropped pixels, ready for view_set_outline.
It also prints each outline's bounding box and suggested centre line.
"""
import argparse
import json
import os
import math
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(os.environ.get('ICONIZER_WORKSPACE') or os.getcwd()).resolve()  # the user's aircraft workspace (one folder per ICAO type)
VIEWS = ('top', 'side', 'front')


def rdp(points, eps):
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = points[a]
        bx, by = points[b]
        dx, dy = bx - ax, by - ay
        length = math.hypot(dx, dy) or 1
        far, index = 0, None
        for i in range(a + 1, b):
            d = abs((points[i][0] - ax) * dy - (points[i][1] - ay) * dx) / length
            if d > far:
                far, index = d, i
        if index is not None and far > eps:
            keep[index] = True
            stack += [(a, index), (index, b)]
    return [p for p, k in zip(points, keep) if k]


def contour(mask):
    next_point = defaultdict(list)
    for x, y in mask:
        if (x, y - 1) not in mask:
            next_point[(x, y)].append((x + 1, y))
        if (x + 1, y) not in mask:
            next_point[(x + 1, y)].append((x + 1, y + 1))
        if (x, y + 1) not in mask:
            next_point[(x + 1, y + 1)].append((x, y + 1))
        if (x - 1, y) not in mask:
            next_point[(x, y + 1)].append((x, y))
    loops = []
    while next_point:
        start = next(iter(next_point))
        loop = [start]
        current = next_point[start].pop()
        if not next_point[start]:
            del next_point[start]
        while current != start:
            loop.append(current)
            step = next_point[current].pop()
            if not next_point[current]:
                del next_point[current]
            current = step
        loops.append(loop)
    return max(loops, key=len)


def largest_component(mask):
    seen, best = set(), []
    for start in mask:
        if start in seen:
            continue
        seen.add(start)
        stack, component = [start], []
        while stack:
            x, y = stack.pop()
            component.append((x, y))
            for near in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if near in mask and near not in seen:
                    seen.add(near)
                    stack.append(near)
        if len(component) > len(best):
            best = component
    return set(best)


def pairs(items):
    return dict((key, value) for key, value in (item.split('=') for item in items or []))


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('folder')
    for view in VIEWS:
        parser.add_argument(f'--{view}', required=True, help='crop x,y,w,h')
    parser.add_argument('--turn', action='append')
    parser.add_argument('--flip', action='append', default=[])
    parser.add_argument('--eps', action='append')
    parser.add_argument('--drop-x-above', type=float)
    parser.add_argument('--drop-below', type=float)
    parser.add_argument('--drop-long-flat', type=float, default=0)
    parser.add_argument('--erase', action='append')
    parser.add_argument('--gap', type=int, default=7)
    args = parser.parse_args()

    folder = ROOT / args.folder
    info = json.loads((folder / 'drawing.json').read_text())
    x0, x1, y0, y1 = info['extents']
    scale = info['pixelsPerUnit']
    margin = 40
    to_pixels = lambda x, y: ((x - x0) * scale + margin, (y1 - y) * scale + margin)
    segments = []
    for ax, ay, bx, by in json.loads((folder / 'segments.json').read_text()):
        if args.drop_below is not None and min(ay, by) < args.drop_below:
            continue
        if args.drop_x_above is not None and max(ax, bx) > args.drop_x_above:
            continue
        segments.append((ax, ay, bx, by))

    turns = {k: int(v) for k, v in pairs(args.turn).items()}
    tolerances = {k: float(v) for k, v in pairs(args.eps).items()}
    output = folder / 'trace'
    output.mkdir(exist_ok=True)
    outlines = {}
    for view in VIEWS:
        x, y, w, h = [int(v) for v in getattr(args, view).split(',')]
        image = Image.new('L', (w, h), 255)
        pen = ImageDraw.Draw(image)
        floor = y + h * 0.85
        for ax, ay, bx, by in segments:
            a, b = to_pixels(ax, ay), to_pixels(bx, by)
            run, rise = abs(ax - bx), abs(ay - by)
            flat = run > args.drop_long_flat > 0 and rise <= run * 0.03  # allows sloped lines
            if flat and a[1] > floor:
                continue
            pen.line([(a[0] - x, a[1] - y), (b[0] - x, b[1] - y)], fill=0, width=3)
        for _ in range(turns.get(view, 0)):
            image = image.transpose(Image.ROTATE_270)
        if view in args.flip:
            image = image.transpose(Image.FLIP_LEFT_RIGHT)
        for spec in args.erase or []:
            target, box = spec.split('=')
            if target == view:
                ex, ey, ew, eh = [int(v) for v in box.split(',')]
                ImageDraw.Draw(image).rectangle([ex, ey, ex + ew, ey + eh], fill=255)
        image.save(output / f'lines_{view}.png')

        thick = image.filter(ImageFilter.MinFilter(args.gap))
        w2, h2 = thick.size
        padded = Image.new('L', (w2 + 2, h2 + 2), 255)
        padded.paste(thick, (1, 1))
        ImageDraw.floodfill(padded, (0, 0), 128, thresh=100)
        filled = padded.crop((1, 1, w2 + 1, h2 + 1)).point(lambda v: 0 if v == 128 else 255)
        filled = filled.filter(ImageFilter.MinFilter(args.gap))
        filled.save(output / f'sil_{view}.png')

        data = filled.load()
        mask = {(i, j) for j in range(h2) for i in range(w2) if data[i, j] > 128}
        body = largest_component(mask)
        loop = contour(body)
        first = min(range(len(loop)), key=lambda k: loop[k])
        loop = loop[first:] + loop[:first]
        last = max(range(len(loop)), key=lambda k: loop[k])
        eps = tolerances.get(view, 1.5)
        points = rdp(loop[:last + 1], eps)[:-1] + rdp(loop[last:] + [loop[0]], eps)[:-1]
        outlines[view] = points
        if len(points) >= 200:
            print(f'WARNING: {view} has {len(points)} points. A build halts the session above '
                  f'220, so raise --eps {view}=... before calling view_set_outline.')
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        print(f'{view}: size {w2}x{h2} bbox x {min(xs)}-{max(xs)} y {min(ys)}-{max(ys)} '
              f'centre x {(min(xs) + max(xs)) / 2} points {len(points)} '
              f'area {len(body)} of filled {len(mask)}')
    (output / 'outlines.json').write_text(json.dumps(outlines, separators=(',', ':')))


if __name__ == '__main__':
    main()
