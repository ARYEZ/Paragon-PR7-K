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



CAM, TARGET = (0.0, -55.0, 3.0), (0.0, 120.0, 48.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 760, 550, 850)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 380, 2130, 280, hue0=0.5)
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
        x0 = side * (74 + r.uniform(0, 6)); x1 = x0 + side * w_
        towers.append((min(x0, x1), max(x0, x1), y, y + d_, h_, side))
        y += d_ + r.uniform(4, 10)
for t_ in towers: v.box(1, t_[0], t_[1], t_[2], t_[3], 0, t_[4])
def tiltedBox(c0, ax, w, d, L):                                        # a tower broken off and fallen against its neighbours
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); s1 = np.cross(ax, (0, 1, 0)); s1 /= np.linalg.norm(s1); s2 = np.cross(ax, s1)
    c0 = np.array(c0, float); cs = [c0 + s1 * a * w + s2 * b * d for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; ce = [c + ax * L for c in cs]
    for i in range(4):
        j = (i + 1) % 4; mid = (cs[i] + cs[j] + ce[i] + ce[j]) / 4 - (c0 + ax * L / 2); v.face(1, [cs[i], cs[j], ce[j], ce[i]], mid)
    v.face(1, ce, ax); v.face(1, cs[::-1], -ax)
tiltedBox((78, 250, 0), (-0.75, 0.05, 0.66), 9, 9, 95)
for _ in range(26):                                                    # rubble on the street
    x_, y_ = r.uniform(-60, 60), r.uniform(30, 260); w_ = r.uniform(1, 4)
    v.box(1, x_ - w_, x_ + w_, y_ - w_ * 0.7, y_ + w_ * 0.7, 0, w_ * r.uniform(0.5, 1.2))
v.render_faces(); ad, gd = v.ad, v.gd
for x0, x1, y0, y1, h_, side in towers:                                # lit windows on the faces along the street
    xf = x0 if side > 0 else x1
    for zz in np.arange(4, h_ - 3, 3.2):
        for yy in np.arange(y0 + 1.5, y1 - 1.5, 2.6):
            if r.random() < 0.3:
                c = mix((255, 130, 70), (255, 60, 90), r.random()); q = [P((xf, yy, zz)), P((xf, yy + 1.1, zz)), P((xf, yy + 1.1, zz + 1.5)), P((xf, yy, zz + 1.5))]
                ad.polygon(q, fill=dim(c, 0.6))
for k in range(-14, 15):                                               # the street
    v.line3d((k * 6, -53, 0), (k * 6, 500, 0), dim(GRIDC, 0.4), 1, 3, steps=40, dimGlow=0.35)
z_ = -53.0
while z_ < 500: v.line3d((-80, z_, 0), (80, z_, 0), dim(GRIDC, 0.4), 1, 3, steps=4, dimGlow=0.35); z_ += 6 * (1 + max(0, z_) / 120)
st = Image.new('L', (WS, HS)); sd_ = ImageDraw.Draw(st)                # smoke rising behind them
for _ in range(10):
    x0, y0 = r.uniform(-60, 60), r.uniform(120, 260)
    for j in range(8):
        c3 = (x0 + j * 2, y0, 10 + j * 14); q = P(c3); rr = v.px(8 + j * 3, c3)
        sd_.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=40)
v.halo = ImageChops.add(v.halo, Image.merge('RGB', [st.filter(ImageFilter.GaussianBlur(20 * S)).point(lambda c, m=m: int(c * m)) for m in (1.0, 0.3, 0.35)])); hd = v.hd = ImageDraw.Draw(v.halo)

