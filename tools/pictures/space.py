from kit import *


def stars(s, n, cols=('#ffffff', '#ffe9a8', '#a9d3ff'), avoid=()):
    placed = []
    for i in range(n * 6):
        if len(placed) >= n:
            break
        x, y, r = s.rnd.uniform(15, 985), s.rnd.uniform(15, 985), s.rnd.uniform(8, 15)
        if any(math.hypot(x - a, y - b) < c + 20 for a, b, c in avoid) or any(math.hypot(x - a, y - b) < 60 for a, b in placed):
            continue
        placed.append((x, y))
        s.add(star(x, y, r * 1.9, r * .75, 4, 0) if i % 3 == 0 else ell(x, y, r * .7), cols[i % len(cols)])


def nebula(s, spots):
    """Cloud layers, each with a lighter heart."""
    for x, y, r, cols in spots:
        for k, c in enumerate(cols):
            f = 1 - k * .27
            g = blob(*[polar(x, y, r * f * (1 + .22 * math.sin(i * 2.1 + x + k)), i * 36) for i in range(10)])
            s.add(g, c)


def planet(s, x, y, r, cols, tilt=0, bands=7, wave=.05, shade=None, spots=()):
    disc = ell(x, y, r)
    s.add(disc, cols[0])
    for i in range(bands):
        yy = -r + 2 * r * i / bands
        top = [(px, yy + r * wave * math.sin(px / r * 5 + i * 1.7)) for px in [(-1.1 + 2.2 * j / 24) * r for j in range(25)]]
        g = affinity.translate(affinity.rotate(poly(*top, (1.1 * r, 1.2 * r), (-1.1 * r, 1.2 * r)), tilt, origin=(0, 0)), x, y)
        if i:
            s.inside(disc, g, cols[i % len(cols)])
    for dx, dy, q, c in spots:
        s.inside(disc, ell(x + dx * r, y + dy * r, q * r, q * r * .7, tilt), c)
    if shade:
        s.inside(disc, clean(disc.difference(ell(x - r * .3, y - r * .22, r * 1.12))), shade)
    return disc


def ringed(s, x, y, r, cols, rings, tilt, shade=None, flat=.26):
    """Planet with rings that pass behind and in front."""
    def R(f, up):
        g = affinity.scale(ell(0, 0, r * f, r * f), 1, flat, origin=(0, 0))
        g = clean(g.intersection(box(-9999, -9999, 9999, 0) if up else box(-9999, 0, 9999, 9999)))
        return affinity.translate(affinity.rotate(g, tilt, origin=(0, 0)), x, y)
    def draw(up):
        fs = [2.15 - i * .2 for i in range(len(rings) + 1)]
        for i, c in enumerate(rings):
            s.add(clean(R(fs[i], up).difference(R(fs[i + 1], up))), c)
    draw(True); planet(s, x, y, r, cols, tilt, 8, .03, shade); draw(False)


def crater_moon(s, x, y, r, c, d, l, n=9, shade=None):
    disc = s.add(ell(x, y, r), c)
    if shade:
        s.inside(disc, clean(disc.difference(ell(x - r * .28, y - r * .2, r * 1.1))), shade)
    for i in range(n):
        a, q = i * 137.5, r * .82 * math.sqrt((i + .6) / n)
        cx, cy = polar(x, y, q, a); cr = r * (.17 if i % 3 == 0 else .11)
        s.inside(disc, ell(cx, cy, cr, cr * .85), d); s.inside(disc, ell(cx + cr * .18, cy + cr * .2, cr * .66, cr * .52), l)


def flame(s, T, x, w, l, cols=('#e8502e', '#ffb52e', '#fff3b8')):
    for k, c in enumerate(cols):
        f = 1 - k * .28
        s.add(T(blob((x, -w * f * .5), (x + l * f * .35, -w * f * .62), (x + l * f, 0), (x + l * f * .35, w * f * .62), (x, w * f * .5))), c)


def place(x, y, k, rot, flip=False):
    def T(g):
        g = affinity.scale(g, -k if flip else k, k, origin=(0, 0))
        return affinity.translate(affinity.rotate(g, rot, origin=(0, 0)), x, y)
    return T


