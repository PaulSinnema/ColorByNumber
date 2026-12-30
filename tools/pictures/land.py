from kit import *


def planks(s, x, y, w, h, n, cols, vertical=False):
    for i in range(n):
        s.add(rect(x + i * w / n, y, w / n, h) if vertical else rect(x, y + i * h / n, w, h / n), cols[i % len(cols)])


def window(s, x, y, w, h, frame, glass, glass2):
    s.add(rect(x, y, w, h), frame)
    t = max(6, w * .09)
    pw, ph = (w - 3 * t) / 2, (h - 3 * t) / 2
    for i in range(2):
        for j in range(2):
            s.add(rect(x + t + i * (pw + t), y + t + j * (ph + t), pw, ph), glass if (i + j) % 2 else glass2)


def tiles(s, g, x0, y0, x1, y1, size, cols):
    y, r = y0, 0
    while y < y1:
        x = x0 - (size / 2 if r % 2 else 0)
        i = 0
        while x < x1:
            s.inside(g, rect(x, y, size, size * .7), cols[(i + r) % len(cols)]); x += size; i += 1
        y += size * .7; r += 1


def bird(s, x, y, k=1):
    s.line([(x - 22 * k, y - 6 * k), (x - 10 * k, y - 11 * k), (x, y)]); s.line([(x, y), (x + 10 * k, y - 11 * k), (x + 22 * k, y - 6 * k)])


def blokhut():
    s = Scene('blokhut', 'Blokhut aan het meer', 'Landschap', '#8fd0ee', 31)
    s.bands(0, 430, ['#6fbfe6', '#8fd0ee', '#b3e1f5', '#d8f1fa'], 18, 1)
    s.sun(180, 130, 55, '#ffd95e', '#fff0ae'); s.cloud(480, 110, 230, '#ffffff', '#e6f4fa'); s.cloud(860, 170, 220, '#ffffff', '#e6f4fa')
    M = ('#8fa3c4', '#6a7fa6', '#ffffff', '#d5e2f0')
    s.mountain(180, 470, 520, 270, *M); s.mountain(830, 470, 560, 300, *M); s.mountain(500, 480, 560, 360, *M)
    s.hill([(-20, 470), (250, 430), (600, 470), (1020, 420)], '#4d8f5b')
    for i in range(15):
        s.pine(20 + i * 70, 520 + (i % 3) * 8, 120 + (i * 37) % 50, '#2f6f4f', '#1f5540', '#5c3a22', 3)
    s.hill([(-20, 540), (300, 510), (700, 540), (1020, 520)], '#7cbf4a')
    s.bands(700, 1000, ['#5cb0d8', '#7cc6e4', '#3f97c4', '#5cb0d8', '#7cc6e4'], 8, 2)
    s.add(blob((-60, 700), (200, 690), (500, 720), (800, 690), (1060, 700), (1060, 740), (800, 745), (500, 770), (200, 745), (-60, 745)), '#5ba946')
    # Cabin
    s.add(rect(720, 340, 56, 130), '#9a5b4a')
    for i in range(3):
        s.add(rect(714 + (i % 2) * 34, 356 + i * 30, 34, 18), '#b9786a')
    planks(s, 380, 480, 400, 230, 7, ['#b5713a', '#c98a4d'])
    for i in range(7):
        for x in (380, 780):
            s.add(ell(x, 480 + (i + .5) * 230 / 7, 16), '#e3b577'); s.add(ell(x, 480 + (i + .5) * 230 / 7, 8), '#8a5229')
    s.add(poly((330, 500), (580, 310), (830, 500), (790, 515), (580, 355), (370, 515)), '#7a2f2a')
    s.add(poly((400, 482), (580, 350), (760, 482)), '#c98a4d'); s.add(ell(580, 432, 30), '#7a2f2a'); s.add(ell(580, 432, 20), '#ffe28a')
    planks(s, 540, 570, 80, 140, 4, ['#8a3b2a', '#a34d38'], True); s.add(ell(608, 645, 6), '#ffd95e')
    window(s, 425, 565, 84, 80, '#fff6ea', '#ffe28a', '#ffd05c'); window(s, 652, 565, 84, 80, '#fff6ea', '#ffe28a', '#ffd05c')
    for x in (425, 652):
        s.add(rect(x - 6, 647, 96, 20, 4), '#8a5229')
        for i in range(4):
            s.add(ell(x + 10 + i * 21, 643, 12), ['#ef476f', '#ffb52e'][i % 2])
    s.add(poly((545, 710), (615, 710), (660, 760), (520, 765)), '#e8cf9f')
    # Jetty and canoe
    planks(s, 560, 760, 90, 170, 6, ['#a8733f', '#c08a52'])
    s.add(blob((180, 850), (240, 880), (400, 880), (460, 845), (430, 920), (320, 940), (210, 920)), '#d9402f'); s.add(blob((195, 862), (320, 850), (445, 860), (320, 888)), '#8a5229')
    s.pine(110, 760, 330, '#3f8f5b', '#2a6b48', '#5c3a22', 5); s.pine(910, 770, 360, '#3f8f5b', '#2a6b48', '#5c3a22', 5); s.pine(250, 740, 200, '#3f8f5b', '#2a6b48', '#5c3a22', 4)
    for x, y, r in ((40, 790, 34), (95, 810, 26), (960, 800, 36), (890, 812, 24)):
        s.add(ell(x, y, r * 1.4, r), '#9aa5b0'); s.add(ell(x - 6, y - 6, r * .8, r * .5), '#c3ccd4')
    bird(s, 330, 200); bird(s, 390, 230, .8); bird(s, 700, 80)
    return s


