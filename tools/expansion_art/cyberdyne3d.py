# MACHINE SUPREMACY's pictures in 3D (the bank called CYBERDYNE until 1.59.0; its title renamed then) (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the war to come as approved (a ruined skyline burning, laser fire across a smoke-red sky, a gunship with its
# searchlight, a tracked war machine with twin guns, rubble on the grid, ranks of machines marching at you with red
# eyes, a reticle locked on the nearest), now built in depth (neon3d.py). All our own shapes (no film's designs).
#
#   python3 -I tools/expansion_art/cyberdyne3d.py <fonts folder> <out folder> [tall|wide]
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


CAM, TARGET = (0.0, -40.0, 17.0), (0.0, 100.0, 15.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 620, 550, 760)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 520, 2130, 300, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
hz = v.hz * S
r = random.Random(109)
for y in range(HS):                                                    # a smoke-red night sky
    t = max(0.0, min(1.0, (hz - y) / max(1, hz)))
    ad.line([(0, y), (WS, y)], fill=mix((110, 14, 22), (10, 1, 4), t ** 0.55) if y < hz else (12, 3, 4))
for k in range(9):                                                     # smoke drifting across it
    y = hz - (60 + k * 55 + r.randint(-20, 20)) * S
    hd.ellipse([r.randint(-300, 600) * S, y - 40 * S, r.randint(900, 2900) * S, y + 40 * S], fill=(26, 6, 8))
hd.rectangle([0, hz - 150 * S, WS, hz + 20 * S], fill=(150, 40, 20))   # the fires along the horizon

# ---- the floor ----
for k in range(-60, 61):
    v.line3d((k * 4, -30, 0), (k * 12, 700, 0), dim(GRIDC, 0.5), 1, 3, steps=120, dimGlow=0.35)
z_ = -30.0
while z_ < 700: v.line3d((-400, z_, 0), (400, z_, 0), dim(GRIDC, 0.5), 1, 3, steps=6, dimGlow=0.35); z_ += 3 * (1 + max(0, z_ + 30) / 40)

# ---- a scorched road up the middle of the march ----
q = [P((-7, -40, 0.02)), P((7, -40, 0.02)), P((7, 290, 0.02)), P((-7, 290, 0.02))]
ad.polygon(q, fill=(22, 5, 7)); gd.polygon(q, fill=(0, 0, 0))
for sx in (-7, 7): v.line3d((sx, -40, 0.03), (sx, 290, 0.03), dim(ORANGE, 0.5), 1.2, 4, steps=60, dimGlow=0.5)
rk = random.Random(17)
for _ in range(40):                                                    # its cracks, still glowing
    x = rk.uniform(-6, 6); y = rk.uniform(-35, 150); pts = [(x, y, 0.04)]
    for _ in range(rk.randint(2, 4)): x += rk.uniform(-1.6, 1.6); y += rk.uniform(0.8, 3.0); pts.append((max(-6.5, min(6.5, x)), y, 0.04))
    v.tube([P(p_) for p_ in pts], dim((255, 80, 40), 0.55), 1, 4, 0.6)
# ---- the ruined skyline, burning ----
def windows(view, fc, rd, rgd, nc):
    pts = fc['pts']
    if fc['n'][1] > -0.5: return
    rr_ = random.Random(int(pts[0][0] * 13 + pts[0][2]))
    for _ in range(rr_.randint(1, 6)):
        x = rr_.uniform(pts[0][0] + 1, pts[1][0] - 2); z = rr_.uniform(2, pts[2][2] - 4)
        q0, q1 = view.proj((x, pts[0][1] - 0.1, z)), view.proj((x + 1.2, pts[0][1] - 0.1, z + 1.8))
        rd.rectangle([q0[0], q1[1], q1[0], q0[1]], fill=(255, 110, 50, 255)); rgd.rectangle([q0[0] - S, q1[1] - S, q1[0] + S, q0[1] + S], fill=(160, 40, 10))
