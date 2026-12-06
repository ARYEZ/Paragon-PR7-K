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

CAM, TARGET = (0.0, -16.0, 8.0), (0.0, 30.0, 10.0)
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
WT = [(-19.0, 22.0), (17.0, 20.0)] if MODE == 'tall' else [(-24.0, 16.0), (24.0, 16.0), (-40.0, 26.0), (40.0, 26.0)]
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

# ---- the church: a New England meeting house, a portico of columns, one tall white steeple with a clock ----
FY, HW, WALLZ, RIDGE = 30.0, 10.0, 10.0, 15.0
v.box(0, -HW, HW, FY, FY + 26, 0, WALLZ, fill=(11, 2, 6))
v.face(0, [(-HW, FY, WALLZ), (HW, FY, WALLZ), (0, FY, RIDGE)], (0, -1, 0), fill=(12, 3, 7))
for sd in (-1, 1):
    v.face(0, [(sd * HW, FY, WALLZ), (0, FY, RIDGE), (0, FY + 26, RIDGE), (sd * HW, FY + 26, WALLZ)], (sd, 0, 2.0), fill=(13, 3, 7))
TX, TY0, TY1 = 3.0, FY + 1.0, FY + 7.0                     # the steeple, rising from the roof's front
v.box(0, -TX, TX, TY0, TY1, RIDGE - 2, 21.0, fill=(13, 3, 8))
v.box(0, -TX - 0.3, TX + 0.3, TY0 - 0.3, TY1 + 0.3, 21.0, 21.5, fill=(15, 4, 9))
v.box(0, -2.4, 2.4, TY0 + 0.6, TY1 - 0.6, 21.5, 25.0, fill=(13, 3, 8))           # the belfry
v.box(0, -2.7, 2.7, TY0 + 0.3, TY1 - 0.3, 25.0, 25.5, fill=(15, 4, 9))
SCN = np.array((0.0, (TY0 + TY1) / 2, 25.5))
v.cyl(0, SCN, SCN + (0, 0, 3.0), 1.7, n=8, fill=(14, 3, 8))                     # the lantern
for k in range(8):                                         # the spire
    a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
    v.face(0, [SCN + (1.7 * math.cos(a0), 1.7 * math.sin(a0), 3.0), SCN + (1.7 * math.cos(a1), 1.7 * math.sin(a1), 3.0), SCN + (0, 0, 13.5)], None, seams=False, fill=(15, 4, 9))
PY = FY - 3.2                                              # the portico: a pediment on four columns
v.box(0, -5.4, 5.4, PY - 0.2, FY, 8.6, 9.3, fill=(15, 4, 9))
v.face(0, [(-5.6, PY - 0.25, 9.3), (5.6, PY - 0.25, 9.3), (0, PY - 0.25, 12.4)], (0, -1, 0), fill=(14, 3, 8))
for sd in (-1, 1):
    v.face(0, [(sd * 5.6, PY - 0.25, 9.3), (0, PY - 0.25, 12.4), (0, FY, 12.4), (sd * 5.6, FY, 9.3)], (sd, 0, 1.8), fill=(15, 4, 9))
for x in (-4.4, -1.5, 1.5, 4.4):
    v.cyl(1, (x, PY + 0.6, 0.6), (x, PY + 0.6, 8.6), 0.42, n=10, fill=(20, 7, 10))
v.box(0, -6.0, 6.0, PY - 0.6, FY, 0, 0.6, fill=(14, 4, 8))                       # its steps
v.render_faces(); ad, gd = v.ad, v.gd
for x in (-4.4, -1.5, 1.5, 4.4):                           # the columns lit pale, as white paint at night
    for xo in (-0.36, 0.36):
        v.line3d((x + xo, PY + 0.2, 0.6), (x + xo, PY + 0.2, 8.6), mix(PINK, WHITE, 0.45), 1.2, 5, steps=6)
fy = FY - 0.05
def win(x, z0, z1, w=0.8):                                 # a tall many-paned window, warm light behind
    q = [P((x - w, fy, z0)), P((x + w, fy, z0)), P((x + w, fy, z1)), P((x - w, fy, z1))]
    ad.polygon(q, fill=(110, 40, 26)); gd.polygon(q, fill=(70, 20, 10)); v.tube(q + [q[0]], mix(PINK, WHITE, 0.4), 1.1, 4)
    v.tube([P((x, fy, z0)), P((x, fy, z1))], (30, 6, 8), 0.8, 0)
    for zz in np.linspace(z0, z1, 5)[1:-1]: v.tube([P((x - w, fy, zz)), P((x + w, fy, zz))], (30, 6, 8), 0.8, 0)