# ---- the titans: plates and limbs posed by their joints ----
SC_ = 0.17; LS = SC_ / 0.12
def titan(X0, Y0, d, col, eye, pose):
    hx_, hy_ = pose['hip']; lean = pose['lean']
    def B(x, y): return (hx_ + x * math.cos(lean) - y * math.sin(lean), hy_ + x * math.sin(lean) + y * math.cos(lean))
    def W3(p, lat): return (X0 + d * p[0] * SC_, Y0 + lat * LS, -p[1] * SC_)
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
    for k in range(3):                                                 # shoulder vents
        v.line3d(W3(B(55, -205 + k * 18), -6.55), W3(B(105, -195 + k * 18), -6.55), dim(col, 0.9), 1.4, 5, steps=4)
    for a_, b_, lat in ((fs, pose['felbow'], -4.8), (pose['felbow'], pose['ffist'], -4.8), (hip, pose['fknee'], -3.5), (pose['fknee'], pose['ffoot'], -3.5)):
        pa = np.array(W3(a_, lat - 2.3)); pb = np.array(W3(b_, lat - 2.3))   # a piston along each near limb
        v.line3d(pa + (pb - pa) * 0.15, pa + (pb - pa) * 0.6, dim(WHITE, 0.55), 1.2, 3, steps=6); v.line3d(pa + (pb - pa) * 0.55, pa + (pb - pa) * 0.85, dim(col, 0.8), 2, 4, steps=6)
    for jn, lat in ((pose['felbow'], -4.8), (pose['fknee'], -3.5), (hip, -3.7), (fs, -4.8)):   # glowing joints
        q = P(W3(jn, lat - 2.4)); jr = v.px(1.1, W3(jn, 0)); v.gd.ellipse([q[0] - jr * 1.8, q[1] - jr * 1.8, q[0] + jr * 1.8, q[1] + jr * 1.8], fill=dim(col, 0.9)); v.ad.ellipse([q[0] - jr, q[1] - jr, q[0] + jr, q[1] + jr], fill=mix(col, WHITE, 0.5))
    rc = random.Random(int(X0))
    for ft, lat in ((pose['ffoot'], -3.5), (pose['bfoot'], 3.5)):      # the street cracking under its feet
        c0 = np.array(W3(ft, lat)); c0[2] = 0.05
        for k in range(9):
            a_ = rc.uniform(0, 2 * math.pi); pts = [c0.copy()]; L_ = rc.uniform(4, 11) * LS
            for j in range(4): a_ += rc.uniform(-0.5, 0.5); pts.append(pts[-1] + np.array((math.cos(a_), math.sin(a_), 0)) * L_ / 4)
            v.tube([P(p) for p in pts], dim(ORANGE, 0.8), 1.2, 5)
    return W3(pose['ffist'], -4.8), W3(((pose['felbow'][0] + pose['ffist'][0]) / 2, (pose['felbow'][1] + pose['ffist'][1]) / 2), -4.8)
lunge = dict(hip=(0, -240), lean=0.4, bknee=(-120, -125), bfoot=(-260, 0), fknee=(130, -160), ffoot=(160, 0),
             felbow=(290, -405), ffist=(440, -455), belbow=(-70, -330), bfist=(40, -290))
guard = dict(hip=(0, -300), lean=-0.22, bknee=(-70, -160), bfoot=(-130, 0), fknee=(110, -255), ffoot=(100, -110),
             felbow=(150, -410), ffist=(190, -560), belbow=(-190, -390), bfist=(-150, -580))
f1, _ = titan(-52, 120, 1, PINK, (255, 120, 180), lunge)
_, f2 = titan(52, 120, -1, ORANGE, (255, 150, 70), guard)
ad, gd, hd = v.ad, v.gd, v.hd
hc = (np.array(f1) + np.array(f2)) / 2 + np.array((0, -6, 0)); hq = P(hc)   # the clash
hr = v.px(16, hc); hd.ellipse([hq[0] - hr, hq[1] - hr, hq[0] + hr, hq[1] + hr], fill=(170, 70, 70))
hd.ellipse([hq[0] - hr * 4.5, hq[1] - hr * 2.5, hq[0] + hr * 4.5, hq[1] + hr * 3.5], fill=(80, 30, 34))   # its flash lighting the towers' faces
gd.ellipse([hq[0] - 18 * S, hq[1] - 18 * S, hq[0] + 18 * S, hq[1] + 18 * S], fill=WHITE); ad.ellipse([hq[0] - 9 * S, hq[1] - 9 * S, hq[0] + 9 * S, hq[1] + 9 * S], fill=WHITE)
for k in range(10):
    a_ = r.uniform(0, 2 * math.pi); L_ = r.uniform(0.6, 1.4) * hr * 0.8
    pts = [hq]; x, y = hq
    for j in range(5): x += L_ / 5 * math.cos(a_) + r.uniform(-1, 1) * L_ * 0.08; y += L_ / 5 * math.sin(a_) + r.uniform(-1, 1) * L_ * 0.08; pts.append((x, y))
    v.tube(pts, mix(WHITE, hue(r.random()), 0.4), 1, 5)
