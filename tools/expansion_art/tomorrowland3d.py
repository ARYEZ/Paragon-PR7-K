# TOMORROWLAND's pictures in 3D (1.61.0, the owner's re-theme of NIGHTDRIVE toward the old optimistic retro-future
# rides of the early '80s): seen from a ride car on its track at dusk, the rails running into a city of tomorrow on
# the horizon (domes, needle towers with saucers, a big lattice dome), a monorail sweeping across on its pylons, the
# glass domes of a robot farm, a wheel-shaped colony turning in the summer sky. Our own design: no park's or ride's
# buildings, names or marks.
#
#   python3 -I tools/expansion_art/tomorrowland3d.py <fonts folder> <out folder> [tall|wide]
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

CAM, TARGET = (0.0, -2.0, 2.6), (0.0, 100.0, 6.0)            # the ride car's seat, looking a little up
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 760, 550, 720)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 460, 2130, 340, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
HZ = int(v.hz * S)
FAR = 150.0

# ---- the summer dusk sky, its stars ----
for y in range(HS):
    if y < HZ:
        t = (y / HZ) ** 1.8
        ad.line([(0, y), (WS, y)], fill=mix((10, 2, 14), (150, 40, 50), t) if t < 0.85 else mix((150, 40, 50), (230, 110, 60), (t - 0.85) / 0.15))
    else:
        t = min(1.0, (y - HZ) / (HS - HZ)); ad.line([(0, y), (WS, y)], fill=mix((30, 6, 12), (5, 1, 3), t ** 0.5))
rs = random.Random(7)
for _ in range(160 if MODE == 'tall' else 380):
    ad.point((rs.uniform(0, WS), rs.uniform(0, HZ * 0.5)), fill=dim(WHITE, rs.uniform(0.25, 0.7)))

# ---- the colony wheel in the sky ----
wc = np.array((-80.0 if MODE == 'tall' else -170.0, 330.0, 175.0)); WR = 44.0
tilt = math.radians(62)
def wheel(a, r):
    return wc + np.array((r * math.cos(a), r * math.sin(a) * math.cos(tilt) * 0.3, r * math.sin(a) * math.sin(tilt)))
for r_, col, wdt in ((WR, PINK, 2.4), (WR * 0.93, mix(PINK, ORANGE, 0.4), 1.2), (WR * 0.22, ORANGE, 1.6)):
    v.tube([P(wheel(a, r_)) for a in np.linspace(0, 2 * math.pi, 120)], col, wdt, 8)
for k in range(6):                                          # spokes
    a = k * math.pi / 3 + 0.3
    v.tube([P(wheel(a, WR * 0.22)), P(wheel(a, WR * 0.93))], dim(ORANGE, 0.8), 1.0, 4, dimGlow=0.5)
for k in range(24):                                         # its windows round the rim
    q = P(wheel(k * math.pi / 12, WR)); gd.ellipse([q[0] - 2 * S, q[1] - 2 * S, q[0] + 2 * S, q[1] + 2 * S], fill=ORANGE)
c0 = P(wc); rr = v.px(WR * 1.6, wc)
hd.ellipse([c0[0] - rr, c0[1] - rr * 0.8, c0[0] + rr, c0[1] + rr * 0.8], fill=(60, 14, 30))

def dome(c, r, rings=5, meridians=10, flat=0.4, warm=0.6):
    """A glass dome of light: a dark silhouette blocking what's behind, then its lattice as neon."""
    c = np.asarray(c, float)
    outline = [P(c + (r * math.cos(a), r * math.sin(a) * flat, 0)) for a in np.linspace(0, math.pi, 30)]
    prof = [P(c + (r * math.cos(a), 0, r * math.sin(a))) for a in np.linspace(0, math.pi, 30)]
    poly = prof + outline[::-1]
    ad.polygon(poly, fill=(22, 6, 12)); gd.polygon(poly, fill=(0, 0, 0))
    col = v.neon(P(c)[0])
    for i in range(1, rings):
        el = math.pi / 2 * i / rings; z = r * math.sin(el); rr_ = r * math.cos(el)
        v.tube([P(c + (rr_ * math.cos(a), -rr_ * math.sin(a) * flat, z)) for a in np.linspace(0, math.pi, 30)], col, 0.9, 4, dimGlow=0.55)
    for k in range(meridians + 1):
        a = math.pi * k / meridians
        v.tube([P(c + (r * math.cos(el) * math.cos(a), -r * math.cos(el) * math.sin(a) * flat, r * math.sin(el)))
                for el in np.linspace(0, math.pi / 2, 16)], col, 0.9, 4, dimGlow=0.55)
    v.tube(outline, mix(col, WHITE, 0.2), 1.4, 6)
    q = P(c + (0, 0, r * 0.35)); rr_ = v.px(r * 0.9, c)
    hd.ellipse([q[0] - rr_, q[1] - rr_ * 0.6, q[0] + rr_, q[1] + rr_ * 0.6], fill=tuple(int(x * warm * 0.5) for x in ORANGE))

