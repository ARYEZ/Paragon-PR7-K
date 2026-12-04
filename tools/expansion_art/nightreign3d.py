# NIGHT REIGN's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a vampire's castle of our own: gothic towers on a cliff against a full moon, a great rose
# window burning blood red, bats streaming across the moon, red mist, a winding road up to the gate; below, a
# graveyard with a coffin standing open and glowing; battlements in front), now built in depth (neon3d.py), seen
# from the graveyard. Nothing from any film, game or band.
#
#   python3 -I tools/expansion_art/nightreign3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -40.0, 7.0), (0.0, 150.0, 30.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 1150, 550, 660)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 560, 2130, 300, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
r = random.Random(105)
for y in range(HS):                                                    # night: blood red low, black above
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((80, 6, 20), (4, 0, 4), t ** 0.6) if y < hz else (8, 1, 4))
rs = random.Random(5)
for _ in range(int(300 * WS / 2200)):
    x, y = rs.uniform(0, WS), rs.uniform(0, hz * 0.8); ad.point((x, y), fill=dim((255, 220, 215), rs.uniform(0.3, 1)))
mq = P((40, 3000, 1000)); mr = v.px(440, (0, 3000, 0))                 # the full moon
hd.ellipse([mq[0] - mr * 1.8, mq[1] - mr * 1.8, mq[0] + mr * 1.8, mq[1] + mr * 1.8], fill=(120, 30, 44))
ad.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=(235, 150, 150)); gd.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=(70, 20, 24))
for _ in range(14):
    x, y, rr = mq[0] + r.uniform(-0.65, 0.65) * mr, mq[1] + r.uniform(-0.65, 0.65) * mr, r.uniform(0.04, 0.15) * mr
    ad.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(210, 125, 130))

# ---- the cliff the castle stands on, and the valley floor ----
CY, CZ = 150.0, 30.0
def hillZ(x, y):                                                       # the cliff: a plateau falling away to the front and sides
    top = CZ * max(0.0, 1 - (max(0, abs(x) - 45) / 70) ** 2)
    front = max(0.0, min(1.0, (y - 40) / (CY - 12 - 40)))
    return top * front ** 1.6
ridge = [P((x, CY + 10, hillZ(x, CY + 10))) for x in np.linspace(-220, 220, 80)]
ad.polygon(ridge + [(WS, HS), (0, HS)], fill=(10, 2, 5)); gd.polygon(ridge + [(WS, HS), (0, HS)], fill=(0, 0, 0))
v.tube(ridge, dim(RED, 0.6), 1.2, 5)
for x0 in (-110, -70, 70, 110):                                        # its flanks, drawn down to the valley
    v.tube([P((x0 * (1 + 0.3 * f), CY - 10 - 90 * f, hillZ(x0, CY + 10) * (1 - f) ** 1.6)) for f in np.linspace(0, 1, 20)], dim(RED, 0.35), 1, 3, 0.4)
for k in range(-30, 31):                                               # the valley floor's grid
    v.line3d((k * 6, -34, 0.02), (k * 6, 60, 0.02), dim(GRIDC, 0.3), 1, 3, steps=10, dimGlow=0.3)
z_ = -34.0
while z_ < 60: v.line3d((-200, z_, 0.02), (200, z_, 0.02), dim(GRIDC, 0.3), 1, 3, steps=6, dimGlow=0.3); z_ += 3 * (1 + max(0, z_) / 40)
road = [(0, 40), (14, 62), (-12, 86), (16, 108), (-6, 128), (0, CY - 14)]   # the winding road up to the gate
pts = []
for (x0, y0), (x1, y1) in zip(road, road[1:]):
    for t in np.linspace(0, 1, 12): x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; pts.append(P((x, y, hillZ(x, y) + 0.2)))
v.tube(pts, dim(ORANGE, 0.5), 1.6, 6)
ad, gd = v.ad, v.gd

# ---- the castle ----
def cone(group, c, rad, h, n=12):
    c = np.array(c, float); top = c + (0, 0, h)
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p0, p1 = c + rad * np.array((math.cos(a0), math.sin(a0), 0)), c + rad * np.array((math.cos(a1), math.sin(a1), 0))
        nn = np.array((math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), rad / h))
        v.face(group, [p0, p1, top], nn, seams=False)
