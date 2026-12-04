# HEXTECH's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (where two cities meet: a glowing hexagonal crystal held in a brass machine of gears, gilded
# spires above and chimneys breathing smog below), now built in depth (neon3d.py): a faceted hexagonal crystal, a long
# double point glowing from inside, held in a thick brass ring by spokes, three solid toothed gears turning round it;
# the gilded city of spires up on its terrace behind, its edge lit, and the lower city's chimneys on the ground in
# front, breathing smog. Our own design: no show's city, crystal or machine copied.
#
#   python3 -I tools/expansion_art/hextech3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -17.0, 7.0), (0.0, 30.0, 11.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 950, 550, 720)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 760, 2130, 300, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
for y in range(HS): ad.line([(0, y), (WS, y)], fill=mix((10, 2, 8), (44, 10, 16), (y / HS) ** 1.2))
R = random.Random(85)

# ---- the gilded city up on its terrace, far behind ----
TZ, TY = 17.0, 70.0
TX0 = -200 if MODE == 'tall' else -66                     # the wide one's terrace stops short of its title
v.box(0, TX0, 200, TY, TY + 40, 0, TZ, fill=(12, 2, 8))     # the terrace's cliff
v.render_faces(); ad, gd = v.ad, v.gd
v.line3d((TX0, TY - 0.05, TZ), (200, TY - 0.05, TZ), mix(ORANGE, WHITE, 0.25), 2.0, 9, steps=40)
for k in range(11):                                        # the cliff's lit windows, in bands
    zz = 3 + 1.2 * k
    for xx in np.arange(TX0 + 2, 180, 2.4):
        if R.random() < 0.18:
            q = P((xx, TY - 0.06, zz)); r_ = max(1, int(S))
            ad.rectangle([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=dim(ORANGE, R.uniform(0.3, 0.7)))
rs = random.Random(3)
SP = sorted([(rs.uniform(-60, 60), rs.uniform(TY + 3, TY + 30)) for _ in range(26 if MODE == 'tall' else 40)], key=lambda p: -p[1])
for x, y in SP:                                            # its spires: a shaft, a gilded crown, a needle
    h = rs.uniform(10, 26); r = rs.uniform(1.0, 1.9)
    v.cyl(1, (x, y, TZ), (x, y, TZ + h), r, n=10, fill=(14, 3, 9))
    v.cyl(1, (x, y, TZ + h), (x, y, TZ + h + 0.8), r * 1.35, n=10, fill=(16, 4, 10))
    for k in range(10):
        a0, a1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
        p0 = (x + r * 1.2 * math.cos(a0), y + r * 1.2 * math.sin(a0), TZ + h + 0.8); p1 = (x + r * 1.2 * math.cos(a1), y + r * 1.2 * math.sin(a1), TZ + h + 0.8)
        v.face(1, [p0, p1, (x, y, TZ + h + 0.8 + r * 4.5)], None, seams=False, fill=(16, 4, 10))
v.render_faces(); ad, gd = v.ad, v.gd

# ---- the lower city: the ground, chimneys breathing smog ----
for xg in np.arange(-60.0, 60.01, 3.0):
    v.line3d((xg, -4.0, 0), (xg, TY, 0), dim(GRIDC, 0.5), 1.0, 3, steps=20, dimGlow=0.4)
for yg in np.arange(-4.0, TY, 3.0):
    v.line3d((-60.0, yg, 0), (60.0, yg, 0), dim(GRIDC, 0.4), 1.0, 2, steps=20, dimGlow=0.3)
rc = random.Random(11)
CH = sorted([(rc.choice([-1, 1]) * rc.uniform(11, 46), rc.uniform(24, 62)) for _ in range(14 if MODE == 'tall' else 24)], key=lambda p: -p[1])
smog = Image.new('RGB', (WS, HS)); sd = ImageDraw.Draw(smog)
for x, y in CH:                                            # far to near: smog behind, each chimney over its own
    h = rc.uniform(5, 12); r = rc.uniform(0.6, 1.1)
    for k in range(6):                                     # its plume, rolling up and drifting
        c3 = np.array((x + k * 0.9, y, h + 1.0 + k * 1.3)); q = P(c3); rr = v.px(0.8 + 0.45 * k, c3)
        sd.ellipse([q[0] - rr, q[1] - rr * 0.8, q[0] + rr, q[1] + rr * 0.8], fill=mix((70, 16, 24), (110, 40, 34), k / 5))
    v.cyl(2, (x, y, 0), (x, y, h), r, n=10, fill=(12, 2, 8))
    v.cyl(2, (x, y, h - 0.6), (x, y, h), r * 1.2, n=10, fill=(14, 3, 9))
v.glow = ImageChops.add(v.glow, smog.filter(ImageFilter.GaussianBlur(6 * S)).point(lambda c: int(c * 0.35))); v.gd = ImageDraw.Draw(v.glow)
v.art = ImageChops.add(v.art, smog.filter(ImageFilter.GaussianBlur(10 * S)).point(lambda c: int(c * 0.45))); v.ad = ImageDraw.Draw(v.art)
v.render_faces(); ad, gd = v.ad, v.gd

# ---- the machine: three gears, the brass ring, the crystal ----
DC = np.array((0.0, 8.0, 11.0))                            # the device's centre
def gear(c, rad, teeth, thick, col):
    c = np.array(c, float); pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4); rr = rad + (0.5 if (i % 4) in (1, 2) else 0)
        pts.append(c + (rr * math.cos(a), 0, rr * math.sin(a)))
    back = [p + (0, thick, 0) for p in pts]
    for i in range(len(pts)):                              # the rim: each tooth's faces
        a_, b_ = pts[i], pts[(i + 1) % len(pts)]
        mid = (a_ + b_) / 2 - c; mid[1] = 0
        v.face(3, [a_, b_, back[(i + 1) % len(pts)], back[i]], mid, fill=(16, 5, 4))
    v.face(3, pts[::-1], (0, -1, 0), fill=(18, 6, 5))
    return pts
