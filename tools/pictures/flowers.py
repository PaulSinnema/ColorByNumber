from kit import *

GREEN = ['#2f7d3b', '#57a63f', '#1d5c3a', '#8cc152']


def bokeh(s, cols, n=16, rmin=40, rmax=95):
    """Soft circles in the background."""
    for i in range(n):
        s.add(ell(s.rnd.uniform(0, 1000), s.rnd.uniform(0, 1000), s.rnd.uniform(rmin, rmax)), cols[i % len(cols)])


def rozen():
    s = Scene('rozen', 'Rozen met vlinder', 'Bloemen', '#9fd8ef', 3)
    s.bands(0, 1000, ['#cdeefa', '#9fd8ef', '#74c3e6', '#9fd8ef', '#cdeefa', '#74c3e6'], 40, 1.1)
    s.cloud(170, 170, 300, '#ffffff', '#e3f2f8'); s.cloud(830, 640, 280, '#ffffff', '#e3f2f8')
    g = '#1d5c3a'
    s.stem([(480, 1020), (470, 800), (560, 560), (640, 380)], 18, g)
    s.stem([(470, 900), (380, 800), (300, 660)], 16, g)
    s.stem([(480, 960), (640, 860), (760, 800)], 14, g)
    for x, y, l, a in ((510, 700, 190, -10), (500, 720, 180, 195), (470, 860, 190, 150), (490, 880, 200, 25), (590, 500, 170, 200),
                       (600, 520, 170, 10), (360, 770, 160, 165), (470, 960, 220, 180), (490, 970, 200, -5), (700, 830, 150, 70), (560, 600, 150, 215)):
        s.leaf(x, y, l, l * .5, a, '#2f7d3b', '#57a63f')
    red = ['#c81e3a', '#e8455a', '#f27c86', '#a3142c']
    org = ['#f0703a', '#f79a5b', '#fcc58c', '#d9502a']
    pnk = ['#d94f93', '#ec82b4', '#f7b3d2', '#b93277']
    s.rose(650, 330, 190, red, 10); s.rose(270, 580, 165, org, 40); s.rose(790, 760, 120, pnk, 70)
    s.butterfly(270, 270, 135, ['#5b2a1a', '#f79a5b', '#ffffff', '#f0703a'], '#33211c', 25)
    return s


def zonnebloemen():
    s = Scene('zonnebloemen', 'Zonnebloemen', 'Bloemen', '#8fd0ee', 4)
    s.bands(0, 700, ['#5fb4e0', '#8fd0ee', '#b9e4f5', '#8fd0ee', '#d9f1fa'], 25, 1)
    s.cloud(250, 120, 260, '#ffffff', '#d9f1fa'); s.cloud(800, 90, 300, '#ffffff', '#d9f1fa')
    s.hill([(-20, 640), (250, 600), (600, 650), (1020, 590)], '#8cc152')
    s.hill([(-20, 720), (300, 700), (700, 740), (1020, 690)], '#57a63f')
    for i in range(9):
        x = 60 + i * 112
        s.add(ell(x, 665 + (i % 2) * 26, 30), '#f9b81f'); s.add(ell(x, 665 + (i % 2) * 26, 13), '#5a3318')
    def sf(x, y, r, stem, rot):
        s.stem([stem, ((stem[0] + x) / 2 + 20, (stem[1] + y) / 2), (x, y)], r * .13, '#2f7d3b')
        for side in (20, 160):
            mx, my = (stem[0] * .45 + x * .55 + 10), (stem[1] * .45 + y * .55)
            s.leaf(mx, my, r * 1.05, r * .62, side, '#57a63f', '#2f7d3b')
        for i in range(16):
            s.add(petal(x, y, r, r * .36, rot + i * 22.5 + 11, 0), '#e8920e')
        for i in range(16):
            a = rot + i * 22.5
            s.add(petal(x, y, r * .92, r * .34, a, 0), '#ffd23c' if i % 2 else '#f9b81f', [(polar(x, y, r * .5, a), polar(x, y, r * .78, a))])
        s.add(ell(x, y, r * .47), '#5a3318')
        for k, (f, n) in enumerate(((.38, 14), (.26, 9))):
            for i in range(n):
                s.add(ell(*polar(x, y, r * f, i * 360 / n + k * 13), r * .055), '#a86428' if k == 0 else '#e8920e')
        s.add(ell(x, y, r * .17), '#8cc152')
    sf(740, 330, 200, (760, 1030), 5); sf(270, 420, 215, (250, 1030), 0); sf(540, 720, 190, (520, 1030), 9)
    return s


