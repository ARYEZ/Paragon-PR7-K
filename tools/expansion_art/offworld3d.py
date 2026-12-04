# OFFWORLD's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (an alien plain under a ringed planet rising, two small moons, a colony of domes and spires
# on the grid, a shuttle climbing away on a trail of light), now built in depth (neon3d.py): the colony's lattice domes
# and spires standing on the grid around us, the planet and its rings huge on the horizon. Our own colony and craft.
#
#   python3 -I tools/expansion_art/offworld3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -30.0, 11.0), (0.0, 100.0, 2.0)

CAM, TARGET = (0.0, -30.0, 6.0), (0.0, 100.0, 9.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 900, 550, 860)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 460, 2130, 330, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = P((0, 8000, 0))[1]
for y in range(HS):
    t = max(0.0, min(1.0, (hz - y) / (hz + 1)))
    ad.line([(0, y), (WS, y)], fill=mix((110, 14, 40), (4, 0, 6), t ** 0.5) if y < hz else (6, 1, 4))
rs = random.Random(101)
for _ in range(int(600 * WS / 2200)):
    x, y = rs.uniform(0, WS), rs.uniform(0, hz - 30 * S); b_ = rs.uniform(0.3, 1); ad.point((x, y), fill=dim((255, 220, 210), b_))
    if b_ > 0.9: gd.point((x, y), fill=(110, 70, 60))

# ---- the planet rising, its rings ----
pc = P((260, 4000, 0)); pr = v.px(1500, (0, 4000, 0))
hd.ellipse([pc[0] - pr * 1.25, pc[1] - pr * 1.25, pc[0] + pr * 1.25, pc[1] + pr * 1.25], fill=(60, 12, 20))
def rings(front):
    for k, (rx, col) in enumerate(((1.32, PINK), (1.45, RED), (1.58, ORANGE))):
        pts = [(pc[0] + pr * rx * math.cos(t), pc[1] - pr * 0.5 + pr * rx * 0.26 * math.sin(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 220)]
        seg = [(x, y) for x, y, sn in pts if (sn >= 0) == front and y < hz]
        if len(seg) > 1: v.tube(seg, dim(col, 0.85 if front else 0.35), 2 if front else 1, 9 if front else 4)
rings(False)
for y in range(int(pc[1] - pr), int(min(hz, pc[1] + pr))):
    hw = math.sqrt(max(0, pr * pr - (y - pc[1]) ** 2))
    ad.line([(pc[0] - hw, y), (pc[0] + hw, y)], fill=mix((130, 28, 44), (24, 4, 10), (y - pc[1] + pr) / (2 * pr)))
    gd.line([(pc[0] - hw, y), (pc[0] + hw, y)], fill=(0, 0, 0))
for k in range(9):                                                     # its cloud bands
    yy = pc[1] - pr + pr * (0.18 + 0.2 * k); hw = math.sqrt(max(0, pr * pr - (yy - pc[1]) ** 2))
    if yy < hz: ad.line([(pc[0] - hw, yy), (pc[0] + hw, yy)], fill=(60, 10, 22), width=int(5 * S))
v.tube([(pc[0] + pr * math.cos(t), pc[1] + pr * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 120) if pc[1] + pr * math.sin(t) < hz], dim(ORANGE, 0.8), 2, 9)
rings(True)
for mx, my, mr in ((0.17, 0.25, 30), (0.3, 0.36, 14)):                 # two moons
    q = (WS * mx, hz * (0.3 + my)); r_ = mr * S
    ad.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=(230, 170, 160)); gd.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=(80, 40, 40))
    ad.ellipse([q[0] - r_ * 0.5, q[1] - r_, q[0] + r_ * 1.5, q[1] + r_], fill=(30, 4, 12)); gd.ellipse([q[0] - r_ * 0.5, q[1] - r_, q[0] + r_ * 1.5, q[1] + r_], fill=(0, 0, 0))
ad.rectangle([0, hz, WS, HS], fill=(6, 1, 4)); gd.rectangle([0, hz, WS, HS], fill=(0, 0, 0))
for k in range(-80, 81):                                               # the grid
    v.line3d((k * 4, -20, 0), (k * 4, 4000, 0), dim(GRIDC, 0.45), 1, 3, steps=60, dimGlow=0.35)