x = -330
while x < 330:
    w = r.uniform(10, 26); h = r.uniform(18, 70) * (1.2 - 0.5 * abs(x) / 330); y0 = 300 + r.uniform(-20, 30)
    v.box(0, x, x + w, y0, y0 + 12, 0, h, fill=(14, 3, 6), detail=windows)
    for _ in range(r.randint(1, 3)):                                    # broken spikes on the top
        sx = r.uniform(x, x + w - 3); v.box(0, sx, sx + r.uniform(1.5, 4), y0, y0 + 12, h, h + r.uniform(4, 16), fill=(14, 3, 6))
    x += w + r.uniform(-2, 6)

# ---- the tracked war machine on the left ----
TX, TY, TS = -92.0, 100.0, 2.2
T = lambda a, b, c: (TX + a * TS, TY + b * TS, c * TS)
v.box(1, TX - 13 * TS, TX + 13 * TS, TY - 4.5 * TS, TY + 4.5 * TS, 0.5 * TS, 4.5 * TS, fill=(10, 2, 5))   # the treads
v.face(1, [T(-11, -4, 4.5), T(12, -4, 4.5), T(9, -3, 9), T(-8, -3, 9)], (0, -1, 0.4), fill=(14, 3, 6))   # the hull
v.face(1, [T(-8, -3, 9), T(9, -3, 9), T(9, 3, 9), T(-8, 3, 9)], (0, 0, 1), fill=(16, 4, 7))
v.face(1, [T(12, -4, 4.5), T(12, 4, 4.5), T(9, 3, 9), T(9, -3, 9)], (1, 0, 0.6), fill=(14, 3, 6))
v.box(1, TX - 3 * TS, TX + 6 * TS, TY - 2.5 * TS, TY + 2.5 * TS, 9 * TS, 12.5 * TS, fill=(16, 4, 7))   # the turret
for k in (0, 1): v.rod(1, T(6, -1 + k * 2, 11 - k * 1.4), T(15, -1 + k * 2, 13.5 - k * 1.4), 0.35 * TS)
for k in range(8): v.cyl(1, T(-11 + k * 3.15, -4.6, 2.5), T(-11 + k * 3.15, -4.4, 2.5), 1.3 * TS, n=12, fill=(20, 5, 9))

# ---- the gunship ----
GX, GY, GZ, GS = 26.0, 110.0, 66.0, 2.0
G = lambda a, b, c: (GX + a * GS, GY + b * GS, GZ + c * GS)
v.face(1, [G(-14, 0, 0), G(-4, -1, 3.5), G(8, -1, 3.6), G(15, 0, 1), G(8, -1, -2), G(-6, -1, -2)], (0, -1, 0), fill=(10, 2, 5))
for px_ in (-8, 8): v.box(1, GX + (px_ - 4) * GS, GX + (px_ + 4) * GS, GY - 2 * GS, GY + 2 * GS, GZ - 4.5 * GS, GZ - 0.5 * GS, fill=(14, 3, 6))
SHIPS = [(-48.0, 190.0, 92.0, 1.4), (70.0, 230.0, 82.0, 1.2)]
for sx_, sy_, sz_, ss_ in SHIPS:
    H_ = lambda a, b, c: (sx_ + a * ss_, sy_ + b * ss_, sz_ + c * ss_)
    v.face(1, [H_(-14, 0, 0), H_(-4, -1, 3.5), H_(8, -1, 3.6), H_(15, 0, 1), H_(8, -1, -2), H_(-6, -1, -2)], (0, -1, 0), fill=(10, 2, 5))
    for px_ in (-8, 8): v.box(1, sx_ + (px_ - 4) * ss_, sx_ + (px_ + 4) * ss_, sy_ - 2 * ss_, sy_ + 2 * ss_, sz_ - 4.5 * ss_, sz_ - 0.5 * ss_, fill=(14, 3, 6))