def slits(view, fc, rd, rgd, nc):                                      # lit lancet windows up a tower
    pts = fc['pts']; c = np.mean(pts, 0); n_ = fc['n']
    if n_[1] > -0.75: return
    z0, z1 = min(p[2] for p in pts), max(p[2] for p in pts)
    for zz in np.arange(z0 + 4, z1 - 2, 6):
        q0, q1 = view.proj((c[0], c[1] - 0.1, zz)), view.proj((c[0], c[1] - 0.1, zz + 2.6)); w_ = max(1.5, view.px(0.35, c))
        rd.rectangle([q0[0] - w_, q1[1], q0[0] + w_, q0[1]], fill=(255, 40, 50, 255)); rd.pieslice([q0[0] - w_, q1[1] - w_, q0[0] + w_, q1[1] + w_], 180, 360, fill=(255, 40, 50, 255))
        rgd.rectangle([q0[0] - w_ * 1.6, q1[1] - w_, q0[0] + w_ * 1.6, q0[1]], fill=(150, 6, 16))
TOWERS = ((-34, 140, 3.6, 30), (-22, 136, 3.0, 40), (20, 136, 3.0, 38), (32, 140, 3.8, 28), (-44, 146, 2.6, 20), (44, 146, 2.6, 22))
for x, y, rad, h in TOWERS:
    v.cyl(1, (x, y, CZ - 2), (x, y, CZ + h), rad, n=14)
    for f in v.faces[-16:]:
        if f['n'][2] == 0 or abs(f['n'][2]) < 0.01: f['detail'] = slits
    cone(1, (x, y, CZ + h), rad * 1.35, rad * 3.4)
v.box(1, -14, 14, 140, 160, CZ - 2, CZ + 26)                           # the great hall and its steep gable
GB = [(-15, 140, CZ + 26), (15, 140, CZ + 26), (0, 140, CZ + 42)]
v.face(1, GB, (0, -1, 0)); v.face(1, [(15, 160, CZ + 26), (-15, 160, CZ + 26), (0, 160, CZ + 42)], (0, 1, 0))
v.face(1, [(15, 140, CZ + 26), (15, 160, CZ + 26), (0, 160, CZ + 42), (0, 140, CZ + 42)], (1, 0, 1)); v.face(1, [(-15, 160, CZ + 26), (-15, 140, CZ + 26), (0, 140, CZ + 42), (0, 160, CZ + 42)], (-1, 0, 1))
for x in np.linspace(-40, 40, 9):                                       # the curtain wall between the towers
    if abs(x) < 15: continue
    v.box(1, x - 5, x + 5, 142, 144, CZ - 2, CZ + 9)
v.render_faces(); ad, gd = v.ad, v.gd
rc = P((0, 139.8, CZ + 16)); rr = v.px(6.5, (0, 140, CZ))               # the rose window burning blood red
ad.ellipse([rc[0] - rr, rc[1] - rr, rc[0] + rr, rc[1] + rr], fill=(200, 20, 30)); gd.ellipse([rc[0] - rr, rc[1] - rr, rc[0] + rr, rc[1] + rr], fill=(200, 10, 20))
for k in range(12): t = k / 12 * 2 * math.pi; ad.line([rc, (rc[0] + rr * math.cos(t), rc[1] + rr * math.sin(t))], fill=(40, 4, 8), width=2 * S)
v.tube([(rc[0] + rr * math.cos(t), rc[1] + rr * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)], ORANGE, 2, 8)
v.tube([(rc[0] + rr * 0.45 * math.cos(t), rc[1] + rr * 0.45 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)], dim(ORANGE, 0.7), 1, 4)
d0, d1 = P((-3, 139.8, CZ - 2)), P((3, 139.8, CZ + 5))                  # the gate, lit
ad.rectangle([d0[0], d1[1], d1[0], d0[1]], fill=(255, 70, 40)); ad.pieslice([d0[0], d1[1] - (d1[0] - d0[0]) / 2, d1[0], d1[1] + (d1[0] - d0[0]) / 2], 180, 360, fill=(255, 70, 40))
gd.rectangle([d0[0], d1[1], d1[0], d0[1]], fill=(140, 20, 10)); hd.ellipse([d0[0] - rr * 2, d1[1] - rr * 2, d1[0] + rr * 2, d0[1] + rr], fill=(120, 16, 14))
hd.ellipse([rc[0] - rr * 3, rc[1] - rr * 3, rc[0] + rr * 3, rc[1] + rr * 3], fill=(110, 8, 20))
mist = Image.new('L', (WS, HS)); md = ImageDraw.Draw(mist)              # red mist in the valley
for k in range(6):
    y_ = 60 + k * 14; q0 = P((0, y_, 2 + k * 2.5)); md.rectangle([0, q0[1] - 18 * S, WS, q0[1] + 18 * S], fill=50 - k * 5)
