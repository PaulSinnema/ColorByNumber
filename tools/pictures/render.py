"""Realistic source images, rendered with Blender (pip install bpy). Usage: python render.py <out-dir> [name...]"""
import math
import os
import random
import sys

import bpy
import numpy as np

SIZE = 1000


# ---------- Helpers ----------

def reset(samples=64, exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 8
    s.render.resolution_x = s.render.resolution_y = SIZE
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Punchy'
    s.view_settings.exposure = exposure
    s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True
    random.seed(4)
    np.random.seed(4)
    return s


def world(color, strength=1.0):
    n = bpy.context.scene.world.node_tree.nodes['Background']
    n.inputs[0].default_value = (*color, 1)
    n.inputs[1].default_value = strength


def gradient_sky(stops, clouds=None, strength=1.0, cloud_amount=.5, scale=2.2):
    """Sky colour by height, optionally with stretched clouds."""
    t = bpy.context.scene.world.node_tree
    bg = t.nodes['Background']
    co = t.nodes.new('ShaderNodeTexCoord')
    sep = t.nodes.new('ShaderNodeSeparateXYZ')
    ramp = t.nodes.new('ShaderNodeValToRGB')
    t.links.new(co.outputs['Generated'], sep.inputs[0])
    half = t.nodes.new('ShaderNodeMath')   # Direction -1..1 to 0..1, horizon at 0.5
    half.operation = 'MULTIPLY_ADD'
    half.inputs[1].default_value = half.inputs[2].default_value = .5
    t.links.new(sep.outputs['Z'], half.inputs[0])
    t.links.new(half.outputs[0], ramp.inputs[0])
    fill_ramp(ramp, stops)
    out = ramp.outputs[0]
    if clouds:
        mp = t.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1, 1, 4.5)
        nz = t.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = scale
        nz.inputs['Detail'].default_value = 7
        r2 = t.nodes.new('ShaderNodeValToRGB')
        fill_ramp(r2, [(cloud_amount, (0, 0, 0)), (cloud_amount + .22, (1, 1, 1))])
        mix = t.nodes.new('ShaderNodeMixRGB')
        mix.inputs[2].default_value = (*clouds, 1)
        t.links.new(co.outputs['Generated'], mp.inputs[0])
        t.links.new(mp.outputs[0], nz.inputs['Vector'])
        t.links.new(nz.outputs[0], r2.inputs[0])
        t.links.new(r2.outputs[0], mix.inputs[0])
        t.links.new(out, mix.inputs[1])
        out = mix.outputs[0]
    t.links.new(out, bg.inputs[0])
    bg.inputs[1].default_value = strength


def fill_ramp(ramp, stops):
    e = ramp.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for el, (p, c) in zip(e, stops):
        el.position = p
        el.color = (*c, 1)


