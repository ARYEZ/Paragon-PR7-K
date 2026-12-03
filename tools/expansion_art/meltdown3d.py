# MELTDOWN's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND): the
# picture as approved (a power station at night after it has gone wrong: the reactor hall broken open, a column of
# light rising out of it into the sky, a tall stack beside it, a fence with its warning sign in front, the air full of
# specks; the title stencilled), now built in depth (neon3d.py) and seen from the side: the hall a block with its middle
# torn open and rubble on its broken roof, lit windows down its faces; the stack in a lattice frame; the fence running
# away along the road; a grid on the ground; ash falling at every distance. Our own design: no real plant or place.
#
#   python3 -I tools/expansion_art/meltdown3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (-30.0, -8.0, 17.0), (3.0, 41.0, 10.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 1250, 540, 690)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 640, 2300, 335, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
XW = 60.0 if MODE == 'tall' else 150.0
hzr = v.hz * S
for y in range(HS):                                        # the night sky, burning red low down, the ground dark
    if y < hzr:
        t = max(0.0, min(1.0, (hzr - y) / hzr)); ad.line([(0, y), (WS, y)], fill=mix((74, 14, 10), (4, 0, 2), t ** 0.55))
    else:
        t = min(1.0, (y - hzr) / max(1, HS - hzr)); ad.line([(0, y), (WS, y)], fill=mix((26, 7, 4), (5, 1, 1), t))

# ---- the ground: a grid running off to the burning horizon ----
for i in range(-int(XW), int(XW) + 1, 4):
    v.line3d((i, 6.0, 0), (i, 160, 0), dim(GRIDC, 0.35 if MODE == 'tall' else 0.2), 1.0, 2, steps=40, dimGlow=0.35)
for y in list(np.arange(6.0, 40, 3.0)) + list(np.arange(40, 160, 6.0)):
    v.line3d((-XW, y, 0), (XW, y, 0), dim(GRIDC, (0.25 + 0.3 * min(1, 14 / y)) * (1 if MODE == 'tall' else 0.6)), 1.0, 2, dimGlow=0.3)

# ---- the stack in its lattice frame, behind the hall on the right ----
SX, SY, SH = 21.0, 60.0, 52.0
v.cyl(2, (SX, SY, 0), (SX, SY, SH), 1.9, n=14, fill=(12, 2, 2))
for k in range(4):                                        # the frame's four legs, leaning in
    a = math.pi / 4 + k * math.pi / 2
    v.rod(2, (SX + 4.2 * math.cos(a), SY + 4.2 * math.sin(a), 0), (SX + 2.4 * math.cos(a), SY + 2.4 * math.sin(a), SH * 0.82), 0.12, fill=(10, 2, 2))
A = v.render_faces(); ad, gd = v.ad, v.gd
# the frame's cross braces and the stack's bands
for k in range(4):
    a0, a1 = math.pi / 4 + k * math.pi / 2, math.pi / 4 + (k + 1) * math.pi / 2
    for j in range(7):
        z0, z1 = SH * 0.82 * j / 7, SH * 0.82 * (j + 1) / 7
        r0, r1 = 4.2 - 1.8 * j / 7, 4.2 - 1.8 * (j + 1) / 7
        p0 = (SX + r0 * math.cos(a0), SY + r0 * math.sin(a0), z0); p1 = (SX + r1 * math.cos(a1), SY + r1 * math.sin(a1), z1)
        v.line3d(p0, p1, dim(RED, 0.4), 0.8, 3, steps=6)
for k in range(5):
    z = SH * (0.6 + 0.08 * k)
    v.tube([P((SX + 1.95 * math.cos(a), SY + 1.95 * math.sin(a), z)) for a in np.linspace(math.pi * 0.95, math.pi * 2.05, 16)], dim(ORANGE, 0.55), 1.2, 4)