def bergmeer():
    s = Scene('bergmeer', 'Bergmeer bij zonsopkomst', 'Landschap', '#f9c08a', 32)
    s.bands(0, 480, ['#5b5aa6', '#8a6cb4', '#c081b0', '#ee9a9a', '#fbbd8b', '#fde0a0'], 12, .9)
    s.sun(500, 400, 95, '#fff6d8', '#ffe28a', '#fdd27a')
    s.mountain(150, 540, 620, 380, '#8d86bd', '#665f9c', '#f9e3e6', '#d9c3da'); s.mountain(870, 540, 600, 420, '#8d86bd', '#665f9c', '#f9e3e6', '#d9c3da')
    s.mountain(330, 545, 380, 190, '#7a9a9e', '#587a82', '#e9eef0', '#c4d3d6'); s.mountain(690, 545, 360, 170, '#7a9a9e', '#587a82', '#e9eef0', '#c4d3d6')
    s.hill([(-20, 530), (250, 500), (500, 540), (760, 505), (1020, 530)], '#3f7a5b')
    s.bands(560, 1000, ['#f7c79a', '#e8a0a0', '#b586b4', '#8a7bbb', '#6a6fb0', '#54609f'], 9, 1.8)
    for i in range(6):
        s.add(blob((420 - i * 12, 600 + i * 42), (500, 592 + i * 42), (580 + i * 12, 600 + i * 42), (500, 612 + i * 42)), '#ffe9b0')
    for i in range(12):
        s.pine((20 + i * 42) if i < 6 else (560 + i * 40), 580, 90 + (i * 53) % 70, '#2f6a55', '#1f4f45', '#4a3328', 3)
    s.hill([(-20, 860), (160, 840), (330, 910), (480, 1010)], '#4a8a4a'); s.hill([(620, 1010), (760, 920), (900, 850), (1020, 850)], '#4a8a4a')
    s.pine(90, 930, 560, '#2f7a58', '#1d5a48', '#4a3328', 6); s.pine(240, 960, 360, '#3b8f62', '#2a6e50', '#4a3328', 5); s.pine(900, 940, 600, '#2f7a58', '#1d5a48', '#4a3328', 6); s.pine(760, 960, 330, '#3b8f62', '#2a6e50', '#4a3328', 5)
    # Deer
    D, L = '#8a5a34', '#c08a58'
    for x in (468, 498, 556, 584):
        s.add(stroke([(x, 830), (x + 3, 960)], 17, 12, False), D)
    s.add(blob((455, 760), (540, 752), (610, 765), (615, 830), (560, 850), (470, 845)), D); s.add(blob((470, 820), (550, 822), (600, 815), (560, 850), (480, 847)), L)
    s.add(poly((455, 830), (420, 690), (455, 670), (505, 765)).buffer(4), D); s.add(blob((455, 660), (420, 640), (370, 672), (372, 695), (430, 712), (462, 695)), D)
    s.add(petal(450, 665, 46, 22, -20, 0), L); s.add(ell(415, 668, 6), '#241a1a'); s.add(ell(372, 683, 9), '#241a1a')
    for sx in (-1, 1):
        s.add(stroke([(440, 650), (440 + sx * 30, 600), (440 + sx * 24, 540)], 13, 10), '#e8cf9f'); s.add(stroke([(440 + sx * 26, 598), (440 + sx * 60, 565)], 12, 10, False), '#e8cf9f')
    s.hill([(300, 1010), (500, 950), (700, 1010)], '#6bab52')
    bird(s, 300, 120); bird(s, 350, 150, .8); bird(s, 640, 110, .9)
    return s