z_ = -20.0
while z_ < 4000:
    v.line3d((-400, z_, 0), (400, z_, 0), dim(GRIDC, 0.45), 1, 3, steps=4, dimGlow=0.35); z_ += 4 * (1 + max(0, z_) / 60)

# ---- the colony: lattice domes and spires on the grid ----
def dome(cx, cy, r, col):
    out = [P((cx + r * math.cos(t), cy, r * math.sin(t))) for t in np.linspace(0, math.pi, 60)]   # its silhouette from here
    ad.polygon(out, fill=(16, 4, 10)); gd.polygon(out, fill=(0, 0, 0))
    ri = random.Random(int(cx * 7 + cy))
    for _ in range(int(r * 0.9)):                                      # inside: gardens and small lit towers
        a_ = ri.uniform(0, 2 * math.pi); rr = r * math.sqrt(ri.random()) * 0.8; x_, y_ = cx + rr * math.cos(a_), cy + rr * math.sin(a_)
        h_ = ri.uniform(0.08, 0.45) * r * math.sqrt(max(0, 1 - (rr / r) ** 2))
        b0 = P((x_, y_, 0)); b1 = P((x_, y_, h_))
        ad.line([b0, b1], fill=(120, 40, 50), width=max(1, int(S * 2)))
        for j in range(int(h_ / max(0.5, r * 0.06))):
            q = P((x_, y_, h_ * (j + 0.5) / max(1, int(h_ / max(0.5, r * 0.06))))); ad.ellipse([q[0] - S, q[1] - S, q[0] + S, q[1] + S], fill=(255, 170, 120))
        gd.ellipse([b1[0] - 3 * S, b1[1] - 3 * S, b1[0] + 3 * S, b1[1] + 3 * S], fill=(160, 60, 40))
    for _ in range(int(r * 1.5)):                                      # and a garden's glow on its floor
        a_ = ri.uniform(0, 2 * math.pi); rr = r * math.sqrt(ri.random()) * 0.85
        q = P((cx + rr * math.cos(a_), cy + rr * math.sin(a_), 0.2)); gd.ellipse([q[0] - 2 * S, q[1] - S, q[0] + 2 * S, q[1] + S], fill=(110, 26, 40))
    for k in range(1, 6):                                              # rings of latitude
        lat = k / 6 * math.pi / 2
        v.tube([P((cx + r * math.cos(lat) * math.cos(t), cy + r * math.cos(lat) * math.sin(t), r * math.sin(lat))) for t in np.linspace(math.pi, 2 * math.pi, 60)], dim(col, 0.55), 1, 3)
    for k in range(13):                                                # and of longitude, the near half
        th = math.pi + k / 12 * math.pi
        v.tube([P((cx + r * math.cos(l_) * math.cos(th), cy + r * math.cos(l_) * math.sin(th), r * math.sin(l_))) for l_ in np.linspace(0, math.pi / 2, 24)], dim(col, 0.55), 1, 3)
    v.tube(out, col, 2, 8)
    v.tube([P((cx + r * 1.01 * math.cos(t), cy - 0.3, r * 1.01 * math.sin(t))) for t in np.linspace(0.05, 0.9, 20)], dim(mix(ORANGE, WHITE, 0.4), 0.8), 1.6, 8, 0.6)
    v.tube([P((cx + r * math.cos(t), cy + r * math.sin(t), 0.05)) for t in np.linspace(0, 2 * math.pi, 80)], dim(col, 0.7), 1.4, 6)
    for k in range(5):                                                 # lit windows in its lower rows
        t = math.pi + (k + 0.5) / 5 * math.pi; q = P((cx + r * 0.98 * math.cos(t) * 0.97, cy + r * 0.98 * math.sin(t), r * 0.15))
        gd.ellipse([q[0] - 3 * S, q[1] - 2 * S, q[0] + 3 * S, q[1] + 2 * S], fill=dim(ORANGE, 0.9)); ad.ellipse([q[0] - 1.5 * S, q[1] - S, q[0] + 1.5 * S, q[1] + S], fill=(255, 200, 160))
