// Draws the picture and turns touch, pencil and mouse into taps on regions

const SIZE = 1000;              // Picture units
const ART_SIZE = 2048;          // Pixels of the painted layer
const MAX_ZOOM = 14;
const TAP_SLOP = 10;            // Movement in pixels that turns a tap into a drag
const TOUCH_REACH = 16;         // Fingers may miss a small region by this many pixels
const LONG_PRESS = 450;
const REVEAL_TIME = 420;
const MIN_NUMBER = 6.5;         // Smallest number in pixels that is still drawn

const pictures = new Map();     // Loaded pictures by id
let version = '';
let board = null;               // The open picture

export function init(appVersion) { version = appVersion; }

// ---------- Loading ----------

async function getPicture(id) {
    if (!pictures.has(id)) {
        const job = loadPicture(id);
        pictures.set(id, job);
        job.catch(() => pictures.delete(id));
    }
    return pictures.get(id);
}

async function loadPicture(id) {
    const response = await fetch(`pictures/${id}.json?v=${version}`);
    if (!response.ok) throw new Error(`Picture ${id}: ${response.status}`);
    const data = await response.json();
    for (const region of data.regions) region.path = new Path2D(region.d);
    data.inkPath = new Path2D(data.ink ?? '');
    data.outline = new Path2D(data.regions.map(r => r.d).join(''));
    if (data.photo) {
        data.image = new Image();
        data.image.src = `pictures/${id}.webp?v=${version}`;
        await data.image.decode();
    }
    return data;
}

export async function load(id) {
    const data = await getPicture(id);
    return { palette: data.palette, regions: data.regions.map(r => r.c) };
}

// ---------- Painting ----------

/** Paints one region with soft shading, or with the photo behind it. */
function paintRegion(ctx, data, region) {
    ctx.save();
    if (data.image) {
        // A slightly wider edge hides seams between neighbours
        const pattern = ctx.createPattern(data.image, 'no-repeat');
        pattern.setTransform(new DOMMatrix().scale(SIZE / data.image.width));
        ctx.fillStyle = ctx.strokeStyle = pattern;
        ctx.lineWidth = 1;
        ctx.fill(region.path, 'evenodd');
        ctx.stroke(region.path);
    } else {
        ctx.clip(region.path, 'evenodd');
        const reach = Math.min(region.r * 1.6, 60);
        const light = ctx.createLinearGradient(region.x - reach, region.y - reach, region.x + reach, region.y + reach);
        ctx.fillStyle = data.palette[region.c];
        ctx.fillRect(0, 0, SIZE, SIZE);
        light.addColorStop(0, 'rgb(255 255 255 / .16)');
        light.addColorStop(.5, 'rgb(255 255 255 / 0)');
        light.addColorStop(1, 'rgb(20 10 50 / .14)');
        ctx.fillStyle = light;
        ctx.fillRect(0, 0, SIZE, SIZE);
        shadeEdge(ctx, region, -1, 'rgb(20 10 50 / .07)');
        shadeEdge(ctx, region, 1, 'rgb(255 255 255 / .10)');
    }
    ctx.restore();
}

/** Darker or lighter rim on one side of the region. */
function shadeEdge(ctx, region, side, color) {
    ctx.fillStyle = color;
    for (const depth of [.1, .2, .32]) {
        const d = side * Math.min(region.r * depth, 9 * depth / .32);
        const rim = new Path2D();
        rim.rect(-50, -50, SIZE + 100, SIZE + 100);
        rim.addPath(region.path, new DOMMatrix().translate(d, d));
        ctx.fill(rim, 'evenodd');
    }
}

function createCanvas(size) {
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = size;
    return canvas;
}

function createArt(data, filled, size = ART_SIZE) {
    const canvas = createCanvas(size);
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, size, size);
    ctx.scale(size / SIZE, size / SIZE);
    for (const i of filled) paintRegion(ctx, data, data.regions[i]);
    return canvas;
}

