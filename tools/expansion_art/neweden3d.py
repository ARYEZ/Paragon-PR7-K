# NEW EDEN's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (the church plus the regime: a cathedral front with a great rose window over a square, tall
# banners with a winged emblem, watchtowers whose searchlights cross the night, ranks of soldiers, guards at the door,
# barbed wire across the front), now built in depth (neon3d.py): behind the wire at the square's edge, the cathedral's
# two towers and spires, its gable, the rose window and three pointed doors, banners hung down the towers, watchtowers
# on legs at either side sweeping the sky, soldiers drawn up in ranks on the paving. Generic: no real regime's symbols,
# and nothing of the show's.
#
#   python3 -I tools/expansion_art/neweden3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -16.0, 3.4), (0.0, 30.0, 12.5)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 860, 550, 760)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 560, 2130, 330, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
for y in range(HS): ad.line([(0, y), (WS, y)], fill=mix((4, 0, 4), (40, 6, 16), (y / HS) ** 1.6))

# ---- the night sky: a pale moon behind the spires, low cloud lit from below by the searchlights ----
mq = (930 * S, 380 * S) if MODE == 'tall' else (2700 * S, 95 * S); mr = 30 * S   # placed on the picture: clear of the title and spires
ad.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=(150, 90, 84)); ad.ellipse([mq[0] - mr * 0.75 + mr * 0.5, mq[1] - mr * 0.9, mq[0] + mr * 1.1 + mr * 0.5, mq[1] + mr * 0.9], fill=(8, 1, 6))
hd.ellipse([mq[0] - mr * 3, mq[1] - mr * 3, mq[0] + mr * 3, mq[1] + mr * 3], fill=(40, 16, 20))
cl = Image.new('L', (WS, HS)); cld = ImageDraw.Draw(cl); rcl = random.Random(6)
for _ in range(26 if MODE == 'tall' else 46):
    x = rcl.uniform(-70, 70); y = rcl.uniform(70, 160); z = rcl.uniform(40, 60); q = P((x, y, z)); w_ = v.px(rcl.uniform(8, 18), (x, y, z))
    cld.ellipse([q[0] - w_, q[1] - w_ * 0.16, q[0] + w_, q[1] + w_ * 0.16], fill=rcl.randint(20, 44))
