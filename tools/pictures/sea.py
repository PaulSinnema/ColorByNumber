from kit import *


def water(s, cols, amp=22):
    s.bands(0, 1000, cols, amp, 1.1)


def eye(s, x, y, r, white='#ffffff', dark='#1f1b24'):
    s.add(ell(x, y, r * 1.15), white); s.add(ell(x, y, r * .5), dark)


def weed(s, x, y, h, c, w=34, lean=0):
    pts = [(x + lean * t + 26 * math.sin(t * 9 + x), y - h * t) for t in [i / 8 for i in range(9)]]
    s.add(stroke(pts, w, 7), c)


def kelp(s, x, y, h, c1, c2):
    s.add(stroke([(x, y), (x + 14, y - h / 2), (x, y - h)], 12), c1)
    for i in range(int(h / 48)):
        yy = y - 30 - i * 48
        s.leaf(x + 8 * math.sin(i), yy, 86, 34, -35 if i % 2 else 215, c1, c2, 0)


def coral(s, x, y, h, c, a=-90, w=30, depth=3):
    ex, ey = polar(x, y, h, a)
    parts = [stroke([(x, y), (ex, ey)], w, smooth=False)]
    if depth:
        for d in (-32, 28):
            parts.append(coral(s, ex, ey, h * .72, None, a + d, w * .8, depth - 1))
    g = unary_union(parts)
    if c:
        s.add(g, c)
    return g


def bubbles(s, spots, c='#dff6fc', c2='#ffffff'):
    for x, y, r in spots:
        s.add(ell(x, y, r), c)
        if r > 15:
            s.add(ell(x - r * .3, y - r * .3, r * .32), c2)


def fish(s, x, y, w, cols, flip=False, rot=0, stripes=4):
    """cols: body, light, stripe, fin"""
    b, l, st, f = cols
    def T(g):
        if flip:
            g = affinity.scale(g, -1, 1, origin=(0, 0))
        return affinity.translate(affinity.rotate(affinity.scale(g, w, w, origin=(0, 0)), rot, origin=(0, 0)), x, y)
    s.add(T(blob((.34, 0), (.6, -.24), (.72, -.22), (.62, 0), (.72, .22), (.6, .24))), f)
    s.add(T(blob((-.2, -.2), (-.02, -.42), (.25, -.36), (.3, -.1))), f)
    s.add(T(blob((-.05, .22), (.1, .42), (.24, .34), (.24, .1))), f)
    body = blob((-.5, .02), (-.3, -.23), (0, -.3), (.28, -.16), (.42, 0), (.28, .16), (0, .29), (-.3, .23))
    s.add(T(body), b)
    s.add(T(clean(body.intersection(rect(-1, .1, 2, 1)))), l)
    for i in range(stripes):
        xx = -.14 + i * .15
        s.add(T(clean(body.intersection(blob((xx, -.4), (xx + .06, -.4), (xx + .1, 0), (xx + .06, .4), (xx, .4), (xx + .03, 0))))), st)
    s.add(T(blob((-.02, .02), (.16, -.04), (.2, .08), (.12, .14))), f)
    ex, ey = T(Point(-.32, -.06)).coords[0]
    eye(s, ex, ey, max(w * .062, 11))