function drawInk(ctx, data, open, scale) {
    ctx.lineJoin = 'round';
    if (data.image) {
        ctx.strokeStyle = '#8d8d99';
        ctx.lineWidth = Math.max(.5, .9 / scale);
        ctx.stroke(open);
    } else {
        ctx.strokeStyle = '#1c1a24';
        ctx.lineWidth = Math.max(1.7, .8 / scale);
        ctx.stroke(data.outline);
        ctx.stroke(data.inkPath);
    }
}

function openOutline(data, filled) {
    if (!data.image) return null;
    const path = new Path2D();
    data.regions.forEach((r, i) => { if (!filled.has(i)) path.addPath(r.path); });
    return path;
}

/** Complete picture with ink on a new canvas. */
function flatten(data, filled, size) {
    const canvas = createArt(data, filled, size);
    drawInk(canvas.getContext('2d'), data, openOutline(data, new Set(filled)), size / SIZE);
    return canvas;
}

// ---------- Gallery ----------

export function drawThumbnails() {
    for (const canvas of document.querySelectorAll('canvas[data-picture]')) {
        const { picture, filled } = canvas.dataset;
        if (canvas.drawn === picture + filled) continue;
        canvas.drawn = picture + filled;
        getPicture(picture).then(data => {
            const small = flatten(data, filled.split(',').map(Number), canvas.width);
            canvas.getContext('2d').drawImage(small, 0, 0);
        }).catch(() => { canvas.drawn = null; });
    }
}

// ---------- Board ----------

export async function open(host, callback, id, filled) {
    close();
    const canvas = host.querySelector('canvas');
    const current = board = {
        host, canvas, callback, ctx: canvas.getContext('2d'), data: await getPicture(id),
        filled: new Set(filled), color: board?.color ?? 0, scale: 1, x: 0, y: 0, minScale: 1,
        reveals: new Map(), pulse: null, frame: 0, replaying: false, stop: new AbortController()
    };
    if (board !== current) return; // Closed while loading
    current.art = createArt(current.data, filled);
    current.stripes = createStripes();
    current.regionsByColor = groupByColor(current.data);
    refresh();

    current.observer = new ResizeObserver(resize);
    current.observer.observe(host);
    listen(current);
    resize();
}

export function close() {
    if (!board) return;
    board.stop.abort();
    board.observer?.disconnect();
    cancelAnimationFrame(board.frame);
    board = null;
}

export function select(color) {
    if (!board) return;
    board.color = color;
    refresh();
    document.getElementById(`color-${color}`)?.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'smooth' });
}

export function paint(index) {
    if (!board || board.filled.has(index)) return;
    const { data, art, reveals, filled } = board;
    filled.add(index);
    paintRegion(art.getContext('2d'), data, data.regions[index]);
    const at = board.lastTap ?? data.regions[index];
    reveals.set(index, { x: at.x, y: at.y, start: performance.now() });
    refresh();
    if (filled.size === data.regions.length) fit();
}

export function fit() {
    if (board) glide((board.width - SIZE * board.minScale) / 2, (board.height - SIZE * board.minScale) / 2, board.minScale);
}

/** Moves to an open region of the selected colour, nearest to the middle of the screen. */
export function hint() {
    if (!board) return;
    const middle = toPicture(board.width / 2, board.height / 2);
    let best = null, distance = Infinity;
    for (const i of openRegions(board.color)) {
        const r = board.data.regions[i];
        const d = Math.hypot(r.x - middle.x, r.y - middle.y);
        if (d < distance) { best = i; distance = d; }
    }
    if (best === null) return;
    const r = board.data.regions[best];
    const scale = clamp(Math.max(board.scale, 22 / r.r), board.minScale, MAX_ZOOM * board.minScale);
    board.pulse = { index: best, start: performance.now() };
    glide(board.width / 2 - r.x * scale, board.height / 2 - r.y * scale, scale);
}

export async function replay(order) {
    if (!board || board.replaying) return;
    const current = board;
    const { data, art } = current;
    const ctx = art.getContext('2d');
    current.replaying = true;
    fit();
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, art.width, art.height);
    ctx.restore();
    const duration = clamp(order.length * 25, 3000, 9000);
    const start = performance.now();
    let done = 0;
    while (done < order.length && board === current) {
        const now = await new Promise(requestAnimationFrame);
        const target = Math.min(order.length, Math.ceil((now - start) / duration * order.length));
        for (; done < target; done++) paintRegion(ctx, data, data.regions[order[done]]);
        requestDraw();
    }
    current.replaying = false;
}