def molen():
    s = Scene('molen', 'Molen met tulpenveld', 'Landschap', '#9ad5f0', 33)
    s.bands(0, 560, ['#79c4ea', '#9ad5f0', '#bce5f6', '#dcf2fa', '#fdf1cf'], 16, 1)
    s.cloud(180, 130, 280, '#ffffff', '#e6f4fa'); s.cloud(830, 190, 270, '#ffffff', '#e6f4fa'); s.cloud(120, 330, 180, '#ffffff', '#e6f4fa')
    s.hill([(-20, 540), (300, 525), (700, 540), (1020, 520)], '#8cc152')
    for x, h in ((60, 110), (150, 90), (240, 105), (860, 120), (950, 95)):
        s.tree(x, 560, h * 1.2, ['#4f9a4a', '#6fb557', '#3b7d40'], '#6b4426')
    s.hill([(-20, 555), (1020, 555)], '#6fb557')
    # Canal
    s.add(poly((620, 560), (680, 560), (1020, 760), (1020, 960)), '#5cb0d8'); s.add(poly((645, 560), (665, 560), (1020, 820), (1020, 890)), '#8fd0ee')
    # Tulip rows in perspective
    cols = ['#e23b4e', '#ffcf3f', '#f48fb8', '#9450bd', '#f7823c', '#ffffff']
    for i in range(5):
        a0, a1 = -1150 + i * 370, -1150 + i * 370 + 250
        s.inside(poly((-20, 600), (600, 600), (1000, 1010), (-20, 1010)), poly((250 + i * 60, 590), (292 + i * 60, 590), (a1 + 300, 1010), (a0 + 300, 1010)), cols[i])
    # Mill
    s.add(poly((390, 620), (440, 290), (560, 290), (610, 620)), '#a8603f')
    for i in range(8):
        y = 300 + i * 40; w = 60 + (y - 290) * .1515
        s.add(rect(500 - w, y, 2 * w, 20).intersection(poly((390, 620), (440, 290), (560, 290), (610, 620))), '#c47a55')
    s.add(blob((430, 295), (440, 230), (500, 195), (560, 230), (570, 295), (500, 300)), '#3f4a5a'); s.add(blob((455, 285), (465, 240), (500, 222), (520, 250), (500, 290)), '#5d6b80')
    s.add(poly((340, 470), (660, 470), (650, 495), (350, 495)), '#f4ead2')
    for i in range(9):
        s.add(rect(352 + i * 36, 430, 9, 42), '#f4ead2')
    s.add(rect(340, 422, 320, 13), '#8a5229')
    window(s, 470, 345, 60, 62, '#fff6ea', '#5d6b80', '#8fb4d0')
    s.add(clean(rect(462, 530, 76, 95).union(ell(500, 530, 38))), '#2f6f5a'); s.add(rect(478, 545, 44, 80), '#4f9a7c')
    for k in range(4):
        a = -62 + k * 90
        def bar(r0, r1, w0, w1):
            c, d = polar(500, 262, r0, a), polar(500, 262, r1, a)
            n0, n1 = polar(0, 0, w0, a + 90), polar(0, 0, w1, a + 90)
            return poly((c[0] + n0[0], c[1] + n0[1]), (d[0] + n0[0], d[1] + n0[1]), (d[0] + n1[0], d[1] + n1[1]), (c[0] + n1[0], c[1] + n1[1]))
        for j in range(5):
            s.add(bar(66 + j * 38, 66 + j * 38 + 38, 6, 54), ['#fff6ea', '#f0d9b0'][j % 2])
        s.add(bar(0, 262, -8, 8), '#8a3b2a')
    s.add(ell(500, 262, 24), '#8a3b2a'); s.add(ell(500, 262, 11), '#ffcf3f')
    # Tulips in front
    for i in range(9):
        x = 50 + i * 92; y = 850 + (i % 3) * 30; c = [('#b3202c', '#e23b4e'), ('#e8a02e', '#ffcf3f'), ('#d9608f', '#f48fb8')][i % 3]
        s.add(stroke([(x, 1010), (x, y + 30)], 13), '#3f8f4f'); s.leaf(x, 1010, 120, 36, -115 if i % 2 else -65, '#3f8f4f', '#5cab50', 0)
        for g, q in ((petal(x, y + 45, 105, 48, -112, 0), 0), (petal(x, y + 45, 105, 48, -68, 0), 0), (petal(x, y + 50, 110, 54, -90, 0), 1)):
            s.add(g, c[q])
    bird(s, 700, 90); bird(s, 760, 110, .8)
    return s


