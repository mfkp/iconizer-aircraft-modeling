#!/usr/bin/env python3
"""Prepare Boeing 3-view CAD drawings for iconizer.

Stages (run in order, or use `all`). Each stage skips work already done:

  list      Scrape Boeing's page, match each download to an ICAO type, and report.
  download  Download each zip and extract only its drawing into <ICAO>[-VARIANT]/.
  render    Use CADCraft to export the geometry, then draw a clean PNG for upload.
            Also saves segments.json, which trace_views.py uses.
  photos    Fetch freely licensed reference photos from Wikimedia Commons.

Options:
  --only B738,B789   Limit to these folders.
  --force            Redo work that already exists.

See AGENTS.md for how these outputs feed the iconizer workflow.
"""
import argparse
import glob
import html
import json
import math
import os
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(os.environ.get('ICONIZER_WORKSPACE') or os.getcwd()).resolve()  # the user's aircraft workspace (one folder per ICAO type)
PAGE = 'https://www.boeing.com/commercial/airports/3-view'
HOST = 'https://www.boeing.com'
DATABASE = 'https://iconizer.plens.win/data/aircraft-data.json'
COMMONS = 'https://commons.wikimedia.org/w/api.php'
USER_AGENT = 'iconizer-aircraft-modeling/1.0 (aircraft icon reference script)'
DELAY_SECONDS = 1.5
PHOTO_DELAY_SECONDS = 6
PORT = 47622
PNG_WIDTH = 4096
PHOTOS_PER_MODEL = 3
COMPLETED = ROOT / '_completed'  # submitted models are moved here

# Download file name (lower case) -> (ICAO type, variant or None).
# Variants use letters, numbers and single dashes, as iconizer requires.
# None for the ICAO type means no master list row exists, so it is skipped.
CATALOG = {
    '7878.zip': ('B788', None), '7879.zip': ('B789', None), '78710.zip': ('B78X', None),
    '7772.zip': ('B772', None), '7772lr.zip': ('B77L', None), '7773.zip': ('B773', None),
    '7773er.zip': ('B77W', None), '777f.zip': ('B77L', 'FREIGHTER'),
    '777-8f.zip': ('B778', 'FREIGHTER'), '7779.zip': ('B779', None),
    '7672.zip': ('B762', None), '7673.zip': ('B763', None),
    '7673w.zip': ('B763', 'WINGLETS'), '7674.zip': ('B764', None),
    '7572.zip': ('B752', None), '7572w.zip': ('B752', 'WINGLETS'), '7573.zip': ('B753', None),
    '7472.zip': ('B742', None), '7473.zip': ('B743', None), '7474.zip': ('B744', None),
    '747sp.zip': ('B74S', None), '7478f.zip': ('B748', 'FREIGHTER'), '7478p.zip': ('B748', None),
    '7372.zip': ('B732', None), '7373.zip': ('B733', None), '7373w.zip': ('B733', 'WINGLETS'),
    '7374.zip': ('B734', None), '7375.zip': ('B735', None), '7376.zip': ('B736', None),
    '7377.zip': ('B737', None), '7377w.zip': ('B737', 'WINGLETS'),
    '7378.zip': ('B738', None), '7378w.zip': ('B738', 'WINGLETS'),
    '7379.zip': ('B739', None), '7379w.zip': ('B739', 'WINGLETS'),
    '737_max7.zip': ('B37M', None), '737_max8.zip': ('B38M', None),
    '737_max9.zip': ('B39M', None), '737_max10.zip': ('B3XM', None),
    '7271p.zip': ('B721', None), '7272.zip': ('B722', None), '717.zip': ('B712', None),
    '707120b.zip': ('B701', None), '707320p.zip': ('B703', None),
    'bbj.zip': ('B737', 'BBJ'), 'bbj2.zip': ('B738', 'BBJ2'), 'bbj3.zip': ('B739', 'BBJ3'),
    'md11.zip': ('MD11', None), 'md90.zip': ('MD90', None), 'md81p.zip': ('MD82', None),
    'md87.zip': ('MD87', None), 'dc1010.zip': ('DC10', '10'), 'dc1030.zip': ('DC10', '30'),
    'dc915.zip': ('DC91', None), 'dc921.zip': ('DC92', None), 'dc932.zip': ('DC93', None),
    'dc941.zip': ('DC94', None), 'dc951.zip': ('DC95', None),
    'dc843.zip': (None, None), 'dc855.zip': ('DC85', None),
    'dc862.zip': ('DC86', None), 'dc873.zip': ('DC87', None),
}