for x in (-7.2, 7.2):
    win(x, 1.5, 4.6); win(x, 6.0, 8.8)
win(0, 1.0, 5.6, 1.1)                                      # the door's fanlight panel, through the columns
for x in (-2.9, 2.9): win(x, 2.0, 7.0, 0.6)
v.tube([P((-HW, fy, 0)), P((-HW, fy, WALLZ)), P((0, fy, RIDGE)), P((HW, fy, WALLZ)), P((HW, fy, 0))], ORANGE, 1.8, 8)
v.tube([P((-5.6, PY - 0.3, 9.3)), P((0, PY - 0.3, 12.4)), P((5.6, PY - 0.3, 9.3)), P((-5.6, PY - 0.3, 9.3))], mix(ORANGE, WHITE, 0.25), 1.6, 7)
v.tube([P((-5.4, PY - 0.25, 8.6)), P((5.4, PY - 0.25, 8.6))], mix(ORANGE, WHITE, 0.25), 1.4, 6)
ty = TY0 - 0.32                                            # the steeple's lit edges, arched belfry openings, the clock
v.tube([P((-TX, ty, RIDGE + 1.3)), P((-TX, ty, 21)), P((TX, ty, 21)), P((TX, ty, RIDGE + 1.3))], mix(PINK, WHITE, 0.35), 1.4, 6)
for x in (-1.1, 1.1):
    q = [P((x - 0.6, TY0 + 0.55, 21.9)), P((x - 0.6, TY0 + 0.55, 24.0)), P((x, TY0 + 0.55, 24.5)), P((x + 0.6, TY0 + 0.55, 24.0)), P((x + 0.6, TY0 + 0.55, 21.9))]
    ad.polygon(q, fill=(4, 0, 2)); v.tube(q, mix(PINK, WHITE, 0.35), 1.2, 5)
cc = np.array((0.0, ty - 0.02, 18.2)); cr = 1.5
ad.polygon([P(cc + (cr * math.cos(t), 0, cr * math.sin(t))) for t in np.linspace(0, 6.28, 40)], fill=(150, 70, 50))
v.tube([P(cc + (cr * math.cos(t), 0, cr * math.sin(t))) for t in np.linspace(0, 6.28, 40)], ORANGE, 1.6, 7)
for k in range(12):
    t = 2 * math.pi * k / 12; ad.line([P(cc + (cr * 0.8 * math.cos(t), 0, cr * 0.8 * math.sin(t))), P(cc + (cr * 0.92 * math.cos(t), 0, cr * 0.92 * math.sin(t)))], fill=(30, 6, 8), width=max(1, int(S)))
ad.line([P(cc), P(cc + (0, 0, cr * 0.7))], fill=(20, 4, 6), width=2 * S); ad.line([P(cc), P(cc + (cr * 0.5, 0, -cr * 0.2))], fill=(20, 4, 6), width=2 * S)
for k in range(8):
    a = 2 * math.pi * k / 8
    v.tube([P(SCN + (1.7 * math.cos(a), 1.7 * math.sin(a), 3.0)), P(SCN + (0, 0, 13.5))], dim(mix(PINK, WHITE, 0.35), 0.5), 1.0, 3)