def schildpad():
    s = Scene('schildpad', 'Zeeschildpad', 'Zee', '#2f9fc9', 21)
    water(s, ['#bdeaf5', '#86d3ea', '#54b9dc', '#2f9fc9', '#1f7fb0', '#176595'])
    for a, l in ((60, 1400), (80, 1400), (100, 1400)):
        s.inside(rect(0, 0, 1000, 640), poly((500, -80), polar(500, -80, l, a - 4), polar(500, -80, l, a + 4)), '#d5f2f9')
    S1, S2, K1, K2, K3 = '#6fae6a', '#a6d08a', '#7a5a2c', '#b98c3f', '#e3bf6b'
    def flip(g):
        s.add(g, S1)
        for i in range(40):
            p = Point(s.rnd.uniform(g.bounds[0], g.bounds[2]), s.rnd.uniform(g.bounds[1], g.bounds[3]))
            if g.buffer(-16).contains(p):
                s.add(p.buffer(s.rnd.uniform(9, 14)), S2)
    R = lambda g: affinity.rotate(g, -28, origin=(500, 500))
    for g in (blob((620, 380), (720, 250), (850, 190), (930, 230), (850, 330), (740, 440), (660, 470)), blob((620, 620), (720, 750), (850, 810), (930, 770), (850, 670), (740, 560), (660, 530)),
              blob((300, 380), (220, 300), (150, 290), (180, 360), (260, 430)), blob((300, 620), (220, 700), (150, 710), (180, 640), (260, 570))):
        flip(R(affinity.scale(g, 1, 1)))
    head = R(blob((740, 440), (820, 420), (900, 450), (925, 500), (900, 550), (820, 580), (740, 560))); s.add(head, S1)
    s.add(R(ell(815, 500, 40, 28)), S2)
    for yy in (455, 545):
        q = R(Point(875, yy)).coords[0]; eye(s, *q, 18)
    shell = R(ell(500, 500, 300, 235)); s.add(shell, K1)
    s.add(R(ell(500, 500, 268, 205)), K2)
    core = R(ell(500, 500, 214, 155)); s.add(core, K1)
    for i in range(16):
        a = i * 22.5
        g = affinity.scale(ring_part(0, 0, .82, .98, a + 1.5, a + 21), 268, 205, origin=(0, 0))
        s.add(R(affinity.translate(g, 500, 500)), K3 if i % 2 else K2)
    for row, xs in ((-1, (-150, -50, 50, 150)), (0, (-200, -100, 0, 100, 200)), (1, (-150, -50, 50, 150))):
        for i, x in enumerate(xs):
            hexa = Polygon([polar(500 + x, 500 + row * 88, 56, 30 + 60 * k) for k in range(6)])
            hx = clean(R(hexa).intersection(core.buffer(-7))); s.add(hx, K2)
            s.add(clean(R(affinity.scale(hexa, .6, .6)).intersection(core.buffer(-14))), K3)
    fish(s, 160, 170, 170, ('#ffb52e', '#ffd95e', '#ffffff', '#f7823c'), rot=10); fish(s, 860, 880, 190, ('#ef476f', '#f9a0b4', '#ffffff', '#c2255c'), True, -8)
    fish(s, 380, 110, 120, ('#ffb52e', '#ffd95e', '#ffffff', '#f7823c'))
    s.hill([(-20, 930), (250, 900), (600, 960), (1020, 930)], '#ecd59b')
    coral(s, 110, 960, 80, '#f0607a'); coral(s, 640, 1000, 60, '#f7943c', w=24)
    kelp(s, 290, 1000, 250, '#1f8f6a', '#57c08a'); kelp(s, 40, 1000, 330, '#1f8f6a', '#57c08a'); kelp(s, 960, 760, 230, '#1f8f6a', '#57c08a')
    bubbles(s, [(700, 120, 26), (740, 60, 16), (660, 180, 13), (90, 420, 24), (130, 360, 14), (900, 600, 22), (945, 540, 13)])
    return s


