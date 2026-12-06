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

NX, NY, CELL, WH, T = 141, 161, 4.0, 8.0, 0.8                          # cells across and away, cell size, wall height, thickness
RX, RY = NX * CELL / 2, NY * CELL / 2
Y0 = -RY                                                               # the near wall
CAM, TARGET = (0.0, Y0 + 6, 40.0), (0.0, Y0 + 92, 0.0)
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
r = random.Random(103); rs = random.Random(7)
for _ in range(int(500 * WS / 2200)):                                  # the first stars coming out above the sunset
    x, y = rs.uniform(0, WS), rs.uniform(0, hz * 0.8); b_ = rs.uniform(0.25, 1) * min(1, (hz - y) / (hz * 0.3)) ** 0.5 * (1 - y / hz) ** 0.3
    ad.point((x, y), fill=dim((255, 215, 205), b_))
    if rs.random() < 0.05: ad.ellipse([x - S, y - S, x + S, y + S], fill=dim((255, 200, 190), b_))
sq = P((-120, 4000, 120)); sr = v.px(280, (0, 4000, 0))                # a low sun, half sunk
hd.ellipse([sq[0] - sr * 2, sq[1] - sr * 2, sq[0] + sr * 2, sq[1] + sr * 2], fill=(130, 40, 30))
for y in range(int(sq[1] - sr), int(min(hz, sq[1] + sr))):
    w_ = math.sqrt(max(0, sr * sr - (y - sq[1]) ** 2)); ad.line([(sq[0] - w_, y), (sq[0] + w_, y)], fill=mix(ORANGE, RED, (y - sq[1] + sr) / (2 * sr)))
for k in range(-60, 61):                                               # the plain round the maze
    v.line3d((k * 8, Y0 - 30, 0), (k * 40, 3000, 0), dim(GRIDC, 0.35), 1, 3, steps=40, dimGlow=0.35)
z_ = Y0 - 30
while z_ < 3000: v.line3d((-1500, z_, 0), (1500, z_, 0), dim(GRIDC, 0.35), 1, 3, steps=6, dimGlow=0.35); z_ += 4 * (1 + max(0, z_ - Y0) / 80)
ad, gd = v.ad, v.gd