def vuurtoren():
    s = Scene('vuurtoren', 'Vuurtoren', 'Landschap', '#8cc9e8', 34)
    s.bands(0, 560, ['#4b6fb0', '#6a93c9', '#8fb8de', '#bcd9ea', '#f7dcb4'], 18, 1)
    s.cloud(200, 180, 280, '#ffffff', '#dce9f4'); s.cloud(870, 120, 260, '#ffffff', '#dce9f4'); s.cloud(850, 400, 190, '#ffffff', '#dce9f4')
    s.bands(550, 1000, ['#3f97c4', '#2f82b0', '#1f6c9a', '#2f82b0', '#1f6c9a', '#175680'], 14, 2)
    for y, x0 in ((620, 40), (680, 640), (760, 80), (840, 560)):
        for i in range(3):
            s.add(blob((x0 + i * 110, y), (x0 + 45 + i * 110, y - 14), (x0 + 90 + i * 110, y), (x0 + 45 + i * 110, y - 2)).buffer(4), '#dff1f8')
    R, W = '#d93a36', '#fff8ee'
    s.add(blob((250, 720), (330, 640), (480, 610), (640, 630), (760, 700), (860, 780), (900, 900), (760, 960), (420, 960), (240, 880), (190, 790)), '#8a7a70')
    for g in (blob((250, 740), (340, 660), (420, 680), (380, 780), (270, 820)), blob((440, 760), (560, 720), (620, 800), (540, 880), (430, 860)), blob((660, 700), (760, 730), (800, 820), (700, 840)), blob((300, 850), (400, 880), (420, 940), (320, 920)), blob((640, 870), (760, 860), (800, 920), (680, 945))):
        s.add(g, '#a89a8e')
    s.add(blob((290, 690), (380, 630), (520, 600), (680, 640), (740, 690), (600, 670), (420, 680)), '#6fae4f')
    # Tower, tapered stripes
    def tw(y): return 52 + (y - 230) * .11
    for i in range(6):
        y0, y1 = 230 + i * 68, 230 + (i + 1) * 68
        s.add(poly((500 - tw(y0), y0), (500 + tw(y0), y0), (500 + tw(y1), y1), (500 - tw(y1), y1)), [R, W][i % 2])
        s.add(poly((500 + tw(y0) * .45, y0), (500 + tw(y0), y0), (500 + tw(y1), y1), (500 + tw(y1) * .45, y1)), ['#ab2a2c', '#ddd3c8'][i % 2])
    for y in (310, 445):
        s.add(clean(rect(478, y, 36, 40).union(ell(496, y, 18))), '#2b3d5c'); s.add(rect(487, y + 2, 18, 30), '#8fb8de')
    s.add(clean(rect(466, 570, 60, 70).union(ell(496, 570, 30))), '#2b3d5c'); s.add(rect(480, 575, 32, 65), '#6a93c9')
    s.add(rect(425, 214, 150, 18), '#2b3d5c')
    for a, b in ((poly((445, 150), (-20, 40), (-20, 230)), '#fff2b0'), (poly((555, 150), (1020, 40), (1020, 230)), '#fff2b0')):
        s.add(a, b)
    s.add(rect(450, 110, 100, 104), '#ffe28a'); s.add(ell(500, 160, 30), '#fff8ee'); s.add(ell(500, 160, 15), '#f7a51e')
    for x in (450, 482, 508, 540):
        s.add(rect(x, 110, 10, 104), '#2b3d5c')
    s.add(blob((436, 112), (460, 70), (500, 50), (540, 70), (564, 112), (500, 116)), R); s.add(rect(493, 20, 14, 36), '#2b3d5c')
    # House
    s.add(rect(610, 580, 140, 90), W); s.add(poly((595, 585), (640, 520), (725, 520), (768, 585)), R); window(s, 630, 600, 44, 44, '#2b3d5c', '#ffe28a', '#ffe28a'); s.add(rect(695, 605, 34, 65), '#2b3d5c')
    # Boat
    s.add(poly((70, 830), (290, 830), (255, 890), (110, 890)).buffer(4), R); s.add(rect(90, 838, 190, 13), W); s.add(rect(175, 600, 10, 230), '#8a5a34')
    s.add(blob((168, 610), (168, 815), (70, 815), (110, 720)), W); s.add(blob((192, 630), (192, 815), (275, 815), (245, 720)), '#ffcf3f')
    for x, y in ((150, 420), (330, 330), (700, 300)):
        g = blob((x, y), (x - 45, y - 28), (x - 90, y - 10), (x - 45, y - 10), (x, y + 14), (x + 45, y - 10), (x + 90, y - 10), (x + 45, y - 28)); s.add(g, W); s.add(ell(x, y + 4, 13, 9), '#f7a51e')
    return s