def rif():
    s = Scene('koraalrif', 'Koraalrif', 'Zee', '#1f86b8', 22)
    water(s, ['#8fd9ec', '#5cc0df', '#38a5cf', '#1f86b8', '#176a9c', '#12507d'])
    s.hill([(-20, 700), (150, 640), (330, 760), (520, 840), (700, 770), (880, 650), (1020, 700)], '#3b4f86')
    s.hill([(-20, 880), (300, 850), (700, 900), (1020, 860)], '#f0d9a0'); s.hill([(-20, 960), (400, 930), (1020, 960)], '#dfc07c')
    coral(s, 130, 880, 105, '#ef476f', w=36); coral(s, 880, 880, 110, '#f7943c', w=38); coral(s, 380, 910, 70, '#b05bd0', w=28); coral(s, 650, 910, 66, '#ff8fa8', w=26)
    for x, y, r, c, d in ((250, 890, 70, '#7bcf6a', '#4aa353'), (760, 900, 62, '#c792e8', '#9450bd'), (510, 930, 58, '#ffd267', '#e8a02e')):
        g = clean(ell(x, y, r).intersection(rect(0, 0, 1000, y + r * .4))); s.add(g, c)
        for i in range(3):
            s.inside(g, stroke([(x - r + i * r * .7, y - r), (x - r * .75 + i * r * .7, y - r * .3), (x - r + i * r * .75, y + r)], 15), d)
    for x, h, c in ((40, 330, '#1f8f6a'), (320, 260, '#57c08a'), (450, 200, '#1f8f6a'), (590, 240, '#57c08a'), (970, 380, '#1f8f6a'), (710, 210, '#1f8f6a')):
        weed(s, x, 950, h, c)
    fish(s, 340, 300, 330, ('#f7943c', '#ffbe6b', '#ffffff', '#e0651a'), stripes=3)
    fish(s, 740, 460, 270, ('#3465c9', '#6d9bea', '#ffd95e', '#ffb52e'), True, 6)
    fish(s, 720, 170, 220, ('#ffd95e', '#fff0ae', '#33305e', '#ffb52e'), rot=-6)
    fish(s, 220, 560, 210, ('#b05bd0', '#dba6f0', '#ff8fa8', '#ef476f'), True, -5); fish(s, 500, 640, 160, ('#4fc28f', '#a2e4bd', '#ffd95e', '#1f8f6a'))
    st = star(560, 955, 50, 24, 5, -80).buffer(6); s.add(st, '#ef476f'); s.add(star(560, 955, 24, 12, 5, -80), '#ff8fa8')
    bubbles(s, [(120, 200, 28), (150, 130, 18), (100, 90, 13), (520, 420, 20), (545, 370, 13), (930, 300, 24), (900, 240, 15), (480, 90, 16)])
    return s


def octopus():
    s = Scene('octopus', 'Octopus', 'Zee', '#12507d', 23)
    water(s, ['#38a5cf', '#2589b7', '#1a6f9f', '#155a88', '#114a73', '#0d3b60'])
    s.hill([(-20, 900), (300, 860), (700, 910), (1020, 870)], '#e7cf98')
    B, L, D, SU = '#e8557a', '#f58aa3', '#b8325a', '#ffd3da'
    for x, h in ((60, 380), (180, 250), (850, 270), (950, 420)):
        kelp(s, x, 960, h, '#1f8f6a', '#57c08a')
    arms = [[(420, 520), (300, 560), (170, 500), (90, 400), (140, 310), (210, 340)], [(430, 560), (320, 660), (190, 680), (90, 740), (90, 840), (170, 850)],
            [(460, 580), (400, 720), (290, 800), (260, 900), (330, 950), (390, 900)]]
    for k, a in enumerate(arms):
        for m in (0, 1):
            p = [(1000 - x, y) for x, y in a] if m else a
            s.add(stroke(p, 96, 26), D if k == 1 else B)
            line = LineString(spline(p, False))
            for i in range(9):
                t = .22 + i * .085
                q = line.interpolate(t, True); q2 = line.interpolate(t + .01, True)
                an = math.degrees(math.atan2(q2.y - q.y, q2.x - q.x)) + (90 if m == 0 else -90)
                w = 96 - 70 * t
                s.add(ell(*polar(q.x, q.y, -w * .2 if k == 0 else w * .2, an), w * .2), SU)
    s.add(blob((500, 90), (650, 130), (730, 270), (690, 430), (640, 540), (600, 640), (500, 670), (400, 640), (360, 540), (310, 430), (270, 270), (350, 130)), B)
    s.add(blob((420, 140), (500, 115), (560, 150), (480, 190), (400, 240), (340, 300), (350, 200)), L)
    for x, y, r in ((610, 200, 26), (650, 270, 18), (560, 250, 15), (450, 290, 17), (640, 340, 13)):
        s.add(ell(x, y, r), D)
    for x in (415, 585):
        s.add(ell(x, 430, 66, 74), L); s.add(ell(x, 430, 50, 58), '#ffffff'); s.add(ell(x, 438, 30, 38), '#33205c'); s.add(ell(x - 10, 422, 11), '#ffffff')
    s.both(ell(360, 540, 34, 20), L)
    s.add(blob((445, 545), (500, 565), (555, 545), (530, 595), (500, 605), (470, 595)), D)
    fish(s, 150, 160, 180, ('#ffb52e', '#ffd95e', '#ffffff', '#f7823c')); fish(s, 860, 150, 170, ('#4fc28f', '#a2e4bd', '#ffd95e', '#1f8f6a'), True)
    coral(s, 640, 990, 54, '#f7943c', w=22); s.add(star(500, 940, 44, 20, 5).buffer(5), '#ffd95e')
    bubbles(s, [(240, 60, 20), (780, 60, 22), (740, 110, 12), (60, 260, 18), (930, 280, 20), (270, 440, 14)])
    return s