def cruiser(s, x, y, k, rot, hull=('#c9d3e0', '#96a5ba', '#5f6f8a'), accent='#e8502e', glass=('#5fd0f0', '#c4f1fb'), flip=False):
    """Large ship, nose to the left."""
    T = place(x, y, k, rot, flip)
    for yy in (-52, 0, 52):
        flame(s, T, 268, 40, 130)
        break
    flame(s, T, 262, 34, 100); 
    for yy in (-70, 70):
        U = lambda g, yy=yy: T(affinity.translate(g, 0, yy))
        flame(s, U, 238, 34, 95)
    s.add(T(poly((60, -40), (190, -190), (270, -205), (235, -40))), hull[1]); s.add(T(poly((120, -60), (205, -165), (238, -170), (215, -60))), accent)
    s.add(T(poly((60, 40), (190, 170), (270, 185), (235, 40))), hull[2]); s.add(T(poly((120, 60), (205, 148), (238, 152), (215, 60))), accent)
    for yy in (-70, 70):
        s.add(T(rect(70, yy - 26, 170, 52, 16)), hull[2]); s.add(T(rect(90, yy - 16, 60, 32, 10)), hull[0]); s.add(T(rect(226, yy - 22, 22, 44, 5)), '#3a4358')
    body = blob((-330, 12), (-240, -34), (-100, -66), (80, -74), (240, -52), (262, 0), (240, 52), (80, 66), (-100, 52), (-240, 34))
    s.add(T(body), hull[0]); s.inside(T(body), T(rect(-400, 14, 800, 100)), hull[1])
    s.inside(T(body), T(rect(-400, -100, 120, 200)), accent)
    for px in (-150, 20, 160):
        s.inside(T(body), T(rect(px, -100, 14, 200)), hull[2])
    s.add(T(blob((-230, -30), (-170, -78), (-90, -92), (-50, -66), (-110, -44))), glass[0]); s.add(T(blob((-190, -52), (-150, -74), (-110, -78), (-130, -58))), glass[1])
    for i in range(4):
        s.add(T(ell(48 + i * 30, -28, 10.5)), glass[0])
    s.add(T(rect(256, -30, 24, 60, 5)), '#3a4358')


def fighter(s, x, y, k, rot, c=('#e9edf3', '#aab6c8', '#2f6fd0'), glass='#ffb52e'):
    """Small ship seen from above, nose to the left."""
    T = place(x, y, k, rot)
    for yy in (-26, 26):
        flame(s, lambda g, yy=yy: T(affinity.translate(g, 0, yy)), 96, 24, 80, ('#2fa0e0', '#a8e6fb'))
    for m in (1, -1):
        s.add(T(poly((-20, 0), (70, m * 130), (112, m * 130), (100, 0))), c[1]); s.add(T(poly((28, m * 58), (74, m * 116), (100, m * 116), (90, m * 58))), c[2])
        s.add(T(rect(-10, m * 124 - 8, 125, 16, 6)), c[0]); s.add(T(rect(60, m * 26 - 14, 44, 28, 5)), '#3a4358')
    s.add(T(blob((-170, 0), (-90, -26), (20, -36), (92, -24), (92, 24), (20, 36), (-90, 26))), c[0])
    s.add(T(blob((-70, 0), (-40, -17), (10, -18), (30, 0), (10, 18), (-40, 17))), glass)
    s.add(T(rect(46, -8, 40, 16, 4)), c[2])


def ruimteschip():
    s = Scene('ruimteschip', 'Ruimteschip bij de ringplaneet', 'Sciencefiction', '#141336', 51)
    s.bands(0, 1000, ['#0f1030', '#17163f', '#221c55', '#2f236b', '#221c55', '#17163f'], 50, .9)
    nebula(s, [(180, 800, 230, ['#4a2a86', '#7a3f9e', '#b85bb0']), (880, 720, 190, ['#23507f', '#2f7fa8', '#63b9cf'])])
    stars(s, 34, avoid=((650, 300, 400), (420, 680, 300)))
    ringed(s, 660, 290, 170, ['#f0b469', '#d98a4a', '#f7d79a', '#c06a3c'], ['#e8d3a8', '#b89a78', '#f4e6c8', '#8f7a78'], -18, '#8f4a3a')
    crater_moon(s, 150, 190, 78, '#b9c0d0', '#8d95ab', '#d9deea', 7)
    cruiser(s, 430, 650, 1.18, -10)
    fighter(s, 790, 860, .75, -14); fighter(s, 180, 440, .55, -8, ('#e9edf3', '#aab6c8', '#e8502e'), '#5fd0f0')
    return s