def tulpen():
    s = Scene('tulpen', 'Tulpenboeket', 'Bloemen', '#fbe6c8', 5)
    s.bands(0, 800, ['#fdf1dc', '#fbe6c8', '#f7d6ab', '#fbe6c8', '#fdf1dc'], 30, .8)
    s.add(rect(0, 800, 1000, 200), '#a9714b')
    for i, y in enumerate((800, 850, 900, 950)):
        s.add(rect(0, y, 1000, 50), ['#a9714b', '#c58a5e'][i % 2])
    def tulip(x, y, h, c, base):
        s.stem([base, ((base[0] + x) / 2 + (x - 500) * .12, (base[1] + y) / 2 + 30), (x, y + h * .4)], 15, '#57a63f')
        d, m, l = c
        a = (x - 500) * .06
        parts = [(blob((x - h * .1, y + h * .45), (x - h * .38, y), (x - h * .2, y - h * .55), (x + h * .05, y - h * .1)), d),
                 (blob((x + h * .1, y + h * .45), (x + h * .38, y), (x + h * .2, y - h * .55), (x - h * .05, y - h * .1)), d),
                 (blob((x, y + h * .5), (x - h * .32, y + h * .25), (x - h * .4, y - h * .15), (x - h * .33, y - h * .5), (x - h * .08, y)), m),
                 (blob((x, y + h * .5), (x + h * .32, y + h * .25), (x + h * .4, y - h * .15), (x + h * .33, y - h * .5), (x + h * .08, y)), m),
                 (blob((x, y + h * .5), (x - h * .22, y + h * .2), (x - h * .16, y - h * .2), (x, y - h * .5), (x + h * .16, y - h * .2), (x + h * .22, y + h * .2)), l)]
        for g, col in parts:
            s.add(affinity.rotate(g, a, origin=(x, y + h * .5)), col)
    R, P, Y, W = ('#a3142c', '#d92c43', '#f26a72'), ('#6b2c91', '#9450bd', '#c08ae0'), ('#d98a0b', '#f7b51e', '#ffd95e'), ('#c44f8d', '#ea8bbb', '#f9c3dd')
    b = (500, 640)
    for a, l in ((-150, 330), (-30, 330), (-120, 300), (-60, 310), (-165, 260), (-15, 260)):
        s.leaf(500, 660, l, 80, a, '#2f7d3b', '#8cc152', 0)
    for x, y, h, c in ((340, 170, 150, P), (660, 170, 150, Y), (500, 130, 160, R), (200, 300, 150, Y), (800, 300, 150, W), (400, 310, 160, W), (600, 320, 160, P),
                       (270, 450, 150, R), (730, 450, 150, R), (500, 460, 165, Y)):
        tulip(x, y, h, c, b)
    v = blob((380, 600), (620, 600), (650, 680), (690, 800), (640, 920), (500, 940), (360, 920), (310, 800), (350, 680))
    s.add(v, '#f4f8fb')
    for i in range(7):
        s.inside(v, ell(500, 610 + i * 55, 260, 12), '#2f62ad' if i % 2 == 0 else '#8fb4e3')
    for i in range(5):
        x = 356 + i * 72
        for k in range(6):
            s.inside(v, petal(x, 790, 40, 22, k * 60, 0), '#2f62ad')
        s.inside(v, ell(x, 790, 9), '#f7b51e')
    s.add(ell(500, 605, 125, 16), '#8fb4e3')
    return s


