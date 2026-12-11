# OFFWORLD's pictures in 3D (NEON RAIN until 1.70.0) (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the rain-soaked megacity from above, as approved in 1.37.0 (towers, flare stacks burning, searchlights, hovercars,
# rain), now built as solid shapes seen by a perspective camera (neon3d.py): black gloss, neon edges by their place
# across the picture, lit windows, the glow of what's behind blocked by what's in front. Our own city.
#
#   python3 -I tools/expansion_art/neonrain3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS, OUT = sys.argv[1], sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else 'tall'
src = open(os.path.join(HERE, 'art.py')).read()
src = src[:src.index("for name, fn in BATCH6")]
g = {'__file__': os.path.join(HERE, 'art.py')}
sys.argv = ['art.py', FONTS, OUT]
exec(compile(src, 'art.py', 'exec'), g)
sys.path.insert(0, HERE)
from neon3d import View
mix, dim, hue, WHITE = g['mix'], g['dim'], g['hue'], g['WHITE']
PINK, RED, ORANGE, GRIDC = g['PINK'], g['RED'], g['ORANGE'], g['GRIDC']

CAM, TARGET = (0.0, -46.0, 50.0), (0.0, 60.0, 4.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 900, 550, 820)
else:
    v = View(g, 2840, 570, 2, (0.0, -80.0, 34.0), (0.0, 60.0, 16.0), 900, 2330, 320, hue0=0.55)
S, WS, HS, hz = v.S, v.WS, v.HS, v.hz
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(7)

# ---- the sky: black above, a red smog glow over the far city ----
hzS = int(hz * S)
for y in range(0, min(hzS, HS)):
    ad.line([(0, y), (WS, y)], fill=mix((3, 0, 3), (62, 7, 18), (y / max(hzS, 1)) ** 3.0))
for y in range(max(hzS, 0), HS):
    ad.line([(0, y), (WS, y)], fill=mix((48, 6, 15), (8, 1, 4), ((y - hzS) / max(1, HS - hzS)) ** 0.6))
c0 = P((0, 120, 0)); hd.ellipse([c0[0] - 0.5 * WS, c0[1] - 0.08 * HS, c0[0] + 0.5 * WS, c0[1] + 0.05 * HS], fill=(70, 6, 18))

# ---- the far city: a low skyline of lights on the horizon ----
for k in range(400):
    x, y = r.uniform(-260, 260), r.uniform(110, 260); h = r.uniform(2, 30)
    a, b = P((x, y, 0)), P((x, y, h))
    ad.line([a, b], fill=dim(hue(min(1, max(0, a[0] / WS))), r.uniform(0.08, 0.25)), width=max(1, int(r.uniform(2, 7) * S * 60 / v.depth((x, y, 0)))))

# ---- the streets: neon lines on the wet ground between the blocks ----
BLOCK = 9.0
for k in range(-16, 17):
    x = k * BLOCK - BLOCK / 2
    a, b = (x, -10, 0), (x, 180, 0)
    ad.line([P(a), P(b)], fill=dim(GRIDC, 0.55), width=max(1, S))
    gd.line([P(a), P(b)], fill=dim(GRIDC, 0.18), width=3 * S)
for k in range(-1, 21):
    y = k * BLOCK - BLOCK / 2
    a, b = (-150, y, 0), (150, y, 0)
    ad.line([P(a), P(b)], fill=dim(GRIDC, 0.5), width=max(1, S))
    gd.line([P(a), P(b)], fill=dim(GRIDC, 0.15), width=3 * S)

# ---- the towers ----
def windows(seed, bright):
    def draw(view, fc, rd, rgd, nc):
        rr = random.Random(seed + int(1000 * abs(fc['n'][0])) + int(77 * fc['n'][1]))
        if abs(fc['n'][2]) > 0.5: return                 # roofs: no windows
        p0, p1, p2, p3 = fc['pts']                         # bottom-a, bottom-b, top-b, top-a
        hgt = np.linalg.norm(p3 - p0); wid = np.linalg.norm(p1 - p0)
        rows, cols = max(2, int(hgt / 0.9)), max(2, int(wid / 0.8))
        for i in range(rows):
            for j in range(cols):
                if rr.random() > 0.28 * bright: continue
                u0, u1 = (j + 0.3) / cols, (j + 0.6) / cols
                w0, w1 = (i + 0.35) / rows, (i + 0.65) / rows
                q = [view.proj((p0 + (p1 - p0) * u) * (1 - w) + (p3 + (p2 - p3) * u) * w) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))]   # bilinear: sloped faces narrow
                c = mix(ORANGE, (255, 200, 150), rr.random() * 0.5) if rr.random() < 0.7 else mix(nc, WHITE, 0.3)
                rd.polygon(q, fill=dim(c, 0.35 + 0.5 * rr.random()) + (255,))
    return draw

