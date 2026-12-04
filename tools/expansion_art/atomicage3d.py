# ATOMIC AGE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (the bright 1950s future: a space-age diner with a boomerang roof and a starburst sign, a
# needle tower crowned by an atom, a flying saucer gliding over, a rocket on the horizon, sparkles in the sky; the title
# in rounded stripes), now built in depth (neon3d.py): the diner a real building under its folded roof with a glass
# front, the sign on its pole, the tower tapering up through its saucer deck to the atom, the saucer a lens with a dome,
# the rocket on its fins, the grid running away under it all. Our own design: no real place, product or mascot.
#
#   python3 -I tools/expansion_art/atomicage3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (-14.0, -20.0, 6.0), (6.0, 44.0, 12.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 1150, 560, 660)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 880, 2300, 285, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
XW = 70.0 if MODE == 'tall' else 170.0
hzr = v.hz * S
for y in range(HS):                                        # a warm 1950s night, rose low down
    if y < hzr:
        t = max(0.0, min(1.0, (hzr - y) / hzr)); ad.line([(0, y), (WS, y)], fill=mix((110, 24, 40), (10, 2, 8), t ** 0.6))
    else:
        ad.line([(0, y), (WS, y)], fill=(10, 2, 6))
rs = random.Random(8)
for _ in range(int(220 * WS / 2200)):                       # stars
    x, y = rs.uniform(0, WS), rs.uniform(0, hzr * 0.85); b = rs.random() ** 2
    ad.point((x, y), fill=dim(mix(WHITE, hue(x / WS), 0.4), 0.3 + 0.6 * b))
for _ in range(int(16 * WS / 2200)):                        # the era's sparkles: four-pointed and eight-pointed starbursts
    x, y = rs.uniform(60 * S, WS - 60 * S), rs.uniform(hzr * 0.3, hzr * 0.92); L = rs.uniform(9, 24) * S
    c = dim(hue(x / WS), 0.8)
    for k in range(8):
        a = k * math.pi / 4; l_ = L if k % 2 == 0 else L * 0.5
        gd.line([(x, y), (x + l_ * math.cos(a), y + l_ * math.sin(a))], fill=c, width=2 * S)
        ad.line([(x, y), (x + l_ * 0.7 * math.cos(a), y + l_ * 0.7 * math.sin(a))], fill=mix(c, WHITE, 0.4), width=S)

# ---- the grid floor ----
for i in range(-int(XW) * 2, int(XW) * 2 + 1, 3):
    v.line3d((i, -12.0, 0), (i, 400, 0), dim(GRIDC, 0.55), 1.0, 3, steps=60, dimGlow=0.45)
for y in list(np.arange(-12.0, 40, 2.0)) + list(np.arange(40, 400, 6.0)):
    v.line3d((-XW * 2, y, 0), (XW * 2, y, 0), dim(GRIDC, 0.3 + 0.4 * min(1, 10 / max(y + 20, 1))), 1.0, 2, dimGlow=0.35)
v.line3d((-XW * 3, 400, 0), (XW * 3, 400, 0), mix(PINK, WHITE, 0.2), 2.0, 10, steps=60)

# ---- far things first: the rocket on its fins and the needle tower ----
RX, RY = 38.0, 80.0
v.cyl(2, (RX, RY, 3.0), (RX, RY, 17.0), 1.5, n=16, fill=(12, 2, 8))
nose = [np.array((RX + 1.5 * math.cos(a), RY + 1.5 * math.sin(a), 17.0)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]]
tipR = np.array((RX, RY, 23.0))
for i in range(16):
    nn = (nose[i] + nose[(i + 1) % 16]) / 2 - np.array((RX, RY, 17.0)); nn[2] = 0.4
    v.face(2, [nose[i], nose[(i + 1) % 16], tipR], nn, seams=False, fill=(12, 2, 8))
for k in range(3):                                         # its fins
    a = math.pi / 2 + k * 2 * math.pi / 3; ca, sa = math.cos(a), math.sin(a)
    fin = [(RX + 1.4 * ca, RY + 1.4 * sa, 8.0), (RX + 4.5 * ca, RY + 4.5 * sa, 0.0), (RX + 1.4 * ca, RY + 1.4 * sa, 3.0)]
    v.face(2, fin, (-sa, ca, 0), fill=(14, 3, 8)); v.face(2, fin[::-1], (sa, -ca, 0), fill=(14, 3, 8))