def klaprozen():
    s = Scene('klaprozen', 'Klaprozenveld', 'Bloemen', '#fde3a7', 6)
    s.bands(0, 620, ['#f7a35c', '#fbbf77', '#fdd998', '#fdebbf', '#fdd998'], 14, 1)
    s.sun(720, 330, 80, '#fff6d8', '#ffe28a')
    s.hill([(-20, 480), (200, 420), (450, 480), (700, 440), (1020, 500)], '#7f9fb5')
    s.hill([(-20, 560), (300, 500), (640, 570), (1020, 520)], '#7fa85b')
    s.hill([(-20, 640), (400, 600), (800, 640), (1020, 600)], '#5c8f45')
    for i in range(26):
        x, y = s.rnd.uniform(0, 1000), s.rnd.uniform(610, 700)
        s.add(ell(x, y, 17, 11), '#d92c2c')
    s.hill([(-20, 720), (400, 700), (1020, 730)], '#3f7336')
    for i in range(30):
        x = i * 35 + s.rnd.uniform(-8, 8)
        s.add(stroke([(x, 1010), (x + 10, 880), (x + s.rnd.uniform(-40, 50), 740 + s.rnd.uniform(-20, 60))], 15, 2), ['#5c8f45', '#7fa85b', '#2c5529'][i % 3])
    def poppy(x, y, r, a=0):
        for k, (d, c) in enumerate(((200, '#b81f22'), (-20, '#b81f22'), (270, '#d92c2c'), (90, '#f0524a'))):
            cx, cy = polar(x, y, r * .42, d + a)
            g = unary_union([ell(*polar(cx, cy, r * .3, d + a + q), r * .42, r * .36, d + a + q) for q in (-90, -45, 0, 45, 90)] + [ell(cx, cy, r * .4)])
            s.add(g, c, [(polar(x, y, r * .35, d + a + q), polar(x, y, r * .85, d + a + q * 1.2)) for q in (-30, 0, 30)])
        for i in range(10):
            s.add(ell(*polar(x, y, r * .3, i * 36), r * .065), '#3a2340')
        s.add(ell(x, y, r * .2), '#7fa85b'); s.add(ell(x, y, r * .1), '#2c5529')
    heads = [(230, 520, 150, 10), (560, 430, 165, -12), (830, 590, 140, 20), (420, 720, 120, 30), (690, 780, 125, -30)]
    for x, y, _, _ in heads:
        s.stem([(x + 30, 1010), (x + 24, (y + 1000) / 2), (x, y)], 11, '#2c5529')
    for x, y in ((370, 380), (930, 400), (90, 700)):
        s.stem([(x + 20, 1010), (x + 25, y + 200), (x, y)], 7, '#2c5529'); s.add(ell(x, y + 5, 26, 38), '#5c8f45'); s.add(ell(x, y - 18, 14, 18), '#d92c2c')
    for head in heads:
        poppy(*head)
    return s


