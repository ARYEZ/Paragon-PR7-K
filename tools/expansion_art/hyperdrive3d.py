# HYPERDRIVE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (the jump to light speed as a trance drop: stars streaking out from a point of light, rings
# of a tunnel rushing past, the grid falling away below, the ship's frame round the view), now built in depth
# (neon3d.py): the rings are gates standing along the tunnel, nearer ones bigger and brighter, the streaks real lines
# running past them, the grid a floor under the tunnel, and the frame a cockpit's dashboard and canopy struts in the
# foreground. Our own design: no film, ship or cockpit copied.
#
#   python3 -I tools/expansion_art/hyperdrive3d.py <fonts folder> <out folder> [tall|wide]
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

CAMZ = 6.0
CAM, TARGET = (0.0, 0.0, CAMZ), (0.0, 100.0, CAMZ)        # a level camera looking straight down the tunnel
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 900, 550, 640)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 620, 2330, 290, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
VP = P((0, 1e5, CAMZ))
for y in range(HS): ad.line([(0, y), (WS, y)], fill=(6, 0, 6))
R = random.Random(82)
hd.ellipse([VP[0] - 200 * S, VP[1] - 170 * S, VP[0] + 200 * S, VP[1] + 170 * S], fill=(180, 70, 80))   # the light at the end
gd.ellipse([VP[0] - 34 * S, VP[1] - 34 * S, VP[0] + 34 * S, VP[1] + 34 * S], fill=(255, 230, 220))
ad.ellipse([VP[0] - 14 * S, VP[1] - 14 * S, VP[0] + 14 * S, VP[1] + 14 * S], fill=(255, 236, 226))

# ---- the grid floor, falling away under the tunnel ----
FZ = 0.0
for x in range(-120, 121, 4):
    v.line3d((x, 1.0, FZ), (x, 500, FZ), dim(GRIDC, 0.55), 1.0, 3, steps=40, dimGlow=0.45)
for y in list(np.arange(2.0, 30, 2.0)) + list(np.arange(30, 500, 8.0)):
    v.line3d((-160, y, FZ), (160, y, FZ), dim(GRIDC, 0.3 + 0.4 * min(1, 12 / (y + 4))), 1.0, 2, steps=30, dimGlow=0.35)
v.line3d((-400, 500, FZ), (400, 500, FZ), mix(PINK, WHITE, 0.2), 1.6, 8, steps=40)

# ---- the tunnel: gates standing along it, far to near, the stars streaking past between them ----
RX, RZ, CZ = 13.0, 10.0, CAMZ
GATES = [6.0 * 1.5 ** k for k in range(10)]               # 6 ... 230 units ahead
GATES = [y + 3.0 for y in GATES]
if MODE == 'wide': GATES = GATES[2:]                     # the nearest gates would sweep across the title
STREAKS = []
for _ in range(900 if MODE == 'tall' else 1100):
    a = R.uniform(0, 2 * math.pi); rr = R.uniform(1.5, 12.5) ** 1.0
    x, z = rr * math.cos(a) * RX / 13, CZ + rr * math.sin(a) * RZ / 13
    if z < FZ + 0.4: continue
    y0 = R.uniform(4, 320) ** 1.0; L = R.uniform(0.15, 0.6) * (y0 * 0.5 + 6)
    c = dim(mix(hue(R.random()), WHITE, R.uniform(0, 0.5)), R.uniform(0.3, 1))
    STREAKS.append((y0, x, z, L, c, R.random() < 0.25))
def drawStreaks(ylo, yhi):
    for y0, x, z, L, c, bright in STREAKS:
        if ylo <= y0 < yhi:
            a_, b_ = P((x, y0, z)), P((x, max(y0 - L, 1.2), z))
            w_ = max(1, int(S * (1.5 if y0 < 40 else 1)))
            (gd if bright else ad).line([a_, b_], fill=c, width=w_)