# ---- the march: ranks of machines coming on ----
def bot(x, y, k, stride):
    """A machine standing at (x, y), k its size, stride swinging the legs (forward is -y, towards us)."""
    B = lambda x0, x1, z0, z1, y0=-0.5, y1=0.5, **kw: v.box(3, x + x0 * k, x + x1 * k, y + y0 * k, y + y1 * k, z0 * k, z1 * k, fill=(8, 2, 4), **kw)
    for sd, st in ((-1, stride), (1, -stride)):
        xl = sd * 0.75
        v.boxAlong(3, (x + xl * k, y, 3.7 * k), (x + xl * k, y - st * 0.6 * k, 2.2 * k), 0.55 * k, 0.55 * k, up=(0, -1, 0), fill=(8, 2, 4))          # thigh
        v.boxAlong(3, (x + xl * k, y - st * 0.6 * k, 2.1 * k), (x + xl * k, y - st * 1.1 * k, 0.35 * k), 0.5 * k, 0.5 * k, up=(0, -1, 0), fill=(8, 2, 4))   # shin
        B(xl - 0.45, xl + 0.45, 0.0, 0.32, -0.6 - st * 1.1, 0.4 - st * 1.1)                                    # foot
        v.boxAlong(3, (x + sd * 1.85 * k, y, 5.7 * k), (x + sd * 1.95 * k, y + st * 0.5 * k, 4.4 * k), 0.45 * k, 0.45 * k, up=(0, -1, 0), fill=(8, 2, 4))  # arm
        v.boxAlong(3, (x + sd * 1.95 * k, y + st * 0.5 * k, 4.3 * k), (x + sd * 1.95 * k, y + st * 0.9 * k, 3.0 * k), 0.42 * k, 0.42 * k, up=(0, -1, 0), fill=(8, 2, 4))
    B(-1.2, 1.2, 3.6, 4.15); B(-0.45, 0.45, 4.15, 4.55)                                                         # pelvis, waist
    frustum(x, y, k, 0.85, 1.6, -0.6, 0.6, 4.55, 5.95)                                                       # chest: shoulders to waist
    B(-0.2, 0.2, 5.95, 6.2); B(-0.5, 0.5, 6.2, 7.35, -0.5, 0.45)                                                # neck, head
    B(-0.56, 0.56, 6.85, 7.0, -0.56, 0.5)                                                                       # its brow
    EYES.append((x, y - 0.52 * k, 6.62 * k, k))
    if RIFLES:
        a_, b_ = (x + 1.5 * k, y - 0.95 * k, 3.7 * k), (x - 1.25 * k, y - 1.35 * k, 6.3 * k)
        v.boxAlong(3, a_, b_, 0.3 * k, 0.36 * k, up=(0, -1, 0), fill=(10, 2, 5))   # a rifle held across the body
        v.boxAlong(3, (x + 0.7 * k, y - 1.0 * k, 4.4 * k), (x + 0.7 * k, y - 1.0 * k, 3.6 * k), 0.25 * k, 0.4 * k, up=(0, -1, 0), fill=(10, 2, 5))   # its magazine
        GUNS.append((a_, b_, k))
def frustum(x, y, k, wb, wt, y0, y1, z0, z1):
    c = lambda sx, sy, zt: (x + sx * (wt if zt else wb) * k, y + (y1 if sy else y0) * k, (z1 if zt else z0) * k)
    v.face(3, [c(-1, 0, 0), c(1, 0, 0), c(1, 0, 1), c(-1, 0, 1)], (0, -1, 0), fill=(8, 2, 4), detail=ribs)
    v.face(3, [c(1, 1, 0), c(-1, 1, 0), c(-1, 1, 1), c(1, 1, 1)], (0, 1, 0), fill=(8, 2, 4))
    v.face(3, [c(1, 0, 0), c(1, 1, 0), c(1, 1, 1), c(1, 0, 1)], (1, 0, -0.4), fill=(8, 2, 4))
    v.face(3, [c(-1, 1, 0), c(-1, 0, 0), c(-1, 0, 1), c(-1, 1, 1)], (-1, 0, -0.4), fill=(8, 2, 4))
    v.face(3, [c(-1, 0, 1), c(1, 0, 1), c(1, 1, 1), c(-1, 1, 1)], (0, 0, 1), fill=(8, 2, 4))
def ribs(view, fc, rd, rgd, nc):
    pts = fc['pts']
    for kk in range(3):
        f = 0.7 - kk * 0.18; z = pts[0][2] + (pts[2][2] - pts[0][2]) * f; xa = pts[0][0] + (pts[1][0] - pts[0][0]) * (0.12 + kk * 0.06); xb = pts[1][0] - (pts[1][0] - pts[0][0]) * (0.12 + kk * 0.06)
        rd.line([view.proj((xa, pts[0][1] - 0.02, z)), view.proj((xb, pts[0][1] - 0.02, z))], fill=dim(nc, 0.7) + (255,), width=S)