def lotus():
    s = Scene('lotus', 'Lotusvijver', 'Bloemen', '#2a7f9e', 7)
    s.bands(0, 1000, ['#1c5f80', '#2a7f9e', '#3f9fb8', '#62b9c9', '#3f9fb8', '#2a7f9e', '#1c5f80', '#2a7f9e'], 16, 2)
    def pad(x, y, r, a, c1, c2):
        g = affinity.scale(clean(ell(x, y, r).difference(poly((x, y), polar(x, y, r * 1.5, a - 14), polar(x, y, r * 1.5, a + 14)))), 1, .5, origin=(x, y))
        s.add(affinity.translate(g, 0, r * .06), '#174d3a')
        for i in range(8):
            wedge = affinity.scale(poly((x, y), polar(x, y, r * 1.5, a + i * 45), polar(x, y, r * 1.5, a + i * 45 + 45)), 1, .5, origin=(x, y))
            s.inside(g, wedge, c1 if i % 2 else c2)
    for x, y, r, a in ((160, 180, 130, 40), (860, 150, 140, 120), (520, 90, 100, 200), (90, 480, 130, 300), (930, 470, 130, 170), (200, 830, 190, 330), (820, 850, 200, 220), (520, 940, 150, 80)):
        pad(x, y, r, a, '#3f9a4e', '#6fbf57')
    def lot(x, y, r, cols):
        for n, f, w, c, spread in ((9, 1, .34, cols[0], 170), (8, .92, .34, cols[1], 140), (7, .84, .34, cols[2], 110), (4, .74, .32, cols[3], 66)):
            order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
            for i in order:
                a = -90 - spread / 2 * 1.05 + spread * 1.05 * i / (n - 1)
                s.add(petal(x, y, r * f, r * w, a, 0), c, [(polar(x, y, r * f * .45, a), polar(x, y, r * f * .8, a))])
        for i in range(7):
            a = 0 + i * 30
            s.add(affinity.scale(petal(x, y - r * .05, r * .8, r * .32, a, 0), 1, .55, origin=(x, y)), cols[i % 2 + 1])
        s.add(ell(x, y - r * .12, r * .2, r * .11), '#ffd23c'); s.add(ell(x, y - r * .14, r * .1, r * .05), '#e8920e')
    pad(500, 640, 330, 100, '#6fbf57', '#3f9a4e')
    lot(500, 610, 350, ['#c43c86', '#de6aa8', '#ee9cc6', '#fbd3e5'])
    lot(170, 380, 130, ['#8d5bc0', '#ab80d6', '#c9abe8', '#e8dcf7']); lot(840, 360, 120, ['#c43c86', '#de6aa8', '#ee9cc6', '#fbd3e5'])
    # Dragonfly
    for a in (200, 225, -20, -45):
        s.add(petal(300, 170, 110, 34, a, 1), '#bfe9f2')
    s.add(stroke([(300, 130), (300, 200), (310, 300)], 18, 7), '#e8920e'); s.add(ell(300, 128, 17), '#1c5f80')
    return s


def margrieten():
    s = Scene('margrieten', 'Margrieten', 'Bloemen', '#2c5f8a', 8)
    bokeh(s, ['#3b78a8', '#234b70', '#4f94c0'], 22, 60, 130)
    G1, G2 = '#2f7d3b', '#6db24a'
    for x, y, l, a in ((80, 950, 260, -70), (200, 980, 240, -110), (400, 1000, 260, -60), (560, 990, 250, -120), (760, 1000, 270, -70), (930, 980, 250, -110),
                       (300, 560, 170, 30), (640, 600, 170, 150), (90, 560, 160, -50), (900, 560, 160, -120), (500, 420, 150, -100), (420, 180, 130, 20)):
        s.leaf(x, y, l, l * .42, a, G1, G2, 5)
    fl = [(250, 260, 190, 0), (720, 240, 175, 9), (490, 560, 210, 5), (160, 690, 160, 3), (840, 650, 175, 12), (330, 880, 150, 8), (680, 900, 160, 0), (505, 90, 100, 4), (950, 420, 95, 6), (50, 440, 95, 2)]
    for x, y, r, a in fl:
        s.stem([(x, y), (x + 14, y + r), (x + 5, y + r * 1.3)], 10, G1)
    for i, (x, y, r, a) in enumerate(fl):
        c = [('#ffffff', '#dfeaf5'), ('#f9c3dd', '#f09ac4'), ('#ffffff', '#dfeaf5')][i % 3]
        s.daisy(x, y, r, *c, '#e8920e', '#ffd23c', 14, a, .7)
    for x, y, a in ((600, 380, -25), (330, 450, 40)):
        s.add(ell(x, y, 26, 21, a), '#c81e2c'); s.add(ell(*polar(x, y, 25, a), 11), '#26222e')
        for d, q in ((10, 60), (12, -70), (12, 170)):
            s.add(ell(*polar(x, y, d, a + q), 6), '#26222e')
    return s


