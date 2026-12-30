from kit import *
from land import planks, window, bird
from space import stars


def cloth(s, y, n, c1, c2, vy=260):
    """Checkered table cloth in perspective."""
    top = 1000
    rows = [y]
    h = 22
    while rows[-1] < top:
        rows.append(rows[-1] + h); h *= 1.32
    for r in range(len(rows) - 1):
        for i in range(-n, n):
            f = lambda k, yy: 500 + k * 95 * (yy - vy) / (y - vy) * .62
            g = poly((f(i, rows[r]), rows[r]), (f(i + 1, rows[r]), rows[r]), (f(i + 1, rows[r + 1]), rows[r + 1]), (f(i, rows[r + 1]), rows[r + 1]))
            s.inside(FRAME, g, c1 if (i + r) % 2 else c2)


def theepot():
    s = Scene('theepot', 'Theetijd', 'Stilleven', '#cfe8dc', 61)
    for i in range(10):
        s.add(rect(i * 100, 0, 100, 660), ['#cfe8dc', '#e4f3ea'][i % 2])
    for i in range(5):
        for j in range(3):
            x, y = 50 + i * 200 + (j % 2) * 100, 110 + j * 200
            for k in range(5):
                s.add(ell(*polar(x, y, 17, k * 72 - 90), 15), '#f4a6b8')
            s.add(ell(x, y, 11), '#ffd95e')
    cloth(s, 640, 11, '#ffffff', '#e8606f')
    B, L, D, G = '#3b82c4', '#8fc1ea', '#235a94', '#f5b63c'
    s.add(ell(420, 760, 330, 60), '#f4f7fb'); s.add(ell(420, 752, 260, 42), '#c9d8ea')
    s.add(blob((610, 470), (720, 420), (780, 500), (740, 620), (620, 670), (600, 640), (700, 590), (725, 510), (690, 470), (620, 510)), D)
    s.add(blob((230, 640), (130, 560), (100, 440), (60, 380), (110, 365), (160, 420), (190, 500), (260, 520)), B); s.add(stroke([(62, 380), (112, 362)], 20, smooth=False), G)
    pot = blob((420, 380), (560, 400), (650, 490), (660, 610), (580, 720), (420, 745), (260, 720), (180, 610), (190, 490), (280, 400)); s.add(pot, B)
    s.inside(pot, rect(0, 460, 1000, 26), G); s.inside(pot, rect(0, 660, 1000, 24), G); s.inside(pot, rect(0, 486, 1000, 174), '#f4f7fb'); s.inside(pot, rect(0, 684, 1000, 100), D)
    for x, c in ((270, 0), (420, 1), (570, 0)):
        for a in (150, 30, 200, -20):
            s.inside(pot, petal(x, 573, 84, 34, a, 0), ['#4fa35a', '#8cc66a'][a % 4 == 0])
        s.rose(x, 573, 50, [['#d92c55', '#ee6585', '#f8a3b4', '#a3143c'], ['#f0803a', '#f8a868', '#fccb9b', '#cf5a1c']][c], 20)
    s.add(ell(420, 388, 118, 26), D); s.add(clean(ell(420, 384, 104, 62).intersection(rect(0, 0, 1000, 386))), L); s.add(ell(420, 308, 26), G)
    s.add(rect(362, 735, 116, 26, 8), D)
    # Cup
    s.add(ell(790, 855, 170, 44), '#f4f7fb'); s.add(ell(790, 850, 120, 27), '#c9d8ea')
    s.add(blob((880, 730), (950, 720), (960, 780), (890, 820), (870, 800), (925, 775), (920, 750), (880, 755)), D)
    cup = blob((680, 690), (900, 690), (890, 780), (840, 850), (740, 850), (690, 780)); s.add(cup, B); s.inside(cup, rect(600, 770, 400, 22), G); s.inside(cup, rect(600, 792, 400, 90), L)
    s.add(ell(790, 692, 113, 29), '#f4f7fb'); s.add(ell(790, 696, 94, 20), '#b5651f')
    for x in (750, 800, 850):
        s.add(stroke([(x, 660), (x + 18, 615), (x - 8, 570), (x + 10, 520)], 20, 9), '#ffffff')
    # Cookies and lemon
    for x, y in ((110, 880), (230, 910), (160, 835)):
        s.add(ell(x, y, 70, 40), '#d99a52')
        for dx, dy in ((-32, -6), (0, 14), (28, -10), (-4, -18), (36, 12)):
            s.add(ell(x + dx, y + dy, 11, 8), '#6b3f22')
    s.add(ell(470, 910, 66), '#f5b63c'); s.add(ell(470, 910, 54), '#fff6d0')
    for i in range(8):
        s.add(ring_part(470, 910, 8, 46, i * 45 + 5, i * 45 + 40), '#ffd95e')
    return s


