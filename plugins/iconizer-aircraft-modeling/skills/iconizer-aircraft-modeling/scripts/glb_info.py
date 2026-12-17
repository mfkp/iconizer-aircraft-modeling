#!/usr/bin/env python3
"""Read a GLB and print bytes, triangles, bounds (x span, y height, z length) and node names.

Use it to verify a published model: download the live GLB linked from https://adsb.win/aircraft/models/<ICAO>
(cdn.adsb.win/glb/<ICAO>/...) and compare with the session's last build (glbBytes, triangles, bounds).
Usage: python3 -I glb_info.py model.glb
"""
import json
import struct
import sys


def info(path):
    b = open(path, 'rb').read()
    magic, _ver, _length = struct.unpack('<4sII', b[:12])
    if magic != b'glTF':
        raise SystemExit('not a GLB file')
    cl = struct.unpack('<I', b[12:16])[0]
    js = json.loads(b[20:20 + cl])
    tri = 0; mn = [1e9] * 3; mx = [-1e9] * 3
    for m in js.get('meshes', []):
        for p in m['primitives']:
            a = js['accessors'][p['attributes']['POSITION']]
            if 'min' in a:
                mn = [min(x, y) for x, y in zip(mn, a['min'])]
                mx = [max(x, y) for x, y in zip(mx, a['max'])]
            tri += (js['accessors'][p['indices']]['count'] if 'indices' in p else a['count']) // 3
    return {'bytes': len(b), 'triangles': tri, 'bounds_xyz_m': [round(x - y, 3) for x, y in zip(mx, mn)],
            'nodes': [n.get('name') for n in js.get('nodes', [])], 'generator': js.get('asset', {}).get('generator')}


if __name__ == '__main__':
    print(json.dumps(info(sys.argv[1]), indent=1))