for _ in range(90):                                                    # sparks flying, falling
    a_ = r.uniform(0, 2 * math.pi); d_ = r.uniform(0.1, 1.6) * hr; x, y = hq[0] + d_ * math.cos(a_), hq[1] + d_ * math.sin(a_) * 0.8 + d_ * d_ / (6 * hr)
    ad.ellipse([x - S, y - S, x + S, y + S], fill=mix(WHITE, ORANGE, r.random())); gd.point((x, y), fill=ORANGE)
beams = Image.new('L', (WS, HS)); bd = ImageDraw.Draw(beams)
for bx, by, ang in ((-95, 260, 0.35), (100, 300, -0.45), (-130, 380, -0.15), (140, 200, 0.2)):   # searchlights sweeping the sky
    b0 = P((bx, by, 120)); top = P((bx + 300 * math.sin(ang), by + 200, 700))
    w0 = v.px(3, (bx, by, 120)); w1 = v.px(40, (bx, by + 200, 700))
    bd.polygon([(b0[0] - w0, b0[1]), (b0[0] + w0, b0[1]), (top[0] + w1, top[1]), (top[0] - w1, top[1])], fill=26)
v.art = ImageChops.add(v.art, Image.merge('RGB', [beams.filter(ImageFilter.GaussianBlur(6 * S)).point(lambda c, m=m: int(c * m)) for m in (1.0, 0.55, 0.5)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad
for hx_, hy_, hz_ in ((-70, 90, 150), (60, 110, 170)):               # helicopters circling the fight
    q = P((hx_, hy_, hz_)); z_ = v.px(8, (hx_, hy_, hz_))
    body_ = [(q[0] - z_ + z_ * 0.75 * (1 + math.cos(t)), q[1] + z_ * 0.4 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 30)]
    ad.polygon(body_, fill=(20, 5, 10)); v.tube(body_, dim(PINK, 0.85), 1.2, 5)
    v.tube([(q[0] + z_ * 0.4, q[1]), (q[0] + z_ * 1.7, q[1] - z_ * 0.15), (q[0] + z_ * 1.8, q[1] - z_ * 0.45)], dim(PINK, 0.85), 1.2, 5)
    v.tube([(q[0] - z_ * 1.8, q[1] - z_ * 0.6), (q[0] + z_ * 1.4, q[1] - z_ * 0.6)], dim(ORANGE, 0.8), 1, 4); v.tube([(q[0] - z_ * 0.2, q[1] - z_ * 0.6), (q[0] - z_ * 0.2, q[1] - z_ * 0.35)], dim(ORANGE, 0.8), 1, 3)
    gd.ellipse([q[0] - 4 * S, q[1] - 4 * S, q[0] + 4 * S, q[1] + 4 * S], fill=RED); ad.point(q, fill=(255, 200, 190))
    lb = Image.new('L', (WS, HS)); ld = ImageDraw.Draw(lb); g0 = P((hx_ + 10, hy_ - 10, 0)); w_ = v.px(12, (hx_, hy_, 0))
    ld.polygon([q, (g0[0] - w_, g0[1]), (g0[0] + w_, g0[1])], fill=40)
    v.art = ImageChops.add(v.art, Image.merge('RGB', [lb.filter(ImageFilter.GaussianBlur(5 * S)).point(lambda c, m=m: int(c * m)) for m in (1.0, 0.6, 0.55)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad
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