def cupcakes():
    s = Scene('cupcakes', 'Cupcakes', 'Stilleven', '#fbd7e4', 62)
    s.rays(500, 420, 28, ['#fbd7e4', '#fdeaf1'])
    for i in range(13):
        x = i * 84 - 5; c = ['#ef476f', '#ffb52e', '#2fa0c9', '#5cb84f', '#9450bd'][i % 5]; y = 60 + 46 * math.sin(math.pi * ((x % 500) / 500))
        s.add(poly((x, y - 8), (x + 70, y - 8 + 4), (x + 35, y + 84)), c)
    s.line([(-10, 50), (250, 104), (500, 50), (750, 104), (1010, 50)])
    s.add(rect(0, 800, 1000, 200), '#8fd0c4')
    for i in range(12):
        s.add(ell(45 + i * 83, 802, 44, 40), ['#ffffff', '#d9f1ec'][i % 2])
    s.add(rect(0, 770, 1000, 32), '#ffffff')
    def cake(x, y, k, wrap, ice, top, cherry=True):
        w = 170 * k
        for i in range(9):
            a, b = -1 + 2 * i / 9, -1 + 2 * (i + 1) / 9
            s.add(poly((x + a * w, y - 170 * k), (x + b * w, y - 170 * k), (x + b * w * .72, y), (x + a * w * .72, y)), wrap[i % 2])
        s.add(ell(x, y - 178 * k, w * 1.08, 34 * k), '#c9854a')
        for i, (r, h) in enumerate(((1.08, 0), (.86, 66), (.62, 128), (.36, 184))):
            yy = y - (205 + h) * k
            g = unary_union([ell(x + d * w * r * .72, yy + abs(d) ** 2 * 10 * k, w * r * .36, 48 * k) for d in (-1, -.5, 0, .5, 1)]); s.add(g, ice[i % 2])
            s.inside(g, stroke([(x - w * r, yy + 26 * k), (x, yy + 8 * k), (x + w * r, yy - 30 * k)], 13 * k), ice[2])
        s.add(blob((x - 30 * k, y - 415 * k), (x - 8 * k, y - 475 * k), (x + 22 * k, y - 490 * k), (x + 34 * k, y - 420 * k)), ice[1])
        for i in range(12):
            a = i * 137.5; q = math.sqrt((i + .5) / 12); px, py = x + math.cos(math.radians(a)) * q * w * .82, y - 268 * k + math.sin(math.radians(a)) * q * 95 * k
            s.add(affinity.rotate(rect(px - 14 * k, py - 5.5 * k, 28 * k, 11 * k + 2, 5 * k), a), top[i % 3])
        if cherry:
            s.add(ell(x + 6 * k, y - 480 * k, 36 * k), '#c81e2c'); s.add(ell(x - 5 * k, y - 492 * k, 11 * k), '#ffffff'); s.line([(x + 8 * k, y - 514 * k), (x + 26 * k, y - 556 * k), (x + 60 * k, y - 574 * k)])
        else:
            s.add(star(x + 5 * k, y - 492 * k, 50 * k, 23 * k, 5), '#ffd95e')
    C = ('#ef476f', '#ffb52e', '#2fa0c9')
    cake(215, 800, .82, ('#9450bd', '#b984dc'), ('#fff3d6', '#fbe3a8', '#f2cc7a'), C, False); cake(790, 800, .82, ('#2fa0c9', '#8fd0ee'), ('#8a5230', '#a86a40', '#6b3f22'), ('#ffffff', '#ffb52e', '#ef476f'), False)
    cake(500, 900, 1.12, ('#ef476f', '#ffffff'), ('#ff9fbe', '#ffc4d6', '#f57aa2'), ('#ffffff', '#2fa0c9', '#ffd95e'))
    for x, y, a in ((120, 910, 20), (250, 950, -30), (780, 930, 40), (900, 890, -15), (700, 965, 10)):
        s.add(affinity.rotate(rect(x, y, 46, 18, 8), a), C[int(x) % 3])
    return s


def fruitschaal():
    s = Scene('fruitschaal', 'Fruitschaal', 'Stilleven', '#fde9c4', 63)
    s.bands(0, 700, ['#fdf3dc', '#fde9c4', '#fbdba0', '#fde9c4', '#fdf3dc'], 30, 1); cloth(s, 700, 11, '#3f8fc0', '#eaf4fa')
    # Pineapple
    for i in range(9):
        a = -90 + (i - 4) * 17; s.add(petal(330, 230, 215 - abs(i - 4) * 16, 44, a, 0), ['#2f7d3b', '#5cab50'][i % 2])
    p = ell(330, 390, 118, 180); s.add(p, '#d9942b')
    for r in range(-6, 8):
        for k in range(-3, 4):
            x, y = 330 + k * 54 + (r % 2) * 27, 390 + r * 31; d = poly((x, y - 29), (x + 25, y), (x, y + 29), (x - 25, y)); s.inside(p, d, ['#f5b63c', '#ffd267'][r % 2])
    # Bananas
    for i, c in enumerate(('#e8b52c', '#ffd23c', '#ffe37a')):
        s.add(blob((560 + i * 30, 230 - i * 8), (590 + i * 30, 225 - i * 8), (680 + i * 32, 340), (690 + i * 34, 480), (640 + i * 36, 580), (600 + i * 34, 560), (630 + i * 28, 440), (610 + i * 28, 340)), c)
    s.add(rect(556, 196, 90, 44, 12), '#7a5a2c')
    def apple(x, y, r, c, l, d):
        g = blob((x, y - r * .8), (x + r * .55, y - r), (x + r, y - r * .3), (x + r * .75, y + r * .7), (x + r * .2, y + r), (x - r * .2, y + r), (x - r * .75, y + r * .7), (x - r, y - r * .3), (x - r * .55, y - r)); s.add(g, c)
        s.inside(g, clean(g.difference(affinity.translate(g, -r * .28, -r * .16))), d); s.add(ell(x - r * .45, y - r * .35, r * .22, r * .34, 25), l)
        s.add(stroke([(x, y - r * .72), (x + r * .08, y - r * 1.25)], r * .13), '#6b4426'); s.leaf(x + r * .08, y - r * 1.0, r * .75, r * .4, -25, '#2f7d3b', '#7cc65a', 2)
    # Grapes
    for r in range(6):
        for k in range(6 - r):
            x, y = 755 + (k - (5 - r) / 2) * 50, 440 + r * 44
            s.add(ell(x, y, 30), ['#6b2c91', '#8e4db8'][(r + k) % 2]); s.add(ell(x - 9, y - 10, 8), '#d3aeea')
    s.leaf(760, 420, 130, 90, -30, '#2f7d3b', '#7cc65a'); s.leaf(745, 420, 120, 85, -150, '#2f7d3b', '#7cc65a')
    apple(480, 470, 112, '#d92c36', '#f9a3a0', '#a31a2a'); apple(215, 540, 96, '#7cc65a', '#d9f2b8', '#4f9a3f'); apple(610, 560, 96, '#f28433', '#fcc78c', '#c9601f')
    s.add(ell(390, 590, 88), '#f7943c'); s.add(ell(390, 590, 74), '#fff0cc')
    for i in range(9):
        s.add(ring_part(390, 590, 9, 66, i * 40 + 4, i * 40 + 36), '#ffb04a')
    b = clean(blob((100, 590), (500, 620), (900, 590), (860, 760), (700, 880), (500, 900), (300, 880), (140, 760)).intersection(rect(0, 612, 1000, 400))); s.add(b, '#2f62ad')
    for i in range(3):
        s.inside(b, stroke([(80, 650 + i * 85), (500, 690 + i * 85), (920, 650 + i * 85)], 22), '#8fb4e3' if i % 2 else '#ffffff')
    for i in range(9):
        x = 150 + i * 88; y = 745 - ((x - 500) / 400) ** 2 * 32
        for k in range(6):
            s.inside(b, petal(x, y, 27, 18, k * 60, 0), '#ffffff')
        s.inside(b, ell(x, y, 8), '#ffd23c')
    s.add(rect(390, 885, 220, 40, 10), '#234a86')
    # Loose fruit
    for x, y in ((110, 900), (185, 935)):
        s.add(ell(x, y, 40), '#c81e3a'); s.add(ell(x - 12, y - 12, 10), '#f9a3a0')
    s.line([(110, 862), (150, 800), (185, 897)])
    st = blob((830, 880), (880, 850), (930, 880), (925, 940), (880, 985), (835, 940)); s.add(st, '#e8303f')
    for dx, dy in ((-24, 0), (0, 18), (24, 0), (-10, 42), (12, 46), (0, -10)):
        s.add(ell(880 + dx, 905 + dy, 7, 9), '#ffd95e')
    for a in (-150, -120, -90, -60, -30):
        s.add(petal(880, 872, 44, 20, a, 0), '#5cab50')
    return s