# ---- the city of tomorrow on the horizon ----
rc = random.Random(23)
SPIRES = []; DOMES = []
x = -170.0 if MODE == 'tall' else -560.0
while x < (150 if MODE == 'tall' else 300):
    kind = rc.random(); yb = FAR + rc.uniform(-10, 30)
    if abs(x) < 40:
        x += 4; continue                                    # room for the big dome
    if kind < 0.25:                                         # a dome (drawn after the solid shapes)
        r_ = rc.uniform(5, 10); DOMES.append((x + r_, yb, r_)); x += 2 * r_ + rc.uniform(1, 4)
    elif kind < 0.62:                                       # a needle tower with a saucer
        h = rc.uniform(26, 58); v.cyl(1, (x, yb, 0), (x, yb, h), 0.9, n=8)
        v.cyl(1, (x, yb, h), (x, yb, h + 2.0), rc.uniform(4, 7), n=16)
        SPIRES.append((x, yb, h + 2.0)); x += rc.uniform(8, 14)
    else:                                                   # a stepped block
        w = rc.uniform(6, 12); h = rc.uniform(8, 20)
        v.box(1, x, x + w, yb, yb + w, 0, h); v.box(1, x + w * 0.2, x + w * 0.8, yb + w * 0.2, yb + w * 0.8, h, h * 1.5)
        x += w + rc.uniform(0.5, 2.5)
v.render_faces(); ad, gd = v.ad, v.gd
for (dx, dy, dr) in DOMES:
    dome((dx, dy, 0), dr, rings=4, meridians=8)
for (sx, sy, sz) in SPIRES:                                 # a beacon on each saucer
    q = P((sx, sy, sz + 2.5)); gd.ellipse([q[0] - 4 * S, q[1] - 4 * S, q[0] + 4 * S, q[1] + 4 * S], fill=RED)
    ad.ellipse([q[0] - 1.5 * S, q[1] - 1.5 * S, q[0] + 1.5 * S, q[1] + 1.5 * S], fill=mix(RED, WHITE, 0.5))

# ---- the big lattice dome in the middle ----
dc = np.array((0.0, FAR - 10.0, 0.0)); DR = 36.0
for i in range(1, 9):                                       # latitude rings
    el = math.pi / 2 * i / 9; z = DR * math.sin(el); r_ = DR * math.cos(el)
    v.tube([P(dc + (r_ * math.cos(a), r_ * math.sin(a) * 0.4, z)) for a in np.linspace(0, math.pi, 60)],
           v.neon(P(dc)[0]), 1.0, 5, dimGlow=0.6)
for k in range(17):                                         # meridians, crossing as a lattice
    a = math.pi * k / 16
    v.tube([P(dc + (DR * math.cos(el) * math.cos(a), DR * math.cos(el) * math.sin(a) * 0.4, DR * math.sin(el)))
            for el in np.linspace(0, math.pi / 2, 30)], v.neon(P(dc + (DR * math.cos(a), 0, 0))[0]), 1.0, 5, dimGlow=0.6)
q = P(dc + (0, 0, DR * 0.5)); rr = v.px(DR * 1.5, dc)
hd.ellipse([q[0] - rr, q[1] - rr * 0.6, q[0] + rr, q[1] + rr * 0.6], fill=(110, 36, 30))
v.tube([P(dc + (DR * math.cos(a), DR * math.sin(a) * 0.4, 0.2)) for a in np.linspace(0, math.pi, 60)], ORANGE, 2.0, 8)