G = [((-5.3, 8.6, 9.6), 2.6, 12), ((5.6, 8.6, 9.8), 3.0, 14), ((0.6, 8.8, 4.6), 2.1, 10)]
GP = [gear(c, r, t, 0.6, ORANGE) for c, r, t in G]
v.render_faces(); ad, gd = v.ad, v.gd
for (c, r, t), pts in zip(G, GP):
    col = dim(ORANGE, 0.85) if c[2] > 6 else dim(RED, 0.9)
    v.tube([P(p) for p in pts] + [P(pts[0])], col, 1.8, 7)
    c = np.array(c)
    v.tube([P(c + (r * 0.35 * math.cos(a), -0.01, r * 0.35 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 30)], dim(col, 0.8), 1.2, 5)   # its hub
    for k in range(5):                                     # its spokes
        a = 2 * math.pi * k / 5 + 0.3
        v.tube([P(c + (r * 0.35 * math.cos(a), -0.01, r * 0.35 * math.sin(a))), P(c + (r * 0.85 * math.cos(a), -0.01, r * 0.85 * math.sin(a)))], dim(col, 0.6), 1.0, 4)
hd.ellipse([P(DC)[0] - 300 * S, P(DC)[1] - 300 * S, P(DC)[0] + 300 * S, P(DC)[1] + 300 * S], fill=(90, 22, 44))   # the crystal's light
RR = 4.4; NS = 48                                          # the brass ring holding it: a thick band
ring = [DC + (RR * math.cos(2 * math.pi * i / NS), 0, RR * math.sin(2 * math.pi * i / NS)) for i in range(NS)]
for i in range(NS):
    a_, b_ = ring[i], ring[(i + 1) % NS]
    v.boxAlong(4, a_, b_, 0.9, 0.6, up=(0, 1, 0), fill=(18, 6, 5))
v.render_faces(); ad, gd = v.ad, v.gd
for off in (-0.46, 0.46):
    v.tube([P(DC + ((RR + off) * math.cos(2 * math.pi * i / 96), -0.31, (RR + off) * math.sin(2 * math.pi * i / 96))) for i in range(97)], ORANGE, 1.8, 8)
for k in range(6):                                         # the spokes holding the crystal
    a = k * math.pi / 3 + math.pi / 6
    v.line3d(DC + (1.6 * math.cos(a), 0, 1.6 * math.sin(a)), DC + ((RR - 0.45) * math.cos(a), 0, (RR - 0.45) * math.sin(a)), ORANGE, 1.8, 7, steps=4)
# the crystal: a long hexagonal double point, faceted, glowing from inside
top, bot = DC + (0, 0, 3.0), DC + (0, 0, -3.0)
mid = [DC + (1.5 * math.cos(k * math.pi / 3 + 0.25), 1.5 * math.sin(k * math.pi / 3 + 0.25), 0) for k in range(6)]
for k in range(6):
    a_, b_ = mid[k], mid[(k + 1) % 6]
    for apex in (top, bot):
        n_ = np.cross(b_ - a_, apex - a_)
        if (n_ @ ((a_ + b_ + apex) / 3 - DC)) < 0: n_ = -n_
        sh = 0.55 + 0.45 * max(0.0, n_ / np.linalg.norm(n_) @ np.array((-0.4, -0.7, 0.6)))
        v.face(5, [a_, b_, apex], n_, fill=(int(150 * sh), int(24 * sh), int(40 * sh)))
v.render_faces(); ad, gd = v.ad, v.gd
cq = P(DC); cr = v.px(0.9, DC)
gd.ellipse([cq[0] - cr * 0.9, cq[1] - cr * 1.4, cq[0] + cr * 0.9, cq[1] + cr * 1.4], fill=(160, 30, 50))
ad.ellipse([cq[0] - cr * 0.3, cq[1] - cr * 0.45, cq[0] + cr * 0.3, cq[1] + cr * 0.45], fill=(255, 200, 215))
for k in range(6):                                         # its lit edges
    v.tube([P(top), P(mid[k]), P(bot)], mix(PINK, WHITE, 0.25), 1.6, 8)
v.tube([P(p) for p in mid + [mid[0]]], mix(PINK, WHITE, 0.25), 1.6, 8)
rb = random.Random(7)
for _ in range(16):                                        # arcs of energy crackling off it
    a = rb.uniform(0, 2 * math.pi); p0 = DC + (1.6 * math.cos(a), -0.2, 1.6 * math.sin(a) * 1.4)
    p1 = DC + ((RR - 0.6) * math.cos(a + rb.uniform(-0.3, 0.3)), -0.2, (RR - 0.6) * math.sin(a + rb.uniform(-0.3, 0.3)))
    pts = g['bolt'](rb, *P(p0), *P(p1), 4, 8 * S)
    gd.line(pts, fill=dim(PINK, 0.85), width=2 * S); ad.line(pts, fill=mix(PINK, WHITE, 0.25), width=max(1, int(S)))
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('HEXTECH', 'Rajdhani-SemiBold.ttf', 150, 100, 'tube', spacing=18)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_HX.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'HX')