cl = cl.filter(ImageFilter.GaussianBlur(9 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [cl.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.3, 0.36)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad

# ---- the searchlights: beams from the watchtowers crossing the sky (drawn first, the buildings in front) ----
WT = [(-17.0, 20.0), (17.0, 20.0)] if MODE == 'tall' else [(-24.0, 16.0), (24.0, 16.0), (-40.0, 26.0), (40.0, 26.0)]
LZ = 15.6
beams = Image.new('L', (WS, HS)); bd = ImageDraw.Draw(beams); cores = Image.new('L', (WS, HS)); cd_ = ImageDraw.Draw(cores)
for k, (x, y) in enumerate(WT):
    for a in ((0.55, 0.95) if x < 0 else (-0.55, -0.95)):
        src3 = np.array((x - np.sign(x) * 0.9, y - 0.9, LZ)); d = np.array((math.sin(a) * 0.9, 0.5, math.cos(a)))
        far = src3 + d / np.linalg.norm(d) * 90; sp = np.cross(d, (0, 1.0, 0)); sp /= np.linalg.norm(sp)
        q0, q1, q2 = P(src3), P(far + sp * 7), P(far - sp * 7)
        bd.polygon([q0, q1, q2], fill=90); cd_.polygon([q0, P(far + sp * 1.8), P(far - sp * 1.8)], fill=80)
beams = beams.filter(ImageFilter.GaussianBlur(16 * S)); cores = cores.filter(ImageFilter.GaussianBlur(3 * S))
v.halo = ImageChops.add(v.halo, Image.merge('RGB', [beams.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.3, 0.32)])); v.hd = ImageDraw.Draw(v.halo); hd = v.hd
v.art = ImageChops.add(v.art, Image.merge('RGB', [cores.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.42, 0.38)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad

# ---- the cathedral ----
FY, HW, WALLZ, GABLE = 30.0, 9.0, 15.0, 22.5                # its front, half width between the towers, the walls, the gable's peak
v.box(0, -HW, HW, FY, FY + 30, 0, WALLZ, fill=(11, 2, 6))  # the nave
v.face(0, [(-HW, FY, WALLZ), (HW, FY, WALLZ), (0, FY, GABLE)], (0, -1, 0), fill=(11, 2, 6))   # the gable
for sd in (-1, 1):                                         # the nave's roof
    v.face(0, [(sd * HW, FY, WALLZ), (0, FY, GABLE), (0, FY + 30, GABLE), (sd * HW, FY + 30, WALLZ)], (sd, 0, 1.2), fill=(13, 3, 7))
TW = 2.6
for sd in (-1, 1):                                         # two towers, their spires
    x0 = sd * (HW + TW)
    v.box(0, x0 - TW, x0 + TW, FY - 0.8, FY + 5, 0, 25.0, fill=(12, 3, 7))
    v.box(0, x0 - TW - 0.3, x0 + TW + 0.3, FY - 1.1, FY + 5.3, 25.0, 25.8, fill=(14, 3, 8))
    for k in range(4):
        a0, a1 = math.pi / 2 * k + math.pi / 4, math.pi / 2 * (k + 1) + math.pi / 4
        p0 = (x0 + TW * 1.3 * math.cos(a0), FY + 2.1 + TW * 1.3 * math.sin(a0), 25.8); p1 = (x0 + TW * 1.3 * math.cos(a1), FY + 2.1 + TW * 1.3 * math.sin(a1), 25.8)
        v.face(0, [p0, p1, (x0, FY + 2.1, 36.0)], None, fill=(14, 3, 8))
v.render_faces(); ad, gd = v.ad, v.gd
RC = np.array((0.0, FY - 0.05, 14.9)); RR = 3.6              # the rose window, glowing from inside
def ring(r, n=64): return [P(RC + (r * math.cos(t), 0, r * math.sin(t))) for t in np.linspace(0, 2 * math.pi, n)]
ad.polygon(ring(RR), fill=(60, 12, 26)); hd.polygon(ring(RR * 1.5), fill=(90, 26, 34))
v.tube(ring(RR), ORANGE, 2.2, 10); v.tube(ring(RR * 0.36, 32), PINK, 1.8, 8)
for k in range(12):
    a = k * math.pi / 6
    v.tube([P(RC + (RR * 0.36 * math.cos(a), 0, RR * 0.36 * math.sin(a))), P(RC + (RR * math.cos(a), 0, RR * math.sin(a)))], v.neon(P(RC + (math.cos(a), 0, 0))[0]), 1.4, 6)
    cc = RC + (RR * 0.7 * math.cos(a + math.pi / 12), 0, RR * 0.7 * math.sin(a + math.pi / 12))
    v.tube([P(cc + (0.42 * math.cos(t), 0, 0.42 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 18)], dim(PINK, 0.7), 1.1, 4)
for x in (-5.6, 0.0, 5.6):                                 # the three pointed doors, warm light behind them
    w = 1.7 if x else 2.2; h = 5.2 if x else 6.6
    q = [P((x - w, FY - 0.05, 0)), P((x - w, FY - 0.05, h)), P((x, FY - 0.05, h + w * 1.2)), P((x + w, FY - 0.05, h)), P((x + w, FY - 0.05, 0))]
    ad.polygon(q, fill=(70, 22, 18)); v.tube(q, dim(PINK, 0.85), 1.8, 8)
    for k in range(3): v.tube([P((x - w + 0.5 * (k + 1) * w * 2 / 4 * 2 - (w if False else 0), FY - 0.06, 0)), P((x - w + 0.5 * (k + 1) * w * 2 / 4 * 2, FY - 0.06, h))], dim(ORANGE, 0.3), 0.8, 2)
BZ = 9.6                                                   # a balcony over the main door, drapes hung either side
bq = lambda x, y, z: P((x, y, z))
top_ = [bq(-3.4, FY - 1.8, BZ + 0.5), bq(3.4, FY - 1.8, BZ + 0.5), bq(3.4, FY - 0.05, BZ + 0.5), bq(-3.4, FY - 0.05, BZ + 0.5)]
front_ = [bq(-3.4, FY - 1.8, BZ), bq(3.4, FY - 1.8, BZ), bq(3.4, FY - 1.8, BZ + 0.5), bq(-3.4, FY - 1.8, BZ + 0.5)]
ad.polygon(top_, fill=(16, 4, 9)); ad.polygon(front_, fill=(13, 3, 7)); gd.polygon(front_, fill=(0, 0, 0))
v.tube(front_ + [front_[0]], ORANGE, 1.6, 7)
v.tube([bq(-3.4, FY - 1.8, BZ + 1.6), bq(3.4, FY - 1.8, BZ + 1.6)], ORANGE, 1.4, 6)
for xx in np.arange(-3.4, 3.41, 0.85): v.tube([bq(xx, FY - 1.8, BZ + 0.5), bq(xx, FY - 1.8, BZ + 1.6)], dim(ORANGE, 0.75), 1.1, 4)
for sd in (-1, 1):
    x0 = sd * 3.0; q = [bq(x0 - 0.7, FY - 1.85, BZ), bq(x0 + 0.7, FY - 1.85, BZ), bq(x0 + 0.55, FY - 1.85, BZ - 4.2), bq(x0, FY - 1.85, BZ - 4.8), bq(x0 - 0.55, FY - 1.85, BZ - 4.2)]
    ad.polygon(q, fill=(80, 8, 18)); gd.polygon(q, fill=(30, 2, 6)); v.tube(q + [q[0]], RED, 1.4, 6)
for sd in (-1, 1):                                         # lit edges: the gable, the towers, the spires
    x0 = sd * (HW + TW)
    v.tube([P((x0 - TW, FY - 0.82, 0)), P((x0 - TW, FY - 0.82, 25)), P((x0 + TW, FY - 0.82, 25)), P((x0 + TW, FY - 0.82, 0))], dim(ORANGE, 0.8), 1.8, 8)
    for zz in (8.0, 16.0):                                 # tall lancet windows up the towers
        q = [P((x0 - 0.7, FY - 0.83, zz - 3.0)), P((x0 - 0.7, FY - 0.83, zz)), P((x0, FY - 0.83, zz + 0.9)), P((x0 + 0.7, FY - 0.83, zz)), P((x0 + 0.7, FY - 0.83, zz - 3.0))]
        ad.polygon(q, fill=(55, 14, 20))
    v.tube([P((x0 - TW * 0.92, FY + 0.2, 25.8)), P((x0, FY + 2.1, 36)), P((x0 + TW * 0.92, FY + 0.2, 25.8))], dim(ORANGE, 0.75), 1.6, 7)
    cq = P((x0, FY + 2.1, 36.6)); v.tube([(cq[0], cq[1] + 6 * S), (cq[0], cq[1] - 14 * S)], ORANGE, 1.4, 5); v.tube([(cq[0] - 6 * S, cq[1] - 6 * S), (cq[0] + 6 * S, cq[1] - 6 * S)], ORANGE, 1.4, 5)
v.tube([P((-HW, FY - 0.06, WALLZ)), P((0, FY - 0.06, GABLE)), P((HW, FY - 0.06, WALLZ))], ORANGE, 2.0, 9)
for sd in (-1, 1):                                         # the banners down the towers: a stark winged emblem
    x0 = sd * (HW + TW); bz0, bz1 = 6.5, 22.0
    q = [P((x0 - 1.6, FY - 0.9, bz1)), P((x0 + 1.6, FY - 0.9, bz1)), P((x0 + 1.6, FY - 0.9, bz0 + 1.2)), P((x0, FY - 0.9, bz0)), P((x0 - 1.6, FY - 0.9, bz0 + 1.2))]
    ad.polygon(q, fill=(70, 7, 16)); gd.polygon(q, fill=(30, 2, 6)); v.tube(q + [q[0]], RED, 1.8, 8)
    ec = np.array((x0, FY - 0.92, 17.0)); e = lambda dx, dz: P(ec + (dx, 0, dz))
    v.tube([e(0, 1.6), e(0, -2.6)], ORANGE, 1.6, 6)
    for s2 in (-1, 1):
        v.tube([e(0, 0.4), e(s2 * 1.3, 1.2), e(s2 * 1.2, 0.5), e(s2 * 0.95, 0.3), e(s2 * 1.1, -0.2), e(s2 * 0.7, -0.4), e(0, -0.8)], ORANGE, 1.3, 5)
    v.tube([e(-0.5, 1.2), e(0, 1.8), e(0.5, 1.2)], ORANGE, 1.3, 5)

# ---- the square: paving, the watchtowers ----
for xg in np.arange(-36.0, 36.01, 2.4):
    v.line3d((xg, -8, 0), (xg, FY, 0), dim(GRIDC, 0.42), 1.0, 3, steps=24, dimGlow=0.35)
for yg in np.arange(-8.0, FY, 2.4):
    v.line3d((-36, yg, 0), (36, yg, 0), dim(GRIDC, 0.34), 1.0, 2, steps=24, dimGlow=0.3)
for x, y in sorted(WT, key=lambda p: -p[1]):               # a watchtower: four legs braced, a cabin, a roof
    for dx in (-1.2, 1.2):
        for dy in (-1.2, 1.2):
            v.rod(1, (x + dx * 1.6, y + dy * 1.6, 0), (x + dx, y + dy, 13.5), 0.14, fill=(10, 2, 5))
    v.box(1, x - 1.6, x + 1.6, y - 1.6, y + 1.6, 13.5, 16.2, fill=(12, 3, 7))
    for k in range(4):
        a0, a1 = math.pi / 2 * k + math.pi / 4, math.pi / 2 * (k + 1) + math.pi / 4
        v.face(1, [(x + 2.6 * math.cos(a0), y + 2.6 * math.sin(a0), 16.2), (x + 2.6 * math.cos(a1), y + 2.6 * math.sin(a1), 16.2), (x, y, 18.0)], None, fill=(13, 3, 7))
v.render_faces(); ad, gd = v.ad, v.gd
for x, y in WT:
    for zz in (3.5, 7.0, 10.5):                            # the bracing, lit
        v.tube([P((x - 1.5, y - 1.5, zz)), P((x + 1.4, y - 1.4, zz + 3.0))], dim(RED, 0.5), 1.0, 3)
        v.tube([P((x + 1.5, y - 1.5, zz)), P((x - 1.4, y - 1.4, zz + 3.0))], dim(RED, 0.5), 1.0, 3)
    v.tube([P((x - 1.6, y - 1.62, 13.5)), P((x - 1.6, y - 1.62, 16.2)), P((x + 1.6, y - 1.62, 16.2)), P((x + 1.6, y - 1.62, 13.5)), P((x - 1.6, y - 1.62, 13.5))], ORANGE, 1.6, 7)
    lq = P((x - np.sign(x) * 0.9, y - 1.7, LZ)); r_ = 5 * S
    ad.ellipse([lq[0] - r_, lq[1] - r_, lq[0] + r_, lq[1] + r_], fill=(255, 225, 205)); gd.ellipse([lq[0] - r_ * 3, lq[1] - r_ * 3, lq[0] + r_ * 3, lq[1] + r_ * 3], fill=(200, 80, 60))

# loudspeakers on poles round the square
for x, y in ((-9.5, 7.0), (9.5, 7.0), (-9.5, 19.0), (9.5, 19.0)):
    v.tube([P((x, y, 0)), P((x, y, 7.5))], dim(RED, 0.75), 1.4, 5)
    for sd in (-1, 1):                                     # two horns, facing across the square
        m3 = np.array((x, y, 7.2 + 0.0)); mouth = m3 + (-np.sign(x) * 1.3, -0.8 * sd, -0.3)
        nk = P(m3 + (-np.sign(x) * 0.2, -0.1 * sd, 0)); mo = P(mouth); r1, r2 = max(1.5 * S, v.px(0.12, m3)), v.px(0.55, mouth)
        dx, dy = mo[0] - nk[0], mo[1] - nk[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        q = [(nk[0] + nx * r1, nk[1] + ny * r1), (mo[0] + nx * r2, mo[1] + ny * r2), (mo[0] - nx * r2, mo[1] - ny * r2), (nk[0] - nx * r1, nk[1] - ny * r1)]
        ad.polygon(q, fill=(14, 3, 7)); gd.polygon(q, fill=(0, 0, 0)); v.tube(q + [q[0]], ORANGE, 1.2, 5)
        ad.ellipse([mo[0] - r2 * 0.4, mo[1] - r2, mo[0] + r2 * 0.4, mo[1] + r2], outline=mix(ORANGE, WHITE, 0.3), width=max(1, int(S)))

# one searchlight turned down onto the square, its pool among the ranks
sx, sy = WT[0]; s3 = np.array((sx + 0.9, sy - 1.7, LZ)); pc = np.array((-3.5, 11.0, 0.0)); prr = 3.6
pool = [P(pc + (prr * math.cos(t), prr * 0.8 * math.sin(t), 0)) for t in np.linspace(0, 2 * math.pi, 40)]
cone = Image.new('L', (WS, HS)); cdr = ImageDraw.Draw(cone); sq3 = P(s3)
cdr.polygon([sq3] + pool[5:16], fill=34); cdr.polygon([sq3] + pool[25:36], fill=34); cdr.polygon(pool, fill=110)
cone = cone.filter(ImageFilter.GaussianBlur(10 * S))
v.art = ImageChops.add(v.art, Image.merge('RGB', [cone.point(lambda c, m=m: int(c * m)) for m in (1.0, 0.55, 0.5)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad
SPOT = (pc, prr)

# ---- the soldiers, drawn up in ranks; guards at the door ----
def soldier(base, k, col):                                 # a soldier in a helmet, a rifle on the shoulder (2D, scaled for depth)
    q = P(base); s_ = v.px(1.0, base) * k
    X = lambda dx, dy: (q[0] + dx * s_, q[1] - dy * s_)
    lit = math.hypot(base[0] - SPOT[0][0], (base[1] - SPOT[0][1]) / 0.8) < SPOT[1]
    body = [X(-0.2, 0), X(-0.22, 0.75), X(-0.3, 0.8), X(-0.32, 1.38), X(-0.17, 1.52), X(0.17, 1.52), X(0.32, 1.38), X(0.3, 0.8), X(0.22, 0.75), X(0.2, 0)]
    fill = (120, 44, 40) if lit else (0, 0, 0)
    ad.polygon(body, fill=fill); gd.polygon(body, fill=(0, 0, 0))
    hb = [X(-0.33, 1.68), X(-0.22, 1.98), X(0.22, 1.98), X(0.33, 1.68)]   # the helmet with its brim
    ad.polygon(hb, fill=fill); ad.ellipse([X(-0.13, 1.68)[0], X(0, 1.7)[1], X(0.13, 1.68)[0], X(0, 1.5)[1]], fill=fill)
    w_ = max(1, int(S * min(1.6, 0.5 + s_ / (34 * S))))
    c2 = mix(col, WHITE, 0.4) if lit else col
    ad.line(body + [body[0]], fill=c2, width=w_); gd.line(body, fill=dim(col, 0.6), width=3 * w_)
    ad.line(hb + [hb[0]], fill=c2, width=w_); ad.line([X(-0.4, 1.67), X(0.4, 1.67)], fill=c2, width=w_)
    ad.line([X(0.22, 1.1), X(0.36, 2.35)], fill=mix(c2, WHITE, 0.25), width=w_ + 1); gd.line([X(0.22, 1.1), X(0.36, 2.35)], fill=dim(col, 0.5), width=3 * w_)
    ad.line([X(0.36, 2.35), X(0.38, 2.52)], fill=WHITE, width=max(1, w_ - 1))   # its bayonet
    ad.line([X(0, 0), X(0, 0.7)], fill=dim(c2, 0.8), width=w_)                  # legs, belt, arms
    ad.line([X(-0.3, 0.82), X(0.3, 0.82)], fill=dim(c2, 0.9), width=w_)
    ad.line([X(-0.25, 1.35), X(-0.24, 0.9)], fill=dim(c2, 0.7), width=w_); ad.line([X(0.25, 1.35), X(0.22, 1.1)], fill=dim(c2, 0.7), width=w_)
for row, yr in enumerate((22.0, 17.5, 13.0, 8.5, 4.0)):
    for i in range(-6, 7):
        x = i * 1.9 + (0.0 if row % 2 else 0.95)
        if abs(x) < 1.2: continue                          # an aisle up the middle to the door
        soldier((x, yr, 0), 1.15, dim(v.neon(P((x, yr, 0))[0]), 0.7 + 0.05 * row))
for x in (-2.8, 2.8): soldier((x, FY - 1.5, 0), 1.35, ORANGE)

for yb in np.arange(5.5, 28.0, 4.5):                       # braziers lining the aisle to the door
    for sd in (-1, 1):
        b3 = np.array((sd * 1.05, yb + 1.0, 0)); top3 = b3 + (0, 0, 1.5)
        v.tube([P(b3), P(top3)], dim(ORANGE, 0.7), 1.2, 3)
        r_ = v.px(0.24, top3); q = P(top3)
        ad.chord([q[0] - r_, q[1] - r_ * 0.6, q[0] + r_, q[1] + r_ * 0.6], 0, 180, fill=(20, 5, 6)); v.tube([(q[0] - r_, q[1]), (q[0] + r_, q[1])], ORANGE, 1.2, 4)
        fl = [(q[0] - r_ * 0.7, q[1]), (q[0] - r_ * 0.3, q[1] - r_ * 1.4), (q[0], q[1] - r_ * 0.9), (q[0] + r_ * 0.2, q[1] - r_ * 2.0), (q[0] + r_ * 0.5, q[1] - r_ * 0.8), (q[0] + r_ * 0.7, q[1])]
        ad.polygon(fl, fill=(255, 112, 60)); gd.ellipse([q[0] - r_ * 2.0, q[1] - r_ * 2.4, q[0] + r_ * 2.0, q[1] + r_ * 0.8], fill=(150, 40, 20))
        hd.ellipse([q[0] - r_ * 6, q[1] - r_ * 4, q[0] + r_ * 6, q[1] + r_ * 4], fill=(40, 12, 8))

# ---- barbed wire across the front ----
rw = random.Random(4)
for xp in np.arange(-24.0, 24.01, 3.0):
    v.tube([P((xp, -3.0, 0)), P((xp, -3.0, 2.2))], dim(RED, 0.8), 1.8, 5)
for zz in (0.6, 1.2, 1.8):
    pts = [P((x, -3.0, zz + 0.05 * math.sin(x))) for x in np.linspace(-24, 24, 60)]
    v.tube(pts, dim(ORANGE, 0.6), 1.2, 4)
    for x in np.arange(-24.0, 24.0, 0.7):
        q = P((x + rw.uniform(-0.1, 0.1), -3.0, zz + 0.05 * math.sin(x))); r_ = 4 * S
        ad.line([(q[0] - r_, q[1] - r_), (q[0] + r_, q[1] + r_)], fill=dim(ORANGE, 0.6), width=max(1, int(S))); ad.line([(q[0] - r_, q[1] + r_), (q[0] + r_, q[1] - r_)], fill=dim(ORANGE, 0.6), width=max(1, int(S)))
out = v.render()
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('NEW EDEN', 'SairaStencilOne-Regular.ttf', 128, 95, 'metal', spacing=10)   # the owner's choice of three
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_NE.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.3 + 0.7 * np.clip((xs_ - 900) / 900, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'NE')