def hibiscus():
    s = Scene('hibiscus', 'Tropische hibiscus', 'Bloemen', '#0f5a55', 9)
    s.rays(500, 500, 24, ['#0f5a55', '#17736b'])
    for i in range(14):
        a = i * 360 / 14
        x, y = polar(500, 500, 230, a)
        s.leaf(x, y, 330, 110, a, ['#2f9e62', '#1f7d4a'][i % 2], ['#7cc65a', '#4fae58'][i % 2], 6)
    def hib(x, y, r, c, a):
        for i in range(5):
            d = a + i * 72
            cx, cy = polar(x, y, r * .55, d)
            g = unary_union([petal(x, y, r * .95, r * .8, d, 1)] + [ell(*polar(cx, cy, r * .28, d + q), r * .22) for q in (-80, -40, 0, 40, 80)])
            s.add(g, c[i % 2], [(polar(x, y, r * .45, d + q), polar(x, y, r * .85, d + q * 1.3)) for q in (-18, 0, 18)])
            s.add(petal(x, y, r * .5, r * .34, d, 0), c[2])
        s.add(stroke([(x, y), (x + r * .3, y - r * .2), (x + r * .62, y - r * .3)], r * .09), '#ffe28a')
        for k in range(6):
            s.add(ell(x + r * (.4 + k * .05), y - r * (.23 + .012 * k) + (r * .08 if k % 2 else -r * .08), r * .04), '#f7a51e')
    hib(500, 480, 260, ('#ef476f', '#f77a96', '#a3123f'), -90)
    hib(210, 220, 165, ('#ffb52e', '#ffd267', '#d9480f'), -60); hib(810, 240, 160, ('#f9f3ff', '#e9d5f7', '#b83ba5'), -100)
    hib(230, 790, 170, ('#f9f3ff', '#e9d5f7', '#b83ba5'), -70); hib(790, 800, 175, ('#ffb52e', '#ffd267', '#d9480f'), -40)
    return s


def bloemenkrans():
    s = Scene('bloemenkrans', 'Bloemenkrans', 'Bloemen', '#fff4e0', 10)
    s.rays(500, 500, 32, ['#fff4e0', '#fde8c4'])
    for i in range(24):
        a = i * 15
        x, y = polar(500, 500, 335, a)
        s.leaf(x, y, 140, 58, a + (35 if i % 2 else -20), '#3f8f4f', '#8cc152', 3)
        s.leaf(x, y, 120, 50, a + 180 + (30 if i % 2 else -30), '#2f6f5a', '#6fb38a', 3)
    for i in range(8):
        a = i * 45
        x, y = polar(500, 500, 345, a)
        if i % 2 == 0:
            s.rose(x, y, 100, [['#d92c55', '#ee6585', '#f8a3b4', '#a3143c'], ['#f0803a', '#f8a868', '#fccb9b', '#cf5a1c']][i // 2 % 2], a)
        else:
            s.daisy(x, y, 95, '#ffffff', '#dfe6f5', '#e8920e', '#ffd23c', 11, a)
    for i in range(8):
        a = i * 45 + 22.5
        x, y = polar(500, 500, 340, a)
        for k in range(5):
            s.add(ell(*polar(x, y, 24, a + k * 72), 21), '#7a6bd0' if i % 2 else '#4f8fd6')
        s.add(ell(x, y, 14), '#ffd23c')
    s.butterfly(500, 520, 150, ['#3a2a6b', '#7a6bd0', '#ffd23c', '#4f8fd6'], '#2b2140', 0)
    return s


ALL = [rozen, zonnebloemen, tulpen, klaprozen, lotus, margrieten, hibiscus, bloemenkrans]
