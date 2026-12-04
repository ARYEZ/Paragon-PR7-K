# WICKED GAME's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a vast walled maze of our own, made by a random walk, seen from above at dusk, its walls
# running out to the horizon round a clearing in the middle with a fire and a lookout, one great door standing open
# with light spilling down the corridor), now built in depth (neon3d.py): every wall a solid slab, the camera high over
# the near wall looking in. Our own maze: nothing from the films or books.
#
#   python3 -I tools/expansion_art/wickedgame3d.py <fonts folder> <out folder> [tall|wide]
#   python3 -I tools/expansion_art/steeltitans3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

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

N, CELL, WH, T = 41, 4.0, 8.0, 0.8                                     # cells, cell size, wall height, wall thickness
R = N * CELL / 2
CAM, TARGET = (0.0, -R + 6, 40.0), (0.0, 4.0, 0.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 900, 550, 760)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 470, 2130, 330, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
for y in range(HS):                                                    # dusk: red at the horizon, black above
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((150, 30, 30), (6, 0, 6), t ** 0.5) if y < hz else (10, 2, 5))
r = random.Random(103)
sq = P((-120, 2000, 60)); sr = v.px(140, (0, 2000, 0))                 # a low sun, half sunk
hd.ellipse([sq[0] - sr * 2, sq[1] - sr * 2, sq[0] + sr * 2, sq[1] + sr * 2], fill=(130, 40, 30))
for y in range(int(sq[1] - sr), int(min(hz, sq[1] + sr))):
    w_ = math.sqrt(max(0, sr * sr - (y - sq[1]) ** 2)); ad.line([(sq[0] - w_, y), (sq[0] + w_, y)], fill=mix(ORANGE, RED, (y - sq[1] + sr) / (2 * sr)))
for k in range(-60, 61):                                               # the plain round the maze
    v.line3d((k * 8, -R - 30, 0), (k * 24, 1500, 0), dim(GRIDC, 0.35), 1, 3, steps=40, dimGlow=0.35)
z_ = -R - 30
while z_ < 1500: v.line3d((-800, z_, 0), (800, z_, 0), dim(GRIDC, 0.35), 1, 3, steps=6, dimGlow=0.35); z_ += 4 * (1 + max(0, z_ + R) / 80)
ad, gd = v.ad, v.gd

