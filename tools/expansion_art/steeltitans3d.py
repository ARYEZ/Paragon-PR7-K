# STEEL TITANS' pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (two titans squaring off in the city at night, giant machines of our own design, one lit
# pink, one orange, a lunging punch meeting a raised guard in a burst of sparks), now built in depth (neon3d.py): seen
# from the street between the towers, the two machines built from plates and limbs in the same poses. Our own
# machines: no film's robots, factions or emblems.
#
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



CAM, TARGET = (0.0, -60.0, 8.0), (0.0, 110.0, 34.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 760, 550, 720)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 420, 2130, 300, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = P((0, 8000, 0))[1]
for y in range(HS):
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((110, 14, 30), (4, 0, 4), t ** 0.6) if y < hz else mix((40, 8, 14), (8, 2, 4), min(1, (y - hz) / (200 * S))))
r = random.Random(102)

# ---- the city: towers down both sides of the street, a far skyline ----
for k in range(60):                                                    # the far skyline
    x0 = -400 + k * 14 + r.uniform(-3, 3); h_ = r.uniform(30, 110)
    q = [P((x0, 700, 0)), P((x0, 700, h_)), P((x0 + 10, 700, h_)), P((x0 + 10, 700, 0))]
    ad.polygon(q, fill=(16, 3, 8)); v.tube(q[1:3], dim(hue((x0 + 400) / 840), 0.35), 1, 3)
towers = []
for side in (-1, 1):
    y = -30.0
    while y < 420:
        d_ = r.uniform(14, 30); w_ = r.uniform(16, 30); h_ = r.uniform(50, 150) if y > 20 else r.uniform(25, 60)
        x0 = side * (58 + r.uniform(0, 6)); x1 = x0 + side * w_
        towers.append((min(x0, x1), max(x0, x1), y, y + d_, h_, side))
        y += d_ + r.uniform(4, 10)
for t_ in towers: v.box(1, t_[0], t_[1], t_[2], t_[3], 0, t_[4])
v.render_faces(); ad, gd = v.ad, v.gd
for x0, x1, y0, y1, h_, side in towers:                                # lit windows on the faces along the street
    xf = x0 if side > 0 else x1
    for zz in np.arange(4, h_ - 3, 3.2):
        for yy in np.arange(y0 + 1.5, y1 - 1.5, 2.6):
            if r.random() < 0.3:
                c = mix((255, 130, 70), (255, 60, 90), r.random()); q = [P((xf, yy, zz)), P((xf, yy + 1.1, zz)), P((xf, yy + 1.1, zz + 1.5)), P((xf, yy, zz + 1.5))]
                ad.polygon(q, fill=dim(c, 0.6))
for k in range(-12, 13):                                               # the street
    v.line3d((k * 6, -40, 0), (k * 6, 500, 0), dim(GRIDC, 0.4), 1, 3, steps=40, dimGlow=0.35)
z_ = -40.0
while z_ < 500: v.line3d((-80, z_, 0), (80, z_, 0), dim(GRIDC, 0.4), 1, 3, steps=4, dimGlow=0.35); z_ += 6 * (1 + max(0, z_) / 120)
st = Image.new('L', (WS, HS)); sd_ = ImageDraw.Draw(st)                # smoke rising behind them
for _ in range(10):
    x0, y0 = r.uniform(-60, 60), r.uniform(120, 260)
    for j in range(8):
        c3 = (x0 + j * 2, y0, 10 + j * 14); q = P(c3); rr = v.px(8 + j * 3, c3)
        sd_.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=40)
v.halo = ImageChops.add(v.halo, Image.merge('RGB', [st.filter(ImageFilter.GaussianBlur(20 * S)).point(lambda c, m=m: int(c * m)) for m in (1.0, 0.3, 0.35)])); hd = v.hd = ImageDraw.Draw(v.halo)