def spire(x, y, w, h):
    for i in range(4):                                                 # a four-sided spire, its beacon on top
        a0, a1 = i * math.pi / 2 + math.pi / 4, (i + 1) * math.pi / 2 + math.pi / 4
        p0 = (x + w * math.cos(a0), y + w * math.sin(a0), 0); p1 = (x + w * math.cos(a1), y + w * math.sin(a1), 0)
        v.face(1, [p0, p1, (x, y, h)])
    v.render_faces()
    q = P((x, y, h)); gd.ellipse([q[0] - 6 * S, q[1] - 6 * S, q[0] + 6 * S, q[1] + 6 * S], fill=RED); ad.ellipse([q[0] - 2 * S, q[1] - 2 * S, q[0] + 2 * S, q[1] + 2 * S], fill=(255, 210, 200))
for x, y, w, h in ((14, 160, 3, 70), (22, 175, 2.4, 55), (-8, 190, 3.4, 90), (-16, 170, 2.2, 50), (40, 230, 4, 100)):
    spire(x, y, w, h)
ad, gd = v.ad, v.gd
DOMES = ((-60, 150, 26, PINK), (-28, 115, 14, RED), (48, 130, 22, ORANGE), (80, 190, 30, PINK), (-110, 230, 34, RED), (20, 95, 9, ORANGE))
pad = (12.0, 62.0)                                                    # the landing pad, where the shuttle lifted off
for rr, c_ in ((9, PINK), (6.3, ORANGE)): v.tube([P((pad[0] + rr * math.cos(t), pad[1] + rr * math.sin(t), 0.05)) for t in np.linspace(0, 2 * math.pi, 60)], dim(c_, 0.8), 1.4, 6)
for k in range(12):
    t = k * math.pi / 6; q = P((pad[0] + 9.8 * math.cos(t), pad[1] + 9.8 * math.sin(t), 0.1)); gd.ellipse([q[0] - 5 * S, q[1] - 3 * S, q[0] + 5 * S, q[1] + 3 * S], fill=RED); ad.point(q, fill=(255, 200, 190))
v.line3d((pad[0] - 4, pad[1], 0.05), (pad[0] + 4, pad[1], 0.05), dim(WHITE, 0.7), 1.4, 4); v.line3d((pad[0], pad[1] - 4, 0.05), (pad[0], pad[1] + 4, 0.05), dim(WHITE, 0.7), 1.4, 4)
rk = random.Random(77)
for _ in range(9):                                                     # rock outcrops on the plain
    x_, y_ = rk.choice((-1, 1)) * rk.uniform(16, 60), rk.uniform(18, 70); w_ = rk.uniform(2.5, 7); h_ = rk.uniform(3, 11)
    n_ = 5; base = [(x_ + w_ * math.cos(2 * math.pi * k / n_ + rk.random()) , y_ + w_ * 0.7 * math.sin(2 * math.pi * k / n_ + rk.random()), 0) for k in range(n_)]
    tip = (x_ + rk.uniform(-0.5, 0.5) * w_, y_, h_)
    for k in range(n_): v.face(1, [base[k], base[(k + 1) % n_], tip])
v.render_faces(); ad, gd = v.ad, v.gd
for _ in range(6):                                                     # craters
    x_, y_ = rk.choice((-1, 1)) * rk.uniform(6, 60), rk.uniform(12, 70); r_ = rk.uniform(2, 6)
    v.tube([P((x_ + r_ * math.cos(t), y_ + r_ * math.sin(t), 0.05)) for t in np.linspace(0, 2 * math.pi, 50)], dim(ORANGE, 0.8), 1.4, 5, 0.5)
    v.tube([P((x_ + r_ * 0.6 * math.cos(t), y_ + r_ * 0.6 * math.sin(t), 0.05)) for t in np.linspace(0.2, math.pi - 0.2, 30)], dim(PINK, 0.3), 1, 2, 0.3)