def walvis():
    s = Scene('walvis', 'Walvis bij zonsondergang', 'Zee', '#1b5f94', 24)
    s.bands(0, 460, ['#7a4a8c', '#b9608f', '#e9807f', '#f7a873', '#fcd08a'], 10, .9)
    s.inside(rect(0, 0, 1000, 470), ell(730, 440, 150), '#fde8a8'); s.inside(rect(0, 0, 1000, 470), ell(730, 440, 105), '#fff6d8')
    s.cloud(230, 130, 260, '#f7b7a8', '#e9807f'); s.cloud(880, 170, 200, '#f7b7a8', '#e9807f')
    s.bands(450, 1000, ['#5fb0cf', '#3d93bd', '#2b79a8', '#1b5f94', '#154c7a', '#103a60'], 18, 1.6)
    B, L, W, D = '#2d4f86', '#4f78b5', '#e9f1f7', '#1c3560'
    s.add(blob((800, 520), (850, 420), (930, 330), (990, 330), (950, 420), (900, 480), (960, 500), (900, 540), (840, 560)), B)
    body = blob((90, 640), (130, 500), (270, 410), (450, 410), (620, 500), (740, 560), (830, 500), (860, 540), (790, 650), (640, 760), (430, 810), (220, 790), (110, 730))
    s.add(body, B)
    s.inside(body, blob((140, 500), (280, 420), (450, 415), (600, 490), (440, 460), (280, 470)), L)
    belly = blob((80, 690), (240, 700), (400, 690), (560, 730), (640, 780), (430, 860), (150, 850)); s.inside(body, belly, W)
    for i in range(6):
        s.inside(clean(belly.intersection(body)), stroke([(70, 712 + i * 21), (240, 722 + i * 20), (400, 716 + i * 21), (640, 770 + i * 14)], 11), '#b7cbdc')
    s.add(blob((390, 700), (470, 690), (500, 780), (470, 880), (400, 900), (390, 800)), L)
    eye(s, 235, 635, 20); s.line([(200, 598), (235, 590), (270, 602)])
    for r in ((300, 520, 15), (350, 500, 11), (420, 540, 14), (500, 560, 10)):
        s.add(ell(*r), D)
    # Spout
    for a, c in ((-125, '#bfe6f2'), (-105, '#e4f6fb'), (-75, '#bfe6f2'), (-55, '#e4f6fb')):
        x, y = polar(330, 400, 190, a)
        s.add(stroke([(330, 410), polar(330, 400, 120, (a * 2 - 90) / 3), (x, y), (x + (x - 330) * .5, y + 70)], 16, 28), c)
    for x, y, r in ((160, 280, 17), (500, 270, 15), (330, 190, 19), (420, 180, 13)):
        s.add(ell(x, y, r), '#e4f6fb')
    fish(s, 720, 900, 170, ('#f7943c', '#ffbe6b', '#ffffff', '#e0651a')); fish(s, 900, 760, 130, ('#ffd95e', '#fff0ae', '#ef476f', '#ffb52e')); fish(s, 200, 930, 140, ('#4fc28f', '#a2e4bd', '#ffd95e', '#1f8f6a'), True)
    # Boat on the horizon
    s.add(poly((560, 420), (680, 420), (660, 455), (580, 455)), '#8f3a2e'); s.add(poly((615, 300), (615, 412), (545, 412)), '#fff6ea'); s.add(poly((624, 320), (624, 412), (680, 412)), '#ef6f5e')
    bubbles(s, [(560, 880, 14), (600, 850, 10), (90, 900, 16), (960, 900, 15)])
    return s


