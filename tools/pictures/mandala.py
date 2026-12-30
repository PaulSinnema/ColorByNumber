from kit import *

SETS = [
    ('mandala-zomer', 'Mandala Zomer', ['#f94f6d', '#ffb52e', '#ffe28a', '#2fa58a', '#7bcfc0', '#fff6e2', '#f7823c', '#1f6f78']),
    ('mandala-oceaan', 'Mandala Oceaan', ['#12507d', '#2f8fd0', '#8fd0ee', '#dff1f8', '#1f9a96', '#7ad6cf', '#f7d79a', '#0d3b60']),
    ('mandala-lavendel', 'Mandala Lavendel', ['#5a2f8c', '#9450bd', '#c9abe8', '#f3e6fb', '#e06aa8', '#f9c3dd', '#4f8f6a', '#a9d6a0']),
    ('mandala-herfst', 'Mandala Herfst', ['#8f2f1f', '#d9502a', '#f7943c', '#fbd38a', '#7a8f3a', '#c3cf6a', '#5c3520', '#fff3dc']),
    ('mandala-pauw', 'Mandala Pauwenveer', ['#1b3f9c', '#1f8f6a', '#35c3c9', '#e0a526', '#8fdcc0', '#6b2c91', '#fbe9b8', '#123a5a']),
    ('mandala-kersen', 'Mandala Kersenbloesem', ['#b8325a', '#ee6585', '#f9b4cb', '#fff0f4', '#7a4d3b', '#8cc152', '#d9f0b8', '#ffd95e']),
    ('mandala-nacht', 'Mandala Sterrennacht', ['#141f4a', '#2b3f8c', '#5f78d0', '#b3c3f7', '#ffd95e', '#fff3c4', '#8f5bc0', '#e08ad8']),
    ('mandala-delft', 'Mandala Delfts blauw', ['#163a7a', '#2f62ad', '#6d9bdc', '#b5d0f2', '#f4f8fd', '#234a86', '#8fb4e3', '#f5b63c']),
]


def around(s, n, draw, rot=0):
    for i in range(n):
        draw(rot + i * 360 / n, i)


def mandala(k):
    id, title, c = SETS[k]
    def build():
        s = Scene(id, title, "Mandala's", c[7], 100 + k)
        r = s.rnd
        n = [12, 16, 12, 10, 16, 12, 12, 16][k]
        C = (500, 500)
        s.rays(*C, n * 2, [c[7], c[0]], rot=-90)
        # Corner flowers
        for x, y in ((60, 60), (940, 60), (60, 940), (940, 940)):
            for j, (rr, col) in enumerate(((130, c[2]), (95, c[1]), (60, c[3]))):
                around(s, 8, lambda a, i: s.add(petal(x, y, rr, rr * .62, a, [.6, 0, .6][j]), col if i % 2 else c[(j * 2 + 4) % 7]), j * 22.5)
            s.add(ell(x, y, 20), c[6])
        styles = [0, 1, 2, 3, 4]
        def ring(r0, r1, style, a, b, d, off):
            step = 360 / n; h = r1 - r0; w = 2 * r1 * math.sin(math.pi / n)
            if style == 0:   # Nested petals
                around(s, n, lambda t, i: s.add(petal(*C, r1, w * 1.05, t, .3, r0 * .6), b), off + step / 2)
                around(s, n, lambda t, i: [s.add(petal(*C, r1 * .985, w * .92, t, .2, r0 * .6), a), s.add(petal(*C, r1 * .93, w * .58, t, 0, r0 * .7), d), s.add(ell(*polar(*C, r1 * .955 - h * .38, t), w * .1), b)], off)
            elif style == 1:  # Scallops with dots
                s.add(ell(*C, r1 * .97), a)
                around(s, n * 2, lambda t, i: [s.add(ell(*polar(*C, r1 - w * .24, t), w * .27), b), s.add(ell(*polar(*C, r1 - w * .24, t), w * .15), d)], off)
            elif style == 2:  # Triangles
                s.add(ell(*C, r1), b)
                around(s, n * 2, lambda t, i: s.add(poly(polar(*C, r0, t - step / 4), polar(*C, r1 - 6, t), polar(*C, r0, t + step / 4)), a if i % 2 else d), off)
                s.add(ell(*C, r0 + 5), d)
            elif style == 3:  # Blocks
                around(s, n * 3, lambda t, i: s.add(ring_part(*C, r0 * .9, r1, t, t + step / 3), [a, b, d][i % 3]), off)
            else:             # Leaves
                s.add(ell(*C, r1), d)
                around(s, n, lambda t, i: [s.add(petal(*polar(*C, r0, t), h * .97, w * .5, t + q, 0), col) for q, col in ((-24, a), (24, a), (0, b))], off)
        edges = [455, 385, 318, 258, 196, 140]
        order = r.sample(styles, 5); order = [0 if k % 2 == 0 else 4] + [o for o in order if o != (0 if k % 2 == 0 else 4)]
        s.add(ell(*C, 470), c[6])
        for j in range(5):
            a, b, d = c[(j * 2 + 0) % 7], c[(j * 2 + 2) % 7], c[(j * 2 + 3) % 7]
            if j:
                s.add(ell(*C, edges[j] + 7), c[(j * 3 + 5) % 7])
            ring(edges[j + 1], edges[j], order[j], a, b, d, (j % 2) * 180 / n - 90)
        s.add(ell(*C, 146), c[(k + 4) % 7])
        around(s, n // 2 * 2, lambda t, i: s.add(petal(*C, 138, 58, t, 0), c[0] if i % 2 else c[1]), -90)
        around(s, 8, lambda t, i: s.add(petal(*C, 92, 48, t, .6), c[3] if i % 2 else c[2]), -90)
        around(s, 8, lambda t, i: s.add(petal(*C, 58, 30, t, 0), c[5] if i % 2 else c[4]), -67.5)
        s.add(ell(*C, 25), c[6]); s.add(ell(*C, 12), c[3])
        return s
    build.__name__ = id
    return build


ALL = [mandala(k) for k in range(len(SETS))]