# Search terms for models whose database name is ambiguous on Commons.
PHOTO_SEARCH = {'BBJ': 'Boeing Business Jet', 'BBJ2': 'Boeing Business Jet',
                'BBJ3': 'Boeing Business Jet', 'FREIGHTER': 'Freighter'}


def fetch(url, timeout=60, retries=3):
    """Fetch a URL, waiting as asked if the server rate-limits us."""
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as reply:
                return reply.read()
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == retries:
                raise
            wait = int(error.headers.get('Retry-After') or 60 * (attempt + 1))
            print(f'  rate limited, waiting {wait}s', flush=True)
            time.sleep(wait)


def cad_files(folder):
    """Return drawings in a folder, whatever the case of their extension."""
    return sorted(p for p in folder.iterdir() if p.suffix.lower() in ('.dwg', '.dxf'))


def catalogue():
    """Return one entry per unique download, with its database row."""
    page = fetch(PAGE).decode('utf8', 'ignore')
    rows = json.loads(fetch(DATABASE))['rows']
    by_id = {row['id']: row for row in rows}
    entries, seen = [], set()
    links = r'<a[^>]+href="([^"]+\.(?:zip|dwg|dxf))"[^>]*>(.*?)</a>'
    for href, label in re.findall(links, page, re.S | re.I):
        name = href.rsplit('/', 1)[-1].lower()
        if name in seen:
            continue
        seen.add(name)
        label = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', label))).strip()
        icao, variant = CATALOG.get(name, (None, None))
        row = by_id.get(icao)
        problem = None
        if name not in CATALOG:
            problem = 'new download: add it to CATALOG'
        elif icao is None:
            problem = 'no master list row'
        elif row is None:
            problem = f'{icao} is not in the database'
        folder = f'{icao}-{variant}' if icao and variant else icao
        entries.append({'file': name, 'url': urllib.parse.urljoin(HOST, href), 'label': label,
                        'icao': icao, 'variant': variant, 'folder': folder,
                        'row': row, 'problem': problem})
    return entries


def is_completed(folder):
    return (COMPLETED / folder).exists()


def selected(entries, only):
    wanted = set(only.split(',')) if only else None
    return [e for e in entries if e['folder'] and not e['problem']
            and not is_completed(e['folder'])
            and (wanted is None or e['folder'] in wanted)]


def stage_list(entries, args):
    for e in entries:
        row = e['row'] or {}
        size = ' x '.join(str(row.get(k, '?')) for k in ('length', 'wingspan', 'height'))
        state = e['problem'] or ('done' if is_completed(e['folder']) else 'ready')
        print(f"{e['label']:<28} {e['file']:<16} {str(e['folder']):<16} {size:<20} {state}")
    print(f"\n{len(entries)} downloads, {len(selected(entries, None))} to process")


def stage_download(entries, args):
    for e in selected(entries, args.only):
        folder = ROOT / e['folder']
        folder.mkdir(exist_ok=True)
        if not args.force and cad_files(folder):
            continue
        archive = folder / e['file']
        print('download', e['folder'], e['label'], flush=True)
        try:
            archive.write_bytes(fetch(e['url']))
            with zipfile.ZipFile(archive) as bundle:
                for item in bundle.infolist():
                    base = os.path.basename(item.filename)
                    # Keep drawings only, and use the base name to stay inside the folder.
                    if base and base.lower().endswith(('.dwg', '.dxf', '.pdf')):
                        (folder / base).write_bytes(bundle.read(item))
            archive.unlink()
        except Exception as error:
            print('  failed:', error, flush=True)
        time.sleep(DELAY_SECONDS)


def find_cadcraft():
    found = sorted(glob.glob(str(Path.home() / 'Applications' / 'cadcraft-*.AppImage')))
    if not found:
        sys.exit('CADCraft AppImage not found in ~/Applications')
    return found[-1]


