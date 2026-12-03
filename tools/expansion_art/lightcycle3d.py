# LIGHTCYCLE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the grid as approved (two light trails turning at right angles across a glowing floor under the stars), now a race
# seen low on the floor (neon3d.py): two light bikes of our own design (a low hull over glowing wheels, a hunched
# rider) crossing each other, each leaving a see-through wall of light; the arena's stands and mountains far off.
# Our own design: no film's vehicles or imagery.
#
#   python3 -I tools/expansion_art/lightcycle3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (6.0, -5.0, 2.4), (7.0, 30.0, 1.5)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 900, 550, 770)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 640, 2250, 300, hue0=0.55)
S, WS, HS, hz = v.S, v.WS, v.HS, v.hz
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(9)

# ---- the sky: black, a red haze at the horizon, stars ----
hzS = int(hz * S)
for y in range(0, min(hzS, HS)):
    ad.line([(0, y), (WS, y)], fill=mix((4, 0, 4), (60, 4, 22), (y / max(hzS, 1)) ** 3.0))
for y in range(max(hzS, 0), HS):
    ad.line([(0, y), (WS, y)], fill=mix((22, 3, 12), (8, 2, 6), ((y - hzS) / max(1, HS - hzS)) ** 0.4))
for _ in range(int(260 * WS / 2200)):
    x, y = r.uniform(0, WS), (r.random() ** 1.5) * hzS * 0.9; rr_ = r.choice((0.6, 0.6, 0.9, 1.4)) * S
    ad.ellipse([x - rr_, y - rr_, x + rr_, y + rr_], fill=mix((60, 30, 50), (255, 210, 220), r.random()))
    if rr_ > S: gd.ellipse([x - 3 * rr_, y - 3 * rr_, x + 3 * rr_, y + 3 * rr_], fill=(60, 20, 30))

# ---- mountains far beyond the arena: wireframe ridges ----
def ridge(y, amp, seed, col_dim):
    rr = random.Random(seed); xs = np.linspace(-1800, 1800, 90); zs = [amp * (0.4 + 0.6 * rr.random()) for _ in xs]
    pts = [P((x, y, z)) for x, z in zip(xs, zs)]
    ad.polygon(pts + [(pts[-1][0], HS), (pts[0][0], HS)], fill=(10, 2, 6))
    for k in range(len(pts) - 1):
        c = v.neon(pts[k][0]); ad.line([pts[k], pts[k + 1]], fill=dim(c, col_dim), width=max(1, S)); gd.line([pts[k], pts[k + 1]], fill=dim(c, col_dim * 0.5), width=4 * S)
        if k % 2 == 0:                                         # the facets down each peak
            b = P((xs[k] + 12, y - 60, 0)); ad.line([pts[k], b], fill=dim(c, col_dim * 0.45), width=max(1, S))
ridge(1400, 260, 2, 0.45)
ridge(1100, 150, 3, 0.6)
# the horizon's line of light
ad.line([(0, hzS), (WS, hzS)], fill=(255, 120, 170), width=max(1, S)); gd.line([(0, hzS), (WS, hzS)], fill=(200, 40, 90), width=10 * S)

# ---- the floor: the grid, glowing ----
for k in range(-120, 121):
    a, b = (k * 4.0, -10, 0), (k * 4.0, 600, 0)
    ad.line([P(a), P(b)], fill=dim(GRIDC, 0.85), width=max(1, S)); gd.line([P(a), P(b)], fill=dim(GRIDC, 0.28), width=4 * S)
for k in range(-2, 150):
    y = k * 4.0
    a, b = (-600, y, 0), (600, y, 0)
    if v.depth(a) > 1 and v.depth(b) > 1:
        ad.line([P(a), P(b)], fill=dim(GRIDC, 0.8), width=max(1, S)); gd.line([P(a), P(b)], fill=dim(GRIDC, 0.25), width=4 * S)

# ---- the arena: tiered stands round the far end, banks of lights ----
AY = 420.0
for x0 in range(-420, 440, 40):
    v.box(2, x0, x0 + 39, AY, AY + 20, 0, 9 + 4 * math.cos(x0 * 0.006))
    v.box(2, x0 + 2, x0 + 37, AY + 20, AY + 44, 0, 17 + 4 * math.cos(x0 * 0.006))
for x0 in (-260, -130, 140, 270, 5):                         # light towers
    v.box(2, x0 - 2.5, x0 + 2.5, AY - 12, AY - 7, 0, 40)
    v.box(2, x0 - 9, x0 + 9, AY - 13, AY - 6, 40, 45)

# ---- the trails: walls of light left behind, turning at right angles ----
PINKC, ORANGEC = (255, 46, 120), (255, 66, 16)
BIKES = [((5.5, 5.0), 1, PINKC, [(-14, 150), (-14, 60), (-5, 60), (-5, 26), (-1, 26), (-1, 5.0), (5.5 - 1.9, 5.0)]),
         ((12.5, 13.0), -1, ORANGEC, [(30, 160), (30, 70), (22, 70), (22, 32), (27, 32), (27, 13), (12.5 + 1.9, 13.0)])]