for cx, cy, r, col in sorted(((-60, 150, 26, PINK), (-28, 115, 14, RED), (48, 130, 22, ORANGE), (80, 190, 30, PINK), (-110, 230, 34, RED), (20, 95, 9, ORANGE)) and DOMES, key=lambda d: -d[1]):
    dome(cx, cy, r, col)

for i, j in ((0, 1), (1, 5), (5, 2), (2, 3), (0, 4)):                 # glowing walkways joining the domes
    A_, B_ = DOMES[i], DOMES[j]; d_ = math.hypot(B_[0] - A_[0], B_[1] - A_[1]); ux, uy = (B_[0] - A_[0]) / d_, (B_[1] - A_[1]) / d_
    a_ = (A_[0] + ux * A_[2] * 0.97, A_[1] + uy * A_[2] * 0.97); b_ = (B_[0] - ux * B_[2] * 0.97, B_[1] - uy * B_[2] * 0.97)   # from wall to wall
    for dz in (2.0, 5.5):
        v.line3d((a_[0], a_[1], dz), (b_[0], b_[1], dz), dim(ORANGE, 0.8), 2, 7, steps=30, dimGlow=0.6)
    for t in np.linspace(0.1, 0.9, 9):
        x_, y_ = a_[0] + (b_[0] - a_[0]) * t, a_[1] + (b_[1] - a_[1]) * t
        v.line3d((x_, y_, 2.0), (x_, y_, 5.5), dim(ORANGE, 0.6), 1.4, 4, steps=3, dimGlow=0.5)

# ---- the shuttle climbing away on its trail ----
sh0 = np.array((12.0, 62.0, 1.0)); sh1 = np.array((-70.0, 300.0, 140.0))
trail = [P(sh0 + (sh1 - sh0) * (1 - (1 - t) ** 2) * np.array((1, 1, 0)) + np.array((0, 0, (sh1 - sh0)[2] * t))) for t in np.linspace(0, 1, 60)]
v.tube(trail, mix(PINK, WHITE, 0.4), 1.4, 7, 0.6); hd.line(trail, fill=(70, 24, 30), width=int(24 * S))
sq = trail[-1]; sz = 16 * S
body = [(sq[0], sq[1] - sz * 1.6), (sq[0] + sz * 0.9, sq[1] + sz * 0.7), (sq[0] + sz * 0.25, sq[1] + sz * 0.45), (sq[0] - sz * 0.25, sq[1] + sz * 0.45), (sq[0] - sz * 0.9, sq[1] + sz * 0.7)]   # a delta-winged shuttle
ad.polygon(body, fill=(20, 5, 10)); v.tube(body + [body[0]], mix(PINK, WHITE, 0.3), 1.4, 6)
gd.ellipse([sq[0] - sz * 0.5, sq[1] + sz * 0.3, sq[0] + sz * 0.5, sq[1] + sz * 1.1], fill=ORANGE)
for (a0, a1, sc_) in (((40, 180, 30), (80, 260, 75), 1.4), ((-60, 220, 40), (-25, 300, 85), 1.1)):   # more traffic in the sky
    tr = [P(np.array(a0) + (np.array(a1) - np.array(a0)) * t) for t in np.linspace(0, 1, 30)]
    v.tube(tr, dim(PINK, 0.6), 1.2, 5, 0.5); q = tr[-1]; z_ = 8 * S * sc_
    ad.polygon([(q[0] + z_, q[1] - z_ * 0.6), (q[0] - z_ * 0.8, q[1] - z_ * 0.2), (q[0] - z_ * 0.6, q[1] + z_ * 0.6)], fill=(255, 200, 190)); gd.ellipse([q[0] - z_, q[1] - z_, q[0] + z_, q[1] + z_], fill=(120, 50, 50))
hz_ = int(hz)                                                          # dust haze along the horizon
hd.rectangle([0, hz_ - 40 * S, WS, hz_ + 30 * S], fill=(60, 16, 22))
out = v.render(halo=60)
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('OFFWORLD', 'KronaOne-Regular.ttf', 92, 104, 'stripe'); TKW = {'spacing': 10}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_OW.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'OW')