def woestijn():
    s = Scene('woestijn', 'Woestijn met cactussen', 'Landschap', '#f9b36b', 35)
    s.bands(0, 520, ['#b9506e', '#dd6a62', '#f08a5c', '#f9ab62', '#fdcf80'], 12, .8)
    s.sun(300, 330, 100, '#fff3c4', '#ffe08a', '#fcc56c')
    for x, w, h in ((180, 300, 150), (700, 380, 210), (960, 260, 170)):
        y = 540
        for i, c in enumerate(['#a34a3c', '#c0604a', '#a34a3c', '#d07a58']):
            hh = h / 4
            s.add(poly((x - w / 2 + i * w * .05, y - i * hh), (x + w / 2 - i * w * .05, y - i * hh), (x + w / 2 - (i + 1) * w * .05, y - (i + 1) * hh), (x - w / 2 + (i + 1) * w * .05, y - (i + 1) * hh)), c)
    s.hill([(-20, 540), (300, 510), (650, 560), (1020, 520)], '#f0b469'); s.hill([(-20, 640), (250, 590), (600, 670), (1020, 600)], '#e59c52'); s.hill([(-20, 760), (400, 700), (800, 780), (1020, 720)], '#f3bf78'); s.hill([(-20, 890), (350, 850), (750, 900), (1020, 850)], '#e0964c')
    def cactus(x, y, h, w, G, L):
        parts = [stroke([(x, y), (x, y - h)], w, smooth=False)]
        arms = [stroke([(x, y - h * .4), (x - w * 1.5, y - h * .42), (x - w * 1.55, y - h * .8)], w * .72, smooth=False), stroke([(x, y - h * .28), (x + w * 1.5, y - h * .3), (x + w * 1.55, y - h * .62)], w * .72, smooth=False)]
        for a in arms:
            s.add(a, G)
        s.add(stroke([(x - w * 1.55, y - h * .5), (x - w * 1.55, y - h * .79)], w * .2, smooth=False), L); s.add(stroke([(x + w * 1.55, y - h * .36), (x + w * 1.55, y - h * .61)], w * .2, smooth=False), L)
        s.add(parts[0], G)
        for d in (-.27, 0, .27):
            s.add(stroke([(x + d * w, y), (x + d * w, y - h - w * .1)], w * .14, smooth=False), L)
        for px, py in ((x, y - h - w * .5), (x - w * 1.55, y - h * .8 - w * .36), (x + w * 1.55, y - h * .62 - w * .36)):
            for i in range(5):
                s.add(petal(px, py, w * .5, w * .36, -90 + (i - 2) * 38, .5), ['#ef476f', '#f9a0b4'][i % 2])
            s.add(ell(px, py, w * .14), '#ffe08a')
    cactus(760, 800, 420, 88, '#3b8f5b', '#7cc67a'); cactus(420, 730, 220, 48, '#2f7d5b', '#5fb08a'); cactus(130, 860, 300, 66, '#3b8f5b', '#7cc67a')
    for x, y, r in ((560, 900, 74), (300, 930, 55), (930, 900, 60)):
        s.add(ell(x, y, r, r * .85), '#2f7d5b')
        for d in (-.62, -.22, .22, .62):
            s.add(ell(x + d * r, y, r * .13, r * .72 * (1 - abs(d) * .4)), '#7cc67a')
        for i in range(5):
            s.add(petal(x, y - r * .8, r * .45, r * .3, -90 + (i - 2) * 40, .5), ['#ffcf3f', '#f7943c'][i % 2])
    for x, y, r in ((60, 950, 44), (680, 960, 36), (450, 850, 24)):
        s.add(ell(x, y, r * 1.4, r), '#a34a3c'); s.add(ell(x - 8, y - 7, r * .8, r * .5), '#d07a58')
    bird(s, 550, 150, 1.4); bird(s, 640, 110, 1.1); bird(s, 480, 90)
    return s