FAR = [(0, 0, (255, 40, 90), [(-90, 300), (-40, 300), (-40, 200), (-20, 200), (-20, 150)]),
       (0, 0, (255, 60, 20), [(110, 340), (80, 340), (80, 230), (55, 230)]),
       (0, 0, (255, 50, 70), [(-160, 140), (-160, 90), (-110, 90)])]
walls = Image.new('RGBA', (WS, HS), (0, 0, 0, 0)); wd = ImageDraw.Draw(walls)
TH = 1.05                                                     # a wall's height
def wall(path, col):
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 1.5))
        for k in range(n):
            a = (x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n); b = (x0 + (x1 - x0) * (k + 1) / n, y0 + (y1 - y0) * (k + 1) / n)
            q = [P((a[0], a[1], 0)), P((b[0], b[1], 0)), P((b[0], b[1], TH)), P((a[0], a[1], TH))]
            if min(v.depth((a[0], a[1], 0)), v.depth((b[0], b[1], 0))) < 1: continue
            wd.polygon(q, fill=col + (70,))
        pts = [(x0, y0), (x1, y1)]
        top = [P((x, y, TH)) for x, y in pts]; bot = [P((x, y, 0)) for x, y in pts]
        ad.line(top, fill=mix(col, WHITE, 0.55), width=max(1, int(1.6 * S))); gd.line(top, fill=dim(col, 0.55), width=7 * S)
        ad.line(bot, fill=mix(col, WHITE, 0.3), width=max(1, S)); gd.line(bot, fill=dim(col, 0.4), width=6 * S)
        for x, y in pts:                                       # each corner's upright
            ad.line([P((x, y, 0)), P((x, y, TH))], fill=mix(col, WHITE, 0.4), width=max(1, S))
refl = Image.new('RGBA', (WS, HS), (0, 0, 0, 0)); rfd = ImageDraw.Draw(refl)
def mirror(path, col):
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        if min(v.depth((x0, y0, 0)), v.depth((x1, y1, 0))) < 1: continue
        q = [P((x0, y0, 0)), P((x1, y1, 0)), P((x1, y1, -TH)), P((x0, y0, -TH))]
        rfd.polygon(q, fill=col + (30,)); rfd.line([q[2], q[3]], fill=col + (90,), width=max(1, S))
for _, _, col, path in FAR + BIKES: mirror(path, col)
v.art = Image.alpha_composite(v.art.convert('RGBA'), refl.filter(ImageFilter.GaussianBlur(1.5 * S))).convert('RGB')
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd
for _, _, col, path in FAR: wall(path, col)
for _, _, col, path in BIKES: wall(path, col)
v.art = Image.alpha_composite(v.art.convert('RGBA'), walls).convert('RGB')
wa = np.asarray(walls, np.float32); v.glow = ImageChops.add(v.glow, Image.fromarray((wa[..., :3] * wa[..., 3:] / 255 * 0.5).astype(np.uint8)))
ad, gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); v.ad, v.gd = ad, gd

# ---- the bikes: a low hull over two glowing wheels, the rider hunched over it ----
PROF = [(-2.15, 0.55), (-2.1, 1.0), (-1.6, 1.18), (-1.0, 1.02), (-0.35, 0.98), (0.3, 1.12), (0.9, 1.2), (1.5, 1.32), (2.0, 1.15),
        (2.3, 0.62), (2.15, 0.36), (1.6, 0.42), (0.9, 0.6), (-0.9, 0.6), (-1.6, 0.42)]
def bike(bx, by, d):
    def L(lx, ly, lz): return (bx + d * lx, by + ly, lz)
    prof = PROF
    hw = 0.2
    left = [L(x, -hw, z) for x, z in prof]; right = [L(x, hw, z) for x, z in prof]
    v.face(5, left, (0, -1, 0)); v.face(5, right[::-1], (0, 1, 0))
    for i in range(len(prof)):
        j = (i + 1) % len(prof)
        e = np.subtract(left[j], left[i]); n = np.cross(e, (0, 1, 0))
        if d < 0: n = -n
        v.face(5, [left[i], left[j], right[j], right[i]], tuple(n), seams=False)
    for wx in (-1.3, 1.3):                                     # the wheels: discs
        v.cyl(4, L(wx, -0.24, 0.62), L(wx, 0.24, 0.62), 0.62, n=24)
    # the rider astride it, crouched forward: helmet, torso, arms to the bars, legs bent on the pegs
    v.sphere(6, L(0.95, 0, 1.92), 0.27, scale=(1.25, 1, 1))
    v.boxAlong(6, L(-0.55, 0, 1.2), L(0.62, 0, 1.78), 0.5, 0.42)
    for sy in (-0.27, 0.27):
        v.boxAlong(6, L(0.5, sy, 1.72), L(0.95, sy, 1.36), 0.16, 0.16)        # upper arm
        v.boxAlong(6, L(0.95, sy, 1.36), L(1.5, sy, 1.42), 0.14, 0.14)        # forearm to the bar
        v.boxAlong(6, L(-0.45, sy, 1.15), L(0.45, sy, 1.02), 0.24, 0.24)      # thigh
        v.boxAlong(6, L(0.45, sy, 1.02), L(0.05, sy, 0.55), 0.2, 0.2)         # shin down to the peg
    v.rod(6, L(1.5, -0.36, 1.42), L(1.5, 0.36, 1.42), 0.05)                  # the handlebar