v.tube([P(SCN + (-1.7, -0.6, 0)), P(SCN + (-1.7, -0.6, 3.0))], mix(PINK, WHITE, 0.3), 1.0, 3); v.tube([P(SCN + (1.7, -0.6, 0)), P(SCN + (1.7, -0.6, 3.0))], mix(PINK, WHITE, 0.3), 1.0, 3)
vq = P(SCN + (0, 0, 13.5)); v.tube([vq, (vq[0], vq[1] - 22 * S)], ORANGE, 1.4, 5); v.tube([(vq[0] - 9 * S, vq[1] - 14 * S), (vq[0] + 9 * S, vq[1] - 14 * S)], ORANGE, 1.2, 4)   # the weathervane
for sd in (-1, 1):                                         # the banners on the front: a stark winged emblem
    x0 = sd * 8.9; bz0, bz1 = 1.0, 9.6
    q = [P((x0 - 0.9, FY - 0.1, bz1)), P((x0 + 0.9, FY - 0.1, bz1)), P((x0 + 0.9, FY - 0.1, bz0 + 0.8)), P((x0, FY - 0.1, bz0)), P((x0 - 0.9, FY - 0.1, bz0 + 0.8))]
    ad.polygon(q, fill=(70, 7, 16)); gd.polygon(q, fill=(30, 2, 6)); v.tube(q + [q[0]], RED, 1.6, 7)
    ec = np.array((x0, FY - 0.12, 7.0)); e = lambda dx, dz: P(ec + (dx, 0, dz))
    v.tube([e(0, 1.0), e(0, -1.6)], ORANGE, 1.4, 5)
    for s2 in (-1, 1):
        v.tube([e(0, 0.3), e(s2 * 0.8, 0.8), e(s2 * 0.75, 0.3), e(s2 * 0.6, 0.2), e(s2 * 0.7, -0.1), e(s2 * 0.45, -0.25), e(0, -0.5)], ORANGE, 1.1, 4)

# the wall: high and plain down the left of the square, floodlights along its top
WX = -15.5
WY0 = -6.0 if MODE == 'tall' else 8.0                     # the wide one's wall starts clear of its title
v.box(0, WX - 0.8, WX, WY0, FY + 6, 0, 7.0, fill=(12, 3, 7))
v.render_faces(); ad, gd = v.ad, v.gd
v.tube([P((WX, WY0, 7.0)), P((WX, FY + 6, 7.0))], dim(ORANGE, 0.8), 1.6, 7)
for yy in np.arange(WY0, FY + 6, 2.2):                    # its stone courses
    v.tube([P((WX + 0.01, yy, 0)), P((WX + 0.01, yy, 7.0))], dim(RED, 0.3), 0.9, 2)