# ---- the maze: a random walk; a 9 x 9 clearing not far in, a door in each side of its wall ----
mi, mj = NX // 2, 22
lo_i, hi_i, lo_j, hi_j = mi - 4, mi + 4, mj - 4, mj + 4
walls = {(i, j, s): (i < NX - 1 if s == 'E' else j < NY - 1) for i in range(NX) for j in range(NY) for s in 'EN'}
seen = {(i, j) for i in range(lo_i, hi_i + 1) for j in range(lo_j, hi_j + 1)}; stack = [(0, 0)]; seen.add((0, 0))
while stack:
    i, j = stack[-1]
    nb = [(i + a, j + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + a < NX and 0 <= j + b < NY and (i + a, j + b) not in seen]
    if not nb: stack.pop(); continue
    ni, nj = r.choice(nb); seen.add((ni, nj)); stack.append((ni, nj))
    if ni != i: walls[(min(i, ni), j, 'E')] = False
    else: walls[(i, min(j, nj), 'N')] = False
for i in range(lo_i, hi_i + 1):
    for j in range(lo_j, hi_j + 1):
        if i < hi_i: walls[(i, j, 'E')] = False
        if j < hi_j: walls[(i, j, 'N')] = False
for i in range(lo_i, hi_i + 1): walls[(i, lo_j - 1, 'N')] = True; walls[(i, hi_j, 'N')] = True
for j in range(lo_j, hi_j + 1): walls[(lo_i - 1, j, 'E')] = True; walls[(hi_i, j, 'E')] = True
doors = [(mi, lo_j - 1, 'N'), (mi, hi_j, 'N'), (lo_i - 1, mj, 'E'), (hi_i, mj, 'E')]
for d_ in doors: walls[d_] = False
for j in range(lo_j - 5, lo_j - 1): walls[(mi, j, 'N')] = False         # a straight corridor out from the near door
XI = lambda i: i * CELL - RX; YJ = lambda j: j * CELL - RY
segs = []
for (i, j, s_), on in walls.items():
    if not on: continue
    segs.append((XI(i + 1), YJ(j), XI(i + 1), YJ(j + 1)) if s_ == 'E' else (XI(i), YJ(j + 1), XI(i + 1), YJ(j + 1)))
for k in range(NX): segs += [(XI(k), -RY, XI(k + 1), -RY), (XI(k), RY, XI(k + 1), RY)]
for k in range(NY): segs += [(-RX, YJ(k), -RX, YJ(k + 1)), (RX, YJ(k), RX, YJ(k + 1))]
runs = {}
for u0, v0, u1, v1 in segs:                                            # join each straight run of wall into one slab
    key = ('v', u0) if u0 == u1 else ('h', v0); runs.setdefault(key, []).append((min(v0, v1), max(v0, v1)) if u0 == u1 else (min(u0, u1), max(u0, u1)))
segs = []
for (kind, c), sp in runs.items():
    sp.sort(); a, b = sp[0]
    for a2, b2 in sp[1:] + [(1e9, 1e9)]:
        if abs(a2 - b) < 1e-6: b = b2; continue
        segs.append((c, a, c, b) if kind == 'v' else (a, c, b, c)); a, b = a2, b2
rv = random.Random(21)
def ivy(view, fc, rd, rgd, nc):                                        # glowing vines hanging down a wall facing us
    pts = fc['pts']; x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); y_ = pts[0][1]
    n_ = int((x1 - x0) / 1.6)
    for k in range(n_):
        if rv.random() > 0.55: continue
        x = x0 + (k + rv.random()) * (x1 - x0) / max(1, n_); L = rv.uniform(0.25, 0.85) * WH; ph = rv.uniform(0, 6)
        line = [view.proj((x + 0.25 * math.sin(ph + q * 0.9), y_ - 0.02, WH - q * L / 10)) for q in range(11)]
        rd.line(line, fill=dim(PINK, 0.75) + (255,), width=max(1, S)); rgd.line(line, fill=dim(PINK, 0.4), width=3 * S)
        for q in line[1::2]: rd.ellipse([q[0] - 1.2 * S, q[1] - 0.8 * S, q[0] + 1.2 * S, q[1] + 0.8 * S], fill=dim(PINK, 0.85) + (255,))
for u0, v0, u1, v1 in segs:
    if u0 == u1: v.box(1, u0 - T / 2, u0 + T / 2, v0 - T / 2, v1 + T / 2, 0, WH)
    else:
        near = v0 < Y0 + 70 and abs((u0 + u1) / 2) < 80
        v.box(1, u0 - T / 2, u1 + T / 2, v0 - T / 2, v0 + T / 2, 0, WH)
        if near: v.faces[-4]['detail'] = ivy                         # its face towards us

# ---- a wall caught sliding across a corridor, its track glowing on the floor ----
sv = YJ(lo_j) - CELL * 2.5; slide = CELL * 0.45; su0, su1 = XI(mi) - CELL * 0.5, XI(mi) + CELL * 0.5   # half across the near door's corridor
TRACK = (su0 - CELL * 0.4, su1 + CELL * 1.6, sv)
def hazard(view, fc, rd, rgd, nc):                                     # the moving wall's face: glowing warning bands
    pts = fc['pts']; x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); y_ = pts[0][1]
    for zz in (WH * 0.25, WH * 0.55, WH * 0.85):
        ln = [view.proj((x0 + 0.1, y_ - 0.02, zz)), view.proj((x1 - 0.1, y_ - 0.02, zz))]
        rd.line(ln, fill=mix(ORANGE, WHITE, 0.3) + (255,), width=2 * S); rgd.line(ln, fill=ORANGE, width=8 * S)
v.box(1, su0 + slide, su1 + slide + CELL * 0.6, sv - T / 2, sv + T / 2, 0, WH)
v.faces[-4]['detail'] = hazard