def planeten():
    s = Scene('planeten', 'Planetenparade', 'Sciencefiction', '#11143a', 52)
    s.add(ell(0, 1000, 1290), '#181c4c'); s.add(ell(0, 1000, 1060), '#20265f'); s.add(ell(0, 1000, 850), '#2a3176'); s.add(ell(0, 1000, 640), '#363d8c'); s.add(ell(0, 1000, 440), '#474b9f')
    for i in range(18):
        a = -94 + i * 6
        s.add(poly(polar(0, 1000, 270, a), polar(0, 1000, 400 if i % 2 else 345, a + 3), polar(0, 1000, 270, a + 6)), ['#f7823c', '#ffb52e'][i % 2])
    s.add(ell(0, 1000, 290), '#ffb52e'); s.add(ell(0, 1000, 235), '#ffd95e'); s.add(ell(0, 1000, 160), '#fff3b8')
    ps = [(200, 420, 0), (330, 700, 0), (590, 830, 0), (560, 490, 0), (840, 640, 0), (400, 190, 0), (770, 220, 0), (110, 130, 0)]
    stars(s, 40, avoid=((0, 1000, 420), (200, 420, 70), (330, 700, 60), (590, 850, 80), (570, 490, 130), (830, 720, 100), (400, 170, 90), (770, 250, 230), (110, 130, 70)))
    crater_moon(s, 330, 700, 44, '#c9a98a', '#9a7a62', '#e3cdb4', 4)
    planet(s, 200, 420, 62, ['#f2c46f', '#e0a24a', '#f9dfa3'], 12, 5, shade='#b8742f')
    e = planet(s, 590, 850, 80, ['#2f86d0'], shade=None)
    for g in (blob((540, 800), (590, 785), (620, 815), (590, 850), (555, 840)), blob((600, 860), (650, 850), (660, 890), (620, 920)), blob((520, 870), (560, 880), (555, 910), (530, 905))):
        s.inside(e, g, '#5cb84f')
    s.inside(e, stroke([(510, 850), (580, 868), (670, 835)], 13), '#ffffff'); s.inside(e, stroke([(530, 805), (600, 800), (650, 812)], 11), '#ffffff')
    crater_moon(s, 705, 800, 26, '#b9c0d0', '#8d95ab', '#d9deea', 1)
    planet(s, 560, 490, 132, ['#e8b080', '#c97f55', '#f4d4ac', '#a85f42'], -8, 9, .035, '#7a4032', [(.35, .3, .2, '#d9502a')])
    planet(s, 850, 640, 66, ['#d9553a', '#b83f2c', '#ee8560'], 20, 5, shade='#8a2c24', spots=[(0, -.85, .5, '#fff3e6')])
    planet(s, 390, 170, 78, ['#6fd0cf', '#9be6de', '#4fb0ba'], 30, 6, .02, '#358a9c')
    ringed(s, 775, 240, 100, ['#ecd08a', '#d2aa5c', '#f7e6b8', '#b98a44'], ['#c9a4d9', '#8f6fb5', '#e6d2f0', '#6b5096'], 20, '#94683a')
    planet(s, 110, 130, 56, ['#4a62d8', '#6f8af0', '#3447a8'], -15, 5, shade='#29357f')
    T = place(930, 900, 1, -40)
    s.add(T(petal(-10, 0, 250, 54, -8, 0)), '#58b2ea'); s.add(T(petal(-10, 0, 180, 36, 2, 0)), '#c4f1fb'); s.add(T(ell(0, 0, 25)), '#ffffff')
    return s