v.tube([P((SX + 1.9 * math.cos(a), SY + 1.9 * math.sin(a), SH)) for a in np.linspace(0, 2 * math.pi, 24)], dim(ORANGE, 0.7), 1.2, 5)
bq = P((SX, SY - 1.9, SH)); br = max(2 * S, v.px(0.5, (SX, SY, SH)))  # its red warning light
gd.ellipse([bq[0] - br * 2, bq[1] - br * 2, bq[0] + br * 2, bq[1] + br * 2], fill=(255, 40, 50)); hd.ellipse([bq[0] - br * 14, bq[1] - br * 14, bq[0] + br * 14, bq[1] + br * 14], fill=(110, 14, 20))
# ---- the reactor hall: two tall blocks, the torn middle, an annex ----
HY0, HY1 = 34.0, 48.0
v.box(3, -16, -4, HY0, HY1, 0, 15, fill=(14, 3, 2))
v.box(3, 4, 16, HY0, HY1, 0, 15, fill=(14, 3, 2))
v.box(3, -4, 4, HY0, HY1, 0, 5.0, fill=(14, 3, 2))
v.box(3, 16, 26, HY0 + 2, HY1, 0, 9, fill=(12, 3, 2))
rr = random.Random(5)
for _ in range(16):                                       # rubble on the broken middle and torn walls hanging in
    x = rr.uniform(-4, 4); y = rr.uniform(HY0, HY1); w_ = rr.uniform(0.6, 1.8); h_ = rr.uniform(0.5, 2.8)
    v.box(4, x - w_ / 2, x + w_ / 2, y - w_ / 2, y + w_ / 2, 5.0, 5.0 + h_, fill=(16, 4, 2))
for sd in (-1, 1):                                        # the torn edges: jagged teeth on the tall blocks' inner tops
    x0 = -4 if sd < 0 else 4
    for k in range(4):
        y = HY0 + 1.5 + k * 3.2; hh = rr.uniform(1.2, 3.5)
        v.face(4, [(x0, y, 15), (x0, y + 2.4, 15), (x0 + sd * 0.01, y + 1.2, 15 + hh)], (-sd, -0.2, 0.3), fill=(14, 3, 2))
v.render_faces(); ad, gd = v.ad, v.gd                     # the hall over the stack's frame
# ---- the column of light, out of the broken hall into the sky (drawn over the hall from its roof's height up) ----
CX, CY0 = 0.0, 41.0
base = P((CX, CY0, 15.5)); topP = P((CX, CY0, 260.0))
def column(wb, wt, col, layer):
    layer.polygon([(base[0] - wb * S, base[1]), (base[0] + wb * S, base[1]), (topP[0] + wt * S, topP[1]), (topP[0] - wt * S, topP[1])], fill=col)
column(70, 160, (140, 50, 30), hd)
column(20, 40, (255, 140, 90), gd)
column(6, 12, (255, 235, 220), ad)

# windows: lit panes down the hall's front and its side, a few flickering
rw = random.Random(11)
def pane(p0, du, dv, col):
    q = [P(p0), P(p0 + du), P(p0 + du + dv), P(p0 + dv)]; ad.polygon(q, fill=col); gd.polygon(q, fill=dim(col, 0.5))
for (x0, x1, top) in ((-16, -4, 15), (4, 16, 15), (16, 26, 9)):
    for x in np.arange(x0 + 0.8, x1 - 0.8, 1.6):
        for z in np.arange(1.5, top - 1.5, 2.2):
            if rw.random() < 0.18:
                pane(np.array((x, HY0 - 0.02 if x0 < 16 else HY0 + 1.98, z)), np.array((0.5, 0, 0)), np.array((0, 0, 0.7)), dim(ORANGE, rw.uniform(0.35, 0.7)))
for y in np.arange(HY0 + 0.8, HY1 - 0.8, 1.6):            # the left block's end wall, towards us
    for z in np.arange(1.5, 13.5, 2.2):
        if rw.random() < 0.16:
            pane(np.array((-16.02, y, z)), np.array((0, 0.5, 0)), np.array((0, 0, 0.7)), dim(ORANGE, rw.uniform(0.3, 0.65)))
for x in np.arange(-15, 16, 3.0):                          # the wall's ribs
    if -4 < x < 4: continue
    v.line3d((x, HY0 - 0.03, 0.2), (x, HY0 - 0.03, 14.8), dim(RED, 0.3), 0.8, 3, steps=6)