TX, TY, TH = 16.0, 50.0, (30.0 if MODE == 'tall' else 25.0)                             # the needle tower: four legs tapering to a spire
legs = [(TX + dx, TY + dy) for dx, dy in ((-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6))]
for (lx, ly) in legs:
    v.rod(2, (lx, ly, 0), (TX + (lx - TX) * 0.12, TY + (ly - TY) * 0.12, TH * 0.82), 0.22, fill=(12, 2, 6))
v.cyl(2, (TX, TY, TH * 0.82), (TX, TY, TH), 0.25, n=8, fill=(12, 2, 6))
DZ = (19.0 if MODE == 'tall' else 16.0)                                                  # its saucer deck
v.cyl(2, (TX, TY, DZ), (TX, TY, DZ + 1.0), 4.6, n=24, fill=(14, 3, 8))
v.cyl(2, (TX, TY, DZ - 0.8), (TX, TY, DZ), 3.2, n=20, fill=(12, 2, 6))
v.render_faces(); ad, gd = v.ad, v.gd
for j in range(1, 7):                                      # the tower's cross braces
    z = TH * 0.82 * j / 7; f = 1 - 0.88 * j / 7
    sq = [P((TX + (lx - TX) * f, TY + (ly - TY) * f, z)) for lx, ly in legs]
    v.tube(sq + [sq[0]], dim(ORANGE, 0.5), 1.0, 4)
for k in range(8):                                         # the deck's lit windows
    a = math.pi * (1.0 + k / 8)
    q = P((TX + 4.62 * math.cos(a), TY + 4.62 * math.sin(a), DZ + 0.5)); rq = max(1.5 * S, v.px(0.25, (TX, TY, DZ)))
    ad.ellipse([q[0] - rq, q[1] - rq * 0.7, q[0] + rq, q[1] + rq * 0.7], fill=(255, 200, 140)); gd.ellipse([q[0] - rq * 2, q[1] - rq * 2, q[0] + rq * 2, q[1] + rq * 2], fill=(180, 80, 50))
AC = np.array((TX, TY, TH + 4.5))                         # the atom on top: three orbits round a glowing nucleus
for k in range(3):
    a0 = k * math.pi / 3
    e1 = np.array((math.cos(a0), 0.25 * math.sin(a0), math.sin(a0))); e2 = np.array((-0.3 * math.sin(a0), 1.0, 0.3 * math.cos(a0)))
    ring = [P(AC + 4.2 * math.cos(t) * e1 + 1.6 * math.sin(t) * e2) for t in np.linspace(0, 2 * math.pi, 60)]
    v.tube(ring, hue(k / 2), 2.0, 9)
    eq = P(AC + 4.2 * math.cos(1.2 + k * 2) * e1 + 1.6 * math.sin(1.2 + k * 2) * e2)   # an electron on each
    gd.ellipse([eq[0] - 6 * S, eq[1] - 6 * S, eq[0] + 6 * S, eq[1] + 6 * S], fill=(255, 210, 180))
nq = P(AC); nr = v.px(0.7, AC)
gd.ellipse([nq[0] - nr * 1.6, nq[1] - nr * 1.6, nq[0] + nr * 1.6, nq[1] + nr * 1.6], fill=(255, 220, 200)); ad.ellipse([nq[0] - nr, nq[1] - nr, nq[0] + nr, nq[1] + nr], fill=WHITE)
hd.ellipse([nq[0] - nr * 10, nq[1] - nr * 10, nq[0] + nr * 10, nq[1] + nr * 10], fill=(140, 60, 60))
for k in range(4):                                         # the rocket's bands and its porthole
    v.tube([P((RX + 1.52 * math.cos(a), RY + 1.52 * math.sin(a), 6 + 3 * k)) for a in np.linspace(math.pi * 0.9, math.pi * 2.1, 14)], dim(ORANGE, 0.5), 1.0, 3)