def koffie():
    s = Scene('koffie', 'Koffie met boek', 'Stilleven', '#8a5a3c', 64)
    planks(s, 0, 0, 1000, 1000, 8, ['#a8734a', '#956240', '#b58054'])
    for i in range(8):
        s.line([(40 + i * 97 % 500, 60 + i * 125), (300 + i * 60, 72 + i * 125), (560 + i * 50, 58 + i * 125)])
    s.leaf(760, 90, 280, 120, 150, '#2f7d5b', '#6cbf7a', 6); s.leaf(840, 120, 260, 110, 80, '#2f7d5b', '#6cbf7a', 6); s.leaf(820, 60, 220, 100, 20, '#2f7d5b', '#6cbf7a', 6)
    s.daisy(820, 90, 100, '#ffffff', '#ece3f4', '#e8920e', '#ffd23c', 12)
    # Open book
    R = lambda g: affinity.rotate(g, -10, origin=(330, 700))
    s.add(R(rect(30, 520, 620, 400, 14)), '#2f4f8a')
    for x0, x1 in ((50, 340), (340, 630)):
        s.add(R(rect(x0, 535, 290, 365, 6)), '#fff6e2')
        for i in range(8):
            w = 240 if i % 4 != 3 else 140
            if x0 == 50 or i > 3:
                s.add(R(rect(x0 + 24, 565 + i * 40, w, 13)), '#cbb798')
    s.add(R(rect(364, 560, 240, 145)), '#a5def3'); s.add(R(poly((364, 705), (440, 600), (500, 660), (545, 610), (604, 705))), '#6fae6a'); s.add(R(ell(560, 592, 20)), '#ffd23c')
    s.add(R(rect(325, 535, 30, 440)), '#d92c43')
    # Cup from above
    s.add(ell(600, 390, 275), '#dfe6ee'); s.add(ell(600, 390, 245), '#ffffff')
    for i in range(20):
        s.add(petal(600, 390, 238, 40, i * 18, 0), ['#3b82c4', '#8fc1ea'][i % 2])
    s.add(affinity.rotate(rect(740, 362, 145, 56, 24), 35, origin=(600, 390)), '#dfe6ee'); s.add(affinity.rotate(rect(770, 376, 92, 28, 13), 35, origin=(600, 390)), '#3b82c4')
    s.add(ell(600, 390, 182), '#ffffff'); s.add(ell(600, 390, 160), '#8a4f28'); s.add(ell(600, 390, 142), '#b8733c')
    for i in range(5):
        k = 1 - i * .18; y = 325 + i * 26
        s.add(blob((600, y + 105 * k), (600 - 95 * k, y + 20 * k), (600 - 60 * k, y - 45 * k), (600, y - 14 * k), (600 + 60 * k, y - 45 * k), (600 + 95 * k, y + 20 * k)), ['#fbe9cc', '#b8733c'][i % 2])
    # Spoon, beans, croissant
    s.add(stroke([(120, 90), (300, 210)], 22, smooth=False), '#c3ccd6'); s.add(ell(335, 235, 62, 40, 34), '#c3ccd6'); s.add(ell(335, 235, 46, 27, 34), '#e9eef3')
    for x, y, a in ((70, 260, 20), (130, 320, 80), (60, 390, 130), (180, 400, 10), (920, 420, 60), (940, 520, 110), (240, 60, 45), (410, 60, 100)):
        s.add(ell(x, y, 36, 24, a), '#5c3520'); s.add(affinity.rotate(blob((x - 30, y - 3), (x, y - 8), (x + 30, y - 3), (x + 30, y + 3), (x, y - 1), (x - 30, y + 3)), a, origin=(x, y)), '#8a5a3c')
    cr = [(720, 940), (690, 850), (740, 760), (830, 730), (920, 770), (950, 860)]
    line = LineString(spline(cr, False))
    for i in range(9):
        t = (i + .5) / 9; p, q = line.interpolate(t, True), line.interpolate(min(t + .02, 1), True); a = math.degrees(math.atan2(q.y - p.y, q.x - p.x))
        s.add(ell(p.x, p.y, 46, 34 + 48 * math.sin(math.pi * t), a), ['#d98a3a', '#f0ae5c'][i % 2])
    return s


# ---------- Gebouwen en voertuigen ----------