def sterrenstelsel():
    s = Scene('sterrenstelsel', 'Spiraalstelsel', 'Sciencefiction', '#0d0f2e', 53)
    s.bands(0, 1000, ['#0d0f2e', '#131640', '#1a1c52', '#131640', '#0d0f2e'], 60, .8)
    def G(g):
        return affinity.translate(affinity.rotate(affinity.scale(g, 1, .66, origin=(0, 0)), -24, origin=(0, 0)), 500, 500)
    s.add(G(ell(0, 0, 520)), '#232266'); s.add(G(ell(0, 0, 430)), '#30297c'); s.add(G(ell(0, 0, 320)), '#443392')
    cols = [['#2f7fd0', '#5fb6ec', '#2a5fb0', '#8ed4f4'], ['#b85bc8', '#e08ad8', '#8f45ae', '#f3b8e6']]
    for arm in range(4):
        cs = cols[arm % 2]
        f = lambda th, o: polar(0, 0, 62 * math.exp(.0068 * th) * o, th + arm * 90)
        n = 15
        for i in range(n):
            a0, a1 = 20 + i * 20, 20 + (i + 1) * 20
            ts = [a0 + (a1 - a0) * j / 5 for j in range(6)]
            fat = lambda t: .30 * math.sin(math.pi * min(1, (t + 10) / 350)) ** .7 + .03
            g = poly(*[f(t, 1 + fat(t)) for t in ts], *[f(t, 1 - fat(t) * .8) for t in ts[::-1]]); s.add(G(g), cs[i % 2])
            mid = poly(*[f(t, 1 + fat(t) * .35) for t in ts], *[f(t, 1 - fat(t) * .3) for t in ts[::-1]]); s.add(G(mid), cs[2 + (i % 2)])
        for i in range(5):
            x, y = f(110 + i * 48, 1.0); p = G(Point(x, y)); s.add(ell(p.x, p.y, 9 + i * 1.3), '#ffffff' if i % 2 else '#ffe9a8')
    for r, c in ((112, '#f7943c'), (88, '#ffb52e'), (62, '#ffd95e'), (36, '#fff6d8')):
        s.add(G(ell(0, 0, r, r * 1.05)), c)
    blocked = G(ell(0, 0, 500))
    for i in range(140):
        x, y, r = s.rnd.uniform(15, 985), s.rnd.uniform(15, 985), s.rnd.uniform(7, 12)
        if not blocked.contains(Point(x, y)) and i < 80:
            s.add(star(x, y, r * 2, r * .75, 4, 0) if i % 3 == 0 else ell(x, y, r * .75), ['#ffffff', '#ffe9a8', '#8ed4f4'][i % 3])
    planet(s, 140, 150, 82, ['#e07f5a', '#f2a77e', '#c0603f'], 25, 6, shade='#8a3f34'); crater_moon(s, 255, 90, 27, '#b9c0d0', '#8d95ab', '#d9deea', 1)
    planet(s, 880, 880, 64, ['#4fc2a8', '#8fe0c8', '#2f9a86'], -20, 5, shade='#1f6f68')
    return s


def zwartgat():
    s = Scene('zwartgat', 'Zwart gat', 'Sciencefiction', '#0b0b26', 54)
    for r, c in ((900, '#0d0e2c'), (610, '#14143d'), (520, '#1c1a50'), (440, '#282163')):
        s.add(ell(500, 480, r), c)
    # Bent star light around the hole
    for k, (r, n) in enumerate(((455, 9), (500, 11), (560, 13), (620, 15))):
        for i in range(n):
            a = i * 360 / n + k * 17; w = 5 + (i * 7 % 9)
            s.add(ring_part(500, 480, r - 6, r + 6, a, a + w), ['#a9d3ff', '#ffffff', '#ffe9a8'][(i + k) % 3])
    hot = ['#8f1f2e', '#c93a2a', '#ee6a2c', '#ffa03a', '#ffd267', '#fff3c4']
    # Lensed far side of the disc: rings over and under the shadow
    radii = [385, 345, 305, 268, 234, 205, 182]
    for i, c in enumerate(hot):
        n = 20 - i * 2
        for j in range(n):
            a = j * 360 / n + i * 11
            s.add(ring_part(500, 480, radii[i + 1], radii[i], a, a + 360 / n), c if j % 2 else hot[max(0, i - 1)] if i else '#6b1730')
    s.add(ell(500, 480, 182), '#fffdf0'); s.add(ell(500, 480, 168), '#07070f')
    # Near side of the disc in front
    def D(g):
        return affinity.translate(affinity.rotate(affinity.scale(g, 1, .17, origin=(0, 0)), -12, origin=(0, 0)), 500, 500)
    rs = [560, 500, 440, 385, 330, 280, 235]
    front = D(poly((-900, 0), (900, 0), (900, 900), (-900, 900)))
    side = D(ell(0, 0, 9000)).difference(ell(500, 480, 384))
    for i, c in enumerate(hot):
        n = 16
        ring = D(clean(ell(0, 0, rs[i]).difference(ell(0, 0, rs[i + 1]))))
        area = clean(unary_union([front, side]))
        for j in range(n):
            a = j * 360 / n + i * 9
            g = clean(D(ring_part(0, 0, rs[i + 1], rs[i], a, a + 360 / n)).intersection(area))
            s.add(g, c if j % 2 else hot[min(5, i + 1)] if i < 5 else '#ffe28a')
    stars(s, 40, avoid=((500, 480, 455),))
    # Ship and torn planet
    planet(s, 130, 860, 92, ['#4fb0ba', '#7ad6cf', '#358a9c', '#a8ece0'], -30, 6, shade='#235f78')
    for i, (x, y, r) in enumerate(((235, 800, 17), (275, 772, 14), (312, 742, 12), (345, 716, 10), (240, 845, 12), (285, 815, 10))):
        s.add(ell(x, y, r * 1.2, r, -30), ['#358a9c', '#7ad6cf'][i % 2])
    fighter(s, 820, 850, .95, 32)
    return s