class CadCraft:
    """Minimal client for CADCraft's local control server."""

    def __enter__(self):
        token_file = Path(f'/run/user/{os.getuid()}/cadcraft-control-{PORT}.token')
        self.process = subprocess.Popen([find_cadcraft(), '--control', str(PORT)],
                                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(60):
            if token_file.exists():
                try:
                    socket.create_connection(('127.0.0.1', PORT), timeout=1).close()
                    self.token = token_file.read_text().strip()
                    return self
                except OSError:
                    pass
            time.sleep(0.5)
        self.process.terminate()
        sys.exit('CADCraft control server did not start')

    def __exit__(self, *_):
        try:
            self.call('app.quit')
        except Exception:
            self.process.terminate()

    def call(self, method, **params):
        with socket.create_connection(('127.0.0.1', PORT), timeout=10) as link:
            message = {'method': method, 'token': self.token, 'id': 1, 'params': params}
            link.sendall((json.dumps(message) + '\n').encode())
            link.settimeout(60)
            data = b''
            while not data.endswith(b'\n'):
                chunk = link.recv(1 << 22)
                if not chunk:
                    break
                data += chunk
        reply = json.loads(data)
        if not reply.get('ok'):
            raise RuntimeError(reply.get('error'))
        return reply.get('result')


def arc_points(cx, cy, radius, start, end):
    if end <= start:
        end += 2 * math.pi
    steps = max(8, int((end - start) / 0.12))
    return [(cx + radius * math.cos(start + (end - start) * i / steps),
             cy + radius * math.sin(start + (end - start) * i / steps)) for i in range(steps + 1)]


def polyline_segments(geometry):
    vertices = geometry.get('vertices') or []
    count = len(vertices)
    for i in range(count if geometry.get('closed') else count - 1):
        a, b = vertices[i]['p'], vertices[(i + 1) % count]['p']
        bulge = vertices[i].get('bulge') or 0
        if abs(bulge) < 1e-9:
            yield (a['x'], a['y']), (b['x'], b['y'])
            continue
        angle = 4 * math.atan(bulge)
        dx, dy = b['x'] - a['x'], b['y'] - a['y']
        chord = math.hypot(dx, dy)
        if chord < 1e-12:
            continue
        radius = chord / (2 * math.sin(angle / 2))
        offset = radius * math.cos(angle / 2)
        cx = (a['x'] + b['x']) / 2 - offset * dy / chord
        cy = (a['y'] + b['y']) / 2 + offset * dx / chord
        first = math.atan2(a['y'] - cy, a['x'] - cx)
        steps = max(4, int(abs(angle) / 0.15))
        last = (a['x'], a['y'])
        for j in range(1, steps + 1):
            t = first + angle * j / steps
            point = (cx + abs(radius) * math.cos(t), cy + abs(radius) * math.sin(t))
            yield last, point
            last = point


def ellipse_points(geometry):
    centre, major = geometry['center'], geometry['major']
    ratio = geometry.get('ratio', 1.0)
    start, end = geometry.get('start', 0.0), geometry.get('end', 2 * math.pi)
    if end <= start:
        end += 2 * math.pi
    steps = max(8, int((end - start) / 0.12))
    points = []
    for i in range(steps + 1):
        t = start + (end - start) * i / steps
        a, b = math.cos(t), math.sin(t) * ratio
        points.append((centre['x'] + a * major['x'] - b * major['y'],
                       centre['y'] + a * major['y'] + b * major['x']))
    return points


def spline_points(geometry, steps_per_span=8):
    """Evaluate a B-spline with de Boor's algorithm, using its stored knots."""
    control = [(p['x'], p['y']) for p in geometry.get('control') or []]
    knots = geometry.get('knots') or []
    degree = geometry.get('degree') or 3
    weights = geometry.get('weights') or [1.0] * len(control)
    if len(control) < 2 or len(knots) < len(control) + degree + 1:
        return control
    spans = [i for i in range(degree, len(control)) if knots[i + 1] > knots[i]]
    points = []
    for span in spans:
        for step in range(steps_per_span + 1):
            u = knots[span] + (knots[span + 1] - knots[span]) * step / steps_per_span
            d = [(control[j][0] * weights[j], control[j][1] * weights[j], weights[j])
                 for j in range(span - degree, span + 1)]
            for r in range(1, degree + 1):
                for j in range(degree, r - 1, -1):
                    i = j + span - degree
                    a = (u - knots[i]) / (knots[i + degree - r + 1] - knots[i])
                    d[j] = tuple((1 - a) * d[j - 1][k] + a * d[j][k] for k in range(3))
            points.append((d[degree][0] / d[degree][2], d[degree][1] / d[degree][2]))
    return points


def annotation_layers_in(entities):
    """Find layers holding annotations and little else.

    Older drawings keep dimensions and text on their own layer, sometimes flattened
    into plain lines. Newer ones put everything on one layer, so a layer is only
    dropped when it also holds under 5% of the geometry.
    """
    geometry_types = {'Line', 'Polyline', 'Arc', 'Circle', 'Spline'}
    per_layer = {}
    for entity in entities:
        if entity['type'] in geometry_types:
            per_layer[entity.get('layer')] = per_layer.get(entity.get('layer'), 0) + 1
    total = sum(per_layer.values()) or 1
    layers = {e.get('layer') for e in entities if e['type'] in ('Dimension', 'Text', 'MText')
              and per_layer.get(e.get('layer'), 0) < total * 0.05}
    return layers | {'Defpoints'}


def segments_from(entities):
    """Return drawing segments and the annotation text, leaving annotations out."""
    annotation_types = {'Dimension', 'Text', 'MText', '2D Solid', 'Point'}
    annotation_layers = annotation_layers_in(entities)
    segments, notes = [], []
    for entity in entities:
        kind, geometry = entity['type'], entity.get('geometry') or {}
        if kind == 'Dimension':
            notes.append(geometry.get('text') or str(geometry.get('measurement')))
        elif kind in ('Text', 'MText'):
            notes.append(geometry.get('value') or geometry.get('contents'))
        if kind in annotation_types or entity.get('layer') in annotation_layers:
            continue
        if kind == 'Line':
            a, b = geometry['a'], geometry['b']
            segments.append(((a['x'], a['y']), (b['x'], b['y'])))
        elif kind == 'Polyline':
            segments.extend(polyline_segments(geometry))
        elif kind in ('Arc', 'Circle'):
            centre = geometry['center']
            start, end = geometry.get('start', 0.0), geometry.get('end', 2 * math.pi)
            points = arc_points(centre['x'], centre['y'], geometry['radius'], start, end)
            segments.extend(zip(points, points[1:]))
        elif kind == 'Spline':
            points = spline_points(geometry)
            segments.extend(zip(points, points[1:]))
        elif kind == 'Ellipse':
            points = ellipse_points(geometry)
            segments.extend(zip(points, points[1:]))
    return segments, [n for n in notes if n]


def draw_png(segments, path):
    from PIL import Image, ImageDraw
    xs = [p[0] for s in segments for p in s]
    ys = [p[1] for s in segments for p in s]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    margin, scale_up = 40, 2
    scale = (PNG_WIDTH - 2 * margin) / (x1 - x0)
    height = int((y1 - y0) * scale) + 2 * margin
    image = Image.new('L', (PNG_WIDTH * scale_up, height * scale_up), 255)
    pen = ImageDraw.Draw(image)
    to_pixels = lambda p: (((p[0] - x0) * scale + margin) * scale_up,
                           ((y1 - p[1]) * scale + margin) * scale_up)
    for a, b in segments:
        pen.line([to_pixels(a), to_pixels(b)], fill=0, width=3)
    image.resize((PNG_WIDTH, height), Image.LANCZOS).convert('RGB').save(path, optimize=True)
    return {'width': PNG_WIDTH, 'height': height, 'pixelsPerUnit': scale,
            'extents': [x0, x1, y0, y1]}


def stage_render(entries, args):
    work = []
    for e in selected(entries, args.only):
        folder = ROOT / e['folder']
        drawings = cad_files(folder) if folder.exists() else []
        if drawings and (args.force or not (folder / 'drawing-clean.png').exists()):
            work.append((e, drawings[0]))
    if not work:
        return
    with CadCraft() as cad:
        for e, drawing in work:
            print('render', e['folder'], drawing.name, flush=True)
            try:
                cad.call('app.open', path=str(drawing))
                time.sleep(1)
                # Some drawings keep each view inside a block. Expand them in memory.
                # The drawing is never saved, so the file on disk stays as supplied.
                for _ in range(8):
                    result = cad.call('drawing.inspect', entities=True, limit=200000)
                    blocks = [x['handle'] for x in result['entities']
                              if x['type'] == 'Block Reference']
                    if not blocks:
                        break
                    expanded = cad.call('engine.execute', command='burst',
                                        params={'handles': blocks})
                    if not expanded.get('handles'):
                        break  # only empty blocks, such as render settings, remain
                segments, notes = segments_from(result['entities'])
                info = draw_png(segments, drawing.parent / 'drawing-clean.png')
                info.update({'source': drawing.name, 'label': e['label'], 'notes': notes,
                             'counts': result.get('counts')})
                (drawing.parent / 'drawing.json').write_text(json.dumps(info, indent=2))
                rounded = [[round(v, 4) for point in pair for v in point] for pair in segments]
                (drawing.parent / 'segments.json').write_text(json.dumps(rounded))
            except Exception as error:
                print('  failed:', error, flush=True)


def commons_photos(query, limit):
    parameters = {
        'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6,
        'gsrsearch': f'{query} filetype:bitmap', 'gsrlimit': 30, 'prop': 'imageinfo',
        'iiprop': 'url|extmetadata|size', 'iiurlwidth': 1280,
    }
    reply = json.loads(fetch(f'{COMMONS}?{urllib.parse.urlencode(parameters)}'))
    results = []
    for page in (reply.get('query') or {}).get('pages', {}).values():
        info = (page.get('imageinfo') or [{}])[0]
        meta = info.get('extmetadata') or {}
        licence = (meta.get('LicenseShortName') or {}).get('value', '')
        allowed = licence.startswith(('CC BY', 'CC0', 'Public domain'))
        if allowed and info.get('width', 0) >= 1200 and 'thumburl' in info:
            artist = re.sub(r'<[^>]+>', '', (meta.get('Artist') or {}).get('value', '')).strip()
            results.append({'title': page['title'], 'url': info['thumburl'],
                            'page': info.get('descriptionurl'), 'licence': licence,
                            'artist': artist, 'rank': page.get('index', 999)})
    return sorted(results, key=lambda r: r['rank'])[:limit]


def stage_photos(entries, args):
    for e in selected(entries, args.only):
        folder = ROOT / e['folder']
        credits_file = folder / 'photo-credits.json'
        if not folder.exists() or (credits_file.exists() and not args.force):
            continue
        name = re.sub(r'\s+', ' ', (e['row'] or {}).get('name') or e['label']).replace('\xa0', ' ')
        extra = PHOTO_SEARCH.get(e['variant'] or '', '')
        query = extra if e['variant'] in ('BBJ', 'BBJ2', 'BBJ3') else f'{name} {extra}'.strip()
        query = f'Boeing {query}' if query[0].isdigit() else query
        print('photos', e['folder'], query, flush=True)
        credits = []
        try:
            for number, photo in enumerate(commons_photos(query, PHOTOS_PER_MODEL), 1):
                target = folder / f'reference{number}.jpg'
                target.write_bytes(fetch(photo['url']))
                photo['file'] = target.name
                credits.append(photo)
                time.sleep(PHOTO_DELAY_SECONDS)
            credits_file.write_text(json.dumps(credits, indent=2))
        except Exception as error:
            print('  failed:', error, flush=True)
        time.sleep(PHOTO_DELAY_SECONDS)


STAGES = {'list': stage_list, 'download': stage_download,
          'render': stage_render, 'photos': stage_photos}


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('stage', choices=[*STAGES, 'all'])
    parser.add_argument('--only', help='comma-separated folder names')
    parser.add_argument('--force', action='store_true', help='redo existing work')
    args = parser.parse_args()
    entries = catalogue()
    for name in (STAGES if args.stage == 'all' else [args.stage]):
        STAGES[name](entries, args)


if __name__ == '__main__':
    main()