for (bx, by), d, col, _ in BIKES: bike(bx, by, d)
mask = v.render_faces()
ad, gd = v.ad, v.gd
for (bx, by), d, col, _ in BIKES:
    for wx in (-1.3, 1.3):                                     # the rims, burning, on the near side, under the hull
        ring = [P((bx + d * wx + 0.58 * math.cos(t), by - 0.25, 0.62 + 0.58 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 48)]
        inner = [P((bx + d * wx + 0.46 * math.cos(t), by - 0.25, 0.62 + 0.46 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 48)]
        ad.line(inner, fill=dim(col, 0.7), width=max(1, S))
        hub = [P((bx + d * wx + 0.22 * math.cos(t), by - 0.25, 0.62 + 0.22 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 24)]
        low = [p for p, t in zip(ring, np.linspace(0, 2 * math.pi, 48)) if math.sin(t) < -0.35]
        high = [p for p, t in zip(ring, np.linspace(0, 2 * math.pi, 48)) if math.sin(t) >= -0.45]
        ad.line(high, fill=dim(col, 0.45), width=max(1, S))                     # glowing through the hull
        gd.line(low, fill=dim(col, 0.75), width=8 * S); ad.line(low, fill=mix(col, WHITE, 0.55), width=max(1, int(1.8 * S)))
        ad.line(hub, fill=mix(col, WHITE, 0.3), width=max(1, S)); gd.line(hub, fill=dim(col, 0.6), width=4 * S)
        mring = [P((bx + d * wx + 0.58 * math.cos(t), by - 0.25, -0.62 - 0.58 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 48)]
        gd.line(mring, fill=dim(col, 0.25), width=6 * S); ad.line(mring, fill=dim(col, 0.35), width=max(1, S))   # its reflection
    # the hull's light line, nose to tail, and a headlight
    line = [P((bx + d * x, by - 0.21, z)) for x, z in ((-2.0, 0.9), (-1.5, 1.05), (-0.9, 0.9), (0.3, 0.95), (1.4, 1.12), (2.15, 0.75))]
    gd.line(line, fill=col, width=6 * S); ad.line(line, fill=mix(col, WHITE, 0.6), width=max(1, int(1.4 * S)))
    h = P((bx + d * 2.28, by - 0.1, 0.7)); hr = v.px(0.08, (bx, by, 0.6))
    gd.ellipse([h[0] - 4 * hr, h[1] - 2 * hr, h[0] + 4 * hr, h[1] + 2 * hr], fill=dim(col, 0.6))
    mp = [P((bx + d * x, by - 0.2, -z)) for x, z in PROF] ; mp.append(mp[0])          # the hull's reflection
    ad.line(mp, fill=dim(col, 0.3), width=max(1, S)); gd.line(mp, fill=dim(col, 0.15), width=5 * S)
    ad.ellipse([h[0] - hr, h[1] - hr, h[0] + hr, h[1] + hr], fill=(255, 230, 230))
    # its light on the floor
    for k in range(6):
        c = P((bx, by, 0)); rx = v.px(1.6 + k * 0.3, (bx, by, 0)); ry = rx * 0.12
        gd.ellipse([c[0] - rx, c[1] - ry, c[0] + rx, c[1] + ry], fill=dim(col, 0.06))
out = v.render(halo=90)

# ---- speed streaks along the floor behind the bikes ----
st = Image.new('RGB', (WS, HS)); sdd = ImageDraw.Draw(st); rr = random.Random(5)
for (bx, by), d, col, _ in BIKES:
    for _ in range(26):
        y_ = by + rr.uniform(-0.8, 0.8); z_ = rr.uniform(0.05, 1.0); x0 = bx - d * rr.uniform(2.0, 2.6); L = rr.uniform(1.5, 6)
        sdd.line([P((x0, y_, z_)), P((x0 - d * L, y_, z_))], fill=dim(col, rr.uniform(0.15, 0.4)), width=max(1, S))
out = ImageChops.add(out, st.filter(ImageFilter.GaussianBlur(0.8 * S)))
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title, as before: Orbitron in tubes ----
g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('LIGHTCYCLE', 'Orbitron%5Bwght%5D.ttf', 128, 150, 'tube', spacing=8, variation=[900])
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_LC.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    w['finish'](np.asarray(scene, np.float32), w['wideTitle'](('drawn', (s, al), {})), 'LC')