STACKS = [(-36.0, 27.0, 46.0), (36.0, 72.0, 52.0), (45.0, 18.0, 40.0), (-45.0, 72.0, 50.0)]
PYR = (0.0, 66.0)                                       # the great stepped pyramid at the head of the avenue (our own design)
towers = []
for bx in (range(-11, 12) if MODE == 'tall' else range(-9, 14)):
    for by in range(0, 20):
        cx, cy = bx * BLOCK, by * BLOCK
        if abs(cx) < 0.1 and by < 1: continue
        if any(abs(cx - sx) < 5 and abs(cy - sy) < 5 for sx, sy, _ in STACKS): continue
        if abs(cx - PYR[0]) < 42 and abs(cy - PYR[1]) < 40: continue
        n = r.choice((1, 1, 2, 4))
        for k in range(n):
            if n == 1: x0, x1, y0, y1 = cx - 3.4, cx + 3.4, cy - 3.4, cy + 3.4
            else:
                qx, qy = (k % 2) - 0.5, (k // 2) - 0.5
                s_ = 3.4 if n == 4 else 3.4
                x0, x1 = (cx + qx * 3.6 - 1.6, cx + qx * 3.6 + 1.6) if n == 4 else ((cx - 3.4, cx - 0.3) if k == 0 else (cx + 0.3, cx + 3.4))
                y0, y1 = (cy + qy * 3.6 - 1.6, cy + qy * 3.6 + 1.6) if n == 4 else (cy - 3.4, cy + 3.4)
            near = math.hypot(cx * 0.8, cy - 50)
            h = r.uniform(3, 9) + max(0.0, 40 - near * 0.75) * r.uniform(0.2, 1.0)
            if abs(cx) < 14 and cy < 20: h = min(h, 6 + cy * 0.4)          # low in front: the avenue looks up at the pyramid
            towers.append((x0, x1, y0, y1, h))
# ---- the pyramid: tiers of sloped, window-lit faces, a spine of light up its front, wings either side ----
def spined(inner):
    """The front face: its windows, then the strip of warm light and the stairway's lamps up its middle."""
    def draw(view, fc, rd, rgd, nc):
        inner(view, fc, rd, rgd, nc)
        p0, p1, p2, p3 = fc['pts']; mb, mt = (p0 + p1) / 2, (p3 + p2) / 2
        q = [view.proj(mb - [1.8, 0, 0]), view.proj(mb + [1.8, 0, 0]), view.proj(mt + [1.8, 0, 0]), view.proj(mt - [1.8, 0, 0])]
        rd.polygon(q, fill=(130, 52, 26, 255)); rgd.polygon(q, fill=(110, 40, 16))
        for k in range(12):
            t = (k + 0.5) / 12; c = view.proj(mb + (mt - mb) * t); rr_ = max(S, view.px(0.3, mb))
            rd.ellipse([c[0] - rr_, c[1] - rr_, c[0] + rr_, c[1] + rr_], fill=(255, 200, 150, 255))
    return draw

def frustum(group, cx, cy, z0, z1, w0, w1, d0=None, d1=None, bright=1.6, seed=0):
    d0 = w0 if d0 is None else d0; d1 = w1 if d1 is None else d1
    B = [(cx - w0, cy - d0, z0), (cx + w0, cy - d0, z0), (cx + w0, cy + d0, z0), (cx - w0, cy + d0, z0)]
    T = [(cx - w1, cy - d1, z1), (cx + w1, cy - d1, z1), (cx + w1, cy + d1, z1), (cx - w1, cy + d1, z1)]
    h = z1 - z0
    for i in range(4):
        j = (i + 1) % 4
        n = [(0, -h, d0 - d1), (h, 0, w0 - w1), (0, h, d0 - d1), (-h, 0, w0 - w1)][i]
        det = windows(seed + i * 17, bright)
        if i == 0 and group == 3 and cx == PYR[0]: det = spined(det)
        v.face(group, [B[i], B[j], T[j], T[i]], n, detail=det)
    v.face(group, T, (0, 0, 1))
px_, py_ = PYR
TIERS = [(0, 12, 36, 31), (12, 24, 30, 25), (24, 36, 24, 19), (36, 48, 18, 13), (48, 60, 12, 7)]
for k, (z0, z1, w0, w1) in enumerate(TIERS):
    frustum(3, px_, py_, z0, z1, w0, w1, bright=2.8, seed=100 + k * 7)
    if k < 4: v.box(3, px_ - w1, px_ + w1, py_ - w1, py_ + w1, z1, z1 + 0.6)      # a ledge at each step
v.box(3, px_ - 4, px_ + 4, py_ - 4, py_ + 4, 60, 63)                             # the crown
for x0, x1, y0, y1, h in towers:
    v.box(3, x0, x1, y0, y1, 0, h, detail=windows(int(x0 * 13 + y0 * 7), 1.0))
    if h > 28:                                            # setbacks and spires on the tall ones
        m = 0.25 * min(x1 - x0, y1 - y0)
        v.box(3, x0 + m, x1 - m, y0 + m, y1 - m, h, h + h * 0.18, detail=windows(int(h * 31), 0.8))
        cx_, cy_ = (x0 + x1) / 2, (y0 + y1) / 2
        v.rod(3, (cx_, cy_, h * 1.18), (cx_, cy_, h * 1.18 + 6), 0.12)

# ---- the flare stacks ----
for sx, sy, sh_ in STACKS:
    v.cyl(4, (sx, sy, 0), (sx, sy, sh_), 1.8, n=16)
    v.cyl(4, (sx, sy, sh_ * 0.55), (sx, sy, sh_ * 0.55 + 1.0), 2.4, n=16)
    v.cyl(4, (sx, sy, sh_), (sx, sy, sh_ + 1.2), 2.3, n=16)

# ---- the hovercars ----
CARS = [(-8.0, 4.0, 22.0, 1), (10.0, 16.0, 30.0, -1), (-22.0, 26.0, 40.0, 1), (28.0, 6.0, 18.0, -1), (6.0, 24.0, 44.0, 1), (-36.0, 12.0, 26.0, -1)]
for cx, cy, cz, d_ in CARS:
    v.box(5, cx - 1.4, cx + 1.4, cy - 0.7, cy + 0.7, cz, cz + 0.6)
    v.box(5, cx - 0.6, cx + 0.8, cy - 0.55, cy + 0.55, cz + 0.6, cz + 1.0)

mask = v.render_faces()
ad, gd = v.ad, v.gd

# fire on the stacks: soft light, a hot core, smoke drifting
FIRE = [Image.new('RGB', (WS, HS))]
def flame(base, length, width, seed):
    rr = random.Random(seed); base = np.asarray(base, float)
    def shape(k, lk=1.0):
        left, right = [], []
        for i in range(25):
            t = i / 24
            c = base + np.array([0.12 * length * math.sin(t * 5 + seed) * t + 0.2 * length * t * t, 0, length * lk * t])
            wv = width * k * math.sin(math.pi * min(1, t * 1.25)) ** 0.6 * (1 - t) ** 0.5
            left.append(P(c + [wv, 0, 0])); right.append(P(c - [wv, 0, 0]))
        return left + right[::-1]
    fl = Image.new('RGB', (WS, HS)); fd = ImageDraw.Draw(fl)
    fd.polygon(shape(1.0), fill=(200, 34, 8)); fd.polygon(shape(0.7, 0.8), fill=(235, 80, 20)); fd.polygon(shape(0.4, 0.5), fill=(255, 170, 110))
    fl = fl.filter(ImageFilter.GaussianBlur(1.5 * S))
    FIRE[0] = ImageChops.lighter(FIRE[0], fl)            # tongues overlap as light does: the brightest, not a sum
    gd.polygon(shape(1.0), fill=(110, 10, 2))
    tip = P(base + [0, 0, length * 0.5]); r_ = v.px(length * 1.2, base)
    hd.ellipse([tip[0] - r_, tip[1] - r_, tip[0] + r_, tip[1] + r_], fill=(80, 10, 2))
smoke = Image.new('L', (WS, HS)); sd = ImageDraw.Draw(smoke)
for i, (sx, sy, sh_) in enumerate(STACKS):
    for k in range(14):                                   # smoke drifting right on the wind
        t = k / 13; p = (sx + 18 * t * t + 4 * t, sy + 3 * t, sh_ + 8 + 16 * t)
        c = P(p); rad = v.px(2.5 + 6 * t, p)
        sd.ellipse([c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad], fill=int(70 * (1 - t)))
smoke = smoke.filter(ImageFilter.GaussianBlur(10 * S))
v.art = Image.composite(Image.new('RGB', (WS, HS), (40, 14, 16)), v.art, smoke.point(lambda q: q))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd
for i, (sx, sy, sh_) in enumerate(STACKS):                # the fire over its own smoke
    for k in range(3): flame((sx + (k - 1) * 0.6, sy, sh_ + 1.2), 15.0 - 3.5 * k, 2.6 - 0.5 * k, 3 + i * 5 + k)
v.art = ImageChops.add(v.art, FIRE[0])
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd

# the glow rising off the pyramid's crown
crown = Image.new('RGB', (WS, HS)); cd_ = ImageDraw.Draw(crown)
for j in range(16):
    t0, t1 = j / 16, (j + 1) / 16
    a0, a1 = 3 + 40 * t0, 3 + 40 * t1
    q = [P((px_ - a0, py_, 63 + 90 * t0)), P((px_ + a0, py_, 63 + 90 * t0)), P((px_ + a1, py_, 63 + 90 * t1)), P((px_ - a1, py_, 63 + 90 * t1))]
    cd_.polygon(q, fill=dim((110, 50, 60), (1 - t0) ** 1.5))
v.art = ImageChops.add(v.art, crown.filter(ImageFilter.GaussianBlur(14 * S)))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd

# searchlights sweeping up from the tallest towers
tall = sorted(towers, key=lambda t: -t[4])[:4]
beams = Image.new('RGB', (WS, HS)); bd = ImageDraw.Draw(beams)
for k, (x0, x1, y0, y1, h) in enumerate(tall):
    top = ((x0 + x1) / 2, (y0 + y1) / 2, h * 1.18 + 6)
    ang = (-0.5, 0.35, -0.2, 0.6)[k]
    for j in range(12):                                   # the beam fading as it climbs
        t0, t1 = j / 12, (j + 1) / 12
        dv = np.array([30 * math.sin(ang), 12, 60])
        sd0, sd1 = np.array([5 * t0 * math.cos(ang), 0, 0]), np.array([5 * t1 * math.cos(ang), 0, 0])
        a0, a1 = np.array(top) + dv * t0, np.array(top) + dv * t1
        bd.polygon([P(a0 - sd0), P(a0 + sd0), P(a1 + sd1), P(a1 - sd1)], fill=dim((90, 24, 36), 1 - t0))
v.art.paste(ImageChops.add(v.art, beams.filter(ImageFilter.GaussianBlur(6 * S))))
for x0, x1, y0, y1, h in tall:                            # the aircraft-warning lights on the spires
    c = P(((x0 + x1) / 2, (y0 + y1) / 2, h * 1.18 + 6)); rr_ = 4 * S
    gd.ellipse([c[0] - rr_, c[1] - rr_, c[0] + rr_, c[1] + rr_], fill=(255, 20, 30))
    ad.ellipse([c[0] - S, c[1] - S, c[0] + S, c[1] + S], fill=(255, 200, 200))

# the hovercars' lights and their light trails
for cx, cy, cz, d_ in CARS:
    head = P((cx + d_ * 1.4, cy, cz + 0.3)); tail = P((cx - d_ * 1.4, cy, cz + 0.3))
    trail = P((cx - d_ * 16, cy, cz + 0.3))
    gd.line([tail, trail], fill=(180, 20, 40), width=3 * S); ad.line([tail, trail], fill=(255, 80, 90), width=max(1, S))
    rr_ = max(1.5 * S, v.px(0.22, (cx, cy, cz)))
    gd.ellipse([head[0] - 3 * rr_, head[1] - 3 * rr_, head[0] + 3 * rr_, head[1] + 3 * rr_], fill=(255, 180, 120))
    ad.ellipse([head[0] - rr_, head[1] - rr_, head[0] + rr_, head[1] + rr_], fill=(255, 240, 220))

out = v.render(halo=70)

# ---- the rain: long streaks slanting across everything ----
rain = Image.new('RGB', (WS, HS)); rd_ = ImageDraw.Draw(rain); rr = random.Random(11)
for _ in range(int(2600 * WS * HS / (2200 * 2520))):
    x, y = rr.uniform(-0.1 * WS, WS), rr.uniform(-0.1 * HS, HS); L = rr.uniform(20, 70) * S
    c = dim(hue(min(1, max(0, x / WS))), rr.uniform(0.15, 0.45))
    rd_.line([(x, y), (x + 0.22 * L, y + L)], fill=c, width=max(1, S // 2 + 1))
out = ImageChops.add(out, rain.filter(ImageFilter.GaussianBlur(0.6)))
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title: Tilt Neon, every letter lit (the half-lit N taken out at the owner's word) ----
g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('OFFWORLD', 'TiltNeon%5BXROT,YROT%5D.ttf', 165, 150, 'tube')
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.5, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_OW.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    w['finish'](np.asarray(scene, np.float32), w['wideTitle'](('drawn', (s, al), {})), 'OW')