def strand():
    s = Scene('strand', 'Tropisch strand', 'Landschap', '#8fe0ea', 36)
    s.bands(0, 440, ['#4fb8e6', '#7accee', '#a5def3', '#d0effa'], 14, 1)
    s.sun(780, 140, 62, '#ffe066', '#fff3b8'); s.cloud(480, 130, 260, '#ffffff', '#e6f5fb'); s.cloud(900, 300, 170, '#ffffff', '#e6f5fb')
    s.hill([(560, 450), (680, 360), (800, 390), (900, 350), (1030, 440)], '#4f9a6a'); s.hill([(620, 450), (760, 410), (900, 430), (1030, 420)], '#7cbf6a')
    s.bands(430, 700, ['#1f86b8', '#2fa0c9', '#46b8d6', '#6fd0de', '#a5e6ea'], 8, 2)
    s.hill([(-20, 640), (250, 690), (560, 665), (800, 700), (1020, 670)], '#ffffff'); s.hill([(-20, 665), (250, 715), (560, 690), (800, 725), (1020, 695)], '#f9e2ab'); s.hill([(-20, 850), (300, 800), (700, 870), (1020, 810)], '#f0cf88')
    # Sailboat
    s.add(poly((540, 480), (690, 480), (665, 515), (565, 515)), '#d93a36'); s.add(poly((612, 330), (612, 472), (540, 472)), '#ffffff'); s.add(poly((622, 350), (622, 472), (680, 472)), '#ffb52e')
    def palm(x, y, tx, ty, r):
        g = stroke([(x, y), ((x + tx) / 2 - 40, (y + ty) / 2), (tx, ty)], r * .26, r * .13); s.add(g, '#a8733f')
        line = LineString(spline([(x, y), ((x + tx) / 2 - 40, (y + ty) / 2), (tx, ty)], False))
        for i in range(1, 12, 2):
            p = line.interpolate(i / 12, True); s.inside(g, ell(p.x, p.y, r * .2, r * .045, 8), '#c9955c')
        for i, a in enumerate((-175, -5, 155, 25, -145, -35, 130, 50, -110, -70)):
            ex, ey = polar(tx, ty, r, a); drop = r * .42
            c = [('#2f8f52', '#5cb84f'), ('#1f7a4a', '#46a350')][i % 2]
            mid = polar(tx, ty, r * .58, a - (14 if math.cos(math.radians(a)) > 0 else -14)); mid = (mid[0], mid[1] - r * .1)
            top = spline([(tx, ty), mid, (ex, ey + drop)], False)
            up = [(px, py - r * .13 * math.sin(math.pi * j / (len(top) - 1))) for j, (px, py) in enumerate(top)]
            dn = [(px, py + r * (.15 if j % 5 else .06) * math.sin(math.pi * j / (len(top) - 1))) for j, (px, py) in enumerate(top)]
            s.add(poly(*top, *dn[::-1]), c[0]); s.add(poly(*top, *up[::-1]), c[1])
        for dx, dy in ((-16, 14), (16, 16), (0, 30)):
            s.add(ell(tx + dx * r / 160, ty + dy * r / 160, r * .1), '#7a4d2b')
    palm(170, 900, 250, 260, 250); palm(60, 850, 60, 420, 180)
    # Parasol, towel, ball
    s.add(poly((560, 850), (780, 830), (840, 930), (600, 955)), '#ef476f')
    for i in range(1, 6, 2):
        a, b = i / 6, (i + 1) / 6
        L = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        s.add(poly(L((560, 850), (780, 830), a), L((560, 850), (780, 830), b), L((600, 955), (840, 930), b), L((600, 955), (840, 930), a)), '#ffffff')
    s.add(stroke([(860, 900), (820, 560)], 15, smooth=False), '#a8733f')
    um = clean(ell(815, 660, 185, 150).intersection(rect(0, 0, 1000, 650)))
    for i in range(6):
        x0, x1 = 630 + i * 61.7, 630 + (i + 1) * 61.7
        s.inside(um, poly((815, 505), (x0, 655), (x1, 655)).union(poly((815, 505), (815 + (x0 - 815) * 1.0, 655), (815 + (x0 - 815) * 1.6, 500))) if i < 3 else poly((815, 505), (x0, 655), (x1, 655), (815 + (x1 - 815) * 1.6, 500)), ['#ffb52e', '#ffffff'][i % 2])
    s.add(ell(815, 508, 13), '#ef476f')
    for i in range(6):
        s.inside(ell(460, 900, 62), poly((460, 900), polar(460, 900, 90, i * 60 - 10), polar(460, 900, 90, i * 60 + 50)), ['#ef476f', '#ffffff', '#2fa0c9', '#ffffff', '#ffb52e', '#ffffff'][i])
    s.add(ell(460, 900, 14), '#ffb52e'); s.add(star(330, 940, 46, 21, 5, -70).buffer(5), '#f7823c'); s.add(star(330, 940, 22, 10, 5, -70), '#ffcf7a')
    return s