# ---- the clearing: the ground lit by the fire, light from all four doors, a lookout, the doors swung open ----
g0x, g1x, g0y, g1y = XI(lo_i), XI(hi_i + 1), YJ(lo_j), YJ(hi_j + 1)
gr = [P((g0x, g0y, 0)), P((g1x, g0y, 0)), P((g1x, g1y, 0)), P((g0x, g1y, 0))]
ad.polygon(gr, fill=(44, 12, 16))
for k in range(1, 12):
    t = k / 12; ad.line([P((g0x + (g1x - g0x) * t, g0y, 0.02)), P((g0x + (g1x - g0x) * t, g1y, 0.02))], fill=(70, 20, 26))
cxm, cym = XI(mi) + CELL / 2, YJ(mj) + CELL / 2
for dx, dy, L in ((0, -1, 7), (0, 1, 7), (-1, 0, 6), (1, 0, 6)):        # each open door's light down its corridor
    if dy: ex, ey = cxm, (g0y if dy < 0 else g1y); q = [(ex - CELL / 2, ey), (ex + CELL / 2, ey), (ex + CELL / 2, ey + dy * CELL * L), (ex - CELL / 2, ey + dy * CELL * L)]
    else: ex, ey = (g0x if dx < 0 else g1x), cym; q = [(ex, ey - CELL / 2), (ex, ey + CELL / 2), (ex + dx * CELL * L, ey + CELL / 2), (ex + dx * CELL * L, ey - CELL / 2)]
    beam = [P((x, y, 0.03)) for x, y in q]; nb_ = [P((x, y, 0.03)) for x, y in q[:2]]
    bl = Image.new('L', (WS, HS)); bd = ImageDraw.Draw(bl)
    for k in range(10):                                                 # fading as it goes
        t0, t1 = k / 10, (k + 1) / 10
        def at(t, side): return P((q[side][0] + (q[3 - side][0] - q[side][0]) * t, q[side][1] + (q[3 - side][1] - q[side][1]) * t, 0.03))
        bd.polygon([at(t0, 0), at(t0, 1), at(t1, 1), at(t1, 0)], fill=int(120 * (1 - t0) ** 1.5))
    bl = bl.filter(ImageFilter.GaussianBlur(3 * S))
    v.art = ImageChops.add(v.art, Image.merge('RGB', [bl.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.42, 0.22)])); v.ad = ImageDraw.Draw(v.art)
    hd.polygon(beam, fill=(50, 22, 14))
ad, gd = v.ad, v.gd
lx, ly = g0x + 5, g1y - 9
for a, b in ((0, 0), (2.4, 0), (0, 2.4), (2.4, 2.4)): v.rod(2, (lx + a, ly + b, 0), (lx + 1.2 + (a - 1.2) * 0.6, ly + 1.2 + (b - 1.2) * 0.6, 15), 0.25)
for zz in (5, 10): v.box(2, lx + 0.1, lx + 2.3, ly + 0.1, ly + 2.3, zz, zz + 0.25)
v.box(2, lx - 0.4, lx + 2.8, ly - 0.4, ly + 2.8, 15, 15.6)
v.face(2, [(lx - 0.6, ly - 0.6, 16.4), (lx + 3, ly - 0.6, 16.4), (lx + 1.2, ly + 1.2, 18.5)], (0, -1, 0.6)); v.face(2, [(lx + 3, ly - 0.6, 16.4), (lx + 3, ly + 3, 16.4), (lx + 1.2, ly + 1.2, 18.5)], (1, 0, 0.6))
v.face(2, [(lx - 0.6, ly + 3, 16.4), (lx - 0.6, ly - 0.6, 16.4), (lx + 1.2, ly + 1.2, 18.5)], (-1, 0, 0.6))
for a, b in ((-0.4, -0.4), (2.8, -0.4), (2.8, 2.8), (-0.4, 2.8)): v.rod(2, (lx + a, ly + b, 15.6), (lx + a, ly + b, 16.4), 0.1)
def leaf(p0, p1):
    p0, p1 = np.array(p0, float), np.array(p1, float); nrm = np.cross(p1 - p0, (0, 0, 1)); nrm /= np.linalg.norm(nrm)
    for sgn in (1, -1): v.face(1, [p0, p1, p1 + (0, 0, WH * 1.05), p0 + (0, 0, WH * 1.05)][::sgn], nrm * sgn)