def grachten():
    s = Scene('grachtenpanden', 'Grachtenpanden', 'Gebouwen', '#a5def3', 65)
    s.bands(0, 640, ['#8fd0ee', '#a5def3', '#c4eaf8', '#e2f5fb'], 14, 1); s.cloud(200, 80, 220, '#ffffff', '#e6f4fa'); s.cloud(800, 70, 240, '#ffffff', '#e6f4fa')
    F = '#fff6ea'
    houses = [(0, 190, '#b5493c', '#8f3a30', 'trap'), (190, 170, '#e0a24a', '#b87c2c', 'klok'), (360, 200, '#4f7f9f', '#3a617d', 'hals'), (560, 180, '#7a9a5b', '#5c7a42', 'trap'), (740, 130, '#c9708a', '#a3506a', 'punt'), (870, 135, '#8a5a3c', '#6b4228', 'klok')]
    for k, (x, w, c, d, top) in enumerate(houses):
        y = 270 + (k * 37) % 60; m = x + w / 2; y1 = 720
        if top == 'trap':
            for i in range(5):
                s.add(rect(x + i * w * .1, y - 26 * (i + 1), w * (1 - .2 * i), 27), [d, F][i % 2])
        elif top == 'klok':
            s.add(blob((x + 4, y + 4), (x + w * .16, y - 40), (x + w * .28, y - 100), (m, y - 140), (x + w * .72, y - 100), (x + w * .84, y - 40), (x + w - 4, y + 4)), F); s.add(blob((x + w * .2, y), (x + w * .26, y - 50), (x + w * .36, y - 92), (m, y - 118), (x + w * .64, y - 92), (x + w * .74, y - 50), (x + w * .8, y)), c)
        elif top == 'hals':
            s.add(rect(x + w * .26, y - 130, w * .48, 135), c); s.add(blob((x + 4, y), (x + w * .1, y - 40), (x + w * .26, y - 90), (x + w * .26, y)), F); s.add(blob((x + w - 4, y), (x + w * .9, y - 40), (x + w * .74, y - 90), (x + w * .74, y)), F); s.add(poly((x + w * .2, y - 128), (m, y - 178), (x + w * .8, y - 128)), F)
        else:
            s.add(poly((x, y + 2), (m, y - 150), (x + w, y + 2)), d); s.add(poly((x + w * .2, y), (m, y - 105), (x + w * .8, y)), c)
        s.add(ell(m, y - 45, 19), F); s.add(ell(m, y - 45, 12), '#33465c')
        s.add(rect(x, y, w, y1 - y), c)
        for i in range(3):
            s.add(rect(x, y + 118 + i * 104, w, 12), d) if y + 130 + i * 104 < 600 else None
        n = 3 if w > 160 else 2
        for r in range(3):
            for i in range(n):
                ww = w / n * .62; wx = x + (i + .5) * w / n - ww / 2; wy = y + 22 + r * 104
                s.add(rect(wx - 5, wy - 5, ww + 10, 86), F); s.add(rect(wx + 3, wy + 3, ww - 6, 30), ['#5f86a8', '#ffe28a'][(k + r + i) % 3 == 0]); s.add(rect(wx + 3, wy + 39, ww - 6, 33), ['#8fb4d0', '#ffd05c'][(k + r + i) % 3 == 0])
        s.add(rect(m - 26, 634, 52, 88), F); s.add(rect(m - 19, 660, 38, 62), ['#2f6f5a', '#b3202c', '#234a86'][k % 3]); s.add(rect(m - 19, 641, 38, 14), '#ffe28a')
    planks(s, 0, 720, 1000, 26, 1, ['#c9b9a5']); 
    for i in range(20):
        for r in range(2):
            s.add(rect(i * 52 - (r * 26), 746 + r * 22, 52, 22), ['#9a7a68', '#b0907c'][(i + r) % 2])
    s.bands(790, 1000, ['#2f7f8f', '#3f97a5', '#58b2ba', '#3f97a5', '#2f7f8f'], 7, 2.2)
    for x in (130, 480, 910):
        s.tree(x, 735, 210, ['#3f8f4f', '#5cab50', '#2f7340'], '#6b4426')
    # Bike and boat
    for x in (612, 700):
        s.add(clean(ell(x, 712, 31).difference(ell(x, 712, 20))), '#26222e')
    s.add(stroke([(612, 712), (640, 668), (685, 668), (700, 712)], 11, smooth=False), '#d92c36'); s.add(stroke([(640, 668), (660, 712), (685, 668)], 11, smooth=False), '#d92c36'); s.add(rect(622, 648, 36, 13, 5), '#26222e'); s.add(stroke([(685, 672), (680, 640), (705, 636)], 10, smooth=False), '#26222e')
    s.add(blob((190, 850), (400, 862), (640, 850), (610, 920), (420, 938), (230, 920)), '#234a86'); s.add(stroke([(196, 862), (400, 878), (634, 862)], 16), '#ffffff'); s.add(rect(300, 795, 220, 66, 8), F)
    for i in range(4):
        s.add(rect(314 + i * 50, 808, 40, 34, 4), '#8fb4d0')
    s.add(rect(286, 782, 248, 18, 6), '#b3202c')
    return s


def kasteel():
    s = Scene('kasteel', 'Sprookjeskasteel', 'Gebouwen', '#f7c7dc', 66)
    s.bands(0, 640, ['#7f8fe0', '#a59be8', '#cdaaea', '#f0bfe0', '#fbd9d6', '#fdebc9'], 18, 1); s.cloud(150, 200, 260, '#ffffff', '#f4e6f7'); s.cloud(860, 150, 260, '#ffffff', '#f4e6f7')
    for i, c in enumerate(('#ef476f', '#f7943c', '#ffd95e', '#5cb84f', '#4f8fd6', '#9450bd')):
        r = 560 - i * 26; s.inside(rect(0, 0, 1000, 640), clean(ell(500, 640, r).difference(ell(500, 640, r - 26))), c)
    s.hill([(-20, 600), (250, 540), (750, 540), (1020, 600)], '#8fcf7a')
    W, V, R, R2 = '#f6efe6', '#d9cbd3', '#4f6fd0', '#7f9aee'
    def tower(x, y, w, h, roof, flag='#ef476f'):
        s.add(rect(x - w / 2, y - h, w * .65, h), W); s.add(rect(x + w * .15, y - h, w * .35, h), V); s.add(rect(x - w * .6, y - h - 22, w * 1.2, 26, 4), V)
        for i in range(4):
            s.add(rect(x - w * .6 + i * w * .33, y - h - 40, w * .21, 20), W)
        s.add(poly((x - w * .55, y - h - 38), (x, y - h - 38 - roof), (x + w * .1, y - h - 38)), R2); s.add(poly((x + w * .1, y - h - 38), (x, y - h - 38 - roof), (x + w * .55, y - h - 38)), R)
        s.add(rect(x - 4, y - h - 38 - roof - 34, 9, 44), '#8a5229'); s.add(poly((x + 5, y - h - 72 - roof), (x + 50, y - h - 58 - roof), (x + 5, y - h - 44 - roof)), flag)
        for i in range(max(1, int(h / 130))):
            wy = y - h + 34 + i * 105; g = clean(rect(x - w * .16, wy + 14, w * .32, 40).union(ell(x, wy + 14, w * .16))); s.add(g, '#5a4a8a'); s.add(rect(x - w * .08, wy + 18, w * .16, 30), '#ffe28a')
    tower(500, 640, 130, 370, 150); tower(370, 660, 96, 270, 120, '#ffd95e'); tower(630, 660, 96, 270, 120, '#ffd95e')
    s.add(rect(260, 560, 480, 190), W)
    for r in range(4):
        for i in range(8):
            if (r * 3 + i) % 4 == 0:
                s.add(rect(270 + i * 60 - (r % 2) * 10, 580 + r * 42, 44, 24, 4), V)
    for i in range(9):
        s.add(rect(260 + i * 55, 528, 34, 34), W)
    s.add(rect(255, 552, 490, 18), V)
    tower(230, 780, 120, 260, 140, '#5cb84f'); tower(770, 780, 120, 260, 140, '#5cb84f')
    s.add(clean(rect(430, 640, 140, 120).union(ell(500, 640, 70))), '#a8733f'); s.add(clean(rect(445, 645, 110, 115).union(ell(500, 645, 55))), '#7a4d2b')
    for i in range(3):
        s.add(rect(462 + i * 32, 600, 11, 160), '#c98a4d')
    s.hill([(-20, 760), (200, 745), (400, 755), (600, 755), (800, 745), (1020, 760)], '#6fbf5b')
    s.add(blob((455, 752), (545, 752), (570, 830), (680, 900), (760, 1040), (300, 1040), (330, 920), (440, 850)), '#f2d9a0')
    for x, y, w in ((490, 800, 26), (530, 860, 34), (440, 910, 40), (570, 930, 46), (480, 970, 40)):
        s.add(ell(x, y, w, w * .45), '#d9b878')
    for x, y, h in ((80, 860, 230), (920, 860, 240), (170, 900, 150), (840, 910, 160)):
        s.tree(x, y, h, ['#3f8f4f', '#5cab50', '#2f7340'], '#6b4426')
    for i, (x, y) in enumerate(((60, 950), (150, 960), (240, 930), (250, 985), (800, 985), (890, 960), (960, 940), (720, 985))):
        s.stem([(x, y), (x, 1010)], 8, '#2f7340'); s.daisy(x, y, 38, *[('#ef476f', '#f9a0b4'), ('#ffffff', '#e9e3f7')][i % 2], '#f7a51e', '#ffd95e', 7, i * 9)
    return s