EYES = []; GUNS = []
RIFLES, EXPLOSIONS = False, False                                      # the owner took both out (kept here, off)
RANKS = [(56.0, 1.7, 9, 100), (30.0, 1.7, 8, 80), (8.0, 1.7, 6, 60), (-12.0, 1.7, 5, 44)]
NEAREST = None
for row, (y, k, n, span) in enumerate(RANKS):
    for i in range(n):
        x = -span / 2 + span * (i + 0.5) / n + r.uniform(-0.5, 0.5) + (row % 2) * 0.8
        bot(x, y, k, 0.6 if (i + row) % 2 else -0.6)
        if row == len(RANKS) - 1 and i == n // 2: NEAREST = len(EYES) - 1
def wreck(x, y, k, ang):                                               # a fallen machine lying in the rubble
    ca, sa_ = math.cos(ang), math.sin(ang)
    W_ = lambda u, w_, z: (x + (u * ca - w_ * sa_) * k, y + (u * sa_ + w_ * ca) * k, z * k)
    v.boxAlong(3, W_(-1.0, 0, 0.75), W_(1.5, 0, 0.75), 2.8 * k, 1.3 * k, fill=(8, 2, 4))          # its chest
    v.faces[-6]['detail'] = ribs
    v.boxAlong(3, W_(-3.4, 0, 0.6), W_(-1.4, 0, 0.6), 1.8 * k, 1.0 * k, fill=(8, 2, 4))          # its hips
    v.boxAlong(3, W_(1.8, 0, 0.55), W_(3.0, 0, 0.55), 1.0 * k, 1.1 * k, fill=(8, 2, 4))        # its head
    for w_ in (-0.7, 0.7): v.boxAlong(3, W_(-3.6, w_, 0.35), W_(-7.2, w_ * 2.2, 0.35), 0.55 * k, 0.55 * k, fill=(8, 2, 4))   # legs
    v.boxAlong(3, W_(0.8, 1.5, 0.3), W_(-1.5, 3.8, 0.3), 0.45 * k, 0.45 * k, fill=(8, 2, 4))     # an arm thrown out
    WRECKS.append((W_(2.6, -0.35, 1.05), W_(2.6, 0.35, 1.05), W_(-0.2, 1.0, 1.4)))
WRECKS = []
wreck(16.0, -12.0, 1.35, 0.5) if MODE == 'tall' else wreck(30.0, -6.0, 1.35, 0.5)
wreck(-17.0, -11.0, 1.35, 2.5) if MODE == 'tall' else wreck(-31.0, -5.0, 1.35, 2.5)
rb = random.Random(3)                                                  # rubble on the grid
for _ in range(40):
    x = rb.uniform(-90, 90); y = rb.uniform(-25, 120); s_ = rb.uniform(0.8, 3.0)
    v.box(2, x, x + s_ * rb.uniform(1, 2), y, y + s_, 0, s_ * rb.uniform(0.4, 0.9), fill=(10, 2, 4))
v.render_faces(); ad, gd = v.ad, v.gd

# lights after the solids: eyes, sensors, guns firing, engines, lasers, the searchlight, the reticle
for x, y, z, k in EYES:
    for ex in (-0.22, 0.22):
        q = P((x + ex * k, y, z)); rr = max(1.0, v.px(0.11 * k, (x, y, z)))
        ad.ellipse([q[0] - rr, q[1] - rr * 0.7, q[0] + rr, q[1] + rr * 0.7], fill=(255, 70, 60)); gd.ellipse([q[0] - rr * 3, q[1] - rr * 2, q[0] + rr * 3, q[1] + rr * 2], fill=(255, 20, 30))
for k in range(3):
    q = P(T(-1 + k * 2.4, -2.6, 11)); rr = v.px(0.45 * TS, T(0, 0, 11))
    ad.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=(255, 40, 40)); gd.ellipse([q[0] - rr * 2, q[1] - rr * 2, q[0] + rr * 2, q[1] + rr * 2], fill=(255, 20, 30))