for zz in (1.75, 3.5, 5.25): v.tube([P((WX + 0.01, WY0, zz)), P((WX + 0.01, FY + 6, zz))], dim(RED, 0.3), 0.9, 2)
for yy in np.arange(WY0 + 4.0, FY + 6, 7.0):
    b = np.array((WX - 0.4, yy, 7.0)); v.tube([P(b), P(b + (0, 0, 1.6)), P(b + (0.8, 0, 1.8))], dim(WHITE, 0.6), 1.2, 3)
    q = P(b + (0.85, 0, 1.75)); r_ = max(2 * S, v.px(0.2, b)); ad.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=(255, 215, 195))
    fl = Image.new('L', (WS, HS)); ImageDraw.Draw(fl).polygon([q, P((WX + 4.5, yy - 1.5, 0)), P((WX + 4.5, yy + 1.5, 0))], fill=30)
    v.art = ImageChops.add(v.art, Image.merge('RGB', [fl.filter(ImageFilter.GaussianBlur(8 * S)).point(lambda c, m=m: int(c * m)) for m in (1.0, 0.5, 0.45)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad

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
sx, sy = WT[0]; s3 = np.array((sx + 0.9, sy - 1.7, LZ)); pc = np.array((-2.5, 15.0, 0.0)); prr = 3.4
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
def robed(base, col):                                      # a robed, hooded figure (plain: no bonnet)
    q = P(base); s_ = v.px(1.0, base)
    X = lambda dx, dy: (q[0] + dx * s_, q[1] - dy * s_)
    lit = math.hypot(base[0] - SPOT[0][0], (base[1] - SPOT[0][1]) / 0.8) < SPOT[1]
    robe = [X(-0.42, 0), X(-0.3, 0.9), X(-0.24, 1.3), X(-0.2, 1.62), X(-0.08, 1.74), X(0.08, 1.74), X(0.2, 1.62), X(0.24, 1.3), X(0.3, 0.9), X(0.42, 0)]
    ad.polygon(robe, fill=(140, 30, 34) if lit else (80, 10, 18)); gd.polygon(robe, fill=(30, 2, 6))
    w_ = max(1, int(S * min(1.4, 0.4 + s_ / (34 * S))))
    ad.line(robe + [robe[0]], fill=mix(col, WHITE, 0.3) if lit else col, width=w_)
    ad.line([X(-0.13, 1.5), X(0, 1.42), X(0.13, 1.5)], fill=(20, 2, 4), width=w_)     # the hood's shadowed face
    ad.line([X(0, 0.1), X(0, 1.1)], fill=dim(col, 0.5), width=w_)
FORM = [(x, y) for y in np.arange(8.0, 22.1, 1.75) for x in np.arange(-6.0, 6.01, 1.5)]   # a perfect block, rows on rows
GUARDS = [(-7.8, y) for y in np.arange(7.0, 23.5, 2.2)] + [(7.8, y) for y in np.arange(7.0, 23.5, 2.2)] + [(x, 23.6) for x in np.arange(-6.0, 6.1, 2.0)] + [(x, 6.0) for x in np.arange(-6.0, 6.1, 2.0)]
ALL = [(y, x, 'r') for x, y in FORM] + [(y, x, 'g') for x, y in GUARDS]
for y, x, kind in sorted(ALL, key=lambda t: -t[0]):
    if kind == 'r': robed((x, y, 0), dim(mix(PINK, RED, 0.4), 0.95))
    else: soldier((x, y, 0), 1.15, dim(v.neon(P((x, y, 0))[0]), 0.8))
for x in (-2.8, 2.8): soldier((x, FY - 4.5, 0), 1.35, ORANGE)
for x, y in ((-7.8, 5.0), (7.8, 5.0), (-7.8, 24.6), (7.8, 24.6)):   # braziers at the formation's corners
    b3 = np.array((x, y, 0)); top3 = b3 + (0, 0, 1.5)
    v.tube([P(b3), P(top3)], dim(ORANGE, 0.7), 1.2, 3)
    r_ = v.px(0.3, top3); q = P(top3)
    ad.chord([q[0] - r_, q[1] - r_ * 0.6, q[0] + r_, q[1] + r_ * 0.6], 0, 180, fill=(20, 5, 6)); v.tube([(q[0] - r_, q[1]), (q[0] + r_, q[1])], ORANGE, 1.2, 4)
    fl = [(q[0] - r_ * 0.7, q[1]), (q[0] - r_ * 0.3, q[1] - r_ * 1.4), (q[0], q[1] - r_ * 0.9), (q[0] + r_ * 0.2, q[1] - r_ * 2.0), (q[0] + r_ * 0.5, q[1] - r_ * 0.8), (q[0] + r_ * 0.7, q[1])]
    ad.polygon(fl, fill=(255, 112, 60)); gd.ellipse([q[0] - r_ * 2.0, q[1] - r_ * 2.4, q[0] + r_ * 2.0, q[1] + r_ * 0.8], fill=(150, 40, 20))

# black vans parked at the square's right edge, headlights on
def van(x, y, facing):
    v.box(2, x - 1.1, x + 1.1, y - 2.6, y + 2.2, 0.35, 2.5, fill=(8, 1, 4))
    v.box(2, x - 1.05, x + 1.05, y - 3.6, y - 2.6, 0.35, 1.5, fill=(9, 1, 5))
for x, y in ((12.0, 17.0), (12.4, 23.5)): van(x, y, -1)
v.render_faces(); ad, gd = v.ad, v.gd
for x, y in ((12.0, 17.0), (12.4, 23.5)):
    ws = [P((x - 1.0, y - 2.62, 1.6)), P((x + 1.0, y - 2.62, 1.6)), P((x + 1.0, y - 2.62, 2.3)), P((x - 1.0, y - 2.62, 2.3))]
    ad.polygon(ws, fill=(26, 6, 10))
    for dx in (-0.75, 0.75):
        q = P((x + dx, y - 3.62, 0.95)); r_ = max(2 * S, v.px(0.17, (x, y - 3.6, 1)))
        ad.ellipse([q[0] - r_, q[1] - r_ * 0.7, q[0] + r_, q[1] + r_ * 0.7], fill=(255, 225, 205)); gd.ellipse([q[0] - r_ * 4, q[1] - r_ * 3, q[0] + r_ * 4, q[1] + r_ * 3], fill=(170, 70, 50))
    hl = Image.new('L', (WS, HS)); ImageDraw.Draw(hl).polygon([P((x - 0.8, y - 3.65, 0.9)), P((x + 0.8, y - 3.65, 0.9)), P((x + 2.5, y - 11, 0)), P((x - 3.5, y - 11, 0))], fill=40)
    v.art = ImageChops.add(v.art, Image.merge('RGB', [hl.filter(ImageFilter.GaussianBlur(10 * S)).point(lambda c, m=m: int(c * m)) for m in (1.0, 0.6, 0.55)])); v.ad = ImageDraw.Draw(v.art); ad = v.ad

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