def ruimtestation():
    s = Scene('ruimtestation', 'Ruimtestation boven een blauwe planeet', 'Sciencefiction', '#10123a', 55)
    s.bands(0, 700, ['#0e1033', '#161845', '#1f205a', '#2b2b72'], 40, .8)
    nebula(s, [(860, 180, 180, ['#5a2f8c', '#9450bd', '#d98ad8'])]); stars(s, 34, avoid=((480, 420, 360),))
    e = ell(500, 1420, 780)
    s.add(ell(500, 1420, 815), '#3f7fd0'); s.add(ell(500, 1420, 797), '#8fd0f4'); s.add(e, '#1f6cb4')
    for g in (blob((150, 760), (300, 700), (420, 720), (400, 800), (280, 830), (240, 900), (130, 860)), blob((560, 690), (700, 690), (820, 760), (780, 850), (680, 820), (600, 760)), blob((420, 890), (540, 870), (620, 930), (560, 1020), (420, 1000)), blob((860, 900), (960, 880), (1010, 960), (900, 1000))):
        s.inside(e, g, '#4fa35a'); s.inside(e, affinity.scale(g, .6, .55), '#8cc66a')
    for pts in ([(60, 850), (200, 800), (420, 850)], [(480, 800), (640, 850), (860, 830)], [(250, 960), (400, 930), (700, 960)], [(650, 1000), (800, 930), (980, 850)]):
        s.inside(e, stroke(pts, 24), '#ffffff')
    C, M, K = '#dbe2ec', '#9aa8bd', '#4a566e'
    # Solar panels
    for x in (70, 190, 690, 810):
        for y in (180, 470):
            for i in range(2):
                for j in range(4):
                    s.add(rect(x + i * 55, y + j * 45, 55, 45), ['#2f6fd0', '#4f93ea'][(i + j) % 2])
    s.add(rect(50, 398, 900, 28, 6), M)
    for x in range(80, 940, 60):
        s.add(rect(x, 398, 12, 28), K)
    # Ring
    wheel = clean(ell(500, 412, 215).difference(ell(500, 412, 160)))
    for i in range(6):
        s.add(stroke([(500, 412), polar(500, 412, 170, i * 60 + 30)], 24, smooth=False), M)
    for i in range(18):
        s.add(ring_part(500, 412, 158, 215, i * 20, i * 20 + 20), [C, M][i % 2]); s.add(ell(*polar(500, 412, 187, i * 20 + 10), 13), '#ffd95e' if i % 3 else '#5fd0f0')
    s.add(ell(500, 412, 88), C); s.add(ell(500, 412, 66), K)
    for i in range(6):
        s.add(ring_part(500, 412, 24, 58, i * 60 + 4, i * 60 + 56), ['#5fd0f0', '#c4f1fb'][i % 2])
    s.add(ell(500, 412, 22), '#e8502e')
    s.add(rect(478, 90, 44, 110, 12), C); s.add(rect(478, 130, 44, 18), '#e8502e'); s.add(clean(ell(500, 80, 62, 40).intersection(rect(0, 0, 1000, 82))), M); s.add(rect(494, 20, 12, 42), K); s.add(ell(500, 18, 11), '#e8502e')
    fighter(s, 790, 760, .62, -160); fighter(s, 170, 740, .5, -20, ('#e9edf3', '#aab6c8', '#e8502e'), '#5fd0f0')
    return s