h_ = CELL / 2; c_, s_ = math.cos(1.15) * h_, math.sin(1.15) * h_
for side in (-1, 1):                                                   # each door's two leaves swung outward
    leaf((cxm + side * h_, g0y, 0), (cxm + side * (h_ - c_), g0y - s_, 0)); leaf((cxm + side * h_, g1y, 0), (cxm + side * (h_ - c_), g1y + s_, 0))
    leaf((g0x, cym + side * h_, 0), (g0x - s_, cym + side * (h_ - c_), 0)); leaf((g1x, cym + side * h_, 0), (g1x + s_, cym + side * (h_ - c_), 0))
WALL_DIM, WALL_GLOW = 0.62, 0.5                                        # the maze's walls kept darker than the light in it
before = np.asarray(v.art, np.float32); glowBefore = np.asarray(v.glow, np.float32)
fm = v.render_faces().filter(ImageFilter.MaxFilter(4 * S + 1))
m_ = np.asarray(fm, np.float32)[..., None] / 255
v.art = Image.fromarray(np.clip(before * (1 - m_) + np.asarray(v.art, np.float32) * m_ * WALL_DIM, 0, 255).astype(np.uint8))
gl_ = np.asarray(v.glow, np.float32); v.glow = Image.fromarray(np.clip(gl_ * (1 - m_) + gl_ * m_ * WALL_GLOW, 0, 255).astype(np.uint8))
v.ad, v.gd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow); ad, gd = v.ad, v.gd

fire = (cxm + 2, cym + 4, 0.4); fq = P(fire)
hd.ellipse([fq[0] - v.px(20, fire), fq[1] - v.px(14, fire), fq[0] + v.px(20, fire), fq[1] + v.px(10, fire)], fill=(120, 40, 22))   # its warm glow over the clearing
hd.ellipse([fq[0] - v.px(12, fire), fq[1] - v.px(9, fire), fq[0] + v.px(12, fire), fq[1] + v.px(6, fire)], fill=(150, 60, 26))
for k in range(16):                                                    # the fire's flames
    a_ = k / 16 * 2 * math.pi; rr = v.px(1.3, fire)
    q0 = (fq[0] + rr * math.cos(a_), fq[1] + rr * 0.4 * math.sin(a_))
    v.tube([q0, (q0[0] + rr * 0.3 * math.sin(k), q0[1] - rr * r.uniform(1.2, 2.6))], dim(mix(RED, PINK, k % 3 / 4), 0.9), 1.4, 6, 0.5)
gd.ellipse([fq[0] - v.px(1, fire), fq[1] - v.px(0.6, fire), fq[0] + v.px(1, fire), fq[1] + v.px(0.6, fire)], fill=(200, 70, 30))
for dy in (-0.7, 0.7): v.line3d((TRACK[0], sv + dy, 0.03), (su0 + slide, sv + dy, 0.03), ORANGE, 1.4, 8, steps=6)   # the slid wall's track and sparks
for k in range(9):
    q = P((su0 + slide, sv - T / 2, r.uniform(0.1, 0.6))); a_ = r.uniform(-2.9, -0.3); L = r.uniform(5, 14) * S
    v.tube([q, (q[0] + L * math.cos(a_), q[1] + L * math.sin(a_))], mix(ORANGE, RED, 0.3), 0.8, 4)
lt = P((lx + 1.2, ly + 1.2, 16)); v.tube([(lt[0], lt[1] - v.px(0.6, (lx, ly, 16))), lt], ORANGE, 1, 8)   # the lookout's lamp
fog = Image.new('L', (WS, HS)); fd = ImageDraw.Draw(fog)               # red mist lying in the far corridors
yF0 = P((0, YJ(hi_j + 6), 0))[1]
for y in range(int(hz), int(yF0)):
    fd.line([(0, y), (WS, y)], fill=int(34 * min(1, (yF0 - y) / (yF0 - hz) * 1.6)))
fog = fog.filter(ImageFilter.GaussianBlur(10 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [fog.point(lambda c, m=m: int(min(255, c * m))) for m in (1.0, 0.25, 0.3)]))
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