/** Share sheet on tablets and phones, download elsewhere. */
export async function exportImage(title) {
    if (!board) return;
    const canvas = flatten(board.data, [...board.filled], ART_SIZE);
    const blob = await new Promise(done => canvas.toBlob(done, 'image/png'));
    const file = new File([blob], `${title}.png`, { type: 'image/png' });
    if (matchMedia('(pointer: coarse)').matches && navigator.canShare?.({ files: [file] })) {
        try { await navigator.share({ files: [file] }); return; }
        catch (error) { if (error.name === 'AbortError') return; }
    }
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = file.name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 10000);
}

// ---------- View ----------

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
const toPicture = (x, y) => ({ x: (x - board.x) / board.scale, y: (y - board.y) / board.scale });

function resize() {
    const { host, canvas } = board;
    const width = host.clientWidth, height = host.clientHeight;
    if (!width || !height) return;
    const ratio = Math.min(devicePixelRatio || 1, 2.5);
    const wasFit = !board.width || board.scale <= board.minScale * 1.001;
    const middle = board.width ? toPicture(board.width / 2, board.height / 2) : null;
    board.width = width;
    board.height = height;
    board.ratio = ratio;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    board.minScale = Math.min(width, height) / SIZE * .985;
    if (wasFit) {
        place((width - SIZE * board.minScale) / 2, (height - SIZE * board.minScale) / 2, board.minScale);
    } else {
        const scale = Math.max(board.scale, board.minScale);
        place(width / 2 - middle.x * scale, height / 2 - middle.y * scale, scale);
    }
    draw(); // At once, because resizing clears the canvas
}

/** Sets the view and keeps the picture on the screen. */
function place(x, y, scale) {
    const size = SIZE * scale;
    const keep = (at, view) => size <= view ? (view - size) / 2 : clamp(at, view - size - view * .25, view * .25);
    board.scale = scale;
    board.x = keep(x, board.width);
    board.y = keep(y, board.height);
    requestDraw();
}

function zoomAt(px, py, factor) {
    const scale = clamp(board.scale * factor, board.minScale, board.minScale * MAX_ZOOM);
    const at = toPicture(px, py);
    place(px - at.x * scale, py - at.y * scale, scale);
}