NSEG = 96
prev = 1e9
for k in range(len(GATES) - 1, -1, -1):
    y = GATES[k]; t = 1 - k / (len(GATES) - 1)                     # t: 0 far, 1 near
    drawStreaks(y, prev); prev = y
    th = 0.45 + 0.35 * t                                             # the gate's band: its width across, its depth along
    dep = 0.8 + 0.6 * t
    def ell(r, yy): return [np.array((r * RX / 13 * math.cos(2 * math.pi * i / NSEG), yy, CZ + r * RZ / 13 * math.sin(2 * math.pi * i / NSEG))) for i in range(NSEG + 1)]
    oF, iF, iB = ell(13 + th, y), ell(13 - th, y), ell(13 - th, y + dep)
    for a in range(NSEG):                                            # the inner surface, seen from inside the tunnel
        if iF[a][2] < FZ and iF[a + 1][2] < FZ: continue
        ad.polygon([P(iF[a]), P(iF[a + 1]), P(iB[a + 1]), P(iB[a])], fill=(16, 3, 10))
    for a in range(NSEG):                                            # the front band
        if oF[a][2] < FZ and oF[a + 1][2] < FZ: continue
        q = [P(oF[a]), P(oF[a + 1]), P(iF[a + 1]), P(iF[a])]
        ad.polygon(q, fill=(12, 2, 8)); gd.polygon(q, fill=(0, 0, 0))
    keep = lambda pts: [P(p) for p in pts if p[2] >= FZ - 0.6]
    col = dim(hue(0.15 + 0.7 * t), 0.35 + 0.6 * t)
    v.tube(keep(iB), dim(col, 0.6), 0.8 + 1.0 * t, 3 + 4 * t)
    v.tube(keep(oF), col, 1.0 + 2.2 * t, 4 + 9 * t)
    v.tube(keep(iF), mix(col, WHITE, 0.15), 1.0 + 1.6 * t, 4 + 7 * t)
    for a in range(0, NSEG, 8):                                      # lights round each gate's face
        p = (oF[a] + iF[a]) / 2
        if p[2] < FZ + 0.3: continue
        q = P(p); r_ = max(1.2 * S, v.px(0.13 + 0.06 * t, p))
        gd.ellipse([q[0] - r_ * 2.5, q[1] - r_ * 2.5, q[0] + r_ * 2.5, q[1] + r_ * 2.5], fill=dim(hue(a / NSEG), 0.8))
        ad.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=mix(hue(a / NSEG), WHITE, 0.5))
drawStreaks(0, prev)