def maanbasis():
    s = Scene('maanbasis', 'Astronaut op de maan', 'Sciencefiction', '#101238', 56)
    s.bands(0, 640, ['#0e1033', '#15173f', '#1d1f55', '#28296b'], 36, .8); stars(s, 36, avoid=((760, 200, 160), (400, 440, 230)))
    e = planet(s, 760, 200, 135, ['#2f86d0'])
    for g in (blob((690, 120), (770, 95), (820, 140), (780, 200), (720, 190)), blob((780, 230), (860, 215), (870, 280), (800, 310)), blob((640, 220), (700, 240), (690, 300), (650, 280))):
        s.inside(e, g, '#5cb84f')
    for p in ([(620, 200), (740, 222), (900, 180)], [(660, 285), (760, 262), (880, 300)]):
        s.inside(e, stroke(p, 18), '#ffffff')
    s.inside(e, clean(e.difference(ell(715, 170, 150))), '#1c4f94')
    s.hill([(-20, 600), (120, 520), (260, 590), (420, 540), (640, 600), (820, 510), (1020, 580)], '#6d7390'); s.hill([(-20, 660), (300, 620), (700, 670), (1020, 620)], '#9298b0'); s.hill([(-20, 780), (400, 740), (1020, 800)], '#b7bccd')
    for x, y, r in ((130, 700, 60), (640, 720, 50), (900, 720, 42), (250, 860, 76), (850, 900, 90), (540, 950, 66), (60, 940, 50)):
        s.add(ell(x, y, r, r * .4), '#7d839c'); s.add(ell(x, y + r * .08, r * .78, r * .27), '#5d6380')
    # Domes
    for x, y, r in ((690, 640, 90), (850, 650, 70)):
        d = clean(ell(x, y, r).intersection(rect(0, 0, 1000, y)))
        for i in range(6):
            s.inside(d, ring_part(x, y, 0.1, r * 1.1, 180 + i * 30, 210 + i * 30), ['#8fd8ef', '#5fb8dc'][i % 2])
        s.add(clean(ell(x, y, r * .45).intersection(d)), '#fff3b8'); s.add(rect(x - r - 8, y - 6, 2 * r + 16, 20, 5), '#4a566e')
    # Rocket
    T = place(140, 430, .8, 90)
    s.add(T(poly((110, -40), (190, -110), (215, -100), (200, -30))), '#e8502e'); s.add(T(poly((110, 40), (190, 110), (215, 100), (200, 30))), '#e8502e')
    b = blob((-230, 0), (-150, -48), (0, -66), (150, -52), (195, -34), (195, 34), (150, 52), (0, 66), (-150, 48)); s.add(T(b), '#e9edf3')
    s.inside(T(b), T(rect(-240, -80, 105, 160)), '#e8502e'); s.inside(T(b), T(rect(90, -80, 26, 160)), '#2f6fd0'); s.inside(T(b), T(rect(-400, -80, 700, 52)), '#b9c4d4')
    s.add(T(ell(-60, 0, 32)), '#4a566e'); s.add(T(ell(-60, 0, 21)), '#5fd0f0'); s.add(T(ell(30, 0, 24)), '#4a566e'); s.add(T(ell(30, 0, 15)), '#5fd0f0'); s.add(T(rect(192, -30, 24, 60, 4)), '#4a566e')
    # Astronaut
    W, G, O = '#f6f8fb', '#c3ccda', '#f7823c'
    s.add(rect(300, 440, 200, 210, 34), G)
    s.add(stroke([(330, 510), (250, 570), (215, 490)], 62), W); s.add(ell(212, 470, 34), O); s.add(stroke([(470, 510), (540, 600), (560, 680)], 62), W); s.add(ell(562, 700, 34), O)
    s.add(blob((345, 660), (400, 660), (395, 780), (385, 850), (325, 850), (330, 760)), W); s.add(blob((405, 660), (460, 660), (475, 760), (480, 850), (420, 850), (408, 780)), W)
    for x in (352, 452):
        s.add(rect(x - 44, 838, 90, 46, 18), G); s.add(rect(x - 34, 760, 68, 20, 6), O)
    s.add(blob((330, 480), (400, 465), (475, 480), (488, 600), (465, 690), (400, 705), (338, 690), (315, 600)), W)
    s.add(rect(350, 560, 104, 74, 10), G)
    for i, c in enumerate(('#e8502e', '#ffd95e', '#5cb84f')):
        s.add(ell(372 + i * 30, 580, 10), c)
    s.add(rect(362, 602, 80, 20, 5), '#2f6fd0')
    s.add(ell(400, 370, 118, 112), W); s.add(ell(400, 375, 92, 80), O); s.add(ell(400, 375, 80, 68), '#26315c'); s.add(blob((345, 350), (380, 322), (420, 325), (380, 345), (350, 380)), '#8fd8ef'); s.add(ell(440, 405, 16, 10), '#5fb8dc')
    s.both(rect(272, 345, 22, 56, 8), O, 400)
    # Flag
    s.add(rect(566, 480, 12, 370, 4), '#4a566e')
    for i, c in enumerate(('#e8502e', '#ffffff', '#2f6fd0')):
        s.add(blob((578, 486 + i * 32), (630, 478 + i * 32), (690, 492 + i * 32), (690, 524 + i * 32), (630, 510 + i * 32), (578, 518 + i * 32)), c)
    return s