def trein():
    s = Scene('stoomtrein', 'Stoomtrein', 'Voertuigen', '#a5def3', 67)
    s.bands(0, 560, ['#8fd0ee', '#a5def3', '#c4eaf8', '#e2f5fb'], 14, 1)
    M = ('#8fa3c4', '#6a7fa6', '#ffffff', '#d5e2f0'); s.mountain(200, 540, 520, 300, *M); s.mountain(720, 540, 620, 340, *M)
    s.hill([(-20, 530), (250, 490), (600, 530), (1020, 480)], '#8fcf7a')
    for i in range(8):
        s.pine(40 + i * 135, 580 + (i % 2) * 14, 130 + (i * 31) % 50, '#3f8f5b', '#2a6b48', '#5c3a22', 3)
    s.hill([(-20, 600), (500, 580), (1020, 600)], '#6fbf5b')
    for x, y, r in ((250, 250, 50), (330, 190, 66), (440, 130, 80), (570, 100, 92), (720, 90, 96)):
        s.add(unary_union([ell(*polar(x, y, r * .55, k * 60 + r), r * .55) for k in range(6)] + [ell(x, y, r * .6)]), ['#ffffff', '#e2e8ef'][int(r) % 4 // 2]); s.add(ell(x - r * .2, y - r * .2, r * .45, r * .35), '#f4f7fa')
    R, D, G, K, Y = '#d2322d', '#9c2027', '#2f6f5a', '#2f3442', '#f5b63c'
    # Carriage
    s.add(rect(730, 440, 300, 270, 10), G); s.add(rect(715, 420, 310, 34, 14), '#1f4f45'); s.add(rect(730, 590, 300, 22), Y)
    for i in range(3):
        s.add(rect(755 + i * 92, 480, 72, 88, 10), '#fff6ea'); s.add(rect(764 + i * 92, 489, 54, 70, 7), '#ffe28a'); s.add(rect(764 + i * 92, 489, 54, 22), '#d2322d')
    s.add(rect(690, 680, 60, 18), K)
    # Locomotive, driving to the left
    s.add(rect(480, 370, 220, 330, 8), R); s.add(rect(455, 340, 270, 40, 14), D); s.add(rect(510, 410, 72, 110, 8), '#fff6ea'); s.add(rect(520, 420, 52, 90, 5), '#8fd8ef'); s.add(rect(605, 410, 72, 110, 8), '#fff6ea'); s.add(rect(615, 420, 52, 90, 5), '#5fb8dc'); s.add(rect(480, 560, 220, 22), Y)
    s.add(rect(180, 480, 310, 180, 20), G); s.add(rect(180, 480, 310, 46, 20), '#4f9a7c')
    for x in (240, 330, 420):
        s.add(rect(x, 476, 18, 188), Y)
    s.add(rect(140, 465, 64, 210, 14), K); s.add(ell(172, 570, 24, 62), '#5d6478')
    s.add(poly((222, 480), (232, 380), (286, 380), (296, 480)), K); s.add(poly((205, 385), (218, 330), (300, 330), (313, 385)), D); s.add(rect(212, 316, 94, 20, 6), Y)
    s.add(clean(ell(380, 482, 40, 52).intersection(rect(0, 0, 1000, 482))), Y); s.add(rect(366, 408, 28, 26, 6), '#c78a1c')
    s.add(rect(118, 500, 40, 54, 8), Y); s.add(ell(118, 527, 17, 25), '#fff6d0'); s.add(poly((118, 540), (-20, 610), (-20, 460), (118, 512)), '#fff3b8')
    s.add(rect(130, 655, 590, 40), D); s.add(poly((135, 690), (60, 780), (180, 780), (190, 690)), R)
    for i in range(3):
        s.add(poly((140 - i * 2 + i * 18, 700), (85 + i * 30, 775), (98 + i * 30, 775), (152 + i * 14, 700)), Y)
    def wheel(x, y, r, n, c):
        s.add(ell(x, y, r), K); s.add(ell(x, y, r * .82), c)
        for i in range(n):
            s.add(ring_part(x, y, r * .3, r * .7, i * 360 / n + 6, (i + 1) * 360 / n - 6), '#fbe3c0')
        s.add(ell(x, y, r * .2), Y)
    wheel(250, 735, 48, 6, R); wheel(400, 710, 76, 8, R); wheel(580, 710, 76, 8, R); wheel(800, 740, 44, 6, R); wheel(930, 740, 44, 6, R)
    s.add(rect(388, 700, 208, 21, 10), '#c3ccd6')
    s.add(rect(0, 784, 1000, 16), '#7d8698')
    for i in range(12):
        s.add(poly((i * 90 - 10, 800), (i * 90 + 38, 800), (i * 90 + 30, 838), (i * 90 - 22, 838)), '#7a4d2b')
    s.hill([(-20, 838), (1020, 838)], '#c9b9a5'); s.hill([(-20, 880), (300, 860), (700, 885), (1020, 860)], '#4f9f4a')
    for i in range(9):
        x, y = 60 + i * 112, 925 + (i % 2) * 34; s.stem([(x, y), (x, 1010)], 8, '#2f7340'); s.daisy(x, y, 40, *[('#ffd95e', '#ffe89a'), ('#ef476f', '#f9a0b4'), ('#ffffff', '#e9e3f7')][i % 3], '#c9601f', '#f7943c', 8, i * 11)
    return s


def zeilschip():
    s = Scene('zeilschip', 'Driemaster op zee', 'Voertuigen', '#8fd0ee', 68)
    s.bands(0, 620, ['#5fa8dc', '#84c0e8', '#aad6f0', '#cfe8f5', '#fdebc4'], 16, 1); s.sun(820, 170, 74, '#ffe066', '#fff3b8', '#fdf6d8'); s.cloud(170, 130, 250, '#ffffff', '#e6f4fa'); s.cloud(880, 400, 210, '#ffffff', '#e6f4fa')
    s.bands(600, 1000, ['#2f8fb8', '#247ba6'], 10, 1.6)
    W, V, B, L, D = '#fff6e2', '#ead9b4', '#8a5229', '#b5713a', '#5c3520'
    for x, h in ((330, 470), (520, 560), (700, 440)):
        s.add(rect(x - 8, 690 - h, 16, h), D)
    s.add(poly((180, 640), (60, 520), (70, 508), (215, 610)), D)
    def sail(x, y, w, h, c1, c2, m=0):
        g = blob((x - w * .42, y), (x, y + h * .03), (x + w * .42, y), (x + w * .5, y + h * .5), (x + w * .46, y + h), (x, y + h * .88), (x - w * .46, y + h), (x - w * .36, y + h * .5)); s.add(g, c1)
        for i in (1, 3):
            s.inside(g, rect(x - w * .6 + i * w * .24, y - 20, w * .24, h * 1.3), c2)
        s.add(rect(x - w * .5, y - 12, w, 14, 5), B)
    sail(330, 270, 160, 120, W, V); sail(330, 420, 200, 170, W, V); sail(520, 180, 160, 120, W, V); sail(520, 325, 200, 130, W, V); sail(520, 480, 230, 130, W, V); sail(700, 300, 140, 110, W, V); sail(700, 435, 175, 150, W, V)
    s.add(blob((300, 300), (240, 430), (110, 535), (200, 540), (300, 520)), '#f7823c'); s.add(blob((205, 420), (150, 500), (80, 522), (140, 522), (210, 480)), '#ffb52e')
    for x, y in ((330, 220), (520, 130), (700, 250)):
        s.add(poly((x + 6, y - 20), (x + 86, y - 4), (x + 60, y + 8), (x + 86, y + 22), (x + 6, y + 26)), '#d92c36')
    hull = blob((160, 640), (330, 675), (600, 680), (740, 640), (870, 570), (880, 640), (840, 770), (740, 850), (320, 850), (230, 780)); s.add(hull, B)
    for i, c in enumerate((L, B, L, D)):
        s.inside(hull, stroke([(140, 672 + i * 38), (340, 706 + i * 38), (620, 708 + i * 38), (900, 640 + i * 38)], 24), c)
    for i in range(7):
        x = 300 + i * 66; y = 742 - max(0, x - 600) * .17; s.add(rect(x, y, 32, 30), '#f5b63c'); s.add(ell(x + 16, y + 15, 9), '#26222e')
    s.add(rect(770, 560, 100, 20, 5), '#f5b63c'); s.add(rect(800, 600, 26, 32, 4), '#ffe28a'); s.add(rect(838, 594, 24, 32, 4), '#ffe28a')
    for k, (y, c) in enumerate(((800, '#3fa3c8'), (850, '#5fbcd8'), (905, '#2f8fb8'), (955, '#247ba6'))):
        pts = []
        for i in range(12):
            x = -60 + i * 100 + (k % 2) * 50; pts += [(x, y + 16), (x + 40, y - 14), (x + 72, y - 18), (x + 60, y + 2)]
        s.inside(FRAME, clean(Polygon(spline(pts, False) + [(1200, 1010), (-100, 1010)])), c)
        for i in range(5):
            s.add(blob((40 + i * 210 + k * 47, y + 28), (90 + i * 210 + k * 47, y + 18), (140 + i * 210 + k * 47, y + 28), (90 + i * 210 + k * 47, y + 32)).buffer(3), '#dff1f8')
    bird(s, 110, 290); bird(s, 160, 320, .8); bird(s, 620, 90)
    return s


# ---------- Winter ----------

def snow(s, n, avoid=()):
    for i in range(n):
        x, y = s.rnd.uniform(10, 990), s.rnd.uniform(10, 640)
        if not any(math.hypot(x - a, y - b) < r for a, b, r in avoid):
            s.add(ell(x, y, s.rnd.uniform(7, 12)), '#ffffff')


def sneeuwpop():
    s = Scene('sneeuwpop', 'Sneeuwpop', 'Winter', '#3f6fae', 71)
    s.bands(0, 700, ['#274b86', '#345f9e', '#4a7dba', '#6d9dd0', '#97bfe3'], 20, 1); snow(s, 40, ((500, 450, 330),))
    s.hill([(-20, 640), (250, 580), (700, 640), (1020, 570)], '#cfe2f2')
    for x, h in ((70, 330), (210, 240), (800, 260), (930, 380)):
        s.pine(x, 720, h, '#2f7a58', '#1d5a48', '#5c3a22', 4, '#ffffff')
    s.hill([(-20, 730), (400, 690), (1020, 740)], '#e9f3fa'); s.hill([(-20, 880), (500, 850), (1020, 900)], '#ffffff')
    W, V, K, R, G = '#ffffff', '#d5e6f3', '#2b2a33', '#d92c36', '#2f8f52'
    for x, y, r in ((500, 780, 190), (500, 540, 145), (500, 330, 112)):
        d = s.add(ell(x, y, r, r * .95), W); s.inside(d, clean(d.difference(ell(x - r * .22, y - r * .16, r * 1.02))), V)
    for m in (1, -1):
        s.add(stroke([(500 + m * 125, 520), (500 + m * 230, 450), (500 + m * 290, 380)], 17), '#7a4d2b'); s.add(ell(500 + m * 296, 372, 34), R); s.add(ell(500 + m * 270, 350, 15, 24, m * -40), R); s.add(affinity.rotate(rect(500 + m * 278 - 36, 398, 72, 22, 8), m * -35), W)
    for y in (490, 560, 630):
        s.add(ell(500, y, 15), K)
    s.add(poly((495, 335), (640, 362), (500, 372)).buffer(6), '#f7823c')
    for x in (460, 540):
        s.add(ell(x, 300, 15, 18), K)
    for i in range(5):
        a = 150 - i * 30; s.add(ell(500 + 58 * math.cos(math.radians(a)), 358 + 42 * math.sin(math.radians(a)), 8.5), K)
    s.both(ell(425, 352, 20, 14), '#f7b6c0')
    s.add(ell(500, 238, 140, 26), K); s.add(rect(412, 90, 176, 150, 10), K); s.add(rect(412, 188, 176, 34), R); s.add(ell(570, 196, 20, 11, -30), G); s.add(ell(588, 214, 20, 11, 30), G); s.add(ell(572, 212, 9), '#ffd95e')
    s.add(stroke([(395, 420), (500, 455), (605, 420)], 46), R)
    for i, x in enumerate((420, 480, 540)):
        s.add(affinity.rotate(rect(x, 412 + [10, 20, 14][i], 22, 48), [16, 0, -16][i]), W)
    for i in range(6):
        s.add(rect(560, 440 + i * 32, 50, 32), [R, W][i % 2])
    for i in range(3):
        s.add(rect(561 + i * 17, 632, 15, 28), R)
    # Presents and robin
    for x, y, w, h, c, d in ((130, 800, 150, 120, '#2f8f52', '#ffd95e'), (240, 860, 120, 90, '#9450bd', '#ffffff'), (740, 820, 160, 130, R, '#ffffff')):
        s.add(rect(x, y, w, h), c); s.add(rect(x + w * .42, y, w * .16, h), d); s.add(rect(x - 8, y - 4, w + 16, 28), c); s.add(rect(x + w * .42, y - 4, w * .16, 28), d); s.add(ell(x + w * .36, y - 20, 28, 16, 25), d); s.add(ell(x + w * .64, y - 20, 28, 16, -25), d)
    s.add(blob((860, 740), (910, 700), (960, 720), (965, 770), (920, 805), (870, 790)), '#8a5a3c'); s.add(blob((862, 745), (895, 735), (915, 775), (885, 798), (862, 780)), '#f0603a'); s.add(ell(890, 722, 9), K); s.add(poly((862, 725), (838, 735), (862, 742)), '#f5b63c')
    return s


def kerstboom():
    s = Scene('kerstboom', 'Kerstboom', 'Winter', '#7a2f3f', 72)
    for i in range(12):
        s.add(rect(i * 84, 0, 84, 760), ['#8f3a48', '#7a2f3f'][i % 2])
    planks(s, 0, 760, 1000, 240, 5, ['#a8733f', '#8f5f33'])
    window(s, 60, 120, 220, 260, '#fff6ea', '#274b86', '#345f9e')
    for x, y in ((110, 170), (220, 200), (130, 310), (240, 330), (180, 160), (90, 240)):
        s.add(ell(x, y, 9), '#ffffff')
    s.add(rect(45, 376, 250, 26, 6), '#fff6ea')
    # Fireplace
    for r in range(8):
        for i in range(5):
            s.inside(rect(715, 440, 285, 340), rect(690 + i * 70 + (r % 2) * 35, 440 + r * 43, 70, 43), ['#b5604a', '#c9775f'][(i + r) % 2])
    s.add(rect(690, 405, 320, 40, 6), '#7a4d2b'); s.add(clean(rect(780, 600, 200, 180).union(ell(880, 600, 100, 60))), '#2b2430')
    for k, c in enumerate(('#e8502e', '#ffb52e', '#fff0a8')):
        f = 1 - k * .3; s.add(blob((880 - 65 * f, 765), (880 - 70 * f, 690), (880 - 25 * f, 720 - 60 * f), (880 - 5 * f, 765 - 165 * f), (880 + 30 * f, 720 - 50 * f), (880 + 72 * f, 685), (880 + 65 * f, 765)), c)
    s.add(rect(800, 755, 160, 26, 12), '#7a4d2b')
    for i, c in enumerate(('#2f8f52', '#d92c36', '#2f6fd0')):
        x = 725 + i * 85; s.add(blob((x, 450), (x + 52, 450), (x + 52, 520), (x + 80, 555), (x + 60, 585), (x + 14, 570), (x + 2, 520)), c); s.add(rect(x - 6, 440, 64, 28, 8), '#ffffff')
    for x in (740, 960):
        s.add(rect(x - 13, 340, 26, 66), '#fff6ea'); s.add(blob((x, 292), (x + 13, 320), (x, 338), (x - 13, 320)), '#ffb52e')
    # Tree
    s.add(rect(445, 850, 80, 80), '#6b4426'); s.add(poly((405, 890), (565, 890), (545, 965), (425, 965)), '#d92c36'); s.add(rect(398, 880, 174, 24, 8), '#ffd95e')
    for i in range(5):
        by = 870 - i * 145; ww = 290 - i * 50; ty = by - 235; t = blob_tri(485, ty, by, ww); s.add(t, ['#2f7a4a', '#256640'][i % 2]); s.inside(t, poly((485, ty), (485 + ww * 1.2, by + 40), (485 + ww * .2, by + 40)), ['#1f5a3a', '#1b4f34'][i % 2])
        s.inside(t, stroke([(485 - ww * .9, by - 45), (485 - ww * .2, by - 18), (485 + ww * .75, by - 72)], 17), '#ffd95e')
        n = 5 - i // 2
        for k in range(n):
            x = 485 + (-.68 + 1.36 * k / (n - 1)) * ww * .95; y = by - 66 + 12 * math.cos((k - n / 2) * 1.2) - (18 if k % 2 else 0); c = ['#d92c36', '#4f93ea', '#f7943c', '#c56ad0'][(k + i) % 4]
            s.add(ell(x, y, 25), c); s.add(ell(x - 8, y - 8, 8.5), '#ffffff'); 
    s.add(star(485, 62, 72, 32, 5), '#ffd95e'); s.add(star(485, 62, 38, 17, 5), '#fff0a8')
    for x, y, w, h, c, d in ((110, 820, 160, 130, '#2f6fd0', '#ffffff'), (240, 880, 130, 90, '#f7943c', '#fff0a8'), (600, 860, 150, 110, '#9450bd', '#ffd95e'), (730, 900, 110, 80, '#2fa58a', '#ffffff')):
        s.add(rect(x, y, w, h), c); s.add(rect(x + w * .42, y, w * .16, h), d); s.add(rect(x, y + h * .42, w * .42, h * .17), d); s.add(rect(x + w * .58, y + h * .42, w * .42, h * .17), d); s.add(ell(x + w * .36, y - 13, 30, 16, 25), d); s.add(ell(x + w * .64, y - 13, 30, 16, -25), d); s.add(ell(x + w / 2, y - 8, 12), c)
    return s


def winterdorp():
    s = Scene('winterdorp', 'Winterdorp bij nacht', 'Winter', '#1c2f63', 73)
    s.bands(0, 620, ['#141f4a', '#1c2f63', '#29447f', '#3b5f9c', '#5a82b8'], 18, 1); stars(s, 22, avoid=((780, 160, 130), (500, 700, 480)))
    s.add(ell(780, 160, 92), '#fff3c4'); s.add(ell(755, 140, 20), '#ead9a0'); s.add(ell(810, 190, 15), '#ead9a0'); s.add(ell(800, 130, 11), '#ead9a0')
    M = ('#5f78a8', '#465c8c', '#e9f1f9', '#bccfe4'); s.mountain(180, 560, 560, 300, *M); s.mountain(640, 560, 620, 330, *M)
    s.hill([(-20, 540), (300, 500), (700, 550), (1020, 490)], '#bcd3ea')
    for i in range(9):
        s.pine(20 + i * 122, 580 - (i % 2) * 24, 140 + (i * 41) % 60, '#2f6f5f', '#1f5248', '#5c3a22', 3, '#ffffff')
    s.hill([(-20, 610), (300, 570), (700, 620), (1020, 570)], '#d9e8f5')
    def house(x, y, w, h, c, d):
        s.add(rect(x + w * .68, y - h - w * .5, w * .14, w * .34), '#8f4a3a'); s.add(rect(x + w * .65, y - h - w * .54, w * .2, w * .07, 3), '#ffffff')
        s.add(poly((x, y - h), (x + w / 2, y - h - w * .5), (x + w, y - h)), d); s.add(rect(x, y - h, w, h), c)
        s.add(poly((x - w * .13, y - h + w * .06), (x + w / 2, y - h - w * .6), (x + w * 1.13, y - h + w * .06), (x + w * 1.0, y - h + w * .1), (x + w / 2, y - h - w * .4), (x, y - h + w * .1)), '#ffffff'); s.add(ell(x + w / 2, y - h - w * .13, w * .09), '#ffe28a')
        window(s, x + w * .1, y - h * .78, w * .27, h * .42, '#fff6ea', '#ffe28a', '#ffc95e'); window(s, x + w * .63, y - h * .78, w * .27, h * .42, '#fff6ea', '#ffe28a', '#ffc95e'); s.add(rect(x + w * .41, y - h * .62, w * .19, h * .62), '#6b3a28'); s.add(ell(x + w * .505, y - h * .42, w * .055), '#2f8f52')
    house(60, 760, 230, 150, '#c9604a', '#a3483a'); house(730, 750, 220, 145, '#4f8f9f', '#3a707f')
    # Church
    s.add(rect(430, 470, 140, 270), '#e8d9c0'); s.add(rect(530, 470, 40, 270), '#cbb798'); s.add(poly((415, 475), (500, 300), (585, 475)), '#4a5f92'); s.add(poly((452, 398), (500, 300), (548, 398), (500, 380)), '#ffffff'); s.add(rect(494, 250, 12, 54), '#ffd95e'); s.add(rect(478, 264, 44, 12), '#ffd95e'); s.add(ell(490, 530, 33), '#fff6ea'); s.line([(490, 508), (490, 530), (505, 540)])
    s.add(clean(rect(462, 620, 56, 120).union(ell(490, 620, 28))), '#6b3a28')
    for x in (447, 548):
        s.add(rect(x - 9, 585, 18, 50, 8), '#ffe28a')
    house(300, 800, 170, 115, '#e0a24a', '#b87c2c'); house(560, 810, 180, 120, '#8f6fb5', '#6b5096')
    s.hill([(-20, 760), (250, 770), (500, 800), (750, 790), (1020, 750)], '#eef5fb'); s.add(blob((250, 880), (500, 840), (760, 870), (800, 930), (560, 980), (290, 960)), '#9fd0ea'); s.add(blob((330, 890), (500, 865), (680, 890), (560, 915), (400, 920)), '#c9e8f6')
    for x, c, d in ((420, '#d92c36', '#2f6fd0'), (590, '#2f8f52', '#f5b63c')):
        s.add(stroke([(x - 12, 900), (x - 16, 940)], 14, smooth=False), '#33405f'); s.add(stroke([(x + 12, 900), (x + 28, 935)], 14, smooth=False), '#33405f'); s.add(stroke([(x - 14, 860), (x - 46, 880)], 14, smooth=False), c); s.add(stroke([(x + 14, 860), (x + 46, 845)], 14, smooth=False), c); s.add(blob((x - 24, 905), (x - 18, 845), (x + 18, 845), (x + 24, 905)), c); s.add(ell(x, 825, 21), '#f7d3b8'); s.add(clean(ell(x, 822, 24, 24).intersection(rect(0, 0, 1000, 820))), d); s.add(ell(x, 794, 10), '#ffffff'); s.add(rect(x - 21, 842, 42, 14, 6), d)
    for x, y, h in ((60, 960, 250), (930, 970, 270), (170, 990, 160)):
        s.pine(x, y, h, '#2f7a58', '#1d5a48', '#5c3a22', 4, '#ffffff')
    snow(s, 24, ((780, 160, 110),))
    return s


ALL = [theepot, cupcakes, fruitschaal, koffie, grachten, kasteel, trein, zeilschip, sneeuwpop, kerstboom, winterdorp]
