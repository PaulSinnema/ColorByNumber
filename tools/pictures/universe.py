"""Realistic black hole and spiral galaxy. Usage: python universe.py <out-dir>"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

N = 1000


def noise(x, y, octaves=6, seed=0):
    rng = np.random.default_rng(seed)
    out, amp = 0, 1
    for k in range(octaves):
        g = rng.random((256, 256))
        out = out + amp * ndi.map_coordinates(g, [np.mod(x, 256), np.mod(y, 256)], order=1, mode='grid-wrap')
        x, y, amp = x * 2.03 + 7, y * 2.03 + 3, amp * .5
    return out / 2


def stars(count, seed, size=1.0, power=1.0):
    rng = np.random.default_rng(seed)
    img = np.zeros((N, N, 3))
    for _ in range(count):
        x, y = rng.integers(0, N, 2)
        img[y, x] += rng.choice([[1, .85, .65], [.7, .85, 1], [1, 1, 1]]) * rng.random() ** 9 * 60 * power
    return ndi.gaussian_filter(img, (1.1 * size, 1.1 * size, 0)) + ndi.gaussian_filter(img, (4 * size, 4 * size, 0)) * 1.2


def bloom(img):
    bright = np.clip(img - .7, 0, 4)
    return img + ndi.gaussian_filter(bright, (9, 9, 0)) * .5 + ndi.gaussian_filter(bright, (35, 35, 0)) * .5


def finish(img, path):
    img = 1 - np.exp(-1.5 * np.clip(bloom(img), 0, None))
    Image.fromarray((np.clip(img, 0, 1) ** (1 / 1.9) * 255).astype(np.uint8)).save(path)


def black_hole(path):
    """Light rays bent by a Schwarzschild black hole of radius 1, with an accretion disc."""
    v, u = np.meshgrid(np.linspace(.62, -.62, N), np.linspace(-.62, .62, N), indexing='ij')
    roll = .22
    u, v = u * np.cos(roll) - v * np.sin(roll), u * np.sin(roll) + v * np.cos(roll)
    tilt, dist = np.radians(9), 21.0
    pos = np.stack([np.zeros_like(u), np.full_like(u, -dist * np.cos(tilt)), np.full_like(u, dist * np.sin(tilt))], -1)
    fwd, up = np.array([0, np.cos(tilt), -np.sin(tilt)]), np.array([0, np.sin(tilt), np.cos(tilt)])
    vel = fwd + u[..., None] * np.array([1, 0, 0]) + v[..., None] * up
    vel /= np.linalg.norm(vel, axis=-1, keepdims=True)
    h2 = np.sum(np.cross(pos, vel) ** 2, -1)
    img, clear, alive = np.zeros((N, N, 3)), np.ones((N, N)), np.ones((N, N), bool)
    for _ in range(900):
        r = np.linalg.norm(pos, axis=-1)
        dt = np.clip(r * .045, .02, .6)[..., None]
        old = pos
        vel = vel - 1.5 * (h2 / r ** 5)[..., None] * pos * dt
        pos = pos + vel * dt
        cross = alive & (old[..., 2] * pos[..., 2] < 0)
        if cross.any():
            t = old[cross][:, 2] / (old[cross][:, 2] - pos[cross][:, 2])
            p = old[cross] + (pos[cross] - old[cross]) * t[:, None]
            q, a = np.hypot(p[:, 0], p[:, 1]), np.arctan2(p[:, 1], p[:, 0])
            swirl = a + 9 / np.sqrt(q)
            streak = noise(q * 7, 40 + 5 * np.cos(swirl), 5, 2) * .6 + noise(q * 2.2 + 90, 60 + 9 * np.sin(swirl), 5, 5) * .7
            dens = np.clip((q - 2.6) / .6, 0, 1) * np.clip((11.5 - q) / 5, 0, 1) * np.clip(streak * 2.6 - .75, .05, 1.6)
            heat = (3 / q) ** 1.1 * (1 + .42 * np.cos(a) / np.sqrt(q / 3)) ** 2.4   # Approaching side is brighter
            glow = np.stack([1.5 * heat ** .8, .62 * heat ** 1.25, .22 * heat ** 2.0], -1) * (dens * 2.1)[:, None]
            img[cross] += glow * clear[cross][:, None]
            clear[cross] *= 1 - np.clip(dens * .85, 0, .92)
        r = np.linalg.norm(pos, axis=-1)
        fallen = alive & (r < 1.02)
        clear[fallen] = 0
        alive &= (r > 1.02) & (r < 40)
        if not alive.any():
            break
    d = vel / np.linalg.norm(vel, axis=-1, keepdims=True)
    # Sky seen along the bent rays
    sx, sy = (d[..., 0] * .5 + .5) * (N - 1), (d[..., 2] * .5 + .5) * (N - 1)
    sky = stars(9000, 4, .42, .11)
    n = noise(sx / 130, sy / 130, 6, 8)
    cloud = np.clip(n * 2.6 - 1.15, 0, 1)[..., None] * np.array([.05, .09, .24]) + np.clip(noise(sx / 90 + 30, sy / 90, 6, 9) * 2.6 - 1.3, 0, 1)[..., None] * np.array([.17, .04, .16])
    back = np.stack([ndi.map_coordinates(sky[..., k], [sy, sx], order=1, mode='wrap') for k in range(3)], -1) + cloud + [.004, .006, .014]
    finish(img + back * clear[..., None], path)


def galaxy(path):
    y, x = np.meshgrid(np.linspace(-1.12, 1.12, N), np.linspace(-1.12, 1.12, N), indexing='ij')
    a = np.radians(-28)
    X, Y = x * np.cos(a) - y * np.sin(a), (x * np.sin(a) + y * np.cos(a)) / .6
    r, t = np.hypot(X, Y) + 1e-4, np.arctan2(Y, X)
    warp = noise(X * 4 + 20, Y * 4 + 20, 5, 3) - .5
    phase = 2 * (t - np.log(r) * 3.1) + warp * 2.6
    arm = (.5 + .5 * np.cos(phase)) ** 2.2
    disc = np.exp(-r * 2.6) * np.clip((1.25 - r) * 3, 0, 1)
    fine = noise(X * 16 + 50, Y * 16 + 50, 6, 4)
    young = arm * disc * np.clip(fine * 2.4 - .35, 0, 2)
    dust = (.5 + .5 * np.cos(phase + .95)) ** 5 * np.clip(noise(X * 9 + 80, Y * 9 + 30, 6, 6) * 2.6 - .55, 0, 1) * np.clip(r * 5 - .35, 0, 1) * np.clip(1.4 - r, 0, 1)
    img = young[..., None] * np.array([.5, 1.0, 2.6]) * 1.5 + disc[..., None] * np.array([.42, .26, .3]) * .55
    img += np.exp(-(r / .13) ** 1.15)[..., None] * np.array([1.9, 1.15, .42]) + np.exp(-(r / .3) ** 1.3)[..., None] * np.array([.55, .3, .12])
    rng = np.random.default_rng(5)
    hii = np.zeros((N, N))
    p = (arm * disc * fine ** 3)
    pick = rng.choice(N * N, 260, p=(p / p.sum()).ravel(), replace=False)
    hii.ravel()[pick] = rng.random(260) * 260
    img += ndi.gaussian_filter(hii, 4)[..., None] * np.array([1.0, .22, .5]) * .7
    img *= (1 - .8 * np.clip(dust, 0, 1))[..., None]
    field = np.clip(noise(x * 3 + 9, y * 3 + 9, 6, 12) * 2.4 - 1.05, 0, 1)[..., None] * np.array([.035, .03, .075])
    finish(img + stars(900, 9) * (1 - np.clip(disc * 2, 0, .8))[..., None] + field + [.003, .004, .01], path)


if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    black_hole(os.path.join(sys.argv[1], 'zwartgat.png'))
    galaxy(os.path.join(sys.argv[1], 'sterrenstelsel.png'))