def mat(name, color=(.8, .8, .8), rough=.5, metal=0, trans=0, ior=1.45, emit=None, power=0, sss=0, noise=None, bump=None, vcol=None, fog=None, coat=0):
    """noise: (scale, colour2, detail, stretch) ; bump: (scale, strength) ; fog: (colour, distance)"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = trans
    b.inputs['IOR'].default_value = ior
    b.inputs['Coat Weight'].default_value = coat
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (.12, .05, .03)
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = power
    co = t.nodes.new('ShaderNodeTexCoord')
    if noise:
        scale, c2, detail, stretch = noise
        mp = t.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = stretch
        nz = t.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = scale
        nz.inputs['Detail'].default_value = detail
        r = t.nodes.new('ShaderNodeValToRGB')
        fill_ramp(r, [(.36, color), (.64, c2)])
        t.links.new(co.outputs['Object'], mp.inputs[0])
        t.links.new(mp.outputs[0], nz.inputs['Vector'])
        t.links.new(nz.outputs[0], r.inputs[0])
        t.links.new(r.outputs[0], b.inputs['Base Color'])
    if vcol:
        a = t.nodes.new('ShaderNodeVertexColor')
        a.layer_name = vcol
        t.links.new(a.outputs[0], b.inputs['Base Color'])
    if bump:
        nz = t.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = bump[0]
        nz.inputs['Detail'].default_value = 6
        bp = t.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump[1]
        t.links.new(co.outputs['Object'], nz.inputs['Vector'])
        t.links.new(nz.outputs[0], bp.inputs['Height'])
        t.links.new(bp.outputs[0], b.inputs['Normal'])
    if fog:
        cam = t.nodes.new('ShaderNodeCameraData')
        div = t.nodes.new('ShaderNodeMath')
        div.operation = 'DIVIDE'
        div.inputs[1].default_value = -fog[1]
        ex = t.nodes.new('ShaderNodeMath')
        ex.operation = 'EXPONENT'
        em = t.nodes.new('ShaderNodeEmission')
        em.inputs[0].default_value = (*fog[0], 1)
        mix = t.nodes.new('ShaderNodeMixShader')
        t.links.new(cam.outputs['View Distance'], div.inputs[0])
        t.links.new(div.outputs[0], ex.inputs[0])
        t.links.new(ex.outputs[0], mix.inputs[0])
        t.links.new(em.outputs[0], mix.inputs[1])
        t.links.new(b.outputs[0], mix.inputs[2])
        t.links.new(mix.outputs[0], t.nodes['Material Output'].inputs[0])
    return m


def mesh(name, verts, faces, m, smooth=True, colors=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces])
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(m)
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if colors is not None:
        a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', np.c_[colors, np.ones(len(colors))].astype(np.float32).ravel())
    me.update()
    return o


def lathe(name, profile, m, loc=(0, 0, 0), seg=64, sub=2, scale=1):
    """Turns a (radius, height) profile around the vertical axis."""
    v, f = [], []
    for r, z in profile:
        for i in range(seg):
            a = math.tau * i / seg
            v.append((r * math.cos(a) * scale, r * math.sin(a) * scale, z * scale))
    for j in range(len(profile) - 1):
        for i in range(seg):
            k = (i + 1) % seg
            f.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    o = mesh(name, v, f, m)
    o.location = loc
    if sub:
        s = o.modifiers.new('s', 'SUBSURF')
        s.levels = s.render_levels = sub
    return o


def sphere(loc, r, m, scale=(1, 1, 1), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object
    o.scale = scale
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def box(loc, size, m, rot=(0, 0, 0), bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width = bevel
        b.segments = 3
    return o


def cyl(a, b, r, m, r2=None, seg=20):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    d /= np.linalg.norm(d)
    u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    w = np.cross(d, u)
    v = [p + rr * (math.cos(t) * u + math.sin(t) * w) for p, rr in ((a, r), (b, r2 if r2 is not None else r)) for t in np.linspace(0, math.tau, seg, False)]
    f = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg - 1, -1, -1)), tuple(range(seg, 2 * seg))]
    return mesh('c', v, f, m)


def light(kind, loc, power, size=1, color=(1, 1, 1), target=(0, 0, 0)):
    l = bpy.data.lights.new('l', kind)
    l.energy = power
    l.color = color
    if kind == 'AREA':
        l.size = size
    elif kind == 'SUN':
        l.angle = size
    else:
        l.shadow_soft_size = size
    o = bpy.data.objects.new('l', l)
    bpy.context.collection.objects.link(o)
    o.location = loc
    aim(o, target)
    return o


def aim(o, target):
    from mathutils import Vector
    o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()


def camera(loc, target, lens=50, blur=None):
    c = bpy.data.cameras.new('c')
    c.lens = lens
    c.clip_end = 5000
    o = bpy.data.objects.new('c', c)
    bpy.context.collection.objects.link(o)
    o.location = loc
    aim(o, target)
    if blur:
        c.dof.use_dof = True
        c.dof.focus_distance = blur[0]
        c.dof.aperture_fstop = blur[1]
    bpy.context.scene.camera = o


def fbm(x, y, octaves=7, seed=0, ridged=False):
    """Value noise summed over octaves."""
    rng = np.random.default_rng(seed)
    total, amp, norm = np.zeros_like(x, float), 1.0, 0
    for _ in range(octaves):
        g = rng.random((257, 257))
        xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - xi, y - yi
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a, b, c, d = g[xi % 257, yi % 257], g[(xi + 1) % 257, yi % 257], g[xi % 257, (yi + 1) % 257], g[(xi + 1) % 257, (yi + 1) % 257]
        n = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
        total += amp * ((1 - abs(2 * n - 1)) ** 1.6 if ridged else n)
        norm += amp
        amp *= .5
        x, y = x * 2.03 + 17.1, y * 2.03 + 9.7
    return total / norm


def grid(name, nx, ny, x0, x1, y0, y1, height, color, m):
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij')
    Z = height(X, Y)
    gx, gy = np.gradient(Z, (x1 - x0) / (nx - 1), (y1 - y0) / (ny - 1))
    slope = np.hypot(gx, gy)
    v = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    i = np.arange(nx * ny).reshape(nx, ny)
    f = np.c_[i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()]
    return mesh(name, v, f, m, True, color(X, Y, Z, slope).reshape(-1, 3)), Z


def mixc(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return np.array(a) * (1 - t) + np.array(b) * t


def instances(base, spots):
    for loc, s, r in spots:
        o = bpy.data.objects.new('i', base.data)
        o.location, o.scale, o.rotation_euler = loc, (s, s, s), (0, 0, r)
        bpy.context.collection.objects.link(o)


def fir(m_leaf, m_trunk, seed=0, layers=22, spokes=16):
    """Conifer of drooping, ragged branches, height 1."""
    r = np.random.default_rng(seed)
    v, f = [], []
    for k in range(layers):
        z = .12 + .86 * k / layers
        L = .27 * (1 - k / layers) ** .85 + .015
        for j in range(spokes):
            a = math.tau * (j + r.random()) / spokes
            l = L * r.uniform(.7, 1.1)
            d, n = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
            p0, p1 = np.array([0, 0, z]) + d * .005, np.array([0, 0, z - l * r.uniform(.25, .5)]) + d * l
            mid = (p0 + p1) / 2 + np.array([0, 0, .012])
            w = l * .24
            i = len(v)
            v += [p0, mid + n * w, p1, mid - n * w, mid + np.array([0, 0, .02])]
            f += [(i, i + 1, i + 4), (i + 1, i + 2, i + 4), (i + 2, i + 3, i + 4), (i + 3, i, i + 4)]
    o = mesh('fir', v, f, m_leaf, False)
    n0 = len(o.data.polygons)
    vs = [tuple(x) for x in v]
    i = len(vs)
    for z, rr in ((0, .018), (.95, .002)):
        vs += [(rr * math.cos(t), rr * math.sin(t), z) for t in np.linspace(0, math.tau, 8, False)]
    f += [(i + j, i + (j + 1) % 8, i + 8 + (j + 1) % 8, i + 8 + j) for j in range(8)]
    bpy.data.objects.remove(o)
    o = mesh('fir', vs, f, m_leaf, False)
    o.data.materials.append(m_trunk)
    for p in list(o.data.polygons)[n0:]:
        p.material_index = 1
    o.location = (0, -9999, 0)
    return o


def water(m, size=400, z=0, waves=.02, res=400, seed=3, scale=.6, y0=-60, y1=340):
    X, Y = np.meshgrid(np.linspace(-size / 2, size / 2, res), np.linspace(y0, y1, res), indexing='ij')
    Z = z + waves * (fbm(X * scale + 500, Y * scale * 1.8 + 500, 5, seed) - .5) * 2
    i = np.arange(res * res).reshape(res, res)
    f = np.c_[i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()]
    return mesh('water', np.c_[X.ravel(), Y.ravel(), Z.ravel()], f, m)


# ---------- Scenes ----------

def stilleven():
    reset(96, .25)
    world((.02, .022, .03), 1)
    light('AREA', (-5, -2.2, 4.2), 520, 1.6, (1, .9, .76), (0, .2, .7))
    light('AREA', (5, -4, 2), 22, 4, (.6, .75, 1), (0, 0, .8))
    box((0, 0, -.1), (9, 4, .2), mat('table', (.16, .07, .03), .32, noise=(3, (.36, .17, .07), 8, (.5, 6, 6)), bump=(30, .06), coat=.3))
    box((0, 3, 2), (14, .1, 8), mat('wall', (.05, .06, .055), .9, noise=(1.2, (.12, .12, .1), 6, (1, 1, 1))))
    # Draped cloth
    X, Y = np.meshgrid(np.linspace(-.3, 2.8, 160), np.linspace(-1.95, .5, 160), indexing='ij')
    Z = .03 + .13 * fbm(X * 1.7 + 9, Y * 1.1 + 3, 3, 5, True) - np.clip(-1.62 - Y, 0, 9) * 3.4
    i = np.arange(160 * 160).reshape(160, 160)
    mesh('cloth', np.c_[X.ravel(), Y.ravel(), Z.ravel()], np.c_[i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()], mat('cloth', (.72, .68, .58), .9, bump=(140, .08)))
    glass_green = mat('bottle', (.05, .16, .05), .05, trans=.75)
    lathe('bottle', [(0, 0), (.33, 0), (.36, .04), (.36, 1.2), (.34, 1.38), (.18, 1.62), (.125, 1.75), (.12, 2.2), (.14, 2.21), (.14, 2.29), (.11, 2.3), (0, 2.3)], glass_green, (-.85, .5, 0))
    lathe('label', [(.364, .42), (.364, 1.02)], mat('label', (.78, .7, .52), .8, noise=(5, (.62, .52, .34), 4, (1, 1, 1))), (-.85, .5, 0), sub=0)
    lathe('cork', [(.128, 2.05), (.146, 2.06), (.146, 2.32), (.1, 2.335), (0, 2.335)], mat('foil', (.35, .03, .03), .35, .6), (-.85, .5, 0))
    clear = mat('glass', (1, 1, 1), 0, trans=1, ior=1.45)
    lathe('glas', [(0, .02), (.3, .015), (.31, .03), (.06, .06), (.035, .12), (.035, .62), (.08, .7), (.27, .86), (.345, 1.08), (.33, 1.35), (.275, 1.58), (.265, 1.58), (.318, 1.35), (.333, 1.08), (.26, .875), (.05, .735), (0, .73)], clear, (.08, .35, 0))
    lathe('wijn', [(0, .737), (.05, .742), (.256, .882), (.326, 1.08), (.327, 1.14), (0, 1.14)], mat('wijn', (.32, .005, .02), 0, trans=.8, ior=1.33), (.08, .35, 0))
    pear = [(0, .03), (.1, .0), (.25, .03), (.36, .16), (.385, .32), (.33, .5), (.22, .66), (.165, .8), (.13, .9), (.06, .945), (0, .93)]
    pm = mat('peer', (.62, .5, .06), .38, noise=(2.2, (.5, .16, .04), 5, (1, 1, .7)), sss=.15, coat=.2)
    stem = mat('steel', (.1, .05, .02), .8)
    for x, y, rx, rz in ((.95, .1, .05, 0), (1.5, -.42, 1.35, 2.3)):
        o = lathe('peer', pear, pm, (x, y, .08 if rx < 1 else .42))
        o.rotation_euler = (rx, 0, rz)
        if rx < 1:
            cyl((x, y - .04, .98), (x + .05, y - .06, 1.2), .016, stem)
    ap = [(0, .1), (.08, .05), (.2, .0), (.36, .1), (.43, .33), (.39, .55), (.24, .67), (.1, .64), (0, .55)]
    am = mat('appel', (.42, .015, .02), .24, noise=(2.6, (.62, .24, .05), 6, (1, 1, .5)), sss=.1, coat=.5)
    for x, y in ((-.35, -.52), (.45, -.62)):
        lathe('appel', ap, am, (x, y, .02 if x < 0 else .11))
        cyl((x, y, .56), (x + .06, y, .82), .015, stem)
    gm = mat('druif', (.1, .012, .09), .22, sss=.2, noise=(3, (.2, .03, .12), 3, (1, 1, 1)), coat=.3)
    r = random.Random(7)
    for k in range(64):
        t = r.random()
        a, q = r.random() * math.tau, r.random() ** .5
        w = .34 * (1 - t * .55)
        sphere((-1.72 + t * .95 + .06 * math.cos(a), -.42 - t * .28 + math.cos(a) * q * w, .12 + abs(math.sin(a)) * q * w * .95), r.uniform(.095, .118), gm, seg=24)
    cyl((-1.8, -.36, .42), (-2.05, -.2, .56), .02, stem)
    camera((.1, -6.2, 1.75), (0, 0, .92), 58, (6.3, 3.2))


def bergmeer():
    reset(48, .1)
    gradient_sky([(.46, (.9, .52, .3)), (.53, (.85, .45, .32)), (.62, (.42, .4, .55)), (.8, (.1, .19, .42))], (.95, .55, .4), .85, .52, 2.4)
    light('SUN', (-60, 20, 26), 4.2, .02, (1, .66, .4), (40, 130, 10))
    fog = ((.5, .36, .4), 700)
    def h(x, y):
        d = np.clip((y - 62) / 90, 0, 1)
        m = (78 * fbm(x / 70 + 40, y / 70 + 12, 4, 11, True) ** 1.5 + 13 * fbm(x / 13 + 4, y / 13 + 12, 6, 12, True)) * d
        shore = 5 * (fbm(x / 18, y / 18, 5, 4) - .47) + np.clip((abs(x) - 20 - y * .12) / 9, -1.4, 3) * 1.1
        return np.where(y > 62, np.maximum(m - 1 + shore * (1 - d), shore * (1 - d) - .2), shore)
    def c(X, Y, Z, s):
        n = fbm(X / 4, Y / 4, 4, 9)
        rock = mixc((.12, .1, .1), (.27, .24, .23), n)
        grass = mixc((.045, .07, .02), (.12, .13, .035), n)
        col = mixc(grass, rock, (s - .55) * 3 + (Z - 14) / 14)
        return mixc(col, (.86, .88, .95), (Z - 20 - n * 12) / 4 * np.clip(2.6 - s, 0, 1))
    ground = mat('land', rough=.95, vcol='col', bump=(1.4, .5), fog=fog)
    _, Z = grid('land', 620, 620, -150, 150, 4, 250, h, c, ground)
    water(mat('water', (.008, .02, .03), .035, ior=1.33), 320, 0, .035, 500, scale=.9, y0=-8, y1=150)
    tree = fir(mat('naald', (.014, .035, .014), .9, noise=(9, (.035, .06, .018), 3, (1, 1, 1)), fog=fog), mat('stam', (.05, .03, .02), .9, fog=fog))
    r = np.random.default_rng(2)
    xs, ys = np.linspace(-150, 150, 620), np.linspace(4, 250, 620)
    spots = []
    while len(spots) < 2600:
        i, j = r.integers(0, 620), int(620 * r.random() ** 1.5)
        z = Z[i, min(j, 619)]
        if .5 < z < 15 and fbm(np.array([xs[i] / 14]), np.array([ys[j] / 14]), 3, 6)[0] > .43 and not (ys[j] < 22 and abs(xs[i]) < 11):
            spots.append(((xs[i], ys[j], z - .1), r.uniform(3.2, 6.4), r.random() * 6))
    instances(tree, spots)
    stone = mat('steen', (.09, .085, .08), .85, noise=(1.5, (.24, .22, .2), 7, (1, 1, 1)), bump=(4, .6))
    for k in range(38):
        x = r.uniform(-9, 9); y = r.uniform(5, 17); s = r.uniform(.25, .95)
        o = rock((x, y, -.12), s, stone, k)
    camera((0, -6, 2.7), (1, 60, 9.5), 30)


def rock(loc, s, m, seed):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1, location=loc)
    o = bpy.context.object
    n = len(o.data.vertices)
    co = np.zeros(n * 3)
    o.data.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    d = .62 + .75 * fbm(co[:, 0] * 1.3 + 9 + seed, co[:, 1] * 1.3 + co[:, 2] * 1.1 + 5, 5, seed)
    co *= d[:, None] * np.array([1.25, 1, .72]) * s
    o.data.vertices.foreach_set('co', co.ravel())
    o.data.materials.append(m)
    o.rotation_euler = (0, 0, seed * 1.7)
    bpy.ops.object.shade_smooth()
    return o


def zeezicht():
    s = reset(64, .1)
    gradient_sky([(.49, (1, .42, .12)), (.515, (.98, .36, .14)), (.58, (.7, .25, .28)), (.72, (.2, .16, .36))], (1, .5, .28), 1, .5, 2.6)
    sphere((14, 300, 16), 10, mat('zon', emit=(1, .72, .32), power=22))
    light('SUN', (14, 300, 22), 2.6, .06, (1, .55, .25), (0, 0, 0))
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.object
    q = o.modifiers.new('o', 'OCEAN')
    q.resolution = q.viewport_resolution = 18
    q.spatial_size = 60
    q.repeat_x, q.repeat_y = 5, 6
    q.wave_scale = 1.15
    q.choppiness = 1.1
    q.wind_velocity = 9
    q.wave_alignment = .5
    q.wave_direction = 1.4
    q.time = 3
    o.location = (-150, -20, 0)
    o.data.materials.append(mat('zee', (.01, .035, .055), .06, ior=1.33, trans=.15))
    m = mat('rots', (.035, .028, .03), .6, noise=(1.4, (.12, .085, .07), 8, (1, 1, 2)), bump=(3, .9))
    for k, (x, y, z, r) in enumerate(((-15, 30, 1, 9), (-20, 40, 4, 11), (-8, 24, -.5, 4), (21, 46, 1, 8), (27, 52, 3, 9), (14, 38, -.4, 3.4), (-3, 17, -.5, 1.8), (6, 14, -.45, 1.3), (-6.5, 14, -.5, 2.0))):
        a = rock((x, y, z), r, m, k + 3)
        a.scale = (.8, .8, 1.7)
    # Sailing boat against the light
    hull = mat('romp', (.05, .02, .012), .4)
    zeil = mat('zeil', (.75, .5, .34), .9, trans=.0, emit=(.9, .4, .16), power=.18)
    v = []
    for t in np.linspace(-1, 1, 24):
        w = (1 - abs(t) ** 2.6) * .95
        for a in np.linspace(-1, 1, 10):
            v.append((t * 4.2 + .6 * (t > 0) * t, a * w, .55 + .35 * t * t - (1 - a * a) ** .5 * w * 1.1))
    f = [(i * 10 + j, i * 10 + j + 1, i * 10 + j + 11, i * 10 + j + 10) for i in range(23) for j in range(9)]
    b = mesh('boot', v, f, hull); b.modifiers.new('d', 'SOLIDIFY').thickness = .1
    parts = [b, cyl((.4, 0, .2), (.4, 0, 10.5), .09, hull, .05), cyl((.4, 0, 1.4), (-3.7, 0, 1.6), .07, hull)]
    def sail(p, bulge):
        n = 14; vs, fs = [], []
        A, B, C = map(np.array, p)
        for i in range(n + 1):
            for j in range(n + 1):
                a, bb = i / n, j / n
                q0 = A * (1 - a) + (B * (1 - bb) + C * bb) * a
                vs.append(q0 + np.array([0, bulge * math.sin(math.pi * a) * math.sin(math.pi * bb), 0]))
        for i in range(n):
            for j in range(n):
                k = i * (n + 1) + j; fs.append((k, k + 1, k + n + 2, k + n + 1))
        return mesh('zeil', vs, fs, zeil)
    parts += [sail(((.3, 0, 10.2), (.3, 0, 1.6), (-3.6, 0, 1.75)), .7), sail(((.55, 0, 9.3), (4.4, 0, 1.2), (.75, 0, 1.5)), .7)]
    for p in parts:
        p.scale = (1, 1, 1); p.location = (4, 44, .2); p.rotation_euler = (.06, 0, .35)
    camera((0, -4, 3.2), (1, 60, 7.5), 38)


def roos():
    reset(96, .15)
    world((.04, .06, .05), .8)
    light('AREA', (-3, -3.5, 5), 330, 1.8, (1, .95, .88), (0, 0, .4))
    light('AREA', (4, 1, 2.4), 90, 2, (.75, .85, 1), (0, 0, .3))
    red = mat('blad', (.52, .008, .03), .5, sss=.25, noise=(2.2, (.7, .035, .08), 4, (1, 1, 1)), bump=(26, .05))
    n = 34
    for k in range(n):
        t = k / (n - 1)
        a0 = k * 2.39996
        R = .1 + 1.02 * t ** 1.05          # Distance from the heart
        H = 1.02 - .5 * t ** 1.6            # Petal height
        W = .85 + .55 * t if t > .12 else 2.4
        curl = .02 + .62 * t ** 1.8
        U, V = 26, 20
        vs = []
        for i in range(U):
            u = -1 + 2 * i / (U - 1)
            for j in range(V):
                v = j / (V - 1)
                edge = 1 - .16 * abs(u) ** 3 - .05 * math.cos(u * 9 + k) * (v > .7)
                hh = v * H * edge
                rr = R * (.18 + .82 * math.sin(min(v * 1.25, 1) * math.pi / 2)) + curl * max(0, v - .62) ** 1.5 * 1.9
                ang = a0 + u * W * (.35 + .65 * math.sin(math.pi * min(v + .22, 1) * .62))
                rr += .05 * u * (1 - t)      # Spiral overlap
                z = hh - curl * max(0, v - .7) ** 2 * 1.9 + .025 * math.sin(u * 5 + k * 2) * v * t
                vs.append((rr * math.cos(ang), rr * math.sin(ang), z - .12 * t))
        fs = [(i * V + j, i * V + j + 1, (i + 1) * V + j + 1, (i + 1) * V + j) for i in range(U - 1) for j in range(V - 1)]
        o = mesh('p', vs, fs, red)
        o.modifiers.new('d', 'SOLIDIFY').thickness = .014
        sb = o.modifiers.new('s', 'SUBSURF'); sb.levels = sb.render_levels = 1
    leaf = mat('groen', (.018, .07, .016), .42, noise=(5, (.05, .15, .03), 5, (1, 1, 1)), bump=(12, .3), coat=.2)
    r = random.Random(3)
    for k in range(40):
        a, d, L = r.random() * math.tau, r.uniform(.75, 2.6), r.uniform(.8, 1.35)
        vs = []
        for i in range(25):
            t = i / 24
            w = .36 * L * math.sin(math.pi * t ** .8) * (1 + .1 * (i % 2))
            for j in range(9):
                u = -1 + j / 4
                vs.append((L * t, w * u, .1 * abs(u) * L - .35 * t * t * L + .03 * math.sin(t * 24) * abs(u)))
        fs = [(i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9) for i in range(24) for j in range(8)]
        o = mesh('l', vs, fs, leaf)
        o.location = (d * math.cos(a), d * math.sin(a), r.uniform(-1.1, -.25)); o.rotation_euler = (r.uniform(-.4, .4), r.uniform(-.3, .3), a + r.uniform(-1, 1))
    # Dew drops on the petals
    drop = mat('druppel', (1, 1, 1), 0, trans=1, ior=1.33)
    bpy.context.view_layer.update()
    from mathutils import Vector
    dg = bpy.context.evaluated_depsgraph_get()
    for k in range(120):
        a, q = r.random() * math.tau, 1.5 * r.random() ** .6
        hit, loc, nrm, *_ = bpy.context.scene.ray_cast(dg, Vector((q * math.cos(a), q * math.sin(a), 4)), Vector((0, 0, -1)))
        if hit and loc.z > -.3:
            sphere(tuple(loc), r.uniform(.018, .05), drop, (1, 1, .75), 20)
    camera((.0, -2.9, 4.0), (0, -.02, .28), 56, (4.7, 4))


def mistbos():
    reset(48, .1)
    fogc = (.52, .56, .44)
    gradient_sky([(.48, (.75, .72, .5)), (.62, (.6, .68, .62))], None, .8)
    light('SUN', (30, 90, 45), 5, .03, (1, .86, .62), (0, 0, 0))
    fog = (fogc, 78)
    r = np.random.default_rng(5)
    ground = mat('mos', rough=1, vcol='col', bump=(6, .8), fog=fog)
    path = lambda y: 2.2 * np.sin(y / 11)
    H = lambda x, y: 1.6 * (fbm(x / 9 + 20, y / 9 + 20, 6, 3) - .5) + .05 * np.clip(abs(x - path(y)) - 1.2, 0, 14)
    def c(X, Y, Z, s):
        n = fbm(X * 1.4, Y * 1.4, 5, 8)
        g = mixc((.03, .05, .012), (.15, .19, .035), n * 1.5 - .25)
        return mixc(mixc((.12, .075, .045), (.25, .17, .1), n * 1.5 - .25), g, (abs(X - path(Y)) - .9 - n * .8) / .5)
    grid('grond', 420, 420, -34, 34, -8, 90, H, c, ground)
    bark = mat('schors', (.055, .035, .024), .95, noise=(3, (.19, .12, .08), 8, (5, 5, .7)), bump=(9, 1), fog=fog)
    leafm = mat('tak', (.018, .05, .014), .9, noise=(4, (.06, .12, .03), 3, (1, 1, 1)), fog=fog)
    for k in range(150):
        y = r.uniform(3, 85); x = r.uniform(-30, 30)
        if abs(x - path(y)) < 2.3 + .02 * y:
            continue
        z, h, w = float(H(np.array(x), np.array(y))), r.uniform(20, 28), r.uniform(.2, .5)
        lean = r.normal(0, .35, 2)
        cyl((x, y, z - .3), (x + lean[0], y + lean[1], z + h), w, bark, w * .4, 14); cyl((x, y, z - .3), (x, y, z + .8), w * 1.7, bark, w * .95, 14)
        for j in range(26):
            q = r.uniform(.32, 1); a = r.random() * math.tau; L = r.uniform(1.6, 4.2) * (1.15 - q * .6)
            p = np.array([x + lean[0] * q, y + lean[1] * q, z + h * q]); d = np.array([math.cos(a), math.sin(a), -.28])
            n = np.array([-math.sin(a), math.cos(a), 0]); vs, fs = [], []
            for i in range(9):
                t = i / 8; ww = .55 * math.sin(math.pi * min(.12 + t * .88, 1)) * (1 + .5 * (i % 2))
                m0 = p + d * L * t - np.array([0, 0, .35 * t * t * L]); vs += [m0 + n * ww - np.array([0, 0, ww * .4]), m0, m0 - n * ww - np.array([0, 0, ww * .4])]
            for i in range(8):
                fs += [(i * 3, i * 3 + 1, i * 3 + 4, i * 3 + 3), (i * 3 + 1, i * 3 + 2, i * 3 + 5, i * 3 + 4)]
            mesh('t', vs, fs, leafm, False)
    # Ferns along the path
    fern = mat('varen', (.05, .12, .02), .7, noise=(3, (.16, .27, .05), 3, (1, 1, 1)), fog=fog)
    vs, fs = [], []
    for k in range(260):
        y = r.uniform(-2, 34); side = r.choice([-1, 1]); x = path(y) + side * r.uniform(1.6, 7); z = float(H(np.array(x), np.array(y)))
        for j in range(9):
            a = j * math.tau / 9 + r.random(); L = r.uniform(.5, 1.0); d = np.array([math.cos(a), math.sin(a), 0]); n = np.array([-d[1], d[0], 0])
            for i in range(9):
                t = .12 + i / 9 * .88; m0 = np.array([x, y, z]) + d * L * t + np.array([0, 0, L * (1.15 * t - 1.05 * t * t)]); w = .2 * L * (1.08 - t)
                q = len(vs); vs += [m0, m0 + n * w + d * .04, m0 + d * .085 * L, m0 - n * w + d * .04]; fs += [(q, q + 1, q + 2), (q, q + 2, q + 3)]
    mesh('varens', vs, fs, fern, False)
    st = mat('steen', (.07, .08, .05), .9, noise=(1.5, (.2, .2, .16), 7, (1, 1, 1)), fog=fog)
    for k in range(16):
        y = r.uniform(1, 24); x = path(y) + r.choice([-1, 1]) * r.uniform(1.4, 4); rock((x, y, float(H(np.array(x), np.array(y)))), r.uniform(.2, .6), st, k)
    # Hiker with a red coat
    coat, trousers, skin = mat('jas', (.5, .03, .02), .8), mat('broek', (.03, .035, .05), .9), mat('huid', (.5, .3, .2), .6)
    x, y = float(path(13.)), 13.; z = float(H(np.array(x), np.array(y)))
    for q in (-.1, .1):
        cyl((x + q, y + q, z), (x + q * .8, y, z + .85), .075, trousers, .1)
        cyl((x + q * 2.2, y, z + 1.38), (x + q * 3.2, y + q, z + .85), .055, coat)
    lathe('jas', [(0, .75), (.2, .75), (.2, 1.1), (.22, 1.35), (.15, 1.5), (0, 1.53)], coat, (x, y, z), 24, 1); sphere((x, y, z + 1.68), .125, mat('muts', (.05, .06, .09), .9)); box((x, y - .22, z + 1.2), (.32, .2, .46), mat('tas', (.12, .13, .05), .9), bevel=.06)
    camera((path(-3.) + .2, -5, 1.75), (float(path(14.)), 14, 3.0), 30)


def gracht():
    reset(72, .75)
    gradient_sky([(.47, (.55, .24, .2)), (.53, (.32, .17, .27)), (.66, (.07, .08, .2)), (.85, (.018, .028, .085))], (.3, .16, .22), .75, .52, 2.2)
    light('SUN', (-40, -30, 40), .35, .2, (.55, .65, 1), (0, 0, 0))
    r = random.Random(12)
    bricks = [((.17, .055, .035), (.1, .03, .022)), ((.09, .05, .04), (.05, .027, .022)), ((.24, .12, .06), (.15, .07, .04)), ((.07, .075, .08), (.04, .043, .05)), ((.2, .17, .13), (.13, .11, .08))]
    white, dark = mat('kozijn', (.55, .52, .45), .6), mat('donker', (.012, .013, .016), .12)
    lits = [mat('licht%d' % i, c, .3, emit=c, power=p) for i, (c, p) in enumerate((((1, .5, .15), 1.5), ((1, .62, .25), 1.1), ((1, .4, .1), .8)))]
    roofm, stone = mat('dak', (.05, .03, .028), .7), mat('kade', (.1, .09, .08), .8, noise=(4, (.18, .16, .14), 5, (1, 1, 1)))
    def house(y0, w, h, side, k):
        """Facade faces the water; side -1 is left."""
        c, c2 = bricks[k % 5]; bm = mat('steen%d%d' % (k, side), c, .85, noise=(7, c2, 6, (1, 1, 3)))
        X = side * 7.2; box((X + side * 4, y0 + w / 2, 1 + h / 2), (8, w * .985, h), bm)
        fx = X - side * .02; m = y0 + w / 2; n = 3 if w > 4.4 else 2; gable = k % 3
        prof = {0: [(-.5, 0), (-.5, .5), (-.36, .5), (-.36, 1), (-.22, 1), (-.22, 1.5), (-.09, 1.5), (-.09, 1.95), (.09, 1.95), (.09, 1.5), (.22, 1.5), (.22, 1), (.36, 1), (.36, .5), (.5, .5), (.5, 0)],
                1: [(-.5, 0), (-.47, .3), (-.36, .55), (-.28, 1), (-.23, 1.5), (-.12, 1.85), (0, 1.95), (.12, 1.85), (.23, 1.5), (.28, 1), (.36, .55), (.47, .3), (.5, 0)], 2: [(-.5, 0), (-.5, .15), (0, 1.9), (.5, .15), (.5, 0)]}[gable]
        vs = [(fx + side * dx, m + p * w * .985, 1 + h + q) for dx in (0, .4) for p, q in prof]; L = len(prof)
        mesh('g', vs, [tuple(range(L)), tuple(range(2 * L - 1, L - 1, -1))] + [(i, (i + 1) % L, L + (i + 1) % L, L + i) for i in range(L)], bm, False)
        for (p, q), (p2, q2) in zip(prof, prof[1:]):
            cyl((fx - side * .04, m + p * w, 1 + h + q), (fx - side * .04, m + p2 * w, 1 + h + q2), .07, white, seg=6)
        rf = [(X + side * .4, y0, 1 + h), (X + side * .4, y0 + w, 1 + h), (X + side * .4, m, 1 + h + 1.7), (X + side * 8, y0, 1 + h), (X + side * 8, y0 + w, 1 + h), (X + side * 8, m, 1 + h + 1.7)]
        mesh('r', rf, [(0, 2, 5, 3), (1, 4, 5, 2)], roofm, False)
        floors = int(h // 2.35)
        for f in range(floors):
            z = 1.35 + f * (h / floors); hh = 1.62 - f * .1
            for i in range(n):
                y = y0 + (i + .5) * w / n; ww = w / n * .56; on = r.random() < (.62 if f < 2 else .42)
                box((fx, y, z + hh / 2), (.1, ww + .2, hh + .2), white); box((fx - side * .035, y, z + hh / 2), (.1, ww, hh), r.choice(lits) if on else dark)
                box((fx - side * .07, y, z + hh * .62), (.08, ww, .06), white); box((fx - side * .07, y, z + hh / 2), (.08, .05, hh), white)
        box((fx - side * .1, m, 1 + h * .985), (.3, w * .98, .16), white)
    for side in (-1, 1):
        y, k = 2, 0 if side < 0 else 2
        while y < 95:
            w = r.uniform(3.7, 5.4); house(y, w, r.uniform(8.2, 11), side, k); y += w; k += 1
        box((side * 6.2, 48, .45), (4.4, 110, 1.1), stone); box((side * 4.02, 48, 1.02), (.3, 110, .12), mat('rand%d' % side, (.2, .18, .16), .8))
        iron = mat('ijzer%d' % side, (.01, .012, .012), .4, .5)
        for i in range(9):
            y = 5 + i * 9; cyl((side * 4.4, y, 1), (side * 4.4, y, 4.3), .05, iron, .035); box((side * 4.4, y, 4.55), (.26, .26, .42), lits[0]); lathe('kap', [(.24, 0), (.1, .2), (0, .24)], iron, (side * 4.4, y, 4.77), 12, 0); light('POINT', (side * 4.4, y, 4.3), 55, .15, (1, .6, .25))
    # Bare trees with leaves
    lf = mat('bl', (.05, .06, .015), .9, noise=(2, (.14, .1, .02), 3, (1, 1, 1))); tr = mat('st', (.04, .03, .025), .9); rn = np.random.default_rng(1)
    for side, y in ((-1, 9), (1, 14), (-1, 26), (1, 32), (-1, 45), (1, 52)):
        x = side * 4.9; cyl((x, y, 1), (x, y, 4.2), .15, tr, .1); vs, fs = [], []
        for i in range(2600):
            v = rn.normal(size=3); v /= np.linalg.norm(v); p = np.array([x, y, 5.6]) + v * np.array([1.6, 1.8, 1.8]) * rn.random() ** .33 * (1 + .25 * math.sin(v[0] * 7 + v[2] * 5)); a, b = rn.normal(size=(2, 3)) * .1; q = len(vs); vs += [p - a, p + b, p + a, p - b]; fs.append((q, q + 1, q + 2, q + 3))
        mesh('kroon', vs, fs, lf, False)
    # Arched bridge
    v = []; N = 40; ym = 40
    for dy in (-1.6, 1.6):
        for i in range(N + 1):
            x = -4.2 + 8.4 * i / N; v += [(x, ym + dy, 1.3 + .95 * (1 - (x / 4.2) ** 2)), (x, ym + dy, max(-.2, 1.75 * math.sqrt(max(0, 1 - (x / 3.4) ** 2))) if abs(x) < 3.4 else -.2)]
    o = N * 2 + 2; f = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(N)] + [(o + i * 2, o + i * 2 + 2, o + i * 2 + 3, o + i * 2 + 1) for i in range(N)] + [(i * 2, i * 2 + 2, o + i * 2 + 2, o + i * 2) for i in range(N)] + [(i * 2 + 1, o + i * 2 + 1, o + i * 2 + 3, i * 2 + 3) for i in range(N)]
    mesh('brug', v, f, mat('brug', (.2, .09, .06), .85, noise=(6, (.12, .05, .04), 6, (1, 1, 3))), False)
    for i in range(25):
        x = -4 + 8 * i / 24; z = 1.3 + .95 * (1 - (x / 4.2) ** 2); cyl((x, ym - 1.55, z), (x, ym - 1.55, z + .85), .025, dark, seg=6); 
        if i: cyl((x, ym - 1.55, z + .85), (x - 1 / 3, ym - 1.55, 2.15 + .95 * (1 - ((x - 1 / 3) / 4.2) ** 2)), .035, dark, seg=6)
        if i % 2 == 0: sphere((x, ym - 1.6, max(.1, 1.86 * math.sqrt(max(0, 1 - (x / 3.55) ** 2)))), .06, lits[0], seg=12)
    # Moored boats
    for side, y, c in ((-1, 7.5, (.03, .07, .12)), (1, 11, (.2, .03, .02)), (-1, 19, (.12, .1, .07)), (1, 24, (.02, .08, .05))):
        vs = []
        for t in np.linspace(-1, 1, 20):
            w = (1 - abs(t) ** 3) * .72
            for a in np.linspace(-1, 1, 9):
                vs.append((a * w + side * 3.1, y + t * 2.5, .55 + .16 * t * t - (1 - a * a) ** .5 * .8))
        b = mesh('boot', vs, [(i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9) for i in range(19) for j in range(8)], mat('b%d' % y, c, .3, coat=.4)); b.modifiers.new('d', 'SOLIDIFY').thickness = .07
        for q in (-1, .3, 1.3):
            box((side * 3.1, y + q, .4), (1.2, .3, .05), mat('bank%d%d' % (y, q * 10), (.2, .1, .05), .5))
    water(mat('water', (.006, .012, .014), .045, ior=1.33), 9, 0, .03, 500, scale=2.2, y0=-14, y1=100)
    camera((-.4, -7.5, 2.5), (.15, 30, 4.3), 30)


def kaarslicht():
    reset(110, .5)
    world((.012, .016, .03), 1)
    box((0, 0, -.1), (9, 5, .2), mat('tafel', (.12, .05, .022), .35, noise=(3, (.27, .12, .05), 8, (.5, 6, 6)), bump=(30, .06), coat=.3)); box((0, 2.6, 2), (14, .1, 8), mat('muur', (.06, .045, .04), .95, noise=(1.3, (.11, .08, .065), 6, (1, 1, 1))))
    light('AREA', (5, -3.5, 4), 120, 2.4, (.6, .72, 1), (.4, 0, .5)); light('AREA', (-4, -4, 4), 70, 2, (1, .72, .45), (0, 0, .5))
    page = mat('papier', (.62, .52, .36), .95, noise=(2, (.5, .39, .25), 5, (1, 1, 14))); gold = mat('goud', (.75, .48, .14), .28, 1)
    def book(x, y, z, w, d, h, rz, c):
        cv = mat('kaft%s' % (x + z), c, .55, noise=(14, tuple(q * .6 for q in c), 5, (1, 1, 1)), bump=(60, .15)); R = lambda px, py: (x + px * math.cos(rz) - py * math.sin(rz), y + px * math.sin(rz) + py * math.cos(rz))
        box((*R(.02, 0), z + h / 2), (w * .97, d * .95, h * .84), page, (0, 0, rz)); box((x, y, z + h * .04), (w, d, h * .08), cv, (0, 0, rz), .012); box((x, y, z + h * .96), (w, d, h * .08), cv, (0, 0, rz), .012)
        box((*R(0, -d / 2 + .012), z + h / 2), (w, .035, h), cv, (0, 0, rz), .014)
        for q in (-.38, -.22, .22, .38):
            box((*R(q * w, -d / 2 - .008), z + h / 2), (.035, .03, h * .98), gold, (0, 0, rz))
    book(.75, .5, 0, 1.9, 1.35, .3, .1, (.17, .025, .02)); book(.7, .5, .3, 1.75, 1.25, .25, -.12, (.02, .07, .05)); book(.8, .52, .55, 1.6, 1.15, .28, .2, (.03, .045, .12)); book(.72, .5, .83, 1.4, 1.0, .2, -.05, (.2, .11, .035))
    wax = mat('was', (.85, .72, .5), .45, sss=.8); flame_m = mat('vlam', (1, .6, .2), emit=(1, .5, .13), power=38); wick = mat('lont', (.01, .01, .01), .9); brass = mat('messing', (.55, .33, .1), .3, 1, bump=(5, .05))
    for x, y, h, z in ((-1.0, .35, 1.15, .42), (-1.75, .7, .75, .3), (-.42, .85, .55, .22)):
        lathe('kandelaar', [(0, 0), (.36, 0), (.37, .03), (.16, .07), (.055, .12), (.05, z * .55), (.1, z * .62), (.05, z * .7), (.06, z * .85), (.2, z * .95), (.21, z), (0, z)], brass, (x, y, 0)); lathe('kaars', [(0, z), (.125, z), (.125, z + h * .4), (.122, z + h - .03), (.105, z + h), (.05, z + h - .035), (0, z + h - .04)], wax, (x, y, 0)); cyl((x, y, z + h - .05), (x + .008, y, z + h + .07), .008, wick)
        for a, l in ((.6, .3), (2.5, .2), (4.6, .42)):
            cyl((x + .124 * math.cos(a), y + .124 * math.sin(a), z + h - .01), (x + .128 * math.cos(a), y + .128 * math.sin(a), z + h - l), .017, wax, .026)
        lathe('vlam', [(0, 0), (.032, .03), (.05, .085), (.036, .17), (.013, .25), (0, .28)], flame_m, (x + .006, y, z + h + .03), 24); light('POINT', (x, y - .02, z + h + .2), 22, .06, (1, .55, .2))
    # Open book, spectacles, inkwell and feather
    vs = []; n = 40
    for side in (-1, 1):
        for i in range(n):
            u = i / (n - 1)
            for q in (0, 1):
                vs.append((side * u * .98 + -.35, -1.45 + q * 1.25, .1 + .17 * math.sin(math.pi * min(1, u * 1.15) ** .6) * (1 - u * .45)))
    f = [(o + i * 2, o + i * 2 + 1, o + i * 2 + 3, o + i * 2 + 2) for o in (0, n * 2) for i in range(n - 1)]; mesh('open', vs, f, mat('blz', (.74, .65, .47), .9, noise=(2, (.62, .52, .35), 4, (1, 1, 1)))); box((-.35, -.83, .04), (2.06, 1.32, .08), mat('kaft', (.13, .04, .02), .5), bevel=.02)
    ink = mat('inkt', (.05, .03, .02), .9)
    r = random.Random(2)
    for side in (-1, 1):
        for k in range(12):
            y = -.33 - k * .088; u0 = .14; u1 = .84 if k % 5 != 4 else .5; q = u0
            while q < u1:
                e = min(u1, q + r.uniform(.05, .14)); a, b = (q, e) if side > 0 else (1 - e, 1 - q)
                hgt = lambda u: .1045 + .17 * math.sin(math.pi * min(1, u * 1.15) ** .6) * (1 - u * .45)
                cyl((side * a * .98 - .35, y, hgt(a)), (side * b * .98 - .35, y, hgt(b)), .0085, ink, seg=6); q = e + .035
    lathe('inktpot', [(0, 0), (.2, 0), (.22, .04), (.22, .2), (.12, .27), (.09, .3), (.11, .36), (.09, .37), (.07, .3), (0, .2)], mat('ig', (.03, .05, .09), .05, trans=.6), (1.35, -.72, 0)); feather = mat('veer', (.75, .7, .62), .8, noise=(9, (.42, .34, .27), 4, (1, 1, 1))); vs = []
    for i in range(40):
        t = i / 39; w = .13 * math.sin(math.pi * max(0, (t - .22) / .78)) ** .6 * (1 + .12 * math.sin(i * 1.9)) if t > .22 else .006; c = np.array([1.35 + .62 * t + .25 * t * t, -.72 + .25 * t, .2 + 1.35 * t - .22 * t * t]); vs += [c + np.array([-.85, 0, .5]) * w, c + np.array([0, -.03, 0]), c + np.array([.85, 0, -.5]) * w]
    mesh('veer', vs, [q for i in range(39) for q in ((i * 3, i * 3 + 1, i * 3 + 4, i * 3 + 3), (i * 3 + 1, i * 3 + 2, i * 3 + 5, i * 3 + 4))], feather)
    camera((.1, -6.0, 2.35), (.0, 0, .78), 58, (6.1, 3.2))


def herfstlaan():
    reset(56, .2)
    gradient_sky([(.46, (.95, .8, .55)), (.6, (.75, .78, .78)), (.8, (.4, .56, .8))], None, .9); light('SUN', (25, 70, 34), 6, .02, (1, .8, .5), (0, 0, 0))
    fog = ((.85, .68, .42), 95); r = np.random.default_rng(8)
    H = lambda x, y: .35 * (fbm(x / 6 + 9, y / 6 + 9, 5, 2) - .5) + .12 * np.clip(abs(x) - 2.6, 0, 3)
    def c(X, Y, Z, s):
        n, m = fbm(X * 2.6, Y * 2.6, 4, 8), fbm(X / 2.2 + 50, Y / 2.2, 4, 5); leaves = mixc((.3, .1, .018), (.62, .3, .045), n * 1.8 - .4); return mixc(mixc((.2, .16, .12), leaves, (m - .42) * 5), mixc((.1, .13, .025), leaves, (m - .33) * 5), (abs(X) - 2.3 - m * .6) / .4)
    grid('grond', 500, 500, -26, 26, -8, 120, H, c, mat('grond', rough=1, vcol='col', bump=(9, .7), fog=fog)); bark = mat('schors', (.05, .035, .025), .95, noise=(3, (.17, .115, .08), 8, (5, 5, .7)), bump=(7, 1), fog=fog)
    mats = [mat('b%d' % i, a, .8, noise=(3, b, 3, (1, 1, 1)), fog=fog, emit=a, power=.12) for i, (a, b) in enumerate((((.68, .2, .015), (.85, .42, .03)), ((.75, .4, .025), (.9, .62, .08)), ((.45, .07, .012), (.7, .19, .02))))]
    for k in range(20):
        side = -1 if k % 2 else 1; y = 2.5 + (k // 2) * 7.4 + r.uniform(-.6, .6); x = side * (4.5 + r.uniform(-.3, .5)); w = r.uniform(.33, .48); cyl((x, y, -.2), (x - side * .2, y, 5), w, bark, w * .72, 16); cyl((x, y, -.2), (x, y, .6), w * 1.55, bark, w * .97, 16); cl = []
        for j in range(9):
            a = r.random() * math.tau; L = r.uniform(2.6, 5); q = np.array([x - side * .2, y, r.uniform(3.6, 5)]); e = q + np.array([math.cos(a) * L * .85 - side * 1.0, math.sin(a) * L * .85, r.uniform(1.6, 4.4)]); cyl(q, e, w * .4, bark, .05, 9); cl += [e, (q + e) / 2 + [0, 0, .6]]
        n = 9000 if k < 6 else 4200; ctr = np.array(cl)[r.integers(0, len(cl), n)]; p = ctr + r.normal(size=(n, 3)) * np.array([1.0, 1.0, .75]); a, b = r.normal(size=(2, n, 3)) * (.085 if k < 6 else .13)
        vs = np.stack([p - a, p + b, p + a, p - b], 1).reshape(-1, 3); mesh('kroon', vs, np.arange(n * 4).reshape(-1, 4), mats[k // 2 % 3 if side > 0 else (k // 2 + 1) % 3], False)
    n = 9000; x, y = r.uniform(-9, 9, n), r.uniform(-4, 45, n); keep = (abs(x) > 1.2) | (r.random(n) < .4); x, y = x[keep], y[keep]; n = len(x); z = H(x, y) + .03; a = r.uniform(0, 6.3, n); q = r.uniform(.05, .11, n); d = np.stack([np.cos(a) * q, np.sin(a) * q, r.uniform(-.03, .05, n)], 1); e = np.stack([-np.sin(a) * q * .7, np.cos(a) * q * .7, r.uniform(-.03, .05, n)], 1); p = np.stack([x, y, z], 1)
    for i in range(3):
        g = slice(i, None, 3); vs = np.stack([(p - d)[g], (p + e)[g], (p + d)[g], (p - e)[g]], 1).reshape(-1, 3); mesh('gevallen', vs, np.arange(len(vs)).reshape(-1, 4), mats[i], False)
    # Park bench
    wood, iron = mat('hout', (.16, .075, .035), .6, noise=(4, (.28, .14, .06), 5, (.4, 5, 5))), mat('ijzer', (.012, .014, .014), .4, .6)
    for i in range(4): box((2.95 + i * .12, 8, .62), (.1, 2, .045), wood)
    for i in range(3): box((3.42 + i * .03, 8, .82 + i * .15), (.04, 2, .11), wood)
    for q in (7.2, 8.8): cyl((2.95, q, .1), (2.95, q, .62), .03, iron); cyl((3.38, q, .1), (3.5, q, 1.2), .03, iron); cyl((2.92, q, .59), (3.42, q, .59), .03, iron)
    camera((-.5, -5.5, 1.7), (.2, 22, 3.3), 28)


def ringwereld():
    reset(64, .1)
    world((0, 0, 0), 0); light('SUN', (-60, -45, 22), 5, .005, (1, .95, .88), (0, 0, 0)); r = np.random.default_rng(3); N, M = 512, 256
    th, ph = np.meshgrid(np.linspace(0, math.tau, N, False), np.linspace(0, math.pi, M), indexing='ij'); d = np.stack([np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), np.cos(ph)], -1)
    def ball(R, col, m, disp=None):
        P = d * R if disp is None else d * (R * (1 + disp))[..., None]; i = np.arange(N * M).reshape(N, M); f = np.c_[i[:, :-1].ravel(), i[:, 1:].ravel(), np.roll(i, -1, 0)[:, 1:].ravel(), np.roll(i, -1, 0)[:, :-1].ravel()]; return mesh('bol', P.reshape(-1, 3), f, m, True, col.reshape(-1, 3))
    lat = d[..., 2] * 9 + .55 * fbm(d[..., 0] * 5 + 20, d[..., 1] * 5 + d[..., 2] * 16 + 20, 6, 2); band = fbm(lat * 1.4 + 40, np.zeros_like(lat) + 3, 5, 6); fine = fbm(d[..., 0] * 9 + 40, d[..., 2] * 40 + d[..., 1] * 6 + 60, 5, 3); col = mixc(mixc((.36, .16, .075), (.82, .6, .36), band * 2.2 - .6), (.92, .8, .62), fine * 1.6 - .75)
    pl = ball(10, col, mat('planeet', rough=.8, vcol='col')); pl.location = (4, 40, 4); pl.rotation_euler = (.42, .28, 0); R = np.linspace(12.6, 23.5, 300); T = np.linspace(0, math.tau, 361); vs = np.array([(q * math.cos(t), q * math.sin(t), 0) for q in R for t in T]); b = fbm(R * 1.7 + 30, R * 0 + 2, 6, 9); cc = np.repeat(mixc((.12, .09, .07), (.8, .68, .52), b * 2.1 - .55), 361, 0); alpha = np.repeat(np.clip(b * 3 - .7, .06, 1) * ((R < 19.3) | (R > 20.1)), 361)
    f = [(i * 361 + j, i * 361 + j + 1, (i + 1) * 361 + j + 1, (i + 1) * 361 + j) for i in range(299) for j in range(360)]; m = mat('ring', rough=.9, vcol='col'); o = mesh('ring', vs, f, m, True, cc); at = o.data.color_attributes.new('a', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.repeat(alpha, 4).astype(np.float32)); t = m.node_tree; vc = t.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'a'; t.links.new(vc.outputs[0], t.nodes['Principled BSDF'].inputs['Alpha']); o.location, o.rotation_euler = pl.location, pl.rotation_euler
    # Cratered moon in the foreground
    n = fbm(d[..., 0] * 3 + 9, d[..., 1] * 3 + d[..., 2] * 2.4 + 9, 7, 4); disp = .035 * (n - .5); shade = n.copy()
    for k in range(260):
        v = r.normal(size=3); v /= np.linalg.norm(v); s = .02 + .16 * r.random() ** 5; q = np.arccos(np.clip(d @ v, -1, 1)) / s; disp += s * .13 * (np.where(q < 1, q * q - 1, 0) + .45 * np.exp(-((q - 1.05) / .22) ** 2)); shade -= .22 * np.exp(-(q / .8) ** 4)
    mo = ball(5.2, mixc((.12, .11, .12), (.46, .43, .41), shade * 1.8 - .4), mat('maan', rough=1, vcol='col'), disp); mo.location = (-5.2, 15.5, -5.0); mo.rotation_euler = (.5, .2, 1.1)
    a = ball(1.1, mixc((.05, .16, .24), (.7, .82, .86), fbm(d[..., 0] * 4 + 9, d[..., 1] * 4 + d[..., 2] * 5 + 9, 6, 7) * 2.4 - .8), mat('ijs', rough=.6, vcol='col')); a.location = (-9.3, 34, 10.2)
    # Space ship
    hull, dk, red, glow = mat('romp', (.5, .52, .55), .35, .5, noise=(7, (.36, .38, .41), 3, (1, 1, 1))), mat('dk', (.05, .055, .065), .4, .6), mat('rd', (.5, .05, .02), .4), mat('gl', (.2, .6, 1), emit=(.25, .6, 1), power=26); wi = mat('wi', (1, .8, .4), emit=(1, .75, .35), power=7); E = bpy.data.objects.new('schip', None); bpy.context.collection.objects.link(E); P = []
    b = lathe('romp', [(0, -3.4), (.12, -3.3), (.36, -2.6), (.52, -1.4), (.56, 0), (.56, 1.8), (.48, 2.3), (.3, 2.4), (0, 2.4)], hull); b.scale = (1.35, .8, 1); P.append(b)
    for z in (-1.4, .2, 1.5): o = lathe('band', [(.53, z), (.585, z + .02), (.585, z + .16), (.53, z + .18)], dk if z != .2 else red, sub=0); o.scale = (1.35, .8, 1); P.append(o)
    for s in (-1, 1):
        P += [mesh('v', [(s * .6, -.03, -.2), (s * .6, -.03, 2), (s * 2.4, -.03, 2.5), (s * 2.4, -.03, 1.7), (s * .6, .05, -.2), (s * .6, .05, 2), (s * 2.4, .05, 2.5), (s * 2.4, .05, 1.7)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7)], hull, False), cyl((s * 2.4, 0, .9), (s * 2.4, 0, 2.9), .2, dk, .24), cyl((s * 2.4, 0, 2.88), (s * 2.4, 0, 2.94), .19, glow), cyl((s * 2.4, 0, .35), (s * 2.4, 0, .9), .03, red, .2), cyl((s * .34, 0, 2.38), (s * .34, 0, 2.72), .2, dk, .27), cyl((s * .34, 0, 2.7), (s * .34, 0, 2.75), .2, glow)]
        P += [box((s * .62, -.26, -1 + i * .34), (.05, .05, .15), wi) for i in range(8)]
    P += [mesh('f', [(-.04, -.4, .8), (-.04, -.4, 2.2), (-.04, -1.5, 2.6), (-.04, -1.5, 2.1), (.04, -.4, .8), (.04, -.4, 2.2), (.04, -1.5, 2.6), (.04, -1.5, 2.1)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7)], red, False), sphere((0, -.36, -2.0), .3, mat('cockpit', (.02, .05, .08), .03, .3), (1, .7, 2.1))]
    for o in P: o.parent = E
    from mathutils import Matrix, Vector
    zv = Vector((-.78, -.5, .1)).normalized(); xv = Vector((.35, -.75, -.3)); xv = (xv - xv.dot(zv) * zv).normalized(); yv = zv.cross(xv); E.matrix_world = Matrix.Translation((3.6, 13.2, -2.2)) @ Matrix((xv, yv, zv)).transposed().to_4x4() @ Matrix.Scale(.78, 4)
    # Stars and nebula
    neb = mat('st', emit=(1, .95, .9), power=9)
    for k in range(420):
        x, z = r.uniform(-105, 105), r.uniform(-105, 105); sphere((x, 180, z), .1 + .32 * r.random() ** 6, neb, seg=8)
    X, Z = np.meshgrid(np.linspace(-130, 130, 300), np.linspace(-130, 130, 300), indexing='ij'); w = fbm(X / 40 + 9, Z / 40 + 9, 6, 1); q = fbm(X / 30 + 3 * w + 20, Z / 30 + 3 * w, 7, 5); u = np.clip(q * 2.4 - .95, 0, 1) ** 1.5 * np.exp(-((X * .6 + Z * .8 + 5) / 46) ** 2); cc = mixc((.004, .006, .016), (.07, .15, .3), u) + mixc((0, 0, 0), (.3, .07, .2), np.clip(w * 2 - .9, 0, 1) * u); i = np.arange(90000).reshape(300, 300)
    m = mat('nevel', (0, 0, 0), 1); t = m.node_tree; vc = t.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'col'; em = t.nodes.new('ShaderNodeEmission'); t.links.new(vc.outputs[0], em.inputs[0]); t.links.new(em.outputs[0], t.nodes['Material Output'].inputs[0]); mesh('nevel', np.c_[X.ravel(), np.full(90000, 200), Z.ravel()], np.c_[i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()], m, True, cc.reshape(-1, 3))
    camera((0, 0, 0), (0, 30, 0), 34)


def vuurtoren():
    s = reset(56, .1)
    gradient_sky([(.47, (.85, .55, .42)), (.55, (.55, .42, .5)), (.68, (.2, .26, .45)), (.85, (.07, .12, .28))], (.75, .45, .42), .9, .48, 2.3); light('SUN', (-50, -8, 16), 4, .03, (1, .62, .36), (0, 40, 4))
    def h(x, y):
        edge = 9 + 5 * (fbm(y / 9 + 30, y * 0 + 3, 4, 7) - .5) - (y - 34) * .12; t = np.clip((x - edge + 6) / 7, 0, 1); n = .6 * fbm(x / 7 + 40, y / 7 + 9, 8, 12, True) + .5 * fbm(x / 2.6 + 40, y / 2.6 + 9, 7, 13, True); return -2 + t ** .75 * (12.5 + 3.2 * fbm(x / 14 + 3, y / 14 + 60, 5, 2)) + 3.4 * (n - .4) * np.clip(t * (1.12 - t) * 4.5, 0, 1)
    def c(X, Y, Z, sl):
        n = fbm(X * 1.1, Y * 1.1 + Z, 5, 9); q = fbm(Z * 1.5 + Y * .12 + 30, Y * .5 + X * .3 + 40, 6, 15); rockc = mixc((.045, .034, .03), (.42, .3, .2), q * 2.6 - .8); g = mixc((.05, .085, .02), (.2, .2, .055), n * 1.7 - .35); return mixc(mixc((.02, .02, .02), rockc, (Z - .3) / 1.2), g, (1.05 - sl) * 2.4 * (Z > 6.5))
    grid('klif', 760, 760, -4, 46, 2, 120, h, c, mat('klif', rough=.95, vcol='col', bump=(2.5, .8), fog=((.5, .4, .42), 420))); H = lambda x, y: float(h(np.array(float(x)), np.array(float(y))))
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; q = o.modifiers.new('o', 'OCEAN'); q.resolution = q.viewport_resolution = 17; q.spatial_size = 60; q.repeat_x = q.repeat_y = 5; q.wave_scale = 1.4; q.choppiness = 1.2; q.wind_velocity = 11; q.use_foam = True; q.foam_layer_name = 'foam'; q.foam_coverage = .12; q.time = 2; o.location = (-150, -20, 0); m = mat('zee', (.012, .045, .06), .1, ior=1.33); o.data.materials.append(m)
    t = m.node_tree; a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'foam'; mx = t.nodes.new('ShaderNodeMixRGB'); mx.inputs[1].default_value = (.012, .045, .06, 1); mx.inputs[2].default_value = (.8, .82, .84, 1); t.links.new(a.outputs[0], mx.inputs[0]); t.links.new(mx.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color'])
    x, y = 17.5, 46; z = H(x, y) - .4; W, R = mat('wit', (.78, .74, .67), .7, noise=(1.5, (.62, .57, .5), 6, (1, 1, .4))), mat('rood', (.5, .045, .03), .65, noise=(1.5, (.36, .03, .025), 6, (1, 1, .4))); K = mat('zwart', (.025, .028, .032), .35, .5); rr = lambda q: 2.3 - .075 * q
    for i in range(5): lathe('t', [(rr(i * 2.6), i * 2.6), (rr(i * 2.6 + 2.6), i * 2.6 + 2.6)], [W, R][i % 2], (x, y, z), 48, 0)
    lathe('g', [(1.3, 12.9), (2.1, 13.2), (2.1, 13.4), (0, 13.4)], K, (x, y, z), 48, 0); lathe('lamp', [(.95, 13.4), (.95, 15.2)], mat('ruit', (1, .8, .45), .05, emit=(1, .7, .3), power=9), (x, y, z), 8, 0); lathe('dak', [(1.25, 15.2), (1.15, 15.4), (.5, 16.3), (.12, 16.6), (.12, 17), (0, 17.1)], R, (x, y, z), 32, 0)
    for i in range(16): a = i * math.tau / 16; b = a + math.tau / 16; p = lambda w, zz: (x + 2 * math.cos(w), y + 2 * math.sin(w), z + zz); cyl(p(a, 13.4), p(a, 14.35), .035, K, seg=6); cyl(p(a, 14.35), p(b, 14.35), .035, K, seg=6); cyl(p(a, 13.9), p(b, 13.9), .025, K, seg=6)
    for i in range(8): a = i * math.tau / 8; cyl((x + .96 * math.cos(a), y + .96 * math.sin(a), z + 13.4), (x + .96 * math.cos(a), y + .96 * math.sin(a), z + 15.2), .045, K, seg=6)
    for q in (3.4, 6.6, 9.8): a = -1.9; box((x + rr(q) * math.cos(a), y + rr(q) * math.sin(a), z + q), (.35, .55, .85), K, (0, 0, a))
    # Keeper's house
    hx, hy = 23.5, 44; hz = H(hx, hy) - .3; box((hx, hy, hz + 1.4), (6, 4, 3), W); mesh('dak', [(hx - 3.3, hy - 2.4, hz + 2.8), (hx + 3.3, hy - 2.4, hz + 2.8), (hx + 3.3, hy, hz + 5), (hx - 3.3, hy, hz + 5), (hx - 3.3, hy + 2.4, hz + 2.8), (hx + 3.3, hy + 2.4, hz + 2.8)], [(0, 1, 2, 3), (3, 2, 5, 4)], mat('pan', (.22, .07, .045), .8, noise=(5, (.13, .045, .03), 5, (1, 1, 1))), False).modifiers.new('d', 'SOLIDIFY').thickness = .2; mesh('gev', [(hx - 3, hy - 2, hz + 2.9), (hx - 3, hy + 2, hz + 2.9), (hx - 3, hy, hz + 4.8)], [(0, 1, 2)], W, False); box((hx + 1.6, hy + .3, hz + 4.8), (.7, .7, 1.6), R)
    lit = mat('raam', (1, .7, .3), emit=(1, .62, .25), power=4)
    for dx in (-1.9, 1.9): box((hx + dx, hy - 2.02, hz + 1.7), (1, .1, 1.1), lit); box((hx + dx, hy - 2.06, hz + 1.7), (.08, .1, 1.1), W); box((hx + dx, hy - 2.06, hz + 1.7), (1, .1, .08), W)
    box((hx, hy - 2.02, hz + 1.1), (.95, .1, 2.1), mat('deur', (.03, .07, .1), .5)); rk = mat('rots', (.04, .032, .03), .7, noise=(1.3, (.16, .12, .1), 8, (1, 1, 1)), bump=(3, .9))
    for k, (a, b, q) in enumerate(((1, 22, 1.6), (-3.5, 27, 1.9), (3.5, 17, 1.4), (-1, 14, 1.0), (4, 32, 2.6), (-7, 36, 1.7), (0, 40, 2.4), (6, 13, 1.7))): rock((a, b, -.2), q, rk, k + 20)
    camera((-7.5, -8, 5.8), (9.5, 40, 10.6), 34)


SCENES = [stilleven, bergmeer, zeezicht, roos, mistbos, gracht, kaarslicht, herfstlaan, ringwereld, vuurtoren]

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    scale = int(os.environ.get('SCALE', '100'))
    for f in SCENES:
        if len(sys.argv) > 2 and f.__name__ not in sys.argv[2:]:
            continue
        f()
        s = bpy.context.scene
        s.render.resolution_percentage = scale
        s.cycles.samples = int(os.environ.get('SAMPLES', s.cycles.samples))
        s.render.filepath = os.path.join(os.path.abspath(out), f.__name__ + '.png')
        bpy.ops.render.render(write_still=True)
        print('DONE', f.__name__, flush=True)