def ballonnen():
    s = Scene('luchtballonnen', 'Luchtballonnen', 'Landschap', '#a9dcf2', 37)
    s.bands(0, 720, ['#7fc6ea', '#a3d8f1', '#c6e8f7', '#e6f5fb', '#fdf0d0'], 20, 1)
    for c in ((170, 420, 250), (870, 560, 240), (560, 90, 260), (930, 150, 170)):
        s.cloud(*c, '#ffffff', '#e2f1f9')
    s.hill([(-20, 720), (200, 650), (450, 720), (720, 640), (1020, 710)], '#8fc7a0'); s.hill([(-20, 800), (300, 740), (650, 800), (1020, 740)], '#6fb56a')
    s.hill([(-20, 880), (350, 820), (700, 890), (1020, 830)], '#a9cf57')
    for i in range(7):
        s.inside(clean(Polygon(spline([(-20, 880), (350, 820), (700, 890), (1020, 830)], False) + [(1020, 1000), (-20, 1000)])), poly((470 + i * 14, 800), (478 + i * 14, 800), (i * 170 + 60, 1010), (i * 170 - 20, 1010)), '#7fae3f')
    for x, y, h in ((60, 800, 110), (130, 790, 85), (900, 770, 110), (960, 780, 90), (640, 800, 70)):
        s.tree(x, y, h, ['#3f8f4f', '#5cab50', '#2f7340'], '#6b4426')
    def balloon(x, y, r, cols, zig):
        env = blob((x, y - r), (x + r * .75, y - r * .72), (x + r, y - r * .05), (x + r * .72, y + r * .62), (x + r * .24, y + r * 1.2), (x - r * .24, y + r * 1.2), (x - r * .72, y + r * .62), (x - r, y - r * .05), (x - r * .75, y - r * .72))
        n = 7
        for i in range(n):
            a, b = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
            L = [(x + math.sin(a * math.pi / 2) * w * r * 1.02, y + v * r) for v, w in ((-1.05, .02), (-.8, .66), (-.4, .93), (0, 1.02), (.4, .9), (.8, .62), (1.25, .24))]
            R = [(x + math.sin(b * math.pi / 2) * w * r * 1.02, y + v * r) for v, w in ((-1.05, .02), (-.8, .66), (-.4, .93), (0, 1.02), (.4, .9), (.8, .62), (1.25, .24))]
            g = clean(Polygon(spline(L, False) + spline(R, False)[::-1])); s.inside(env, g, cols[i % 2])
            band = clean(g.intersection(rect(x - r * 1.1, y - r * .22, r * 2.2, r * .5)))
            s.inside(env, band, cols[2 + i % 2])
            if zig:
                p = band.centroid; s.add(poly((p.x, p.y - r * .17), (p.x + r * .09 * math.cos(a * 1.3), p.y), (p.x, p.y + r * .17), (p.x - r * .09 * math.cos(a * 1.3), p.y)), cols[0])
        s.add(rect(x - r * .24, y + r * 1.14, r * .48, r * .1, 3), cols[2])
        for d in (-1, 1):
            s.line([(x + d * r * .2, y + r * 1.24), (x + d * r * .17, y + r * 1.5)])
        s.add(rect(x - r * .2, y + r * 1.48, r * .4, r * .28, 4), '#a8733f'); s.add(rect(x - r * .23, y + r * 1.46, r * .46, r * .08, 3), '#7a4d2b')
    balloon(350, 270, 205, ['#e23b4e', '#ffcf3f', '#2f6fd0', '#58b2ea'], True); balloon(740, 400, 160, ['#9450bd', '#f48fb8', '#ffffff', '#ffcf3f'], True)
    balloon(110, 610, 78, ['#2fa58a', '#c6f0dc', '#f7823c', '#ffcf3f'], False); balloon(790, 120, 68, ['#f7823c', '#ffe6a8', '#e23b4e', '#ffffff'], False); balloon(540, 610, 62, ['#2f6fd0', '#ffffff', '#ffcf3f', '#e23b4e'], False)
    bird(s, 600, 220); bird(s, 60, 180); bird(s, 110, 210, .8)
    return s