function glide(x, y, scale) {
    const current = board, from = { x: board.x, y: board.y, scale: board.scale }, start = performance.now();
    const token = current.gliding = {};
    const step = now => {
        if (board !== current || current.gliding !== token) return;
        const t = clamp((now - start) / 350, 0, 1), e = 1 - (1 - t) ** 3;
        const s = from.scale * (scale / from.scale) ** e;
        const k = scale === from.scale ? e : (s - from.scale) / (scale - from.scale);
        place(from.x + (x - from.x) * k, from.y + (y - from.y) * k, s);
        if (t < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
}

// ---------- Drawing ----------

function createStripes() {
    const canvas = createCanvas(12);
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#d3d6e4';
    ctx.fillRect(0, 0, 12, 12);
    ctx.fillStyle = '#a9afc8';
    ctx.fillRect(0, 0, 6, 6);
    ctx.fillRect(6, 6, 6, 6);
    return canvas;
}

function groupByColor(data) {
    const groups = data.palette.map(() => []);
    data.regions.forEach((r, i) => groups[r.c].push(i));
    return groups;
}

const openRegions = color => (board.regionsByColor[color] ?? []).filter(i => !board.filled.has(i));

/** Rebuilds the paths that depend on the state. */
function refresh() {
    if (!board?.regionsByColor) return;
    board.highlight = new Path2D();
    for (const i of openRegions(board.color)) board.highlight.addPath(board.data.regions[i].path);
    board.outline = openOutline(board.data, board.filled);
    requestDraw();
}

function requestDraw() {
    if (board && !board.frame) board.frame = requestAnimationFrame(draw);
}

function draw() {
    if (!board?.width || !board.art) return;
    const { ctx, data, ratio, scale, x, y, canvas } = board;
    const now = performance.now();
    cancelAnimationFrame(board.frame);
    board.frame = 0;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.setTransform(scale * ratio, 0, 0, scale * ratio, x * ratio, y * ratio);
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(board.art, 0, 0, SIZE, SIZE);

    if (!board.replaying) {
        drawHighlight(ctx, scale);
        drawReveals(ctx, now);
    }
    drawInk(ctx, data, board.replaying ? new Path2D() : board.outline, scale);
    if (!board.replaying) {
        drawNumbers(ctx, scale);
        drawPulse(ctx, now, scale);
    }
    if (board.reveals.size || board.pulse) requestDraw();
}

function drawHighlight(ctx, scale) {
    const pattern = ctx.createPattern(board.stripes, 'repeat');
    pattern.setTransform(new DOMMatrix().scale(1 / scale)); // Same size at every zoom level
    ctx.fillStyle = pattern;
    ctx.fill(board.highlight, 'evenodd');
}

/** New colour spreads from the tapped point. */
function drawReveals(ctx, now) {
    for (const [i, reveal] of board.reveals) {
        const t = (now - reveal.start) / REVEAL_TIME;
        if (t >= 1) { board.reveals.delete(i); continue; }
        const region = board.data.regions[i];
        const hole = new Path2D();
        hole.rect(-10, -10, SIZE + 20, SIZE + 20);
        hole.arc(reveal.x, reveal.y, (region.r * 2 + 260 * t) * t, 0, Math.PI * 2);
        ctx.save();
        ctx.clip(region.path, 'evenodd');
        ctx.fillStyle = '#fff';
        ctx.fill(hole, 'evenodd');
        ctx.restore();
    }
}

function drawNumbers(ctx, scale) {
    const { data, filled, width, height, x, y } = board;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (let i = 0; i < data.regions.length; i++) {
        if (filled.has(i)) continue;
        const r = data.regions[i];
        const text = String(r.c + 1);
        const size = Math.min(r.r * (text.length > 1 ? 1.05 : 1.35), 20 / scale + 4);
        if (size * scale < MIN_NUMBER) continue;
        const sx = r.x * scale + x, sy = r.y * scale + y;
        if (sx < -20 || sy < -20 || sx > width + 20 || sy > height + 20) continue;
        ctx.font = `${r.c === board.color ? 700 : 500} ${size}px system-ui, sans-serif`;
        ctx.fillStyle = r.c === board.color ? '#111118' : '#555562';
        ctx.fillText(text, r.x, r.y + size * .05);
    }
}

/** Circles around the hinted region. */
function drawPulse(ctx, now, scale) {
    if (!board.pulse) return;
    const t = (now - board.pulse.start) / 2000;
    if (t >= 1 || board.filled.has(board.pulse.index)) { board.pulse = null; return; }
    const r = board.data.regions[board.pulse.index];
    ctx.strokeStyle = `rgb(224 49 98 / ${1 - t})`;
    ctx.lineWidth = 4 / scale;
    ctx.beginPath();
    ctx.arc(r.x, r.y, r.r + (12 + 26 * (t * 3 % 1)) / scale, 0, Math.PI * 2);
    ctx.stroke();
}

// ---------- Input ----------

function regionAt(px, py) {
    const { ctx, data } = board;
    const p = toPicture(px, py);
    if (p.x < 0 || p.y < 0 || p.x > SIZE || p.y > SIZE) return -1;
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    const found = data.regions.findIndex(r => ctx.isPointInPath(r.path, p.x, p.y, 'evenodd'));
    ctx.restore();
    return found;
}

const isTarget = i => i >= 0 && !board.filled.has(i) && board.data.regions[i].c === board.color;

/** Region under the pointer; fingers also reach a nearby region with the selected number. */
function targetAt(px, py, isFinger) {
    const hit = regionAt(px, py);
    if (isTarget(hit) || !isFinger) return hit;
    for (const reach of [TOUCH_REACH / 2, TOUCH_REACH]) {
        for (let a = 0; a < 8; a++) {
            const near = regionAt(px + Math.cos(a * Math.PI / 4) * reach, py + Math.sin(a * Math.PI / 4) * reach);
            if (isTarget(near)) return near;
        }
    }
    return hit;
}

function listen({ canvas, callback, stop }) {
    const pointers = new Map();
    const options = { signal: stop.signal, passive: false };
    let press = null, holdTimer = 0, pinch = null;

    const locate = e => {
        const box = canvas.getBoundingClientRect();
        return { x: e.clientX - box.left, y: e.clientY - box.top };
    };
    const tap = (at, index) => {
        if (index < 0 || board.filled.has(index)) return;
        board.lastTap = toPicture(at.x, at.y);
        callback.invokeMethodAsync('TapAsync', index);
    };
    const span = () => {
        const [a, b] = [...pointers.values()];
        return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, size: Math.max(20, Math.hypot(a.x - b.x, a.y - b.y)) };
    };

    canvas.addEventListener('pointerdown', e => {
        // Hand resting on the screen while drawing with a pencil
        if (press?.pen && e.pointerType === 'touch') return;
        e.preventDefault();
        canvas.setPointerCapture(e.pointerId);
        board.gliding = null;
        const at = locate(e);
        pointers.set(e.pointerId, at);
        clearTimeout(holdTimer);
        if (pointers.size > 1) {
            press = null;
            pinch = pointers.size === 2 ? span() : null;
            return;
        }
        press = { ...at, start: at, moved: false, pen: e.pointerType === 'pen', finger: e.pointerType === 'touch', pan: e.button !== 0 };
        const held = press;
        holdTimer = setTimeout(() => {
            if (press !== held || held.moved || !board) return;
            const index = regionAt(at.x, at.y);
            press = null;
            if (index >= 0 && !board.filled.has(index)) callback.invokeMethodAsync('PickAsync', index);
        }, LONG_PRESS);
    }, options);

    canvas.addEventListener('pointermove', e => {
        if (!pointers.has(e.pointerId)) return;
        const at = locate(e);
        pointers.set(e.pointerId, at);
        if (pinch && pointers.size === 2) {
            const now = span();
            place(board.x + now.x - pinch.x, board.y + now.y - pinch.y, board.scale);
            zoomAt(now.x, now.y, now.size / pinch.size);
            pinch = now;
            return;
        }
        if (!press) return;
        if (!press.moved && Math.hypot(at.x - press.start.x, at.y - press.start.y) < TAP_SLOP) return;
        if (!press.moved) clearTimeout(holdTimer);
        press.moved = true;
        if (press.pen) {
            // The pencil colours every matching region that it crosses
            const index = regionAt(at.x, at.y);
            if (isTarget(index)) tap(at, index);
        } else {
            place(board.x + at.x - press.x, board.y + at.y - press.y, board.scale);
        }
        press.x = at.x;
        press.y = at.y;
    }, options);

    const release = e => {
        if (!pointers.delete(e.pointerId)) return;
        clearTimeout(holdTimer);
        pinch = null;
        if (pointers.size === 1) {
            // One finger stays down after a pinch: continue as a drag
            const [at] = pointers.values();
            press = { ...at, start: at, moved: true };
            return;
        }
        if (e.type === 'pointerup' && press && !press.moved && !press.pan) tap(press.start, targetAt(press.start.x, press.start.y, press.finger));
        press = null;
    };
    canvas.addEventListener('pointerup', release, options);
    canvas.addEventListener('pointercancel', release, options);

    canvas.addEventListener('wheel', e => {
        e.preventDefault();
        const at = locate(e);
        board.gliding = null;
        zoomAt(at.x, at.y, Math.exp(-clamp(e.deltaY, -120, 120) * (e.ctrlKey ? .01 : .0022)));
    }, options);

    canvas.addEventListener('contextmenu', e => e.preventDefault(), options);
    // Safari on iPad would zoom the whole page
    for (const name of ['gesturestart', 'gesturechange', 'touchmove']) canvas.addEventListener(name, e => e.preventDefault(), options);
    document.addEventListener('visibilitychange', requestDraw, options);
}

// Used by tools/pictures/build.py for the gallery thumbnails
export async function renderFull(id, size) {
    const data = await getPicture(id);
    return flatten(data, data.regions.map((_, i) => i), size).toDataURL('image/png');
}