pq = P((RX - 1.0, RY - 1.1, 14.5)); pr = v.px(0.45, (RX, RY, 14.5))
gd.ellipse([pq[0] - pr, pq[1] - pr, pq[0] + pr, pq[1] + pr], fill=(255, 180, 120)); ad.ellipse([pq[0] - pr * 0.7, pq[1] - pr * 0.7, pq[0] + pr * 0.7, pq[1] + pr * 0.7], fill=(255, 210, 170))

# ---- the diner: walls under a folded boomerang roof, a glass front ----
DY0, DY1 = 30.0, 40.0
def roofZ(x): return 7.0 + (abs(x - (-6.0)) / 12.0) * (2.2 if x < -6 else 4.0)
xs_ = [-16.0, -6.0, 4.0]
front = [(-16, DY0, 0), (4, DY0, 0), (4, DY0, roofZ(4) - 0.6), (-6, DY0, roofZ(-6) - 0.6), (-16, DY0, roofZ(-16) - 0.6)]
v.face(3, front, (0, -1, 0), fill=(12, 2, 8))
v.face(3, [(-16, DY1, 0), (-16, DY0, 0), (-16, DY0, roofZ(-16) - 0.6), (-16, DY1, roofZ(-16) - 0.6)], (-1, 0, 0), fill=(14, 3, 8))
v.face(3, [(4, DY0, 0), (4, DY1, 0), (4, DY1, roofZ(4) - 0.6), (4, DY0, roofZ(4) - 0.6)], (1, 0, 0), fill=(14, 3, 8))
for xa, xb in ((-18.5, -6.0), (-6.0, 7.0)):                # the roof's two wings, overhanging
    za, zb = roofZ(xa), roofZ(xb)
    q = [(xa, DY0 - 2.0, za), (xb, DY0 - 2.0, zb), (xb, DY1 + 1.5, zb), (xa, DY1 + 1.5, za)]
    n_ = np.cross(np.array(q[1]) - np.array(q[0]), np.array(q[3]) - np.array(q[0]))
    v.face(4, q, n_ if n_[2] > 0 else -n_, fill=(16, 3, 10))
    v.face(4, q[::-1], -(n_ if n_[2] > 0 else -n_), fill=(16, 3, 10))
v.render_faces(); ad, gd = v.ad, v.gd
v.tube([P((-18.5, DY0 - 2.0, roofZ(-18.5))), P((-6.0, DY0 - 2.0, roofZ(-6.0))), P((7.0, DY0 - 2.0, roofZ(7.0)))], PINK, 2.6, 11)
rw = random.Random(4)
for x in np.arange(-15.0, 3.6, 1.7):                       # the glass front: mullions, warm panes, people inside
    ztop = roofZ(x) - 0.8
    v.line3d((x, DY0 - 0.03, 0.1), (x, DY0 - 0.03, ztop), dim(ORANGE, 0.5), 1.0, 3, steps=4)
    if rw.random() < 0.7:
        q = [P((x + 0.15, DY0 - 0.02, 1.2)), P((x + 1.55, DY0 - 0.02, 1.2)), P((x + 1.55, DY0 - 0.02, 4.2)), P((x + 0.15, DY0 - 0.02, 4.2))]
        ad.polygon(q, fill=dim(ORANGE, rw.uniform(0.35, 0.55))); gd.polygon(q, fill=dim(ORANGE, 0.22))
        if rw.random() < 0.4:                              # a diner at the counter, in silhouette
            cx_ = x + rw.uniform(0.5, 1.2); hb = P((cx_, DY0 - 0.01, 2.6)); ht = P((cx_, DY0 - 0.01, 3.6)); r_ = v.px(0.28, (cx_, DY0, 3))
            ad.ellipse([ht[0] - r_, ht[1] - r_, ht[0] + r_, ht[1] + r_], fill=(30, 8, 8))
            ad.polygon([(hb[0] - r_ * 1.5, hb[1] + r_ * 2.5), (hb[0] + r_ * 1.5, hb[1] + r_ * 2.5), (hb[0] + r_, ht[1] + r_), (hb[0] - r_, ht[1] + r_)], fill=(30, 8, 8))