def herfstbos():
    s = Scene('herfstbos', 'Herfstbos met brug', 'Landschap', '#fbe3b0', 38)
    s.bands(0, 500, ['#fdf0cc', '#fbe3b0', '#f9d38c', '#f5bd74'], 20, 1)
    s.sun(520, 260, 90, '#fffbe6', '#fff0b4', '#fde59a')
    cs = [['#e0762e', '#f29a45', '#c4562a'], ['#d9a02b', '#f2c84e', '#c07f1e'], ['#b8382e', '#db5a3c', '#932a2a'], ['#8f9a3a', '#b5bf52', '#6d7a2e']]
    for i in range(11):
        s.tree(20 + i * 98, 560, 260 + (i * 71) % 90, cs[(i * 3) % 4], '#7a5038')
    s.hill([(-20, 550), (300, 520), (700, 555), (1020, 520)], '#c99a3a')
    s.add(blob((470, 540), (560, 545), (640, 640), (560, 740), (680, 860), (700, 1060), (260, 1060), (330, 880), (420, 750), (520, 640)), '#4f9fc0')
    for y, x, w in ((610, 560, 34), (700, 510, 40), (800, 500, 70), (930, 480, 120), (970, 540, 70)):
        s.add(blob((x - w, y), (x, y - 11), (x + w, y), (x, y + 9)), '#9ad5e6')
    s.tree(120, 780, 640, cs[0], '#6b4030'); s.tree(890, 790, 670, cs[2], '#6b4030')
    # Bridge
    s.add(clean(Polygon(spline([(210, 760), (350, 690), (500, 665), (650, 690), (800, 760)], False) + spline([(780, 830), (650, 760), (500, 738), (350, 760), (230, 830)], False))), '#a8603f')
    for i in range(15):
        x = 240 + i * 37; y = 668 + ((x - 500) / 290) ** 2 * 92
        s.add(rect(x, y, 19, 68), '#c98052')
    for i in range(7):
        x = 235 + i * 85; y = 590 + ((x + 9 - 500) / 290) ** 2 * 92; s.add(rect(x, y, 20, 100), '#7a3f2a')
    s.add(stroke([(215, 680), (350, 612), (500, 588), (650, 612), (800, 680)], 20), '#8f4a32')
    r = s.rnd
    s.hill([(-20, 830), (150, 850), (300, 960), (330, 1010)], '#d9a94a'); s.hill([(690, 1010), (760, 930), (880, 860), (1020, 840)], '#d9a94a')
    for i in range(22):
        x, y = (r.uniform(0, 270), r.uniform(880, 990)) if i % 2 else (r.uniform(760, 990), r.uniform(890, 990))
        c = cs[i % 3]; s.leaf(x, y, 56, 32, r.uniform(0, 360), c[0], c[1], 0)
    for i in range(10):
        c = cs[i % 3]; s.leaf(r.uniform(250, 750), r.uniform(60, 480), 44, 26, r.uniform(0, 360), c[0], c[1], 0)
    return s


ALL = [blokhut, bergmeer, molen, vuurtoren, woestijn, strand, ballonnen, herfstbos]