def vreemdewereld():
    s = Scene('vreemdewereld', 'Vreemde wereld', 'Sciencefiction', '#2a1c5e', 57)
    s.bands(0, 640, ['#1d1650', '#33206e', '#552a86', '#83398f', '#b94f8e', '#e87a86', '#f7b08a'], 16, .9)
    stars(s, 16, avoid=((650, 230, 330), (200, 160, 100), (0, 1000, 600), (1000, 1000, 600), (500, 1000, 560)))
    ringed(s, 660, 230, 140, ['#58c2c9', '#8fe0d8', '#3a9ab0', '#c4f3e6'], ['#f7c79a', '#d98a8a', '#fbe3b8'], 16, '#2a6f92'); crater_moon(s, 190, 170, 72, '#f0c8d8', '#cf93b4', '#fbe3ec', 6)
    for x, w, h, c, d in ((90, 170, 330, '#5a2f7a', '#7a4597'), (250, 130, 230, '#6b3a88', '#8d57a8'), (900, 190, 380, '#5a2f7a', '#7a4597'), (740, 120, 220, '#6b3a88', '#8d57a8')):
        s.add(blob((x - w / 2, 700), (x - w * .3, 700 - h * .6), (x - w * .12, 700 - h), (x + w * .1, 700 - h * .95), (x + w * .28, 700 - h * .5), (x + w / 2, 700)), c); s.add(blob((x - w * .1, 700), (x - w * .12, 700 - h * .5), (x - w * .04, 700 - h * .88), (x + w * .05, 700 - h * .5), (x + w * .1, 700)), d)
    s.hill([(-20, 650), (300, 610), (700, 660), (1020, 620)], '#2f8f8a')
    # City of domes
    for x, h, r in ((430, 150, 34), (500, 230, 44), (575, 170, 36)):
        s.add(rect(x - r * .5, 640 - h, r, h), '#c9d3e0'); s.add(rect(x, 640 - h, r * .5, h), '#96a5ba')
        for i in range(int(h / 44)):
            s.add(rect(x - r * .32, 640 - h + 30 + i * 40, r * .64, 16, 4), '#ffd95e')
        s.add(ell(x, 640 - h, r, r * .62), '#5fd0f0'); s.add(ell(x - r * .3, 632 - h, r * .4, r * .24), '#c4f1fb'); s.add(rect(x - 6, 640 - h - r * 1.25, 12, r * .75), '#e8502e')
    s.hill([(-20, 720), (250, 690), (600, 740), (1020, 690)], '#1f6f78')
    s.add(blob((380, 760), (520, 745), (660, 775), (760, 850), (640, 930), (420, 940), (270, 880), (290, 800)), '#8ff0d0'); s.add(blob((400, 800), (520, 785), (630, 815), (670, 855), (580, 890), (420, 895), (340, 855)), '#4fd0c0')
    def mush(x, y, h, w, c1, c2, c3):
        s.add(stroke([(x, y), (x + w * .06, y - h * .5), (x, y - h)], w * .26, w * .17), '#f3dff0'); cap = blob((x - w / 2, y - h), (x - w * .4, y - h - w * .34), (x, y - h - w * .5), (x + w * .4, y - h - w * .34), (x + w / 2, y - h), (x, y - h + w * .12)); s.add(cap, c1)
        s.add(blob((x - w * .42, y - h + w * .01), (x, y - h - w * .07), (x + w * .42, y - h + w * .01), (x, y - h + w * .1)), c3)
        for dx, dy, r in ((-.22, -.2, .085), (.06, -.33, .1), (.27, -.16, .075), (-.02, -.15, .05)):
            s.add(ell(x + dx * w, y - h + dy * w, r * w), c2)
    mush(140, 920, 330, 260, '#ef476f', '#ffd3da', '#b8325a'); mush(870, 930, 380, 290, '#f7943c', '#ffe6a8', '#c9601f'); mush(290, 960, 150, 140, '#9450bd', '#e0c6f2', '#6b2c91'); mush(720, 980, 170, 150, '#2f86d0', '#c4f1fb', '#1c4f94')
    for x, y, h in ((40, 1000, 190), (440, 1010, 130), (590, 1010, 150), (970, 1010, 170)):
        for a in (-125, -105, -90, -72, -52):
            tip = polar(x, y, h, a); s.add(stroke([(x, y), polar(x, y, h * .6, (a - 90) / 2), tip], 17, 8), '#4fd0a0'); s.add(ell(*tip, 14), '#ffd95e')
    # Saucer
    T = place(330, 330, .95, -10)
    s.add(T(ell(0, -28, 62, 52)), '#5fd0f0'); s.add(T(ell(-18, -46, 20, 14)), '#c4f1fb'); s.add(T(ell(0, 8, 160, 40)), '#96a5ba'); s.add(T(ell(0, -6, 150, 30)), '#c9d3e0')
    for i in range(5):
        s.add(T(ell(-100 + i * 50, 16 + (6 if 0 < i < 4 else 0), 14, 11)), ['#e8502e', '#ffd95e'][i % 2])
    return s