def zeepaardje():
    s = Scene('zeepaardje', 'Zeepaardjes', 'Zee', '#1c8a8f', 25)
    water(s, ['#b6ece0', '#7ad6cb', '#49bdb8', '#2aa2a4', '#1c8a8f', '#146d78'])
    s.hill([(-20, 900), (400, 870), (1020, 910)], '#f2dca8')
    for x, h in ((70, 520), (500, 330), (930, 560)):
        kelp(s, x, 980, h, '#2f7d3b', '#7cc65a')
    coral(s, 420, 980, 46, '#ef476f', w=22); coral(s, 620, 980, 44, '#f7943c', w=22)
    def horse(x0, y0, k, m, B, L, D):
        T = lambda g: affinity.translate(affinity.scale(g, -k if m else k, k, origin=(0, 0)), x0, y0)
        s.add(T(blob((70, 30), (150, 0), (165, 70), (150, 140), (70, 110))), L)
        for i in range(3):
            s.add(T(stroke([(70, 50 + i * 24), (155, 25 + i * 42)], 9, smooth=False)), D)
        body = [(-20, -190), (45, -110), (40, 0), (55, 90), (20, 200), (-10, 290), (-50, 360), (-110, 350), (-110, 290), (-60, 290)]
        widths = [70, 88, 128, 140, 110, 74, 50, 36, 26, 18]
        line = spline(body, False); n = len(line)
        def wd(i):
            t = i / (n - 1) * (len(widths) - 1); j = min(int(t), len(widths) - 2)
            return widths[j] + (widths[j + 1] - widths[j]) * (t - j)
        full = unary_union([Point(p).buffer(wd(i) / 2) for i, p in enumerate(line)])
        s.add(T(full), B)
        for i in range(8, n - 14, 9):
            p, q = line[i], line[i + 1]; an = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
            s.add(T(clean(full.intersection(ell(*p, 7 if wd(i) > 60 else 6, wd(i) * .56, an)))), D if i % 2 else L)
        s.add(T(clean(full.intersection(blob((-60, -80), (-5, -60), (0, 40), (10, 130), (-20, 160), (-80, 100), (-90, 0))))), L)
        s.add(T(blob((-150, -205), (-90, -232), (-60, -285), (0, -300), (45, -250), (40, -180), (-10, -160), (-60, -178), (-145, -172), (-168, -188))), B)
        for a in (-135, -110, -85, -60, -35):
            s.add(T(petal(5, -262, 78, 34, a, 0)), D)
        s.add(T(ell(-20, -235, 30)), L); eye(s, *T(Point(-24, -236)).coords[0], 19 * k)
        s.add(T(ell(15, -190, 16)), L)
    horse(330, 460, 1.15, False, '#f7943c', '#ffd267', '#d9541e'); horse(720, 520, 1.0, True, '#b05bd0', '#f0b8ea', '#7a3f9e')
    s.add(star(520, 940, 46, 21, 5, -70).buffer(5), '#ffd267')
    bubbles(s, [(130, 230, 26), (160, 160, 16), (520, 190, 28), (550, 110, 18), (500, 60, 13), (880, 200, 24), (850, 130, 14), (540, 420, 17)])
    return s


ALL = [schildpad, rif, octopus, walvis, zeepaardje]