for k in (0, 1):
    q = P(T(15.3, -1 + k * 2, 13.6 - k * 1.4)); rr = v.px(0.9 * TS, T(0, 0, 12))
    gd.ellipse([q[0] - rr * 1.6, q[1] - rr * 1.6, q[0] + rr * 1.6, q[1] + rr * 1.6], fill=(255, 90, 50)); ad.ellipse([q[0] - rr * 0.6, q[1] - rr * 0.6, q[0] + rr * 0.6, q[1] + rr * 0.6], fill=(255, 170, 140))
for px_ in (-8, 8):
    q = P(G(px_, -2.1, -4.5)); rr = v.px(3.0 * GS, G(px_, 0, 0))
    gd.ellipse([q[0] - rr, q[1] - rr * 0.35, q[0] + rr, q[1] + rr * 0.45], fill=(255, 80, 40))
for a_, b_, col in (((120, 240, 130), (10, 120, 60), PINK), ((140, 200, 110), (20, 110, 52), RED), ((-140, 260, 120), (-30, 140, 62), PINK), ((90, 320, 160), (0, 200, 100), RED)):
    v.line3d(a_, b_, col, 2, 7, steps=30)
    q = P(b_); rr = v.px(2.0, b_); gd.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=mix(col, WHITE, 0.4))
for a_, b_, k in GUNS:                                                  # the rifles: a lit barrel, the muzzle
    v.line3d((a_[0] + (b_[0] - a_[0]) * 0.35, a_[1] - 0.2 * k, a_[2] + (b_[2] - a_[2]) * 0.35), (b_[0], b_[1] - 0.2 * k, b_[2]), (255, 60, 60), 1.2, 4, steps=4, dimGlow=0.6)
    x, y, z = b_[0], b_[1] - 0.2 * k, b_[2]
    q = P((x, y, z)); rr = max(1.0, v.px(0.16 * k, (x, y, z)))
    ad.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=(255, 120, 90)); gd.ellipse([q[0] - rr * 3, q[1] - rr * 3, q[0] + rr * 3, q[1] + rr * 3], fill=(200, 30, 30))
for e1, e2, sp in WRECKS:                                              # the fallen ones: eyes dimming, sparks from a torn joint
    for p_ in (e1, e2):
        q = P(p_); rr = max(1.0, v.px(0.16, p_))
        ad.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=(200, 30, 30)); gd.ellipse([q[0] - rr * 3, q[1] - rr * 3, q[0] + rr * 3, q[1] + rr * 3], fill=(150, 10, 16))
    q = P(sp); rs = random.Random(int(sp[0] * 10))
    for _ in range(10):
        t = rs.uniform(math.pi * 1.1, math.pi * 1.9); L = v.px(rs.uniform(0.6, 2.0), sp)
        v.tube([q, (q[0] + L * math.cos(t), q[1] + L * math.sin(t))], (255, 90, 60), 0.8, 3, 0.6)
for sx_, sy_, sz_, ss_ in SHIPS:
    for px_ in (-8, 8):
        q = P((sx_ + px_ * ss_, sy_ - 2.1 * ss_, sz_ - 4.5 * ss_)); rr = v.px(3.0 * ss_, (sx_, sy_, sz_))
        gd.ellipse([q[0] - rr, q[1] - rr * 0.35, q[0] + rr, q[1] + rr * 0.45], fill=(255, 70, 40))
rx = random.Random(77)
for ex, ez, sz in (((-60, 30, 1.0), (20, 50, 1.3), (95, 20, 0.9), (-130, 15, 0.8)) if EXPLOSIONS else ()):   # explosions in the city
    c_ = (ex, 296, ez); q = P(c_); R = v.px(14 * sz, c_)
    hd.ellipse([q[0] - R * 3, q[1] - R * 3, q[0] + R * 3, q[1] + R * 3], fill=(150, 30, 20))
    ball = [(q[0] + R * (0.75 + 0.35 * rx.random()) * math.cos(t), q[1] + R * (0.75 + 0.35 * rx.random()) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18)]
    gd.polygon(ball, fill=(190, 34, 22)); ad.polygon(ball, fill=(200, 36, 28))
    core = [(q[0] + R * 0.45 * math.cos(t), q[1] + R * 0.45 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18)]
    ad.polygon(core, fill=(255, 110, 90)); gd.polygon(core, fill=(220, 60, 40))
    for _ in range(9):                                                 # debris thrown out
        t = rx.uniform(math.pi * 1.05, math.pi * 1.95); L = R * rx.uniform(1.3, 2.4)
        v.tube([(q[0] + R * 0.8 * math.cos(t), q[1] + R * 0.8 * math.sin(t)), (q[0] + L * math.cos(t), q[1] + L * math.sin(t))], (255, 60, 50), 1.2, 4, 0.6)