# ---- the maze: a random walk, the middle 7 x 7 cells the clearing, a door in each side of its wall ----
lo, hi = N // 2 - 4, N // 2 + 4; mid = N // 2
walls = {(i, j, s): (i < N - 1 if s == 'E' else j < N - 1) for i in range(N) for j in range(N) for s in 'EN'}
seen = {(i, j) for i in range(lo, hi + 1) for j in range(lo, hi + 1)}; stack = [(0, 0)]; seen.add((0, 0))
while stack:
    i, j = stack[-1]
    nb = [(i + a, j + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + a < N and 0 <= j + b < N and (i + a, j + b) not in seen]
    if not nb: stack.pop(); continue
    ni, nj = r.choice(nb); seen.add((ni, nj)); stack.append((ni, nj))
    if ni != i: walls[(min(i, ni), j, 'E')] = False
    else: walls[(i, min(j, nj), 'N')] = False
for i in range(lo, hi + 1):
    for j in range(lo, hi + 1):
        if i < hi: walls[(i, j, 'E')] = False
        if j < hi: walls[(i, j, 'N')] = False
for i in range(lo, hi + 1): walls[(i, lo - 1, 'N')] = True; walls[(i, hi, 'N')] = True
for j in range(lo, hi + 1): walls[(lo - 1, j, 'E')] = True; walls[(hi, j, 'E')] = True
doors = [(mid, lo - 1, 'N'), (mid, hi, 'N'), (lo - 1, mid, 'E'), (hi, mid, 'E')]
for d_ in doors: walls[d_] = False
X = lambda i: i * CELL - R
segs = []
for (i, j, s), on in walls.items():
    if not on: continue
    segs.append((X(i + 1), X(j), X(i + 1), X(j + 1)) if s == 'E' else (X(i), X(j + 1), X(i + 1), X(j + 1)))
for k in range(N):
    segs += [(X(k), -R, X(k + 1), -R), (X(k), R, X(k + 1), R), (-R, X(k), -R, X(k + 1)), (R, X(k), R, X(k + 1))]
runs = {}
for u0, v0, u1, v1 in segs:                                            # join each straight run of wall into one slab
    key = ('v', u0) if u0 == u1 else ('h', v0); runs.setdefault(key, []).append((min(v0, v1), max(v0, v1)) if u0 == u1 else (min(u0, u1), max(u0, u1)))
segs = []
for (kind, c), sp in runs.items():
    sp.sort(); a, b = sp[0]
    for a2, b2 in sp[1:] + [(1e9, 1e9)]:
        if abs(a2 - b) < 1e-6: b = b2; continue
        segs.append((c, a, c, b) if kind == 'v' else (a, c, b, c)); a, b = a2, b2
for u0, v0, u1, v1 in segs:
    if u0 == u1: v.box(1, u0 - T / 2, u0 + T / 2, v0 - T / 2, v1 + T / 2, 0, WH)
    else: v.box(1, u0 - T / 2, u1 + T / 2, v0 - T / 2, v0 + T / 2, 0, WH)

# ---- the clearing: a lookout of poles and the doors standing open ----
g0, g1 = X(lo), X(hi + 1)
lx, ly = g0 + 5, g1 - 9
for a, b in ((0, 0), (2.4, 0), (0, 2.4), (2.4, 2.4)): v.rod(2, (lx + a, ly + b, 0), (lx + 1.2 + (a - 1.2) * 0.6, ly + 1.2 + (b - 1.2) * 0.6, 15), 0.25)
for zz in (5, 10): v.box(2, lx + 0.1, lx + 2.3, ly + 0.1, ly + 2.3, zz, zz + 0.25)
v.box(2, lx - 0.4, lx + 2.8, ly - 0.4, ly + 2.8, 15, 15.6)
v.face(2, [(lx - 0.6, ly - 0.6, 16.4), (lx + 3, ly - 0.6, 16.4), (lx + 1.2, ly + 1.2, 18.5)], (0, -1, 0.6)); v.face(2, [(lx + 3, ly - 0.6, 16.4), (lx + 3, ly + 3, 16.4), (lx + 1.2, ly + 1.2, 18.5)], (1, 0, 0.6))
v.face(2, [(lx - 0.6, ly + 3, 16.4), (lx - 0.6, ly - 0.6, 16.4), (lx + 1.2, ly + 1.2, 18.5)], (-1, 0, 0.6))
for a, b in ((-0.4, -0.4), (2.8, -0.4), (2.8, 2.8), (-0.4, 2.8)): v.rod(2, (lx + a, ly + b, 15.6), (lx + a, ly + b, 16.4), 0.1)
du = X(mid) + CELL / 2; dv = g0
for side in (-1, 1):                                                   # the near door's two leaves swung outward
    hx = du + side * CELL / 2; ang = side * 1.15
    tip = (hx - side * (CELL / 2) * math.cos(ang) * side * side, dv - (CELL / 2) * abs(math.sin(ang)), 0)
    v.boxAlong(2, (hx, dv, 0), (tip[0], tip[1], 0), 0.35, 0.01, up=(0, 0, 1)) if False else None
    p0, p1 = np.array((hx, dv, 0.0)), np.array((hx - side * CELL / 2 * math.cos(1.15), dv - CELL / 2 * math.sin(1.15), 0.0))
    nrm = np.cross(p1 - p0, (0, 0, 1)); nrm /= np.linalg.norm(nrm)
    for sgn in (1, -1): v.face(2, [p0, p1, p1 + (0, 0, WH * 1.05), p0 + (0, 0, WH * 1.05)][::sgn], nrm * sgn)
v.render_faces(); ad, gd = v.ad, v.gd

grass = Image.new('L', (WS, HS)); gdr = ImageDraw.Draw(grass)          # the clearing's ground lit by the fire
fire = (X(mid) + 2, X(mid) + 4, 0.4); fq = P(fire)
for k in range(1, 12):
    t = k / 12; gdr.line([P((g0 + (g1 - g0) * t, g0, 0.02)), P((g0 + (g1 - g0) * t, g1, 0.02))], fill=40)
hd.ellipse([fq[0] - v.px(14, fire), fq[1] - v.px(9, fire), fq[0] + v.px(14, fire), fq[1] + v.px(9, fire)], fill=(220, 90, 30))
for k in range(16):                                                    # the fire's flames
    a_ = k / 16 * 2 * math.pi; rr = v.px(1.3, fire)
    q0 = (fq[0] + rr * math.cos(a_), fq[1] + rr * 0.4 * math.sin(a_))
    v.tube([q0, (q0[0] + rr * 0.3 * math.sin(k), q0[1] - rr * r.uniform(1.2, 2.6))], dim(mix(RED, PINK, k % 3 / 4), 0.9), 1.4, 6, 0.5)
gd.ellipse([fq[0] - v.px(1, fire), fq[1] - v.px(0.6, fire), fq[0] + v.px(1, fire), fq[1] + v.px(0.6, fire)], fill=(200, 70, 30))
lt = P((lx + 1.2, ly + 1.2, 16)); v.tube([(lt[0], lt[1] - v.px(0.6, (lx, ly, 10))), lt], ORANGE, 1, 8)   # the lookout's lamp
beam = [P((du - CELL / 2, dv, 0.03)), P((du + CELL / 2, dv, 0.03)), P((du + CELL / 2, dv - CELL * 5, 0.03)), P((du - CELL / 2, dv - CELL * 5, 0.03))]
hd.polygon(beam, fill=(150, 70, 40))
bl = Image.new('L', (WS, HS)); ImageDraw.Draw(bl).polygon(beam, fill=90); bl = bl.filter(ImageFilter.GaussianBlur(6 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [bl.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.45, 0.25)])); v.ad = ImageDraw.Draw(v.art)
v.art = ImageChops.add(v.art, Image.merge('RGB', [grass.point(lambda c, m=m: int(c * m)) for m in (0.9, 0.3, 0.3)])); v.ad = ImageDraw.Draw(v.art)
for y in range(int(hz) - 4 * S, int(hz) + 60 * S, S * 2):              # haze lying over the far walls
    hd.line([(0, y), (WS, y)], fill=(60, 16, 24))
out = v.render(halo=60)
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('WICKED GAME', 'RubikMaze-Regular.ttf', 118, 86, 'metal'); TKW = {'spacing': 4}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_WG.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'WG')
