# Slice triangles with the plane z = z0; returns segments in (x, y) model metres.
def slice_z(tris, z0):
    segs = []
    for t in tris:
        pts = []
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            da, db = a[2] - z0, b[2] - z0
            if (da < 0) != (db < 0):
                f = da / (da - db); pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
        if len(pts) == 2: segs.append(pts)
    return segs