beams = Image.new('RGB', (WS, HS)); bd = ImageDraw.Draw(beams)
q = [P(G(-0.6, -1, -1)), P(G(0.6, -1, -1)), P((GX + 26, GY - 60, 0)), P((GX - 14, GY - 60, 0))]
bd.polygon(q, fill=(90, 34, 30))
gq = P(G(0, -1.1, -1.5)); rr = v.px(0.9 * GS, G(0, 0, 0)); gd.ellipse([gq[0] - rr, gq[1] - rr, gq[0] + rr, gq[1] + rr], fill=WHITE)
q = [P(T(12, -4, 4)), P(T(12, -4, 6)), P((TX + 70, TY - 60, 0)), P((TX + 40, TY - 60, 0))]
bd.polygon(q, fill=(70, 26, 26))
for sx_, ang in ((-190, 0.42), (-95, 0.12), (-10, -0.3), (70, 0.05), (165, -0.22)):   # searchlights sweeping up from the city
    b0 = P((sx_, 300, 4)); b1 = P((sx_ + math.tan(ang) * 260, 300, 260))
    w0, w1 = 1.5 * S, v.px(7, (sx_, 300, 0))
    bd.polygon([(b0[0] - w0, b0[1]), (b0[0] + w0, b0[1]), (b1[0] + w1, b1[1]), (b1[0] - w1, b1[1])], fill=(140, 36, 44))
    bd.line([b0, b1], fill=(200, 70, 70), width=3 * S)
out = v.render(halo=60)
out = ImageChops.add(out, beams.filter(ImageFilter.GaussianBlur(14 * S)))
od = ImageDraw.Draw(out); rg = Image.new('RGB', out.size); rgd_ = ImageDraw.Draw(rg)
x, y, z, k = EYES[NEAREST]                                             # the reticle on the nearest one's eyes
q = P((x, y, z)); R = v.px(1.5, (x, y, z))
for dd, w_ in ((od, 3), (rgd_, 9)):
    dd.line([(q[0] + R * math.cos(t), q[1] + R * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60)], fill=RED if dd is od else dim(RED, 0.8), width=w_ * S)
    for qx, qy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        c0 = (q[0] + qx * R * 1.4, q[1] + qy * R * 1.4)
        dd.line([(c0[0], c0[1] - qy * R * 0.35), c0, (c0[0] - qx * R * 0.35, c0[1])], fill=RED if dd is od else dim(RED, 0.8), width=w_ * S)
    dd.line([(q[0] - R * 1.8, q[1]), (q[0] - R * 0.6, q[1])], fill=dim(RED, 0.8), width=w_ * S // 2); dd.line([(q[0] + R * 0.6, q[1]), (q[0] + R * 1.8, q[1])], fill=dim(RED, 0.8), width=w_ * S // 2)
out = ImageChops.add(out, rg.filter(ImageFilter.GaussianBlur(4 * S)))
out = ImageChops.add(out, rg.filter(ImageFilter.GaussianBlur(12 * S)))
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('MACHINE SUPREMACY', 'LexendZetta%5Bwght%5D.ttf', 74, 92, 'stripe'); TKW = {'spacing': 4, 'variation': [800]}
# The tall picture's title on two lines (one line ran off both edges in this wide font).
s1, a1, h1 = g['title']('MACHINE', *TARGS[1:3], 60, *TARGS[4:], **TKW)
s2, a2, h2 = g['title']('SUPREMACY', *TARGS[1:3], 150, *TARGS[4:], **TKW)
s, al, sh = np.maximum(s1, s2), np.maximum(a1, a2), np.maximum(h1, h2)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_MS.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW), lines=['MACHINE', 'SUPREMACY'])
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.15 + 0.85 * np.clip((xs_ - 1150) / 750, 0, 1)) ** 1.6
    w['finish'](sa, (S_, A_, SH_ * 0), 'MS')