mist = mist.filter(ImageFilter.GaussianBlur(16 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [mist.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.12, 0.25)])); v.ad = ImageDraw.Draw(v.art)
ad, gd = v.ad, v.gd
for _ in range(160):                                                   # bats streaming from the spires across the moon
    t = r.random(); x0, y0 = P((-22, 136, CZ + 50))
    x = x0 + t * (mq[0] + mr * 1.2 - x0) + r.gauss(0, 22 * S); y = y0 - t * (y0 - (mq[1] - mr * 0.8)) + r.gauss(0, 26 * S) + 40 * S * math.sin(t * 6)
    s_ = (3 + 6 * t) * S
    ad.polygon([(x - s_, y - s_ * 0.3), (x - s_ * 0.4, y), (x, y - s_ * 0.2), (x + s_ * 0.4, y), (x + s_, y - s_ * 0.3), (x, y + s_ * 0.3)], fill=(0, 0, 0))

# ---- the graveyard below, a coffin standing open; battlements on the left ----
def stone(view, fc, rd, rgd, nc): pass
STONES = ((3.5, 0, 'stone'), (6, 5, 'cross'), (13.5, 1, 'stone'), (10, 7, 'cross'), (16, 6, 'stone'), (2.5, 9, 'cross'), (8, 12, 'stone'), (14, 12, 'cross'), (18.5, 11, 'cross'))
for x, y, kind in STONES:
    if kind == 'stone':
        v.box(2, x - 1.1, x + 1.1, y - 0.3, y + 0.3, 0, 2.2); v.cyl(2, (x, y - 0.3, 2.2), (x, y + 0.3, 2.2), 1.1, n=14)
    else:
        v.box(2, x - 0.22, x + 0.22, y - 0.22, y + 0.22, 0, 3.6); v.box(2, x - 1.0, x + 1.0, y - 0.22, y + 0.22, 2.4, 2.85)
CFX, CFY = 9.0, -5.0                                                   # the open coffin, propped up
cof = [(-1.5, 0), (-2.1, 4.6), (-1.1, 6.6), (1.1, 6.6), (2.1, 4.6), (1.5, 0)]
lean = 0.25
C3 = [(CFX + x, CFY + z * lean, z) for x, z in cof]; B3 = [(x, y + 1.2, z) for x, y, z in C3]
for i in range(5): v.face(2, [C3[i], C3[i + 1], B3[i + 1], B3[i]], None)
v.face(2, B3, (0, -1, 0), fill=(200, 20, 36))
LID = [(CFX + 3.4 + x * 0.9, CFY - 0.8 + z * 0.12, z * 0.95) for x, z in cof]
v.face(2, LID, (0, -1, 0)); v.face(2, LID[::-1], (0, 1, 0))
for k in range(5):                                                     # the battlements
    x0 = -21 + k * 3.2; v.box(2, x0, x0 + 3.2, -1, 0.4, -3, 2.6); v.box(2, x0, x0 + 1.7, -1, 0.4, 2.6, 3.6)
v.render_faces(); ad, gd = v.ad, v.gd
cq = [P((CFX + x, CFY + 1.1 + z * lean, z)) for x, z in cof]
gd.polygon(cq, fill=(170, 10, 24)); hd.ellipse([cq[2][0] - v.px(4, (CFX, CFY, 0)), cq[2][1] - v.px(1, (CFX, CFY, 0)), cq[2][0] + v.px(4, (CFX, CFY, 0)), cq[0][1] + v.px(1, (CFX, CFY, 0))], fill=(150, 16, 26))
for x, y, kind in STONES:                                              # the lit headstones' faint glow
    q = P((x, y, 1)); hd.ellipse([q[0] - 16 * S, q[1] - 10 * S, q[0] + 16 * S, q[1] + 10 * S], fill=(26, 4, 8))
out = v.render(halo=60)
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('NIGHT REIGN', 'PirataOne-Regular.ttf', 140, 70, 'carved'); TKW = {'spacing': 4}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_NG.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'NG')