def vloot():
    s = Scene('vloot', 'Ruimtevloot bij de rode reus', 'Sciencefiction', '#1a1030', 58)
    s.bands(0, 1000, ['#140d2a', '#1e1339', '#2a1a4c', '#1e1339', '#140d2a'], 50, .9); stars(s, 40, avoid=((900, 160, 480),))
    for r, c in ((470, '#4a1c3c'), (410, '#7a2438'), (350, '#b83a2e')):
        s.add(ell(900, 160, r), c)
    d = s.add(ell(900, 160, 300), '#ee6a2c')
    for i in range(14):
        a, q = i * 137.5, 270 * math.sqrt((i + .5) / 14); x, y = polar(900, 160, q, a)
        s.inside(d, blob(*[polar(x, y, 42 * (1 + .3 * math.sin(k * 2 + i)), k * 45) for k in range(8)]), ['#ffa03a', '#ffc95e', '#d9502a'][i % 3])
    planet(s, 150, 830, 130, ['#6f7fd0', '#8fa3ea', '#5060ac', '#b3c3f7'], 20, 7, .05, '#36407c'); crater_moon(s, 330, 920, 38, '#b9c0d0', '#8d95ab', '#d9deea', 4)
    cruiser(s, 420, 420, 1.15, 12, ('#d5dbe6', '#a0adc2', '#66758f'), '#2fa58a', ('#ffb52e', '#fff3b8')); cruiser(s, 660, 760, .72, 8, ('#e3d9c8', '#b8a88f', '#7a6b58'), '#9450bd')
    fighter(s, 170, 160, .72, 14); fighter(s, 170, 590, .62, 10, ('#e9edf3', '#aab6c8', '#e8502e'), '#5fd0f0'); fighter(s, 880, 580, .55, 16, ('#e9edf3', '#aab6c8', '#2fa58a')); fighter(s, 430, 170, .5, 14, ('#e9edf3', '#aab6c8', '#e8502e'), '#5fd0f0'); fighter(s, 860, 920, .6, 6)
    for x, y, r in ((520, 930, 40), (590, 890, 24), (460, 960, 22)):
        s.add(blob(*[polar(x, y, r * (1 + .2 * math.sin(k * 2.3 + r)), k * 45) for k in range(8)]), '#8a7a86'); s.add(ell(x - r * .2, y - r * .2, r * .42, r * .32), '#b3a5b0')
    return s


ALL = [ruimteschip, planeten, sterrenstelsel, zwartgat, ruimtestation, maanbasis, vreemdewereld, vloot]
