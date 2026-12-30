"""Turns a photo or render into numbered regions with the photo as paint."""
import os
import sys

import numpy as np
import shapely
from PIL import Image, ImageEnhance
from rasterio.features import shapes
from scipy import ndimage as ndi
from shapely.geometry import shape
from shapely.ops import polylabel
from skimage import color, exposure, measure, restoration
from sklearn.cluster import KMeans

from kit import SIZE, path

COLORS = 30
MIN_AREA = 130       # Picture units squared
MIN_RADIUS = 4.5


def tone(img, lift):
    """Opens the shadows and adds some colour, like a painting."""
    a = np.asarray(img.convert('RGB')) / 255
    if lift:
        lo, hi = np.percentile(a, .5), np.percentile(a, 99.7)
        a = np.clip((a - lo) / (hi - lo), 0, 1)
        gamma = np.clip(np.log(.42) / np.log(max(a.mean(), .02)), .5, 1.1)
        a = a ** (1 + (gamma - 1) * lift)
        a = .72 * a + .28 * exposure.equalize_adapthist(a, clip_limit=.012)
    img = Image.fromarray((a * 255).astype(np.uint8))
    return ImageEnhance.Color(img).enhance(1.12 if lift else 1.05)


def regions_of(img, sigma=1.6, smooth=2.6):
    a = np.asarray(img) / 255
    soft = restoration.denoise_bilateral(a, sigma_color=.07, sigma_spatial=3, channel_axis=-1)
    soft = ndi.gaussian_filter(soft, (sigma, sigma, 0))
    lab = color.rgb2lab(soft)
    pix = lab.reshape(-1, 3)
    km = KMeans(COLORS, n_init=3, random_state=1).fit(pix[np.random.default_rng(1).choice(len(pix), 40000, False)])
    cent = km.cluster_centers_
    # Look-alike colours share one number
    while True:
        d = np.linalg.norm(cent[:, None] - cent[None], axis=2) + np.eye(len(cent)) * 999
        if d.min() > 6.5:
            break
        i, j = np.unravel_index(d.argmin(), d.shape)
        cent = np.vstack([np.delete(cent, [i, j], 0), (cent[i] + cent[j]) / 2])
    dist = np.stack([ndi.gaussian_filter(np.linalg.norm(lab - c, axis=2), smooth) for c in cent], -1)
    label = dist.argmin(-1)
    return merge(label, cent), cent


def merge(label, cent):
    """Joins parts that are too small to tap to the neighbour that looks most alike."""
    for limit in (12, 40, 90, MIN_AREA, MIN_AREA, MIN_AREA, MIN_AREA):
        parts = measure.label(label, connectivity=1, background=-1)
        area = np.bincount(parts.ravel())
        # Thickest point of every part, measured inside its own border
        edge = np.zeros(label.shape, bool)
        edge[:-1] |= parts[:-1] != parts[1:]
        edge[1:] |= parts[:-1] != parts[1:]
        edge[:, :-1] |= parts[:, :-1] != parts[:, 1:]
        edge[:, 1:] |= parts[:, :-1] != parts[:, 1:]
        thick = ndi.maximum(ndi.distance_transform_edt(~edge), parts, np.arange(len(area)))
        small = [i for i in np.argsort(area) if area[i] and (area[i] < limit or (limit == MIN_AREA and thick[i] < MIN_RADIUS))]
        boxes = ndi.find_objects(parts)
        for i in small:
            if i == 0:
                continue
            ys, xs = boxes[i - 1]
            win = (slice(max(ys.start - 1, 0), ys.stop + 1), slice(max(xs.start - 1, 0), xs.stop + 1))
            mine = parts[win] == i
            around = ndi.binary_dilation(mine) & ~mine
            if not around.any():
                continue
            own = label[win][mine][0]
            near, count = np.unique(label[win][around], return_counts=True)
            keep = near != own
            if not keep.any():
                continue
            near, count = near[keep], count[keep]
            score = np.linalg.norm(cent[near] - cent[own], axis=1) - 14 * count / count.sum()
            label[win][mine] = near[score.argmin()]
    return label


def build(id, img, sigma=1.6, smooth=2.6):
    label, cent = regions_of(img, sigma, smooth)
    parts = measure.label(label, connectivity=1, background=-1).astype(np.int32)
    polys = [(shape(g), int(v)) for g, v in shapes(parts, connectivity=4)]
    # Shared borders are simplified once, so neighbours keep fitting
    simple = shapely.coverage_simplify([p for p, _ in polys], 1.5)
    first = {v: k for v, k in zip(*np.unique(parts, return_index=True))}
    used = {}
    for (_, v), g in zip(polys, simple):
        c = label.ravel()[first[v]]
        used[c] = used.get(c, 0) + g.area
    order = sorted(used, key=lambda c: cent[c][0])  # Dark to light
    rgb = color.lab2rgb(cent[None])[0]
    out = []
    for (_, v), g in zip(polys, simple):
        at = polylabel(g, 1)
        out.append({'c': order.index(label.ravel()[first[v]]), 'd': path(g), 'x': round(at.x, 1), 'y': round(at.y, 1), 'r': round(at.distance(g.boundary), 1)})
    out.sort(key=lambda r: (r['y'] // 100, r['x']))
    return {'id': id, 'size': SIZE, 'photo': True, 'palette': ['#%02x%02x%02x' % tuple(int(q) for q in np.clip(rgb[c] * 255, 0, 255)) for c in order], 'regions': out}


def square(img, box=None):
    if box:
        img = img.crop(box)
    s = min(img.size)
    x, y = (img.width - s) // 2, (img.height - s) // 2
    return img.crop((x, y, x + s, y + s)).resize((SIZE, SIZE), Image.LANCZOS)