# ---- the titans: plates and limbs posed by their joints ----
SC_ = 0.12
def titan(X0, Y0, d, col, eye, pose):
    hx_, hy_ = pose['hip']; lean = pose['lean']
    def B(x, y): return (hx_ + x * math.cos(lean) - y * math.sin(lean), hy_ + x * math.sin(lean) + y * math.cos(lean))
    def W3(p, lat): return (X0 + d * p[0] * SC_, Y0 + lat, -p[1] * SC_)
    def prism(pts, lat0, lat1, body=True):
        q = [B(*p) if body else p for p in pts]; n = len(q)
        a_ = [W3(p, lat0) for p in q]; b_ = [W3(p, lat1) for p in q]
        v.face(2, a_, (0, -1, 0)); v.face(2, b_[::-1], (0, 1, 0))
        for i in range(n):
            j = (i + 1) % n; e = np.array(a_[j]) - np.array(a_[i]); nn = np.cross(e, (0, 1, 0)); c = np.mean(a_, 0)
            if nn @ (np.array(a_[i]) - c) < 0: nn = -nn
            v.face(2, [a_[i], a_[j], b_[j], b_[i]], nn)
    def limb(p0, p1, w0, lat):
        v.boxAlong(2, W3(p0, lat), W3(p1, lat), w0 * 2 * SC_, w0 * 1.8 * SC_, up=(0, 1, 0))
    hip = (hx_, hy_); bs, fs = B(-60, -185), B(80, -180)
    limb(hip, pose['bknee'], 26, 3.5); limb(pose['bknee'], pose['bfoot'], 20, 3.5)
    limb(bs, pose['belbow'], 18, 4.5); limb(pose['belbow'], pose['bfist'], 16, 4.5)
    x, y = pose['bfist']; prism([(x - 30, y - 28), (x + 30, y - 28), (x + 32, y + 26), (x - 28, y + 28)], 2.8, 6.2, False)
    x, y = pose['bfoot']; prism([(x - 30, y), (x + 40, y), (x + 32, y - 26), (x - 26, y - 26)], 1.5, 5.5, False)
    prism([(-55, -35), (60, -35), (62, 20), (-58, 20)], -3.6, 3.6)                          # pelvis
    prism([(-75, -30), (75, -30), (100, -170), (65, -225), (-65, -225), (-95, -170)], -4.2, 4.2)   # torso
    prism([(-10, -225), (60, -230), (78, -275), (40, -300), (-5, -285)], -2.4, 2.4)        # head
    limb(hip, pose['fknee'], 26, -3.5); limb(pose['fknee'], pose['ffoot'], 20, -3.5)
    x, y = pose['ffoot']; prism([(x - 30, y), (x + 40, y), (x + 32, y - 26), (x - 26, y - 26)], -5.5, -1.5, False)
    prism([(30, -230), (115, -210), (120, -150), (45, -140)], -6.5, -2.0)                  # front shoulder
    limb(fs, pose['felbow'], 20, -4.8); limb(pose['felbow'], pose['ffist'], 18, -4.8)
    x, y = pose['ffist']; prism([(x - 30, y - 28), (x + 30, y - 28), (x + 32, y + 26), (x - 28, y + 28)], -6.6, -3.0, False)
    v.render_faces()
    vis = [P(W3(B(30, -268), -2.45)), P(W3(B(76, -262), -2.45)), P(W3(B(74, -252), -2.45)), P(W3(B(32, -256), -2.45))]   # the visor and the core
    v.ad.polygon(vis, fill=eye); v.gd.polygon(vis, fill=eye)
    e = P(W3(B(50, -260), -2.5)); er = v.px(4, W3(B(50, -260), 0)); v.hd.ellipse([e[0] - er, e[1] - er, e[0] + er, e[1] + er], fill=dim(eye, 0.5))
    c = P(W3(B(20, -130), -4.25)); cr = v.px(1.2, W3(B(20, -130), 0))
    v.ad.ellipse([c[0] - cr, c[1] - cr, c[0] + cr, c[1] + cr], fill=eye); v.gd.ellipse([c[0] - cr * 1.7, c[1] - cr * 1.7, c[0] + cr * 1.7, c[1] + cr * 1.7], fill=dim(eye, 0.8))
    for yy in range(-200, -40, 26):                                    # armour lines across the chest
        v.line3d(W3(B(-60, yy), -4.25), W3(B(80, yy + 6), -4.25), dim(col, 0.45), 1, 3, steps=6)
    return W3(pose['ffist'], -4.8), W3(((pose['felbow'][0] + pose['ffist'][0]) / 2, (pose['felbow'][1] + pose['ffist'][1]) / 2), -4.8)
lunge = dict(hip=(0, -240), lean=0.4, bknee=(-120, -125), bfoot=(-260, 0), fknee=(130, -160), ffoot=(160, 0),
             felbow=(290, -405), ffist=(440, -455), belbow=(-70, -330), bfist=(40, -290))
guard = dict(hip=(0, -300), lean=-0.22, bknee=(-70, -160), bfoot=(-130, 0), fknee=(110, -255), ffoot=(100, -110),
             felbow=(150, -410), ffist=(190, -560), belbow=(-190, -390), bfist=(-150, -580))
f1, _ = titan(-37, 110, 1, PINK, (255, 120, 180), lunge)
_, f2 = titan(37, 110, -1, ORANGE, (255, 150, 70), guard)
ad, gd, hd = v.ad, v.gd, v.hd
hc = (np.array(f1) + np.array(f2)) / 2 + np.array((0, -6, 0)); hq = P(hc)   # the clash
hr = v.px(16, hc); hd.ellipse([hq[0] - hr, hq[1] - hr, hq[0] + hr, hq[1] + hr], fill=(170, 70, 70))
gd.ellipse([hq[0] - 18 * S, hq[1] - 18 * S, hq[0] + 18 * S, hq[1] + 18 * S], fill=WHITE); ad.ellipse([hq[0] - 9 * S, hq[1] - 9 * S, hq[0] + 9 * S, hq[1] + 9 * S], fill=WHITE)
for k in range(10):
    a_ = r.uniform(0, 2 * math.pi); L_ = r.uniform(0.6, 1.4) * hr * 0.8
    pts = [hq]; x, y = hq
    for j in range(5): x += L_ / 5 * math.cos(a_) + r.uniform(-1, 1) * L_ * 0.08; y += L_ / 5 * math.sin(a_) + r.uniform(-1, 1) * L_ * 0.08; pts.append((x, y))
    v.tube(pts, mix(WHITE, hue(r.random()), 0.4), 1, 5)
for _ in range(90):                                                    # sparks flying, falling
    a_ = r.uniform(0, 2 * math.pi); d_ = r.uniform(0.1, 1.6) * hr; x, y = hq[0] + d_ * math.cos(a_), hq[1] + d_ * math.sin(a_) * 0.8 + d_ * d_ / (6 * hr)
    ad.ellipse([x - S, y - S, x + S, y + S], fill=mix(WHITE, ORANGE, r.random())); gd.point((x, y), fill=ORANGE)
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('STEEL TITANS', 'Teko%5Bwght%5D.ttf', 150, 70, 'metal'); TKW = {'spacing': 6, 'variation': [600]}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_ST.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'ST')