# the fire inside the torn middle, lighting the rubble from below
fq = P((0, (HY0 + HY1) / 2, 7)); fr_ = v.px(9, (0, 41, 7))
hd.ellipse([fq[0] - fr_, fq[1] - fr_ * 0.6, fq[0] + fr_, fq[1] + fr_ * 0.6], fill=(220, 90, 44))

# ---- the fence along the road in front, posts running away, and its warning sign ----
FY = 18.0
for x in np.arange(-XW, XW + 0.1, 3.0):
    v.line3d((x, FY, 0), (x, FY, 3.2), dim(RED, 0.75), 1.6, 6, steps=4)
    for j in range(5):
        v.line3d((x, FY, 0.3 + 0.55 * j), (x + 3, FY, 0.3 + 0.55 * (j + 1)), dim(ORANGE, 0.22), 0.7, 1, steps=4)
        v.line3d((x + 3, FY, 0.3 + 0.55 * j), (x, FY, 0.3 + 0.55 * (j + 1)), dim(ORANGE, 0.16), 0.7, 1, steps=4)
for z in (1.1, 2.6):
    v.line3d((-XW, FY, z), (XW, FY, z), dim(ORANGE, 0.55), 1.0, 4, steps=80)
for x in np.arange(-XW, XW + 0.1, 0.5):                   # barbed wire along the top
    v.line3d((x, FY, 3.2), (x + 0.5, FY, 3.25 + 0.06 * math.sin(x * 9)), dim(ORANGE, 0.4), 0.7, 2, steps=2)
SGX = -7.0                                                # the warning sign on the fence: a trefoil in a triangle
sgz = 2.0; sgs = 1.5
tri = [P((SGX, FY - 0.05, sgz + sgs)), P((SGX + sgs * 1.15, FY - 0.05, sgz - sgs * 0.85)), P((SGX - sgs * 1.15, FY - 0.05, sgz - sgs * 0.85))]
ad.polygon(tri, fill=(40, 14, 2)); gd.polygon(tri, fill=(0, 0, 0)); v.tube(tri + [tri[0]], mix(ORANGE, RED, 0.35), 2.4, 9, dimGlow=0.6)
cq = P((SGX, FY - 0.06, sgz - 0.1)); cr = v.px(sgs * 0.62, (SGX, FY, sgz))
for k in range(3):
    a0 = -math.pi / 2 + k * 2 * math.pi / 3
    blade = [cq] + [(cq[0] + cr * math.cos(a0 + t), cq[1] + cr * math.sin(a0 + t)) for t in np.linspace(-0.5, 0.5, 9)]
    ad.polygon(blade, fill=ORANGE)
ad.ellipse([cq[0] - cr * 0.3, cq[1] - cr * 0.3, cq[0] + cr * 0.3, cq[1] + cr * 0.3], fill=(40, 14, 2)); ad.ellipse([cq[0] - cr * 0.17, cq[1] - cr * 0.17, cq[0] + cr * 0.17, cq[1] + cr * 0.17], fill=ORANGE)
hd.ellipse([cq[0] - cr * 3, cq[1] - cr * 3, cq[0] + cr * 3, cq[1] + cr * 3], fill=(90, 40, 10))

# ---- ash and specks in the air at every distance ----
ra = random.Random(78)
for _ in range(int(900 * WS / 2200)):
    p_ = np.array((ra.uniform(-XW, XW), ra.uniform(4, 90), ra.uniform(0, 40)))
    if v.depth(p_) < 2: continue
    q = P(p_); sz = min(2.2 * S, max(0.6, v.px(0.06, p_))); b = ra.random()
    if not (0 <= q[0] < WS and 0 <= q[1] < HS): continue
    c = dim(mix(ORANGE, WHITE, 0.4), 0.25 + 0.6 * b)
    ad.ellipse([q[0] - sz, q[1] - sz, q[0] + sz, q[1] + sz], fill=c)
    if b > 0.95: gd.ellipse([q[0] - sz * 3, q[1] - sz * 3, q[0] + sz * 3, q[1] + sz * 3], fill=ORANGE)
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('MELTDOWN', 'BlackOpsOne-Regular.ttf', 140, 110, 'stripe', spacing=8)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_MD.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'MD')
