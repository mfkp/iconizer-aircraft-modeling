# Minimal GLB loader + orthographic flat-shaded rasteriser (pure Python) for close-up checks.
import json, struct, sys, math
from PIL import Image
def load(path):
    b = open(path, 'rb').read()
    jl = struct.unpack('<I', b[12:16])[0]; js = json.loads(b[20:20 + jl]); off = 20 + jl
    bl = struct.unpack('<I', b[off:off + 4])[0]; bin_ = b[off + 8:off + 8 + bl]
    def acc(i):
        a = js['accessors'][i]; bv = js['bufferViews'][a['bufferView']]
        o = bv.get('byteOffset', 0) + a.get('byteOffset', 0); n = a['count']
        comp = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        fmt = {5126: 'f', 5125: 'I', 5123: 'H', 5121: 'B'}[a['componentType']]
        sz = struct.calcsize(fmt); stride = bv.get('byteStride', sz * comp)
        return [struct.unpack_from('<' + fmt * comp, bin_, o + k * stride) for k in range(n)]
    def mat_of(node):
        m = [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]
        if 'matrix' in node: return node['matrix']
        t = node.get('translation', [0,0,0]); r = node.get('rotation', [0,0,0,1]); s = node.get('scale', [1,1,1])
        x,y,z,w = r
        R = [1-2*(y*y+z*z), 2*(x*y+z*w), 2*(x*z-y*w), 0, 2*(x*y-z*w), 1-2*(x*x+z*z), 2*(y*z+x*w), 0, 2*(x*z+y*w), 2*(y*z-x*w), 1-2*(x*x+y*y), 0]
        return [R[0]*s[0],R[1]*s[0],R[2]*s[0],0, R[4]*s[1],R[5]*s[1],R[6]*s[1],0, R[8]*s[2],R[9]*s[2],R[10]*s[2],0, t[0],t[1],t[2],1]
    def mul(a, b):
        return [sum(a[k*4+i]*0 for i in range(1)) for k in range(0)] or [sum(b[r*4+k]*a[k*4+c] for k in range(4)) if False else sum(a[k*4+c]*b[r*4+k] for k in range(4)) for r in range(4) for c in range(4)]
    tris = []
    def walk(ni, M):
        node = js['nodes'][ni]; L = mat_of(node); W = mul(M, L)
        if 'mesh' in node:
            for p in js['meshes'][node['mesh']]['primitives']:
                pos = acc(p['attributes']['POSITION'])
                pos = [(W[0]*x+W[4]*y+W[8]*z+W[12], W[1]*x+W[5]*y+W[9]*z+W[13], W[2]*x+W[6]*y+W[10]*z+W[14]) for x,y,z in pos]
                idx = [i[0] for i in acc(p['indices'])] if 'indices' in p else list(range(len(pos)))
                for k in range(0, len(idx), 3): tris.append((pos[idx[k]], pos[idx[k+1]], pos[idx[k+2]]))
        for c in node.get('children', []): walk(c, W)
    I = [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]
    for ni in js['scenes'][js.get('scene', 0)]['nodes']: walk(ni, I)
    return tris
def render(tris, view, box, px, out):
    # view: 'front' looks along -z (x right, y up); 'side' x->z; 'iso' custom; box = (u0,u1,v0,v1) metres in view coords
    def proj(p):
        x, y, z = p
        if view == 'front': return (x, y, z)
        if view == 'rear': return (-x, y, -z)
        if view == 'below': return (x, -z, -y)
        if view == 'side': return (z, y, -x)
        if view.startswith('rot'):
            yaw, pitch = [math.radians(float(a)) for a in view[3:].split(',')]
            x1 = x*math.cos(yaw) + z*math.sin(yaw); z1 = -x*math.sin(yaw) + z*math.cos(yaw)
            y2 = y*math.cos(pitch) - z1*math.sin(pitch); z2 = y*math.sin(pitch) + z1*math.cos(pitch)
            return (x1, y2, z2)
    u0, u1, v0, v1 = box; W = int((u1-u0)*px); H = int((v1-v0)*px)
    zb = [[-1e9]*W for _ in range(H)]; img = Image.new('RGB', (W, H), (20, 12, 40)); P = img.load()
    L = (0.3, 0.6, 0.75); n_ = math.sqrt(sum(c*c for c in L)); L = tuple(c/n_ for c in L)
    for t in tris:
        a, b, c = [proj(p) for p in t]
        ux = [(q[0]-u0)*px for q in (a,b,c)]; vy = [(v1-q[1])*px for q in (a,b,c)]
        if max(ux) < 0 or min(ux) >= W or max(vy) < 0 or min(vy) >= H: continue
        e1 = [b[i]-a[i] for i in range(3)]; e2 = [c[i]-a[i] for i in range(3)]
        nx = e1[1]*e2[2]-e1[2]*e2[1]; ny = e1[2]*e2[0]-e1[0]*e2[2]; nz = e1[0]*e2[1]-e1[1]*e2[0]
        nn = math.sqrt(nx*nx+ny*ny+nz*nz) or 1; sh = abs(nx*L[0]+ny*L[1]+nz*L[2])/nn
        col = (int(60+150*sh), int(140+100*sh), int(140+100*sh))
        x0, x1 = max(0, int(min(ux))), min(W-1, int(max(ux))+1); y0, y1 = max(0, int(min(vy))), min(H-1, int(max(vy))+1)
        d = (vy[1]-vy[2])*(ux[0]-ux[2]) + (ux[2]-ux[1])*(vy[0]-vy[2])
        if abs(d) < 1e-12: continue
        for yy in range(y0, y1+1):
            for xx in range(x0, x1+1):
                l1 = ((vy[1]-vy[2])*(xx+.5-ux[2]) + (ux[2]-ux[1])*(yy+.5-vy[2]))/d
                l2 = ((vy[2]-vy[0])*(xx+.5-ux[2]) + (ux[0]-ux[2])*(yy+.5-vy[2]))/d
                l3 = 1-l1-l2
                if l1 < 0 or l2 < 0 or l3 < 0: continue
                z = l1*a[2]+l2*b[2]+l3*c[2]
                if z > zb[yy][xx]: zb[yy][xx] = z; P[xx, yy] = col
    img.save(out)
if __name__ == '__main__':
    tris = load(sys.argv[1]); print(len(tris))
    xs=[p[0] for t in tris for p in t]; ys=[p[1] for t in tris for p in t]; zs=[p[2] for t in tris for p in t]
    print('x',min(xs),max(xs),'y',min(ys),max(ys),'z',min(zs),max(zs))