# ---- the cockpit: a dashboard across the bottom of the view, canopy struts up the sides ----
DY, DZ = 2.6, CAMZ - 1.0
if MODE == 'tall':
    v.face(5, [(-4, DY, DZ), (4, DY, DZ), (4, DY - 0.9, DZ - 1.6), (-4, DY - 0.9, DZ - 1.6)], (0, -0.6, 1), fill=(12, 2, 8))
    v.face(5, [(-0.38, DY - 0.05, DZ + 0.18), (0.38, DY - 0.05, DZ + 0.18), (0.5, DY - 0.55, DZ - 0.3), (-0.5, DY - 0.55, DZ - 0.3)], (0, -0.6, 1), fill=(16, 3, 10))
    v.face(5, [(-0.38, DY - 0.05, DZ + 0.18), (0.38, DY - 0.05, DZ + 0.18), (0.38, DY, DZ), (-0.38, DY, DZ)], (0, -1, 0.2), fill=(14, 3, 9))
    for sx in (-1, 1):                                             # the canopy struts, rising out of the frame
        v.boxAlong(5, (sx * 1.25, DY, DZ), (sx * 2.3, DY - 0.5, CAMZ + 3.2), 0.16, 0.12, up=(0, -1, 0), fill=(14, 3, 9))
    v.render_faces(); ad, gd = v.ad, v.gd
    v.line3d((-4, DY - 0.01, DZ + 0.01), (4, DY - 0.01, DZ + 0.01), mix(PINK, WHITE, 0.3), 2.2, 10, steps=24)
    for sx in (-1, 1):
        v.line3d((sx * 1.25, DY - 0.07, DZ), (sx * 2.3, DY - 0.57, CAMZ + 3.2), dim(PINK, 0.8), 1.6, 8, steps=12)
    rc = np.array((0, DY - 0.3, DZ - 0.04))                       # the radar on the hood
    rad = [P(rc + (0.22 * math.cos(a), 0.17 * 0.55 * math.sin(a), 0.17 * 0.84 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 40)]
    ad.polygon(rad, fill=(30, 6, 12)); v.tube(rad, ORANGE, 1.4, 6)
    for f in (0.66, 0.33):
        v.tube([P(rc + (0.22 * f * math.cos(a), 0.17 * 0.55 * f * math.sin(a), 0.17 * 0.84 * f * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 30)], dim(ORANGE, 0.6), 0.8, 3)
    v.tube([P(rc), P(rc + (0.21 * math.cos(0.6), 0.17 * 0.55 * math.sin(0.6), 0.17 * 0.84 * math.sin(0.6)))], mix(ORANGE, WHITE, 0.5), 1.2, 5)
    def panel(x0, x1, u0, u1, col):                                # a lit screen on the sloping panel (u: 0 top edge, 1 bottom)
        q = [P((x, DY - 0.9 * u, DZ - 1.6 * u)) for x, u in ((x0, u0), (x1, u0), (x1, u1), (x0, u1))]
        ad.polygon(q, fill=dim(col, 0.09)); gd.polygon(q, fill=dim(col, 0.05)); v.tube(q + [q[0]], col, 1.0, 4)
        return q
    rp = random.Random(9)
    for sx in (-1, 1):
        for j, (x0, x1) in enumerate(((0.6, 0.98), (1.05, 1.45))):
            q = panel(sx * x0, sx * x1, 0.05, 0.22, hue(0.2 + 0.6 * (j + (sx + 1) / 2) / 3))
            for b in range(6):                                     # bars and readouts on each screen
                hgt = rp.uniform(0.2, 0.9); bx = x0 + (x1 - x0) * (0.1 + 0.8 * b / 6)
                v.tube([P((sx * bx, DY - 0.9 * 0.205, DZ - 1.6 * 0.205)), P((sx * bx, DY - 0.9 * (0.205 - 0.14 * hgt), DZ - 1.6 * (0.205 - 0.14 * hgt)))], dim(hue(b / 5), 0.9), 1.6, 4)
        for b in range(5):                                         # rows of buttons nearer the pilot
            for c_ in range(2):
                p_ = (sx * (0.62 + 0.17 * b), DY - 0.9 * (0.27 + 0.05 * c_), DZ - 1.6 * (0.27 + 0.05 * c_)); q = P(p_); r_ = v.px(0.02, p_)
                on = rp.random() < 0.6
                ad.ellipse([q[0] - r_, q[1] - r_ * 0.7, q[0] + r_, q[1] + r_ * 0.7], fill=mix(hue(rp.random()), WHITE, 0.4) if on else (40, 10, 14))
                if on: gd.ellipse([q[0] - r_ * 1.4, q[1] - r_ * 1.4, q[0] + r_ * 1.4, q[1] + r_ * 1.4], fill=dim(hue(rp.random()), 0.8))
    lever = (0.0, DY - 0.75, DZ - 1.35)                            # the throttle, pushed all the way
    v.line3d(lever, (0.25, DY - 0.55, DZ - 0.95), dim(ORANGE, 0.9), 2.4, 8, steps=4)
    hq = P((0.25, DY - 0.55, DZ - 0.95)); hr = v.px(0.07, lever)
    gd.ellipse([hq[0] - hr * 2, hq[1] - hr * 2, hq[0] + hr * 2, hq[1] + hr * 2], fill=(255, 180, 120)); ad.ellipse([hq[0] - hr, hq[1] - hr, hq[0] + hr, hq[1] + hr], fill=(255, 220, 190))
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('HYPERDRIVE', 'RussoOne-Regular.ttf', 124, 110, 'tube', spacing=6)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_HD.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'HD')
