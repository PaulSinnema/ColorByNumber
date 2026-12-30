"""Builds all pictures for the game.

Usage: python build.py <renders-dir> <photos-dir> [id...]
Needs: numpy scipy shapely scikit-image scikit-learn rasterio pillow playwright
"""
import hashlib
import http.server
import json
import os
import sys
import threading
from base64 import b64decode
from functools import partial
from io import BytesIO
from pathlib import Path

from PIL import Image

import animals
import flowers
import land
import mandala
import photo
import sea
import space
import still

ROOT = Path(__file__).resolve().parents[2] / 'ColorByNumber' / 'wwwroot'
OUT = ROOT / 'pictures'
CATEGORIES = ['Realistisch', 'Sciencefiction', 'Landschap', 'Dieren', 'Bloemen', 'Zee', 'Stilleven', 'Gebouwen', 'Voertuigen', 'Winter', "Mandala's"]

# file, title, lift, crop, sigma, smooth
RENDERS = [
    ('stilleven', 'Stilleven met wijn', .7, None, .5, .9), ('bergmeer', 'Bergmeer bij avondlicht', 1, None, 1.3, 2.0),
    ('gracht', 'Gracht in de avond', .9, None, 1.1, 1.7), ('zeezicht', 'Zeilboot bij zonsondergang', .9, None, 1.2, 1.8),
    ('roos', 'Rode roos', .7, None, 1.0, 1.6), ('kaarslicht', 'Boeken bij kaarslicht', .8, None, .9, 1.4),
    ('mistbos', 'Wandelaar in het mistbos', .8, None, 1.2, 1.9), ('herfstlaan', 'Herfstlaan', .7, None, 1.6, 2.4),
    ('zwartgat', 'Zwart gat met accretieschijf', 0, None, 1.3, 2.0), ('sterrenstelsel', 'Spiraalstelsel in de diepte', .3, None, 1.4, 2.2),
    ('vuurtoren', 'Vuurtoren op de klif', .9, None, 1.2, 1.9), ('ringwereld', 'Ringplaneet met ruimteschip', .6, None, 1.0, 1.6),
]
PHOTOS = [
    ('chelsea', 'Rode kat', 0, (95, 0, 395, 300), 1.6, 2.2), ('raccoon', 'Wasbeer', 0, (256, 0, 1024, 768), 1.8, 2.6),
    ('coffee', 'Kop koffie', .3, (130, 0, 530, 400), 1.2, 1.9), ('rocket', 'Raket op het platform', .4, (115, 0, 542, 427), 1.2, 1.9),
]


def save(data, title, category):
    text = json.dumps(data['regions'], separators=(',', ':'))
    (OUT / f"{data['id']}.json").write_text(json.dumps(data, separators=(',', ':')))
    return {'id': data['id'], 'title': title, 'category': category, 'regions': len(data['regions']), 'colors': len(data['palette']),
            'revision': hashlib.md5(text.encode()).hexdigest()[:8]}


def main(renders, photos, only):
    OUT.mkdir(parents=True, exist_ok=True)
    index = OUT / 'index.json'
    entries = {e['id']: e for e in json.loads(index.read_text())} if only and index.exists() else {}
    wanted = lambda id: not only or id in only
    for folder, items in ((renders, RENDERS), (photos, PHOTOS)):
        for file, title, lift, crop, sigma, smooth in items:
            id = 'foto-' + file.replace('_', '-')
            if not wanted(id):
                continue
            img = photo.tone(photo.square(Image.open(f'{folder}/{file}.png').convert('RGB'), crop), lift)
            entries[id] = save(photo.build(id, img, sigma, smooth), title, 'Realistisch')
            img.save(OUT / f'{id}.webp', quality=82, method=6)
            print(entries[id], flush=True)
    for module in (space, land, animals, flowers, sea, still, mandala):
        for make in module.ALL:
            if only and make.__name__ not in only:
                continue
            scene = make()
            entries[scene.id] = save(scene.build(), scene.title, scene.category)
            print(entries[scene.id], flush=True)
    ordered = sorted(entries.values(), key=lambda e: CATEGORIES.index(e['category']))
    index.write_text(json.dumps(ordered, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    thumbnails([e['id'] for e in ordered if not only or e['id'] in only or not (OUT / f"{e['id']}-thumb.webp").exists()])


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def thumbnails(ids):
    """Gallery images and icons, drawn by the game's own board.js."""
    from playwright.sync_api import sync_playwright
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{server.server_port}'
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('CHROME'))
        page = browser.new_page()
        page.goto(base + '/manifest.webmanifest')
        for id in ids:
            png = page.evaluate("async id => (await import('/js/board.js')).renderFull(id, 800)", id)
            Image.open(BytesIO(b64decode(png.split(',')[1]))).convert('RGB').resize((400, 400), Image.LANCZOS).save(OUT / f'{id}-thumb.webp', quality=80, method=6)
        for size in (180, 512):
            page.set_viewport_size({'width': size, 'height': size})
            page.goto(base + '/favicon.svg')
            page.screenshot(path=str(ROOT / f'icon-{size}.png'))
        browser.close()
    server.shutdown()


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