v.line3d((-16, DY0 - 0.04, 4.9), (4, DY0 - 0.04, 4.9), dim(RED, 0.7), 1.2, 5, steps=10)
v.line3d((-16, DY0 - 0.04, 0.9), (4, DY0 - 0.04, 0.9), dim(RED, 0.6), 1.0, 4, steps=10)
hd.polygon([P((-16, DY0 - 0.1, 0)), P((4, DY0 - 0.1, 0)), P((6, 20, 0)), P((-18, 20, 0))], fill=(70, 26, 20))   # its light on the ground
# ---- the starburst sign on its pole ----
SPX, SPY, SPH = -11.0, 26.0, 16.0
v.line3d((SPX, SPY, 0), (SPX, SPY, SPH), dim(RED, 0.8), 2.0, 6, steps=6)
sc_ = np.array((SPX, SPY, SPH)); sq = P(sc_)
for k in range(12):
    a = k * math.pi / 6; L = 3.0 if k % 2 == 0 else 1.8
    v.line3d(sc_, sc_ + (L * math.cos(a), 0, L * math.sin(a)), hue(k / 11), 2.0, 8, steps=6)
    tq = P(sc_ + (L * math.cos(a), 0, L * math.sin(a))); gd.ellipse([tq[0] - 4 * S, tq[1] - 4 * S, tq[0] + 4 * S, tq[1] + 4 * S], fill=dim(hue(k / 11), 0.9))
sr_ = v.px(0.6, sc_)
gd.ellipse([sq[0] - sr_ * 1.5, sq[1] - sr_ * 1.5, sq[0] + sr_ * 1.5, sq[1] + sr_ * 1.5], fill=(255, 210, 180)); ad.ellipse([sq[0] - sr_, sq[1] - sr_, sq[0] + sr_, sq[1] + sr_], fill=WHITE)
hd.ellipse([sq[0] - sr_ * 9, sq[1] - sr_ * 9, sq[0] + sr_ * 9, sq[1] + sr_ * 9], fill=(120, 40, 50))

# ---- the flying saucer gliding over, a lens with a dome, lights round its rim ----
UC = np.array((2.0, 62.0, 33.0)) if MODE == 'tall' else np.array((-26.0, 70.0, 22.0)); UR = 8.0
ringU = [UC + (UR * math.cos(a), UR * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 33)[:-1]]
for i in range(32):                                       # the lens: two shallow cones, smooth (no seams)
    a_, b_ = ringU[i], ringU[(i + 1) % 32]
    for apex, sg in ((UC + (0, 0, 1.6), 1), (UC + (0, 0, -1.3), -1)):
        nn = (a_ + b_) / 2 - UC; nn[2] = sg * 4.0
        v.face(5, [a_, b_, apex], nn, seams=False, fill=(14, 2, 8) if sg > 0 else (10, 2, 6))
v.sphere(5, UC + (0, 0, 1.2), 2.8, n=8, scale=(1, 1, 0.75), fill=(20, 5, 12))
v.render_faces(); ad, gd = v.ad, v.gd
rim = [P(UC + (UR * math.cos(a), UR * math.sin(a), 0)) for a in np.linspace(0, 2 * math.pi, 80)]
v.tube(rim, mix(PINK, WHITE, 0.3), 2.0, 9)
for k in range(9):
    a = math.pi * (1.05 + 0.9 * k / 8)
    lq = P(UC + (UR * math.cos(a), UR * math.sin(a), -0.3))
    gd.ellipse([lq[0] - 7 * S, lq[1] - 5 * S, lq[0] + 7 * S, lq[1] + 5 * S], fill=hue(k / 8)); ad.ellipse([lq[0] - 3 * S, lq[1] - 2 * S, lq[0] + 3 * S, lq[1] + 2 * S], fill=mix(hue(k / 8), WHITE, 0.5))
beam = [P(UC + (-2.5, 0, -1.2)), P(UC + (2.5, 0, -1.2)), P((UC[0] + 7, UC[1], 0)), P((UC[0] - 7, UC[1], 0))]
hd.polygon(beam, fill=(70, 30, 30))
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('ATOMIC AGE', 'Righteous-Regular.ttf', 120, 105, 'stripe', spacing=8)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_AA.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'AA')