# ---- the robot farm's glass domes, left ----
FARM = ((-36, 30, 3.6), (-26, 48, 5.5), (-12, 58, 3.2), (-16, 34, 4.0))   # far to near
for (fx, fy, fr) in sorted(FARM, key=lambda f: -f[1]):
    dome((fx, fy, 0), fr, rings=4, meridians=8, warm=1.0)
for j in range(7):                                          # the farm's crop rows, lit, running away
    xx = -40 + j * 3.2
    v.line3d((xx, 14, 0.05), (xx - 4, 70, 0.05), dim(mix(ORANGE, PINK, j / 6), 0.75), 0.9, 4, steps=20, dimGlow=0.45)

# ---- the monorail sweeping across on its pylons ----
def rail(t):                                                # a long S across the middle distance
    return np.array((8 + 110 * t, 40 + 60 * t, 9 + 2 * math.sin(t * math.pi)))
ts = np.linspace(0, 1, 80)
for t in np.linspace(0.05, 0.95, 6):                        # pylons
    p = rail(t); v.boxAlong(3, (p[0], p[1], 0), (p[0], p[1], p[2] - 0.8), 1.4, 1.4, up=(1, 0, 0))
for a_, b_ in zip(ts[:-1], ts[1:]):                          # the beam
    v.boxAlong(3, rail(a_), rail(b_), 1.6, 1.0)
v.render_faces(); ad, gd = v.ad, v.gd
v.tube([P(rail(t) + (0, 0, 0.5)) for t in ts], PINK, 1.4, 6)
# the train on it, its windows lit
t0, t1 = 0.08, 0.26
tr = [rail(t) for t in np.linspace(t0, t1, 24)]
top = [P(p + (0, 0, 3.4)) for p in tr]; bot = [P(p + (0, 0, 0.6)) for p in tr]
ad.polygon(top + bot[::-1], fill=(18, 6, 10))
v.tube(top, mix(PINK, WHITE, 0.25), 1.4, 6); v.tube(bot, ORANGE, 1.2, 5)
for k in range(2, 22, 2):
    a_, b_ = tr[k], tr[k + 1]
    qq = [P(a_ + (0, 0, 1.6)), P(b_ + (0, 0, 1.6)), P(b_ + (0, 0, 2.7)), P(a_ + (0, 0, 2.7))]
    ad.polygon(qq, fill=(255, 190, 120)); gd.polygon(qq, fill=(200, 110, 50))
nose = P(tr[-1] + (1.5, 0, 2.0)); gd.ellipse([nose[0] - 5 * S, nose[1] - 5 * S, nose[0] + 5 * S, nose[1] + 5 * S], fill=(255, 200, 150))

# ---- THE GRID's floor ----
for k in range(-40, 41, 2):
    v.line3d((k * 4.0, 2.0, 0), (k * 4.0, FAR, 0), dim(GRIDC, 0.55), 0.8, 3, steps=40, dimGlow=0.35)
yy = 2.0
while yy < FAR:
    v.line3d((-170, yy, 0), (170, yy, 0), dim(GRIDC, 0.55), 0.8, 3, steps=30, dimGlow=0.35); yy *= 1.18

# ---- the ride's track, running ahead into the city ----
def track(y):                                               # a gentle curve to the right, then back
    return 2.4 * math.sin(y / 40.0)
ys = np.linspace(1.5, 140, 140)
for side in (-0.9, 0.9):
    v.tube([P((track(y) + side, y, 0.25)) for y in ys if v.depth((0, y, 0)) > 0.5], mix(ORANGE, WHITE, 0.25), 3.0, 12)
y = 1.5
while y < 140:                                              # its ties, each lit underneath
    a_, b_ = P((track(y) - 1.3, y, 0.1)), P((track(y) + 1.3, y, 0.1))
    ad.line([a_, b_], fill=dim(PINK, 0.9), width=max(1, min(5 * S, int(v.px(0.08, (0, y, 0))))))
    gd.line([a_, b_], fill=dim(PINK, 0.45), width=max(1, min(10 * S, int(v.px(0.2, (0, y, 0))))))
    y += 1.6 + y * 0.04

out = v.render(halo=90)
scene = out.resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
TARGS = ('TOMORROWLAND', 'JosefinSans%5Bwght%5D.ttf', 94, 96, 'tube'); TKW = {'spacing': 4, 'variation': [300]}
s, al, sh = g['title'](*TARGS, **TKW)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_TL.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('title', TARGS, TKW))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'TL')
