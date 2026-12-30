"""Drawing kit: layered shapes become a flat map of numbered regions."""
import json
import math
import random

from shapely import affinity, make_valid, set_precision
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polylabel, unary_union

SIZE = 1000
MIN_RADIUS = 5.0   # Smaller parts are merged into a neighbour
MAX_COLORS = 24
MIN_COLOR_DISTANCE = 7
FRAME = box(0, 0, SIZE, SIZE)


# ---------- Geometry ----------

def spline(pts, closed=True, steps=10):
    """Catmull-Rom curve through the points."""
    n = len(pts)
    out = []
    for i in range(n if closed else n - 1):
        if closed:
            p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        else:
            p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        for s in range(steps):
            t = s / steps
            out.append(tuple(
                .5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                      + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def clean(g):
    """Valid polygons only."""
    if not g.is_valid:
        g = make_valid(g)
    if g.geom_type == 'GeometryCollection':
        g = unary_union([p for p in g.geoms if p.geom_type in ('Polygon', 'MultiPolygon')])
    return g


def blob(*pts):
    return clean(Polygon(spline(pts)))


def poly(*pts):
    return clean(Polygon(pts))


def ell(x, y, rx, ry=None, rot=0):
    g = affinity.scale(Point(x, y).buffer(1, 32), rx, ry or rx, origin=(x, y))
    return affinity.rotate(g, rot, origin=(x, y)) if rot else g


def rect(x, y, w, h, r=0):
    return box(x + r, y + r, x + w - r, y + h - r).buffer(r) if r else box(x, y, x + w, y + h)


def stroke(pts, w, w2=None, smooth=True):
    """Ribbon along a curve, optionally tapering to w2."""
    line = spline(pts, False) if smooth and len(pts) > 2 else list(pts)
    if w2 is None:
        return LineString(line).buffer(w / 2)
    left, right = [], []
    n = len(line)
    for i, (x, y) in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, n - 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        h = (w + (w2 - w) * i / (n - 1)) / 2
        left.append((x + nx * h, y + ny * h))
        right.append((x - nx * h, y - ny * h))
    return clean(Polygon(left + right[::-1]))


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def petal(cx, cy, length, width, deg, tip=.5, start=0):
    """Petal from the centre outwards; tip 0 = pointed, 1 = blunt."""
    w = width / 2
    p = [(start, 0), (length * .3, w * .72), (length * .65, w), (length * .9, w * (.35 + .4 * tip)), (length, 0),
         (length * .9, -w * (.35 + .4 * tip)), (length * .65, -w), (length * .3, -w * .72)]
    if tip == 0:
        half = spline([(start, 0), (length * .28, w * .8), (length * .6, w * .85), (length, 0)], False)
        g = Polygon(half + [(x, -y) for x, y in half[::-1]][1:-1])
    else:
        g = Polygon(spline(p))
    return affinity.translate(affinity.rotate(clean(g), deg, origin=(0, 0)), cx, cy)


def star(cx, cy, r1, r2, n, rot=-90):
    return poly(*[polar(cx, cy, r1 if i % 2 == 0 else r2, rot + i * 180 / n) for i in range(2 * n)])


def ring_part(cx, cy, r1, r2, a1, a2):
    k = max(3, int((a2 - a1) / 4))
    arc = [a1 + (a2 - a1) * i / k for i in range(k + 1)]
    return poly(*([polar(cx, cy, r2, a) for a in arc] + [polar(cx, cy, r1, a) for a in arc[::-1]]))


def cloud_shape(x, y, w):
    r = w / 6
    return unary_union([ell(x - 2 * r, y, r * 1.1, r * .85), ell(x - .8 * r, y - .8 * r, r * 1.25), ell(x + .8 * r, y - .45 * r, r * 1.1),
                        ell(x + 2.1 * r, y + .1 * r, r, r * .75), rect(x - 2.4 * r, y - .1 * r, 4.8 * r, r * .9, r * .4)])


def mirror(g, x=500):
    return affinity.scale(g, -1, 1, origin=(x, 0))


# ---------- Scene ----------

class Scene:
    def __init__(self, id, title, category, bg, seed=1):
        self.id, self.title, self.category = id, title, category
        self.rnd = random.Random(seed)
        self.items = []
        self.add(FRAME, bg)

    def add(self, g, color, ink=()):
        """Ink lines belong to the shape and disappear where the shape is covered."""
        if not g.is_empty:
            self.items.append((g, color, [LineString(l) if isinstance(l, (list, tuple)) else l for l in ink]))
        return g

    def line(self, pts):
        """Loose ink line on top of everything drawn so far."""
        self.items.append((None, None, [LineString(spline(pts, False))]))

    def both(self, g, color, x=500, ink=()):
        ink = [LineString(l) for l in ink]
        self.add(g, color, ink)
        self.add(mirror(g, x), color, [mirror(l, x) for l in ink])

    def inside(self, clip, g, color, ink=()):
        g = clean(g.intersection(clip))
        self.add(g, color, [LineString(l) for l in ink])

    # ----- Reusable parts -----

    def leaf(self, x, y, length, width, deg, c1, c2, veins=4):
        whole = petal(x, y, length, width, deg, 0)
        ex, ey = polar(x, y, length, deg)
        nx, ny = polar(0, 0, width * 2, deg + 90)
        half = poly((x, y), (ex, ey), (ex + nx, ey + ny), (x + nx, y + ny))
        lines = []
        for side in (1, -1):
            part = []
            for i in range(1, veins + 1):
                a = polar(x, y, length * i / (veins + 1.6), deg)
                b = polar(*a, width * .42, deg + side * 42)
                part.append((a, b))
            lines.append(part)
        self.add(clean(whole.intersection(half)), c1, lines[0])
        self.add(clean(whole.difference(half)), c2, lines[1])

    def stem(self, pts, w, color):
        self.add(stroke(pts, w), color)

    def daisy(self, x, y, r, c, c2, center, center2, n=12, rot=0, tip=.8):
        for i in range(n):
            a = rot + i * 360 / n
            self.add(petal(x, y, r, 2.5 * r * math.sin(math.pi / n), a, tip), c if i % 2 else c2,
                     [(polar(x, y, r * .4, a), polar(x, y, r * .72, a))])
        self.add(ell(x, y, r * .32), center)
        self.add(ell(x, y, r * .18), center2)

    def rose(self, x, y, r, cols, rot=0, squash=1.0):
        """Layered petals around a spiral heart; cols from outside to inside."""
        rings = [(1.0, 5, .62), (.8, 5, .52), (.6, 4, .44), (.41, 3, .34)]
        for k, (f, n, w) in enumerate(rings):
            for i in range(n):
                a = rot + k * 37 + i * 360 / n
                px, py = polar(0, 0, r * f * .52, a)
                g = ell(px, py, r * f * .52, r * w * f ** .1 * .95, a)
                g = affinity.translate(affinity.scale(g, 1, squash, origin=(0, 0)), x, y)
                self.add(g, cols[(k + (i % 2)) % len(cols)])
                rim = affinity.translate(affinity.scale(
                    ring_part(0, 0, r * f * .86, r * f * 1.05, a - 30, a + 30), 1, squash, origin=(0, 0)), x, y)
                self.add(clean(g.intersection(rim)), cols[(k + 1 + (i % 2)) % len(cols)])
        self.add(ell(x, y, r * .23, r * .23 * squash), cols[-1])
        self.add(ell(x + r * .03, y - r * .02, r * .13, r * .12 * squash), cols[0])

    def cloud(self, x, y, w, c1, c2):
        g = cloud_shape(x, y, w)
        self.add(g, c1)
        self.inside(g, affinity.translate(g, -w * .03, w * .1), c2)

    def bands(self, y0, y1, cols, amp=14, freq=1.4, phase=0):
        """Wavy horizontal bands, from top to bottom."""
        h = (y1 - y0) / len(cols)
        for i, c in enumerate(cols):
            y = y0 + i * h
            top = [(x, y + (amp * math.sin(x / SIZE * math.tau * freq + phase + i * 1.3) if i or y0 > 0 else 0)) for x in range(-20, 1021, 20)]
            self.add(poly(*top, (1020, y1 + 20), (-20, y1 + 20)).intersection(box(0, 0, SIZE, y1 + 0.01)), c)

    def rays(self, cx, cy, n, cols, r=1500, rot=0):
        for i in range(n):
            a = rot + i * 360 / n
            self.inside(FRAME, poly((cx, cy), polar(cx, cy, r, a), polar(cx, cy, r, a + 360 / n)), cols[i % len(cols)])

    def sun(self, x, y, r, c1, c2, c3=None):
        if c3:
            self.add(ell(x, y, r * 1.7), c3)
        self.add(ell(x, y, r * 1.3), c2)
        self.add(ell(x, y, r), c1)

    def hill(self, pts, color, y1=1000, ink=()):
        line = spline(pts, False)
        self.inside(FRAME, poly(*line, (pts[-1][0], y1), (pts[0][0], y1)), color, ink)

    def mountain(self, x, y, w, h, light, dark, snow, snow2):
        r = self.rnd
        peak = (x, y - h)
        ridge = [peak, (x + w * .05, y - h * .72), (x - w * .04, y - h * .45), (x + w * .06, y - h * .2), (x, y)]
        left = [(x - w / 2, y), (x - w * .33, y - h * .38), (x - w * .2, y - h * .55)]
        right = [(x + w * .17, y - h * .62), (x + w * .3, y - h * .42), (x + w / 2, y)]
        lp, rp = poly(*left, *ridge), poly(*ridge[::-1], *right)
        self.inside(FRAME, lp, light)
        self.inside(FRAME, rp, dark)
        for side, col in ((lp, snow), (rp, snow2)):
            zig = [(x - w / 2, y - h * .6)]
            for i in range(11):
                zig.append((x - w * .3 + w * .06 * i, y - h * (.52 if i % 2 else .7) - r.uniform(-.04, .04) * h))
            zig += [(x + w / 2, y - h * .6), (x + w / 2, y - h * 1.1), (x - w / 2, y - h * 1.1)]
            self.inside(clean(side.intersection(FRAME)), poly(*zig), col)

    def pine(self, x, y, h, c1, c2, trunk, layers=4, snow=None):
        w = h * .5
        self.add(rect(x - h * .035, y - h * .12, h * .07, h * .12), trunk)
        for i in range(layers):
            f = 1 - i / layers * .72
            by = y - h * .1 - i * h * .9 / layers * .82
            ty = by - h * .9 / layers * 1.45
            ww = w * f / 2
            tri = blob_tri(x, ty, by, ww)
            self.add(tri, c1 if i % 2 == 0 else c2)
            self.inside(tri, poly((x, ty), (x + ww * 1.2, by + 30), (x + ww * .15, by + 30)), c2 if i % 2 == 0 else c1)
            if snow:
                self.inside(tri, blob_tri(x, ty - 1, ty + (by - ty) * .5, ww * .62), snow)

    def tree(self, x, y, h, cols, trunk):
        r = self.rnd
        self.add(stroke([(x, y), (x + h * .02, y - h * .3), (x, y - h * .6)], h * .1, h * .05), trunk)
        spots = [(-.2, -.5, .17), (.2, -.52, .17), (-.13, -.7, .18), (.14, -.72, .17), (0, -.56, .18), (0, -.85, .14)]
        for i, (dx, dy, rr) in enumerate(spots):
            cx, cy, R = x + dx * h, y + dy * h, rr * h
            g = unary_union([ell(*polar(cx, cy, R * .62, k * 60 + r.uniform(-12, 12)), R * .5) for k in range(6)] + [ell(cx, cy, R * .7)])
            self.add(g, cols[i % len(cols)])
            self.inside(g, ell(cx - R * .25, cy - R * .3, R * .55, R * .42), cols[(i + 1) % len(cols)])

    def butterfly(self, x, y, s, cols, body, rot=0):
        def put(g, c, side):
            if side < 0:
                g = affinity.scale(g, -1, 1, origin=(0, 0))
            self.add(affinity.translate(affinity.rotate(affinity.scale(g, s, s, origin=(0, 0)), rot, origin=(0, 0)), x, y), c)
        for side in (1, -1):
            low = blob((.04, .05), (.45, .12), (.72, .45), (.55, .85), (.32, .78), (.12, .45))
            up = blob((.04, 0), (.3, -.5), (.75, -.85), (1.02, -.72), (.92, -.25), (.6, .1), (.2, .12))
            put(low, cols[0], side)
            put(affinity.scale(low, .72, .72, origin=(.12, .2)), cols[1], side)
            put(ell(.45, .52, .12), cols[2], side)
            put(up, cols[0], side)
            inner = affinity.scale(up, .76, .76, origin=(.12, 0))
            put(inner, cols[3], side)
            for a, b in (((.1, -.02), (.75, -.62)), ((.1, 0), (.85, -.25))):
                cut = stroke([a, b], .04, smooth=False).intersection(inner)
                put(cut, cols[0], side)
            for px, py, pr in ((.93, -.62, .05), (.9, -.42, .045), (.62, .62, .04), (.78, -.75, .045)):
                put(ell(px, py, pr), cols[2], side)
        put(ell(0, .1, .07, .42), body, 1)
        put(ell(0, -.36, .085), body, 1)
        for side in (1, -1):
            put(stroke([(.02, -.42), (.1, -.65), (.26, -.8)], .028), body, side)

    # ----- Export -----

    def build(self):
        covered = Polygon()
        regions, ink = [], []
        for g, color, lines in reversed(self.items):
            if g is None:
                free = lines[0].intersection(FRAME).difference(covered)
                ink += [p for p in getattr(free, 'geoms', [free]) if p.length > 5]
                continue
            g = clean(set_precision(clean(clean(g).intersection(FRAME)), .01))
            vis = clean(g.difference(covered)) if not covered.is_empty else g
            for l in lines:
                part = l.intersection(vis.buffer(-1.5))
                ink += [p for p in (part.geoms if hasattr(part, 'geoms') else [part]) if isinstance(p, LineString) and p.length > 9]
            covered = clean(set_precision(covered.union(g), .01))
            for p in polygons(vis):
                if p.area > 1:
                    regions.append([p, color])
        regions = merge_small(regions)
        regions.sort(key=lambda r: (r[0].centroid.y // 120, r[0].centroid.x))
        limit_colors(regions)
        used = {}
        for p, c in regions:
            used[c] = used.get(c, 0) + p.area
        # Numbers in order of hue-neutral size: big colours first
        palette = sorted(used, key=lambda c: -used[c])
        out = []
        for p, c in regions:
            s = p.simplify(.35)
            s = s if s.is_valid and s.geom_type == 'Polygon' else p
            at = polylabel(s, 1.5)
            out.append({'c': palette.index(c), 'd': path(s), 'x': round(at.x, 1), 'y': round(at.y, 1),
                        'r': round(at.distance(s.boundary), 1)})
        return {'id': self.id, 'size': SIZE, 'palette': palette, 'regions': out,
                'ink': ''.join('M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in l.simplify(.5).coords) for l in ink)}


def blob_tri(x, ty, by, ww):
    """Fir layer with a scalloped lower edge."""
    n = 5
    pts = [(x, ty)]
    pts += [(x + ww * .45, ty + (by - ty) * .55), (x + ww, by)]
    for i in range(1, n * 2):
        pts.append((x + ww - 2 * ww * i / (n * 2), by + (7 if i % 2 == 0 else -5) * ww / 60))
    pts += [(x - ww, by), (x - ww * .45, ty + (by - ty) * .55)]
    return poly(*pts)


def polygons(g):
    if isinstance(g, Polygon):
        return [] if g.is_empty else [g]
    return [p for p in getattr(g, 'geoms', []) if isinstance(p, Polygon)]


def lab(c):
    """Hex colour to CIE Lab."""
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    xyz = ((.4124 * r + .3576 * g + .1805 * b) / .9505, .2126 * r + .7152 * g + .0722 * b, (.0193 * r + .1192 * g + .9505 * b) / 1.089)
    f = [t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116 for t in xyz]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def limit_colors(regions):
    """Merges look-alike colours, so every number is clearly different."""
    while True:
        area = {}
        for p, c in regions:
            area[c] = area.get(c, 0) + p.area
        cols = sorted(area, key=lambda c: -area[c])
        labs = {c: lab(c) for c in cols}
        d, a, b = min((math.dist(labs[a], labs[b]), a, b) for i, a in enumerate(cols) for b in cols[i + 1:])
        if d >= MIN_COLOR_DISTANCE and len(cols) <= MAX_COLORS:
            return
        for r in regions:
            if r[1] == b:
                r[1] = a


def tiny(p):
    return p.area < 90 or p.buffer(-MIN_RADIUS).is_empty


def merge_small(regions):
    """Joins untappable slivers to the neighbour with the longest shared edge."""
    alive = dict(enumerate(regions))
    for _ in range(4):
        small = sorted((i for i, r in alive.items() if tiny(r[0])), key=lambda i: alive[i][0].area)
        if not small:
            break
        for i in small:
            if i not in alive or not tiny(alive[i][0]):
                continue
            p = alive[i][0]
            fat = p.buffer(.4)
            best, score = None, 0
            for j, (q, _) in alive.items():
                if j == i or not q.envelope.intersects(fat.envelope):
                    continue
                shared = fat.intersection(q).area
                if shared > score:
                    best, score = j, shared
            if best is None:
                continue
            joined = clean(alive[best][0].buffer(.05).union(p.buffer(.05)))
            parts = sorted(polygons(joined), key=lambda g: -g.area)
            alive[best][0] = parts[0]
            del alive[i]
    return list(alive.values())


def path(p):
    def ring(r):
        c = [f'{x:.1f} {y:.1f}'.replace('.0', '') for x, y in r.coords[:-1]]
        return 'M' + 'L'.join(c) + 'Z'
    return ring(p.exterior) + ''.join(ring(h) for h in p.interiors if Polygon(h).area > 12)
